"""The live recorder: connects to IB Gateway (paper, read-only), streams market data and writes it to the Store.

Records only. It connects with ``readonly=True`` and never calls an order method. Paper rule as in the broker
adapter: live ports refused and every managed account must start with ``DU``.

Day cycle (New York time, US trading days only):

* 04:00  build the watchlist (switcher, crawler news + watchlist, IBKR scanner); start Level 1 on up to ``lines``
* every ``rebuild_minutes``: rebuild (crawler pre-market gappers join once ready, ~09:35), add/drop names
* every ``rerank_minutes``: re-score live activity, move tick-by-tick and Level 2 to the hottest names
* every 2 minutes: crawler halts and new crawler signals become ``events`` rows (signal ids kept)
* every ``flush_seconds``: buffered rows to part files; ``status.json`` every 30 s for the overseer
* 20:00  cancel everything, flush, compact the day, disconnect until the next session
"""
from __future__ import annotations

import json
import logging
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import yaml

from tradebot.intraday.clock import NY, rule_session
from tradebot.orderflow import watchlist as wl
from tradebot.orderflow.store import Store, compact

log = logging.getLogger("orderflow")

LIVE_PORTS = {7496, 4001}
CONFIG = Path(__file__).resolve().parents[3] / "config" / "orderflow.yaml"
NOT_SUBSCRIBED = {354, 10089, 10090, 10091, 10092, 10167, 10168, 10186}   # per-symbol data permission messages
COMPETING = 10197                                                               # live login elsewhere took the data
LIMIT_HIT = {101, 309, 10190}
ETP_TYPES = {"ETF", "ETN", "ETMF", "ETC"}                                         # IBKR stockType of exchange-traded products                                                   # too many lines / depth / tbt


def load_config(path: Path | str | None = None) -> dict:
    return yaml.safe_load(Path(path or CONFIG).read_text())


def ns(t=None) -> int:
    if t is None:
        return time.time_ns()
    if isinstance(t, (int, float)):
        return int(t * 1e9)
    if isinstance(t, datetime):
        if t.tzinfo is None:
            t = t.replace(tzinfo=timezone.utc)
        return int(t.timestamp() * 1e9)
    return time.time_ns()


def _f(x) -> float | None:
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if x != x or x in (float("inf"), -float("inf")) or x == -1 else x


def ny_now(now: float | None = None) -> pd.Timestamp:
    return pd.Timestamp(now if now is not None else time.time(), unit="s", tz="UTC").tz_convert(NY)


def session_window(day: str, cfg: dict) -> tuple[float, float] | None:
    """Recording window (epoch seconds) for a New York date, or None when the market is shut."""
    if rule_session(day) is None:
        return None
    s = pd.Timestamp(f"{day} {cfg['session']['start']}", tz=NY)
    e = pd.Timestamp(f"{day} {cfg['session']['end']}", tz=NY)
    return s.timestamp(), e.timestamp()


class Recorder:
    def __init__(self, ib, root: Path | str, cfg: dict | None = None, crawler=None, host: str | None = None,
                 port: int | None = None, client_id: int | None = None, delayed: bool | None = None,
                 paper_log: str | None = None, clock=time.time):
        self.ib = ib
        self.root = Path(root)
        self.cfg = cfg or load_config()
        self.cr = crawler
        self.host = host or os.environ.get("IBKR_HOST", "127.0.0.1")
        self.port = port or int(os.environ.get("ORDERFLOW_PORT") or os.environ.get("IBKR_PORT") or 4002)
        self.client_id = client_id or int(os.environ.get("ORDERFLOW_CLIENT_ID", 41))
        self.delayed = (os.environ.get("ORDERFLOW_DELAYED") == "1") if delayed is None else delayed
        self.paper_log = paper_log or os.environ.get("PAPER_LOG_DIR")
        self.clock = clock
        if self.port in LIVE_PORTS:
            raise RuntimeError(f"port {self.port} is a LIVE port; the recorder is paper only")
        self.store: Store | None = None
        self.day: str | None = None
        self.contracts: dict[str, object] = {}      # symbol -> qualified contract
        self.tickers: dict[str, object] = {}        # symbol -> Ticker (Level 1)
        self.added_at: dict[str, float] = {}
        self.reasons: dict[str, list[str]] = {}
        self.kind: dict[str, dict] = {}          # symbol -> {"type": IBKR stockType, "name", "underlying", "lev"}
        self.hot: dict[str, float] = {}             # symbol -> time it got its slot
        self.depth_direct: set[str] = set()     # names whose Level 2 comes straight from NASDAQ (TotalView), not SMART
        self.depth_refused: set[str] = set()    # NASDAQ direct depth was refused: stay on SMART (no ping-pong)
        self.depth_venues: dict[str, list[str]] = {}   # from warning 2152: depth venues IBKR serves per name
        self.line_refused: dict[str, float] = {}  # Level 1 refused with 101 (account's lines full): probed every 15 min
        self.hot_log: list[dict] = []           # last slot changes, for the dashboard's Server page
        self.min_rows: dict[int, int] = {}       # minute (epoch // 60) -> Level 1 rows, since this process started
        self.rec_since: float | None = None
        self.l1_seen = 0                          # Level 1 rows since start, for the rows-a-minute heartbeat
        self.rate_mark: tuple[float, int] | None = None
        self.l1_per_min: float | None = None
        self.line_refused_at = 0.0               # time of the latest 101
        self.line_cap: int | None = None          # Level 1 lines that actually fit today (learned from 101); None = config
        self.hot_order: list[str] = []
        self.hot_slot: dict[str, int] = {}       # hot symbol -> slot index of the frozen design (hot.strata)
        self.hot_label: dict[str, str] = {}      # hot symbol -> why it got the slot (catalyst/nonews/flex.../fill)
        self.halt_at: dict[str, float] = {}      # symbol -> time of its latest halt or resume (crawler or IBKR)
        self.halt_names: dict[str, float] = {}   # names put on the list because the crawler saw them halt
        self.vol_mark: dict[str, float] = {}
        self.halted: dict[str, float] = {}
        self.seen_halts: set[str] = set()
        self.halt_after: int | None = None
        self.sig_after: int | None = None
        self.scanner_rows: list[tuple[str, int, str]] = []
        self.liquid_scan: list[tuple[str, int, str]] = []    # IBKR scans over $20+ stocks (liquid in-play slots)
        self.liquid_universe: dict[str, dict] = {}           # symbol -> {close, adv_usd_m}; loaded per session
        self.liquid_earnings: set[str] = set()               # liquid names reporting today (crawler calendar)
        self.liquid_wide: dict[str, float] = {}              # liquid names quoted too wide today -> spread bps
        self.liquid_now: list[str] = []                      # names holding a reserved place right now
        self.liquid_only: set[str] = set()                   # of those, on the list only through the reservation
        self.news_extra: list[tuple[str, float, str]] = []
        self.errors: list[dict] = []
        self.no_data: set[str] = set()
        self.timers: dict[str, float] = {"retry_denied": clock()}
        self.last_tick = 0.0
        self.competing_since: float | None = None
        self.subscribed_at = 0.0
        self._wired = False

    # --- connection ---------------------------------------------------------------------------------------
    def connect(self) -> None:
        if not self.ib.isConnected():
            self.ib.connect(self.host, self.port, clientId=self.client_id, readonly=True, timeout=20)
        accts = list(self.ib.managedAccounts() or [])
        if not accts or any(not a.startswith("DU") for a in accts):
            self.ib.disconnect()
            raise RuntimeError("Gateway is logged into a non-paper account; disconnected (paper only)")
        self.ib.reqMarketDataType(3 if self.delayed else 1)
        if not self._wired:
            self.ib.pendingTickersEvent += self.on_tickers
            self.ib.errorEvent += self.on_error
            self.ib.disconnectedEvent += self.on_disconnect
            self._wired = True
        if self.store:
            self.store.event(ns(), None, "connect", str(self.client_id), {"accounts": len(accts), "delayed": self.delayed})

    def on_disconnect(self) -> None:
        if self.store:
            self.store.event(ns(), None, "disconnect")
        self.tickers.clear()
        self.hot.clear()
        self.hot_order = []
        self.depth_direct.clear()

    def on_error(self, req_id, code, msg, contract=None, *_) -> None:
        sym = getattr(contract, "symbol", None) if contract is not None else None
        if code in (2104, 2106, 2107, 2108, 2158, 2119, 2100, 2150, 2188):   # farm status / harmless notices
            return
        if code == 162 and "scanner subscription cancelled" in str(msg).lower():
            return                     # IBKR's normal reply when a one-off scanner request ends
        e = {"t": round(self.clock()), "code": code, "symbol": sym, "msg": str(msg)[:200]}
        self.errors = (self.errors + [e])[-30:]
        if code == 309:   # "Max number (N) of market depth requests has been reached": learn the account's real cap
            import re
            m = re.search(r"\((\d+)\)", str(msg))
            cap = int(m.group(1)) if m else max(1, self.cfg["hot"]["depth"] - 1)
            if cap < self.cfg["hot"]["depth"]:
                self.cfg["hot"]["depth"] = cap
                if self.store:
                    self.store.event(ns(), sym, "depth_cap", str(cap), str(msg)[:200])
            return
        if code == 101 and sym and sym in self.tickers and sym not in self.hot:
            # "Max number of tickers": the account's ~100 lines were full (another client, e.g. the 15-min IBKR pass,
            # held some, or IBKR hadn't released a just-cancelled line). The request never started, so the name
            # would sit in the list with no data; take it out and retry it shortly.
            del self.tickers[sym]
            self.line_refused[sym] = self.clock()
            # learn the real cap so watch() stops asking (no more 101 storms every minute); depth books and
            # tick-by-tick streams share the account's lines, so the cap moves with the hot set
            self.line_cap = len(self.tickers)
            self.line_refused_at = self.clock()
            if self.store:
                self.store.event(ns(), sym, "line_refused", "101", str(msg)[:200])
            return
        if code == 2152 and sym:      # which venues' depth IBKR is serving for this name (e.g. "NASDAQ; IEX")
            got = str(msg).split("Depth:", 1)[1] if "Depth:" in str(msg) else ""
            for stop in ("Top:", "Need additional", "Unknown market"):      # served venues only
                got = got.split(stop)[0]
            self.depth_venues[sym] = [v.strip() for v in got.split(";") if v.strip()]
        auto = str(self.cfg["hot"].get("depth_exchange", "auto")).lower() == "auto"
        if code == 2152 and sym and auto and sym in self.hot_order[:self.cfg["hot"]["depth"]]:
            need = str(msg).split("Need additional market data permissions - Depth:")
            if len(need) > 1 and "NASDAQ" in need[1].split("Unknown")[0] and sym not in self.depth_direct \
                    and sym not in self.depth_refused:
                self.reroute_depth(sym, True, str(msg))
                return
        if code in NOT_SUBSCRIBED and sym in self.depth_direct and auto:
            self.depth_refused.add(sym)
            self.reroute_depth(sym, False, f"NASDAQ direct depth refused ({code})")   # fall back to SMART/IEX
        elif code in NOT_SUBSCRIBED and sym:
            self.no_data.add(sym)
        if code == COMPETING:
            if self.competing_since is None:
                self.competing_since = self.clock()
            e["msg"] = "competing live session: a live TWS/IBKR Mobile login is using the market data"
        if self.store:
            self.store.event(ns(), sym, "ib_error", str(code), str(msg)[:300])

    # --- incoming data ------------------------------------------------------------------------------------
    def on_tickers(self, tickers) -> None:
        if self.store is None:
            return
        recv = ns()
        add = self.store.add
        from ib_async import TickByTickAllLast, TickByTickBidAsk
        for t in tickers:
            sym = t.contract.symbol
            if t.ticks:
                add("l1", (recv, sym, _f(t.bid), _f(t.bidSize), _f(t.ask), _f(t.askSize), _f(t.last), _f(t.lastSize),
                           _f(t.volume), _f(t.high), _f(t.low), _f(t.close), _f(t.halted), _f(t.shortableShares),
                           int(t.marketDataType or 0)))
                self.last_tick = self.clock()
                self.l1_seen += 1
                m = int(self.last_tick // 60)
                self.min_rows[m] = self.min_rows.get(m, 0) + 1
                self.competing_since = None
                h = _f(t.halted) or 0.0
                if h != self.halted.get(sym, 0.0):
                    self.store.event(recv, sym, "ibkr_halted" if h else "ibkr_resumed", str(h))
                    self.halted[sym] = h
                    self.halt_at[sym] = self.clock()
            for x in t.tickByTicks or ():
                if isinstance(x, TickByTickAllLast):
                    a = x.tickAttribLast
                    add("trades", (ns(x.time), recv, sym, _f(x.price), _f(x.size), x.exchange or None,
                                   x.specialConditions or None, bool(getattr(a, "pastLimit", False)),
                                   bool(getattr(a, "unreported", False))))
                elif isinstance(x, TickByTickBidAsk):
                    add("quotes", (ns(x.time), recv, sym, _f(x.bidPrice), _f(x.askPrice), _f(x.bidSize), _f(x.askSize)))
            for d in t.domTicks or ():
                add("depth", (ns(d.time) if d.time else recv, sym, int(d.position), d.marketMaker or None,
                              int(d.operation), int(d.side), _f(d.price), _f(d.size)))

    # --- watchlist ----------------------------------------------------------------------------------------
    def scan(self) -> None:
        """IBKR's own scanner: live gainers/hot names, available before the crawler's 09:35 gapper list."""
        from ib_async import ScannerSubscription
        rows = []
        for code in self.cfg["watchlist"]["scanner_codes"]:
            try:
                sub = ScannerSubscription(instrument="STK", locationCode="STK.US.MAJOR", scanCode=code,
                                          numberOfRows=self.cfg["watchlist"]["scanner_rows"],
                                          abovePrice=self.cfg["min_price"])
                for r in self.ib.reqScannerData(sub) or []:
                    rows.append((r.contractDetails.contract.symbol, int(r.rank), code))
            except Exception as e:   # scanner trouble never stops the recorder
                self.on_error(-1, -1, f"scanner {code}: {type(e).__name__}: {e}")
        self.scanner_rows = rows
        lq = self.cfg["watchlist"].get("liquid") or {}
        rows = []
        for code in (lq.get("scanner_codes") or []) if self.liquid_universe else []:
            try:
                sub = ScannerSubscription(instrument="STK", locationCode="STK.US.MAJOR", scanCode=code,
                                          numberOfRows=int(lq.get("scanner_rows", 50)),
                                          abovePrice=float(lq.get("min_price", 20.0)))
                for r in self.ib.reqScannerData(sub) or []:
                    rows.append((r.contractDetails.contract.symbol, int(r.rank), code))
            except Exception as e:
                self.on_error(-1, -1, f"liquid scanner {code}: {type(e).__name__}: {e}")
        self.liquid_scan = rows

    def liquid_candidates(self, src: dict) -> list[tuple[str, float, str]]:
        """Liquid in-play names for the reserved places, best first (watchlist.liquid_rows). A reserved name quoted
        wider than `drop_spread_bps` in regular hours is left out for the rest of the day."""
        lq = self.cfg["watchlist"].get("liquid") or {}
        if not lq.get("slots") or not self.liquid_universe:
            return []
        ny = pd.Timestamp(self.clock(), unit="s", tz="UTC").tz_convert(NY)
        if (9, 45) <= (ny.hour, ny.minute) < (15, 55):
            for s in self.liquid_now:
                t = self.tickers.get(s)
                bid, ask = (_f(t.bid), _f(t.ask)) if t is not None else (None, None)
                if bid and ask and ask > bid > 0:
                    bps = 2e4 * (ask - bid) / (ask + bid)
                    if bps > float(lq.get("drop_spread_bps", 30)) and s not in self.liquid_wide:
                        self.liquid_wide[s] = round(bps, 1)
                        self.store.event(ns(), s, "liquid_wide", str(round(bps, 1)))
        return wl.liquid_rows(self.liquid_universe, src.get("news"), src.get("gap"), self.liquid_scan,
                              self.liquid_earnings, self.liquid_now, self.liquid_wide, self.cfg["excluded"],
                              int(lq.get("scanner_rows", 50)))

    def load_liquid(self) -> None:
        """Once a session: the liquid universe and which of its names report earnings today."""
        from tradebot.orderflow import liquid
        lq = self.cfg["watchlist"].get("liquid") or {}
        self.liquid_universe = {s: v for s, v in liquid.load(self.root).items()
                                if liquid.qualifies(v["close"], v["adv_usd_m"] * 1e6, float(lq.get("min_price", 20.0)),
                                                    float(lq.get("min_adv_usd_m", 100.0)))} if lq.get("slots") else {}
        self.liquid_earnings = set()
        if self.liquid_universe and self.cr is not None and self.cr.configured:
            try:
                e = self.cr.earnings(sorted(self.liquid_universe), days=1)
                self.liquid_earnings = {wl._sym(i.get("ticker")) for i in e.get("items") or []
                                        if str(i.get("date"))[:10] == self.day} - {None}
            except Exception as e:  # noqa: BLE001 - the calendar is one catalyst of several
                self.on_error(-1, -1, f"liquid earnings: {type(e).__name__}: {e}")

    def sources(self) -> tuple[dict, dict]:
        now = self.clock()
        since = (datetime.fromtimestamp(now, timezone.utc) - timedelta(hours=self.cfg["watchlist"]["news_hours"]))
        src, info = wl.crawler_sources(self.cr, self.day, since.isoformat(), self.cfg["min_price"])
        if self.news_extra:
            have = {s for s, *_ in src.get("news", [])}
            src.setdefault("news", []).extend(r for r in self.news_extra if r[0] not in have)
        src["switcher"] = wl.from_switcher(wl.read_switcher(self.paper_log), self.day)
        src["scanner"] = wl.from_scanner(self.scanner_rows)
        self.halt_names = {s: t for s, t in self.halt_names.items() if now - t <= 3600}   # stay an hour
        if self.halt_names:
            src["halt"] = [(s, 0.0, "halt") for s in sorted(self.halt_names, key=lambda k: -self.halt_names[k])]
        if self.sig_after is None and info.get("signals"):
            self.sig_after = max((s["id"] or 0) for s in info["signals"])
        return src, info

    def rebuild(self) -> None:
        self.scan()
        src, info = self.sources()
        # names already streaming get a small bonus so the list doesn't churn on noise
        src["streaming"] = [(s, 0.0, "streaming") for s in self.tickers if s not in self.cfg["core"]]
        never = set(self.cfg["excluded"])     # a data-permission message only keeps a name out of the hot set
        lq = self.cfg["watchlist"].get("liquid") or {}
        liquid = self.liquid_candidates(src)
        # with places reserved, the list is cut to the lines IBKR actually gives (once learned), so the reserved
        # names displace the bottom of the usual list instead of queueing behind names that already stream
        cap = self.cfg["lines"] if (self.line_cap is None or not liquid) else max(len(self.cfg["core"]), min(self.cfg["lines"], self.line_cap))
        ranked, self.liquid_only = wl.rank_reserved(src, cap, self.cfg["core"], never, liquid, int(lq.get("slots") or 0))
        self.liquid_now = [e.symbol for e in ranked if any(str(r).startswith(wl.LIQUID + " ") for r in e.reasons)]
        if liquid and self.line_cap is not None:      # hot names stay streaming whatever their rank: make room for them
            extra = len([h for h in self.hot if h not in {e.symbol for e in ranked}])
            keep = set(self.liquid_now) | set(self.hot)
            for e in [e for e in reversed(ranked) if not e.core and e.symbol not in keep][:extra]:
                ranked.remove(e)
        want = {e.symbol: e for e in ranked}
        for s in list(self.hot):        # hot names stay streaming
            want.setdefault(s, wl.Entry(s, 0, ["hot"]))
        drop = [s for s in self.tickers if s not in want or self.is_etp(s)]
        add = [s for s in want if s not in self.tickers]
        for s, e in want.items():
            self.reasons[s] = [r for r in e.reasons if r != "streaming"]
        for s in drop:
            self.unwatch(s)
        self.line_refused = {s: t for s, t in self.line_refused.items() if s not in want}
        self.watch(add)
        self.store.event(ns(), None, "watchlist", str(len(self.tickers)),
                         {"added": add, "dropped": drop, "sources": {k: len(v) for k, v in src.items()},
                          "liquid": self.liquid_now, "liquid_candidates": len(liquid),
                          "crawler_errors": info.get("errors"), "premarket_complete": info.get("premarket_complete"),
                          "premarket_snapshot": info.get("premarket_snapshot")})
        self.write_watchlist(ranked)

    def qualify(self, symbols: list[str]) -> list[str]:
        from ib_async import Stock
        need = [s for s in symbols if s not in self.contracts]
        for i in range(0, len(need), 40):
            batch = [Stock(s, "SMART", "USD") for s in need[i:i + 40]]
            try:
                got = self.ib.qualifyContracts(*batch)
            except Exception as e:
                self.on_error(-1, -1, f"qualify: {type(e).__name__}: {e}")
                continue
            for c in got or []:
                if c is not None and getattr(c, "conId", 0):
                    self.contracts[c.symbol] = c
        return [s for s in symbols if s in self.contracts]

    def watch(self, symbols: list[str]) -> None:
        now = self.clock()
        for s in self.qualify(symbols):
            if len(self.tickers) >= self.max_lines():
                break
            if self.is_etp(s):
                continue
            self.tickers[s] = self.ib.reqMktData(self.contracts[s], "236")
            self.added_at[s] = now
            self.subscribed_at = self.subscribed_at or now
            self.store.event(ns(), s, "watch_add", None, self.reasons.get(s))
            px = getattr(self.contracts[s], "primaryExchange", None)
            if px:
                self.store.event(ns(), s, "listing", px)
            self.ib.sleep(0.03)          # stay well under IBKR's 50 messages a second

    def unwatch(self, s: str) -> None:
        if s in self.hot:
            self.set_hot([h for h in self.hot_order if h != s])
        if s in self.tickers:
            try:
                self.ib.cancelMktData(self.contracts[s])
            except Exception:
                pass
            del self.tickers[s]
            self.store.event(ns(), s, "watch_drop")

    # --- hot set ------------------------------------------------------------------------------------------
    def instrument(self, s: str) -> dict:
        """IBKR stockType and long name (cached). A leveraged/inverse ETF gets its underlying from the fund name,
        e.g. "Defiance Daily Target 2x Long AVAV ETF" -> underlying AVAV, lev "2x long"."""
        if s in self.kind:
            return self.kind[s]
        k = {"type": None, "name": None, "underlying": None, "lev": None}
        try:
            det = self.ib.reqContractDetails(self.contracts[s]) if s in self.contracts else []
            if det:
                k["type"] = getattr(det[0], "stockType", None) or None
                k["name"] = getattr(det[0], "longName", None) or None
        except Exception as e:
            self.on_error(-1, -1, f"contract details {s}: {type(e).__name__}: {e}")
        m = wl.leveraged_underlying(k["name"] or "")
        if m:
            k["lev"], k["underlying"] = m
            k["type"] = k["type"] or "ETF"
        self.kind[s] = k
        if self.store and (k["type"] not in (None, "COMMON") or k["underlying"]):
            self.store.event(ns(), s, "instrument", k["type"], k)
        return k

    def catalyst(self, s: str) -> bool:
        """News, a pre-market gap or a switcher pick behind the name."""
        return any(r.split(" ", 1)[0] in ("news", "gap", "switcher") for r in self.reasons.get(s) or [])

    def is_etp(self, s: str) -> bool:
        """ETF/ETN (leveraged and inverse included): filtered out while the account can't trade them (James,
        9 Dec 2026; the IBKR complex/leveraged ETP permission is to be retried ~7 Jan 2027). Core index ETFs stay."""
        if s in self.cfg["core"] or not self.cfg.get("exclude_etps", True):
            return False
        k = self.instrument(s)
        return (k["type"] or "").upper() in ETP_TYPES or bool(k["underlying"])

    def rerank(self) -> None:
        h = self.cfg["hot"]
        scores = {}
        for s, t in self.tickers.items():
            if s in self.cfg["core"]:
                continue
            vol, last, prev = _f(t.volume) or 0.0, _f(t.last) or _f(t.close) or 0.0, _f(t.close)
            dv = max(vol - self.vol_mark.get(s, 0.0), 0.0) * last
            move = (last / prev - 1) * 100 if prev and last else 0.0
            scores[s] = wl.hot_score(dv, move)
            self.vol_mark[s] = vol
        slots = max(h["depth"], h["tbt_last"])
        never = set(self.no_data) | self.liquid_only    # reserved-only names never take a hot slot (frozen rule)
        for s in scores:
            if self.is_etp(s):              # backstop: watch() already keeps ETPs off the list
                never.add(s)
        strata = list(h.get("strata") or [])
        if strata:                          # frozen design: one slot per situation (docs/orderflow.md)
            strata = (strata + ["flex"] * slots)[:slots]
            picks = wl.pick_strata(scores, self.hot, self.hot_slot, strata,
                                   {s: wl.tags(self.reasons.get(s)) for s in self.tickers}, self.halt_at,
                                   self.clock(), h["min_hold_minutes"] * 60, h["switch_ratio"],
                                   float(h.get("halt_window_minutes", 30)) * 60, never=never)
            self.hot_slot = {s: i for s, i, _ in picks}
            for s, _i, label in picks:
                if label:
                    self.hot_label[s] = label
            self.hot_label = {s: v for s, v in self.hot_label.items() if s in self.hot_slot}
            new = [s for s, _i, _l in picks]
        else:                               # old rule: the most active names, news-backed names boosted
            boost = float(h.get("catalyst_boost", 1.0))
            for s in scores:
                if s not in never and boost != 1.0 and self.catalyst(s):
                    scores[s] *= boost
            new = wl.pick_hot(scores, self.hot, slots, self.clock(), h["min_hold_minutes"] * 60, h["switch_ratio"],
                              never=never)
        new.sort(key=lambda s: -scores.get(s, 0.0))
        self.set_hot(new, scores)

    def depth_route(self, s: str):
        """(contract, isSmartDepth) for a name's Level 2.

        hot.depth_exchange: SMART (aggregated; needs depth rights on every venue, else IBKR serves IEX only),
        NASDAQ (TotalView straight from Nasdaq for every hot name), or auto (default: SMART, and a name moves to
        NASDAQ direct when IBKR answers 2152 "Need additional market data permissions - Depth: NASDAQ").
        """
        mode = str(self.cfg["hot"].get("depth_exchange", "auto")).upper()
        c = self.contracts[s]
        if mode == "NASDAQ" or s in self.depth_direct:
            from copy import copy
            d = copy(c)
            d.exchange = "NASDAQ"
            return d, False
        return c, True

    def reroute_depth(self, s: str, direct: bool, why: str) -> None:
        if s not in self.contracts or (s in self.depth_direct) == direct:
            return
        try:
            c, smart = self.depth_route(s)
            self.ib.cancelMktDepth(c, isSmartDepth=smart)
        except Exception:
            pass
        (self.depth_direct.add if direct else self.depth_direct.discard)(s)
        c, smart = self.depth_route(s)
        self.ib.reqMktDepth(c, numRows=self.cfg["hot"]["depth_rows"], isSmartDepth=smart)
        if self.store:
            self.store.event(ns(), s, "depth_route", "NASDAQ" if direct else "SMART", why[:200])

    def max_lines(self) -> int:
        cap = self.cfg["lines"] + len(self.hot)
        return cap if self.line_cap is None else min(cap, self.line_cap)

    def retry_lines(self, wait_s: float = 900.0, probe: int = 2) -> None:
        """Every 15 min: let the learned cap rise by a couple of lines and probe refused names. A 101 can be a
        passing thing (IBKR had not yet released lines cancelled a moment earlier at a rebuild), and on 11 Dec that
        ratcheted the cap from 68 down to 55 with nothing to raise it again. If the extra names stream, the cap
        stays up; if IBKR refuses, on_error puts it back and stamps the time, so this waits another 15 minutes."""
        now = self.clock()
        if self.line_cap is None or now - self.line_refused_at < wait_s:
            return
        due = [s for s, t in self.line_refused.items() if now - t >= wait_s and s not in self.tickers][:probe]
        for s in due:
            del self.line_refused[s]
        self.line_cap = len(self.tickers) + probe
        if self.line_cap >= self.cfg["lines"] + len(self.hot):
            self.line_cap = None                 # back to the configured limit: nothing learned any more
        if due:
            self.watch(due)
        else:
            self.timers.pop("rebuild", None)     # the next loop's rebuild fills the freed room from the watchlist

    def retry_depth(self) -> None:
        """Hourly: try NASDAQ direct again for hot names it refused (a TotalView API add-on can switch on mid-day)."""
        refused, self.depth_refused = self.depth_refused, set()
        if str(self.cfg["hot"].get("depth_exchange", "auto")).lower() != "auto":
            return
        for s in refused:
            if s in self.hot_order[:self.cfg["hot"]["depth"]]:
                self.reroute_depth(s, True, "hourly retry of NASDAQ direct depth")

    def set_hot(self, new: list[str], scores: dict | None = None) -> None:
        h = self.cfg["hot"]
        old = list(self.hot_order)

        def roles(order):
            return {"depth": set(order[:h["depth"]]), "AllLast": set(order[:h["tbt_last"]]),
                    "BidAsk": set(order[:h["tbt_bidask"]])}
        was, now_ = roles(old), roles(new)
        for kind in ("depth", "AllLast", "BidAsk"):
            for s in was[kind] - now_[kind]:
                try:
                    if kind == "depth":
                        c, smart = self.depth_route(s)
                        self.ib.cancelMktDepth(c, isSmartDepth=smart)
                    else:
                        self.ib.cancelTickByTickData(self.contracts[s], kind)
                except Exception:
                    pass
        for kind in ("depth", "AllLast", "BidAsk"):
            for s in now_[kind] - was[kind]:
                if s not in self.contracts:
                    continue
                if kind == "depth":
                    c, smart = self.depth_route(s)
                    self.ib.reqMktDepth(c, numRows=h["depth_rows"], isSmartDepth=smart)
                else:
                    self.ib.reqTickByTickData(self.contracts[s], kind, 0, False)
                self.ib.sleep(0.05)
        t = self.clock()
        for s in set(old) - set(new):
            self.hot.pop(s, None)
            self.store.event(ns(), s, "hot_off")
            self.hot_log.append({"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), "symbol": s, "on": False})
        for s in new:
            if s not in self.hot:
                self.hot[s] = t
                self.store.event(ns(), s, "hot_on", self.hot_label.get(s),
                                 {"score": round((scores or {}).get(s, 0.0), 3), "why": self.reasons.get(s),
                                  "slot": self.hot_label.get(s), "sel": self.cfg["hot"].get("selection")})
                self.hot_log.append({"t": datetime.now(timezone.utc).isoformat(timespec="seconds"), "symbol": s,
                                     "on": True, "slot": self.hot_label.get(s),
                                     "score": round((scores or {}).get(s, 0.0), 2)})
        del self.hot_log[:-80]
        self.hot_order = list(new)

    # --- crawler events -----------------------------------------------------------------------------------
    def poll_crawler(self) -> None:
        from tradebot.crawler.client import CrawlerError
        if self.cr is None or not self.cr.configured:
            return
        since = None
        if self.halt_after is None:
            since = pd.Timestamp(f"{self.day} {self.cfg['session']['start']}", tz=NY).tz_convert("UTC").isoformat()
        items, self.halt_after = wl.crawler_halts(self.cr, self.halt_after, since)
        for hlt in items:
            sym = wl._sym(hlt.get("ticker"))
            hid = hlt.get("id")
            for kind, at in (("halt", hlt.get("halted_at")), ("resume", hlt.get("resumed_at"))):
                key = f"{kind}|{hid if hid is not None else sym}|{at if hid is None else ''}"
                if not sym or not at or key in self.seen_halts:
                    continue
                self.seen_halts.add(key)
                try:
                    ts = ns(pd.Timestamp(at).to_pydatetime())
                except (ValueError, TypeError):
                    ts = ns()
                if abs(self.clock() - ts / 1e9) <= 1800:      # fresh: the flex hot slot goes to it (frozen design)
                    self.halt_at[sym] = max(self.halt_at.get(sym, 0.0), ts / 1e9)
                    if sym not in self.tickers and sym not in self.cfg["excluded"]:
                        self.reasons[sym] = [f"halt {hlt.get('halt_code') or ''}".strip()]
                        self.halt_names[sym] = self.clock()
                        try:
                            self.watch([sym])
                        except Exception as e:
                            log.warning("halt watch %s: %s", sym, e)
                self.store.event(ts, sym, kind, hlt.get("halt_code"),
                                 {"halt_id": hid, "resume_id": hlt.get("resume_id"), "reason": hlt.get("reason"),
                                  "news_halt": hlt.get("news_halt"), "halt_time_et": hlt.get("halt_time_et"),
                                  "resume_time_et": hlt.get("resume_time_et"), "first_seen_at": hlt.get("first_seen_at"),
                                  "resume_seen_at": hlt.get("resume_seen_at"),
                                  "seen_delay_minutes": hlt.get("seen_delay_minutes"), "watched": sym in self.tickers})
        if self.sig_after is None:
            return
        try:
            sigs, nxt, _ = self.cr.signals(self.sig_after, max_pages=5)
        except CrawlerError:
            return
        for g in sigs:
            sym = wl._sym(g.get("ticker"))
            if not sym:
                continue
            self.store.event(ns(), sym, "crawler_signal", str(g.get("id")),
                             {"label": g.get("label"), "type": g.get("type"), "title": (g.get("title") or "")[:200],
                              "published_at": g.get("published_at"), "watched": sym in self.tickers})
        self.news_extra += [r for r in wl.from_signals(sigs, self.cfg["min_price"])]
        if nxt is not None:
            self.sig_after = nxt

    # --- files --------------------------------------------------------------------------------------------
    def write_watchlist(self, ranked) -> None:
        d = self.root / self.day
        d.mkdir(parents=True, exist_ok=True)
        (d / "watchlist.json").write_text(json.dumps(
            {"made": datetime.now(timezone.utc).isoformat(), "names": [
                {"symbol": e.symbol, "score": round(e.score, 3) if not e.core else None, "reasons": e.reasons}
                for e in ranked]}, indent=1))

    def stale(self, quiet_s: float = 300) -> bool:
        """No Level 1 update from any streaming name for `quiet_s`: the feed is dead (e.g. a competing live session)."""
        if not self.tickers:
            return False
        since = max(self.last_tick, self.subscribed_at)
        return since > 0 and self.clock() - since >= quiet_s

    def resubscribe(self) -> None:
        """Cancel and re-request every stream. IBKR doesn't always resume data by itself after a competing session."""
        syms, hot = list(self.tickers), list(self.hot_order)
        self.store.event(ns(), None, "resubscribe", None,
                         {"names": len(syms), "competing": self.competing_since is not None,
                          "quiet_s": round(self.clock() - max(self.last_tick, self.subscribed_at))})
        try:
            self.set_hot([])
        except Exception:
            pass
        for s in syms:
            try:
                self.ib.cancelMktData(self.contracts[s])
            except Exception:
                pass
        self.tickers.clear()
        self.ib.sleep(1)
        self.watch(syms)
        self.subscribed_at = self.clock()
        if hot:
            self.set_hot([h for h in hot if h in self.tickers])

    def quiet_minutes(self) -> dict:
        """Minutes with no Level 1 row at all since this process began recording today (a live view of holes;
        the nightly gap file in pool/gaps/ is the full record)."""
        if self.rec_since is None:
            return {"since": None, "minutes": 0, "missing": 0, "gaps": []}
        a, b = int(self.rec_since // 60) + 1, int(self.clock() // 60)      # whole minutes only
        gaps, run = [], None
        for m in range(a, b):
            if self.min_rows.get(m):
                if run:
                    gaps.append(run)
                    run = None
            else:
                run = [run[0], m] if run else [m, m]
        if run:
            gaps.append(run)
        hm = lambda m: ny_now(m * 60).strftime("%H:%M")      # noqa: E731
        return {"since": datetime.fromtimestamp(self.rec_since, timezone.utc).isoformat(timespec="seconds"),
                "minutes": max(b - a, 0), "missing": sum(y - x + 1 for x, y in gaps),
                "gaps": [{"from": hm(x), "to": hm(y + 1), "minutes": y - x + 1} for x, y in gaps[-20:]]}

    def status(self, state: str) -> dict:
        now = self.clock()
        if self.rate_mark is None:
            self.rate_mark = (now, self.l1_seen)
        elif now - self.rate_mark[0] >= 60:          # Level 1 rows a minute over the last minute or so
            self.l1_per_min = round((self.l1_seen - self.rate_mark[1]) * 60 / (now - self.rate_mark[0]), 1)
            self.rate_mark = (now, self.l1_seen)
        st = {"time": datetime.now(timezone.utc).isoformat(), "state": state, "day": self.day,
              "connected": bool(self.ib.isConnected()), "delayed": self.delayed, "client_id": self.client_id,
              "streaming": len(self.tickers), "hot": self.hot_order,
              "selection": self.cfg["hot"].get("selection"),
              "watch_selection": self.cfg["watchlist"].get("selection"), "liquid": self.liquid_now,
              "liquid_universe": len(self.liquid_universe),
              "hot_slots": {h: self.hot_label.get(h) for h in self.hot_order}, "no_data": sorted(self.no_data)[:50],
              "last_tick_age_s": round(self.clock() - self.last_tick) if self.last_tick else None,
              "competing_session": self.competing_since is not None,
              "depth_direct": sorted(self.depth_direct), "depth_slots": self.cfg["hot"]["depth"],
              "line_refused": sorted(self.line_refused),
              "line_cap": self.line_cap, "l1_rows_per_min": self.l1_per_min,
              "watching": {k: self.reasons.get(k) or (["core"] if k in self.cfg["core"] else []) for k in sorted(self.tickers)},
              "hot_log": self.hot_log[-40:], "quiet": self.quiet_minutes(),
              "depth_venues": {h: self.depth_venues.get(h) for h in self.hot_order[:self.cfg["hot"]["depth"]]},
              "rows": dict(self.store.counts) if self.store else {}, "errors": self.errors[-10:]}
        self.root.mkdir(parents=True, exist_ok=True)
        tmp = self.root / ".status.json.tmp"
        tmp.write_text(json.dumps(st, indent=1))
        tmp.replace(self.root / "status.json")
        return st

    # --- main loop ----------------------------------------------------------------------------------------
    def due(self, key: str, every_s: float) -> bool:
        now = self.clock()
        if now - self.timers.get(key, 0) >= every_s:
            self.timers[key] = now
            return True
        return False

    def end_day(self) -> None:
        try:
            self.set_hot([])
        except Exception:
            pass
        for s in list(self.tickers):
            self.unwatch(s)
        self.line_refused.clear()
        self.line_cap = None
        if self.store:
            self.store.event(ns(), None, "session_end")
            self.store.flush()
            rows = compact(self.store.day_dir)
            (self.store.day_dir / "summary.json").write_text(json.dumps(
                {"day": self.day, "rows": rows, "errors": self.errors, "no_data": sorted(self.no_data),
                 "delayed": self.delayed}, indent=1))
        self.status("idle")
        self.store, self.day = None, None
        self.subscribed_at, self.last_tick, self.competing_since = 0.0, 0.0, None
        self.timers = {"retry_denied": self.clock()}
        self.no_data.clear()
        self.depth_refused.clear()
        self.news_extra, self.scanner_rows, self.vol_mark, self.halted = [], [], {}, {}
        self.hot_slot, self.hot_label, self.halt_at, self.halt_names = {}, {}, {}, {}
        self.liquid_scan, self.liquid_wide, self.liquid_now, self.liquid_only = [], {}, [], set()
        self.rec_since, self.min_rows = None, {}
        self.seen_halts.clear()
        self.sig_after = None
        self.halt_after = None

    def run_session(self, day: str, end_s: float) -> None:
        cfg = self.cfg
        self.day = day
        self.store = Store(self.root, day)
        self.store.event(ns(), None, "session_start", None, {"delayed": self.delayed})
        self.rec_since, self.min_rows, self.hot_log = self.clock(), {}, []
        h = cfg["hot"]
        self.store.event(ns(), None, "selection", h.get("selection"),
                         {k: h.get(k) for k in ("strata", "depth", "tbt_last", "tbt_bidask", "rerank_minutes",
                                                "min_hold_minutes", "switch_ratio", "halt_window_minutes")})
        w = cfg["watchlist"]
        self.load_liquid()
        self.store.event(ns(), None, "watch_selection", w.get("selection"),
                         {**(w.get("liquid") or {}), "universe": len(self.liquid_universe),
                          "earnings_today": sorted(self.liquid_earnings)})
        while self.clock() < end_s:
            if not self.ib.isConnected():
                try:
                    self.connect()
                    self.timers.pop("rebuild", None)        # re-subscribe everything
                except Exception as e:
                    log.warning("connect failed: %s", e)
                    self.on_error(-1, -1, f"connect: {e}")
                    self.status("waiting for gateway")
                    time.sleep(30)
                    continue
            try:
                if self.due("rebuild", cfg["watchlist"]["rebuild_minutes"] * 60):
                    self.rebuild()
                if self.due("rerank", cfg["hot"]["rerank_minutes"] * 60):
                    self.rerank()
                if self.due("retry_denied", 3600):
                    self.no_data.clear()       # retry names refused data: subscriptions can switch on mid-day
                    self.retry_depth()
                if self.due("lines", 900):
                    self.retry_lines()
                if self.due("crawler", 120):    # the crawler itself refreshes halts about every 2 minutes
                    self.poll_crawler()
                if self.due("heal", 120) and self.stale():
                    self.resubscribe()
                if self.due("flush", cfg["flush_seconds"]):
                    self.store.flush()
                if self.due("status", 30):
                    self.status("recording")
            except ConnectionError as e:
                self.on_error(-1, -1, f"connection lost: {e}")
            self.ib.sleep(1)
        self.end_day()

    def run_forever(self) -> None:
        """Sleep until the next session window, record it, repeat. Gateway's daily restart is handled by reconnecting."""
        while True:
            now = self.clock()
            day = ny_now(now).strftime("%Y-%m-%d")
            win = session_window(day, self.cfg)
            if win and win[0] <= now < win[1]:
                self.run_session(day, win[1])
                continue
            if self.ib.isConnected():
                self.ib.disconnect()
            self.status("idle")
            time.sleep(60)
