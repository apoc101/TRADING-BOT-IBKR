"""Overnight backfill of IBKR historical ticks (trades and top-of-book quotes, no Level 2) for past big movers.

Research only: read-only connection, its own client id (61), never touches the recorder (41) or the watcher (51).
It runs while the market is shut (systemd timer 20:45 New York) and stops by itself at ``stop`` (03:30 New York),
before the recorder's 04:00 start, so it never competes for pacing during a session.

Queue: ``config/orderflow_movers.csv`` (date, symbol, ret, gap, dollar_volume, close, rank). Two ways a name is
picked (``picks()``), recorded in the ``pick`` column of the research pool:
  gap   top ``per_day`` per date by |opening gap| among gaps of ``clean_gap``+ (known at 09:30 New York, so the
        opening-hour returns are free of hindsight; use this set for any net-return test)
  move  top ``per_day`` per date by dollar volume among |day move| 25%+ or gap 20%+ (chosen with hindsight of the
        whole day: rank-within-name-day statistics only)
Order: gap picks before ``holdout`` oldest first (the research walk-forward period), then move-only picks before
``holdout``, then everything later, newest first. Each name-day takes the trades between ``trades`` times and quotes
between ``quotes`` times (New York), capped at ``max_requests`` requests each.

IBKR rules followed: at most 1,000 ticks per request; historical requests paced to ``gap_seconds`` apart
(12 s = 50 per 10 minutes, under IBKR's 60); times are whole seconds. The Gateway's nightly restart (23:50 New York)
is ridden out by reconnecting.

Output (same columns as the live recorder, so features.py reads both):
  <root>/history/<date>/trades/part-<SYMBOL>.parquet, <root>/history/<date>/quotes/part-<SYMBOL>.parquet
  <root>/history/progress.json   {"<date>|<symbol>": {"trades": "done|partial|empty|failed", ...}}
Caveat: a ticker that was delisted can't be found (marked "unknown"); a ticker later reused by another company
would resolve to the new one, so old rows are checked against the panel close (``close`` column) within 35%.
"""
from __future__ import annotations

import csv
import asyncio
import json
import logging
import os
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from tradebot.orderflow.store import STREAMS, _schema

log = logging.getLogger("orderflow.backfill")
NY = "America/New_York"
LIVE_PORTS = {7496, 4001}

DEFAULTS = {"client_id": 61, "per_day": 5, "trades": ["09:30", "10:30"], "quotes": ["09:30", "10:00"],
            "max_requests": 60, "gap_seconds": 12.0, "stop": "03:30", "since": "2025-01-01",
            "movers": "config/orderflow_movers.csv", "clean_gap": 0.20, "holdout": "2025-12-01"}


def picks(path: Path | str, per_day: int, since: str = "", clean_gap: float = 0.20) -> pd.DataFrame:
    """date, symbol, gap, gap_rank, pick ("gap", "move" or "gap+move") for every queued name-day."""
    d = pd.read_csv(path, dtype={"date": str, "symbol": str})
    d = d[(d["date"] >= since) & (d["symbol"] != "TJX")].copy()
    d["absgap"] = d["gap"].abs()
    g = d[d["absgap"] >= clean_gap].copy()
    g["gap_rank"] = g.groupby("date")["absgap"].rank(ascending=False, method="first")
    d = d.merge(g[["date", "symbol", "gap_rank"]], on=["date", "symbol"], how="left")
    is_gap = d["gap_rank"].fillna(1e9) <= per_day
    is_move = d["rank"].fillna(1e9).astype(float) <= per_day
    d = d[is_gap | is_move].copy()
    d["pick"] = [("gap+move" if a and b else "gap" if a else "move") for a, b in zip(is_gap[d.index], is_move[d.index])]
    return d.drop(columns="absgap").reset_index(drop=True)


def load_queue(path: Path | str, per_day: int, since: str, done: dict, clean_gap: float = 0.20,
               holdout: str = "2025-12-01") -> list[dict]:
    d = picks(path, per_day, since, clean_gap)
    rows = []
    for r in d.to_dict("records"):
        if done.get(f"{r['date']}|{r['symbol']}", {}).get("final"):
            continue
        r = {k: ("" if (isinstance(v, float) and v != v) else v) for k, v in r.items()}
        if r["date"] < holdout:
            tier = 0 if "gap" in r["pick"] else 1
        else:
            tier = 2
        r["_tier"] = tier
        rows.append(r)
    early = sorted((r for r in rows if r["_tier"] < 2),
                   key=lambda r: (r["_tier"], r["date"], -float(r.get("dollar_volume") or 0)))
    late = sorted((r for r in rows if r["_tier"] == 2),
                  key=lambda r: (r["date"], float(r.get("dollar_volume") or 0)), reverse=True)
    return early + late


def ny_dt(day: str, hhmm: str) -> datetime:
    return pd.Timestamp(f"{day} {hhmm}", tz=NY).to_pydatetime().astimezone(timezone.utc)


class Backfill:
    def __init__(self, ib, root: Path | str, cfg: dict | None = None, host: str = "127.0.0.1", port: int = 4002,
                 clock=time.time, sleep=None):
        self.ib, self.root, self.cfg = ib, Path(root), {**DEFAULTS, **(cfg or {})}
        self.host, self.port = host, port
        self.clock = clock
        self.sleep = sleep or (lambda s: ib.sleep(s))
        self.hist = self.root / "history"
        self.hist.mkdir(parents=True, exist_ok=True)
        self.progress_path = self.hist / "progress.json"
        self.progress = json.loads(self.progress_path.read_text()) if self.progress_path.exists() else {}
        self.last_req = 0.0
        self.requests = 0

    # --- connection ---------------------------------------------------------------------------------------
    def connect(self) -> None:
        if self.port in LIVE_PORTS:
            raise RuntimeError(f"port {self.port} is a LIVE port: the backfill only uses paper")
        self.ib.connect(self.host, self.port, clientId=int(self.cfg["client_id"]), readonly=True, timeout=20)
        accts = self.ib.managedAccounts()
        if not accts or not all(a.startswith("DU") for a in accts):
            self.ib.disconnect()
            raise RuntimeError(f"not a paper account ({accts}): refusing")

    def ensure(self, tries: int = 20) -> None:
        for i in range(tries):
            if self.ib.isConnected():
                return
            try:
                self.connect()
                return
            except Exception as e:   # the Gateway restarts nightly; wait for it
                log.warning("connect failed (%s), retry in 60 s", e)
                time.sleep(60)
        raise RuntimeError("Gateway unreachable")

    def wait_gateway(self, until: float, every_s: float = 60.0) -> bool:
        """IBKR's nightly reset can keep the Gateway offline for 40+ minutes (seen 10 Dec 2026 ~00:10-00:30 New
        York): keep trying until ``until`` instead of giving up the night. True once connected."""
        while self.clock() < until:
            try:
                self.ensure(tries=1)
                return True
            except Exception:
                time.sleep(every_s)
        return False

    # --- requests -----------------------------------------------------------------------------------------
    def pace(self) -> None:
        wait = self.last_req + float(self.cfg["gap_seconds"]) - self.clock()
        if wait > 0:
            self.sleep(wait)
        self.last_req = self.clock()
        self.requests += 1

    def ticks(self, contract, what: str, start: datetime, end: datetime) -> tuple[list, str]:
        """Page through [start, end). Returns (ticks, status)."""
        out, cur, n = [], start, 0
        while cur < end:
            if n >= int(self.cfg["max_requests"]):
                return out, "partial"
            self.ensure()
            self.pace()
            n += 1
            page = self.ib.reqHistoricalTicks(contract, cur, "", 1000, what, useRth=False, ignoreSize=False) or []
            page = [t for t in page if t.time >= cur]
            if not page:
                break
            last = page[-1].time
            inside = [t for t in page if t.time < end]
            if last >= end or len(page) < 1000:
                out += inside
                break
            if page[0].time == last:      # over 1,000 prints in one second: keep them and move on a second
                out += page
                cur = last + timedelta(seconds=1)
            else:                         # drop the last (maybe incomplete) second; the next page starts there
                out += [t for t in page if t.time < last]
                cur = last
        return out, ("done" if out else "empty")

    # --- one name-day -------------------------------------------------------------------------------------
    def write(self, day: str, stream: str, sym: str, rows: list[tuple]) -> None:
        import pyarrow as pa
        import pyarrow.parquet as pq
        schema = _schema(stream)
        d = self.hist / day / stream
        d.mkdir(parents=True, exist_ok=True)
        cols = list(zip(*rows)) if rows else [[] for _ in STREAMS[stream]]
        t = pa.table({f.name: pa.array(list(c), type=f.type) for f, c in zip(schema, cols)}, schema=schema)
        tmp = d / f".part-{sym}.tmp"
        pq.write_table(t, tmp, compression="zstd")
        tmp.rename(d / f"part-{sym}.parquet")

    def item(self, r: dict) -> dict:
        from ib_async import Stock
        day, sym = r["date"], r["symbol"]
        rec = {"at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "pick": r.get("pick")}
        self.ensure()
        try:
            q = self.ib.qualifyContracts(Stock(sym, "SMART", "USD"))
        except Exception as e:
            if isinstance(e, (TimeoutError, asyncio.TimeoutError)):   # IBKR not answering: not the name's fault
                return {**rec, "stalled": True, "final": False}
            q = []
            rec["error"] = f"{type(e).__name__}: {e}"
        if not q or not getattr(q[0], "conId", 0):
            return {**rec, "trades": "unknown", "quotes": "unknown", "final": True}
        c = q[0]
        rec["conId"] = c.conId
        ns = lambda t: int(t.timestamp() * 1e9)
        try:
            tr, rec["trades"] = self.ticks(c, "TRADES", ny_dt(day, self.cfg["trades"][0]), ny_dt(day, self.cfg["trades"][1]))
            close = float(r.get("close") or 0)
            if tr and close:
                px = sorted(t.price for t in tr)[len(tr) // 2]
                if abs(px / close - 1) > 0.35:     # ticker reused by another company, or a split mismatch
                    rec.update(trades="mismatch", quotes="skipped", median=px, final=True)
                    return rec
            self.write(day, "trades", sym, [(ns(t.time), ns(t.time), sym, float(t.price), float(t.size),
                                            t.exchange or None, t.specialConditions or None,
                                            bool(getattr(t.tickAttribLast, "pastLimit", False)),
                                            bool(getattr(t.tickAttribLast, "unreported", False))) for t in tr])
            rec["n_trades"] = len(tr)
            qt, rec["quotes"] = self.ticks(c, "BID_ASK", ny_dt(day, self.cfg["quotes"][0]), ny_dt(day, self.cfg["quotes"][1]))
            self.write(day, "quotes", sym, [(ns(t.time), ns(t.time), sym, float(t.priceBid), float(t.priceAsk),
                                            float(t.sizeBid), float(t.sizeAsk)) for t in qt])
            rec["n_quotes"] = len(qt)
            rec["final"] = True
        except Exception as e:   # one bad name never stops the night; it is retried next night
            rec.update(error=f"{type(e).__name__}: {e}", final=False)
            log.warning("%s %s: %s", day, sym, rec["error"])
        return rec

    # --- end-of-day bars for every name seen today ----------------------------------------------------------
    def eod(self, day: str, symbols: list[str], stop_at: float | None = None) -> dict:
        """1-minute TRADES and BID_ASK bars, 04:00-20:00 New York, for each symbol: 2 paced requests a name.

        Covers the names the recorder only had on Level 1 (and any extra list, e.g. the vault's tickers), so research
        gets a whole-day minute picture of price, volume, trade count, VWAP and the quoted spread for all of them.
        BID_ASK bars from IBKR: open = time-weighted bid, high = max ask, low = min bid, close = time-weighted ask.
        Writes <root>/eod/<day>/bars.parquet (one row per symbol-minute). Resumable via eod/<day>/done.json.
        """
        import pyarrow as pa
        import pyarrow.parquet as pq
        out_dir = self.root / "eod" / day
        out_dir.mkdir(parents=True, exist_ok=True)
        done_p = out_dir / "done.json"
        done = json.loads(done_p.read_text()) if done_p.exists() else {}
        from ib_async import Stock
        end = ny_dt(day, "20:00")
        for sym in symbols:
            if sym in done or sym == "TJX":
                continue
            if stop_at is not None and self.clock() >= stop_at:
                break
            self.ensure()
            rec = {}
            try:
                q = self.ib.qualifyContracts(Stock(sym, "SMART", "USD"))
                if not q or not getattr(q[0], "conId", 0):
                    done[sym] = {"status": "unknown"}
                    continue
                rows = {}
                for what in ("TRADES", "BID_ASK"):
                    self.pace()
                    bars = self.ib.reqHistoricalData(q[0], end, "57600 S", "1 min", what, False, formatDate=2) or []
                    for b in bars:
                        t = int(pd.Timestamp(b.date).tz_convert("UTC").value) if getattr(b.date, "tzinfo", None) \
                            else int(pd.Timestamp(b.date, tz="UTC").value)
                        r = rows.setdefault(t, {"ts": t, "symbol": sym})
                        if what == "TRADES":
                            r.update(open=float(b.open), high=float(b.high), low=float(b.low), close=float(b.close),
                                     volume=float(b.volume),
                                     vwap=float(b.average), trades=int(b.barCount))
                        else:
                            r.update(bid=float(b.open), ask=float(b.close), ask_max=float(b.high), bid_min=float(b.low))
                if rows:
                    df = pd.DataFrame(sorted(rows.values(), key=lambda r: r["ts"]))
                    tmp = out_dir / f".{sym}.tmp"
                    pq.write_table(pa.Table.from_pandas(df, preserve_index=False), tmp, compression="zstd")
                    tmp.rename(out_dir / f"part-{sym}.parquet")
                rec = {"status": "done", "bars": len(rows)}
            except Exception as e:   # retried next night
                rec = {"status": "error", "error": f"{type(e).__name__}: {e}"[:200]}
                if isinstance(e, (TimeoutError, asyncio.TimeoutError)):   # IBKR not answering: wait, not the next name
                    log.warning("eod %s: IBKR not answering, waiting %s s", sym, self.cfg.get("stall_wait", 300))
                    self.sleep(float(self.cfg.get("stall_wait", 300)))
            if rec.get("status") != "error":
                done[sym] = rec
            done_p.write_text(json.dumps(done))
        parts = sorted(out_dir.glob("part-*.parquet"))
        if parts:
            def floats(tb):   # older parts held decimals of differing precision (ib_async Decimal prices)
                # ... and a name with no trade bars has "trades" as NaN (double) where others have int64
                return tb.cast(pa.schema([pa.field(f.name, pa.float64())
                                          if pa.types.is_decimal(f.type) or f.name == "trades" else f
                                          for f in tb.schema]))
            t = pa.concat_tables([floats(pq.read_table(p)) for p in parts], promote_options="default")
            pq.write_table(t, out_dir / "bars.parquet", compression="zstd")
        return {"day": day, "names": len(symbols), "done": sum(1 for v in done.values() if v.get("status") == "done")}

    def save(self) -> None:
        tmp = self.progress_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.progress, indent=0))
        tmp.rename(self.progress_path)

    def run(self, stop_at: float, queue: list[dict]) -> dict:
        done = 0
        for r in queue:
            if self.clock() >= stop_at:
                break
            key = f"{r['date']}|{r['symbol']}"
            prev = self.progress.get(key, {})
            if prev.get("attempts", 0) >= 3:
                continue
            if not self.ib.isConnected():
                log.warning("Gateway offline: waiting for it (until the night's stop)")
                if not self.wait_gateway(stop_at):
                    break
            try:
                rec = self.item(r)
            except RuntimeError as e:          # lost the Gateway mid-item: wait for it, retry this name next time
                log.warning("%s: %s", key, e)
                if not self.wait_gateway(stop_at):
                    break
                continue
            if rec.pop("stalled", False):      # no answer from IBKR (weekend maintenance, farms down): wait, don't
                log.warning("%s: IBKR not answering, waiting %s s", key, self.cfg.get("stall_wait", 300))   # count it
                self.sleep(float(self.cfg.get("stall_wait", 300)))
                continue
            rec["attempts"] = prev.get("attempts", 0) + 1
            self.progress[key] = rec
            self.save()
            done += 1
            (self.hist / "status.json").write_text(json.dumps(
                {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "running": True, "items": done,
                 "requests": self.requests, "remaining": max(0, len(queue) - done),
                 "finished": sum(1 for v in self.progress.values() if v.get("final"))}, indent=1))
            log.info("%s: trades %s (%s) quotes %s (%s), %d requests so far", key, rec.get("trades"),
                     rec.get("n_trades"), rec.get("quotes"), rec.get("n_quotes"), self.requests)
        st = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "items": done,
              "requests": self.requests, "remaining": max(0, len(queue) - done),
              "finished": sum(1 for v in self.progress.values() if v.get("final"))}
        (self.hist / "status.json").write_text(json.dumps(st, indent=1))
        return st


def stop_time(now_utc: datetime, stop: str) -> float:
    """Next ``stop`` (New York) after now, skipping Saturday and Sunday: the Friday-night run carries on through the
    weekend (no sessions to protect) and stops before Monday's 04:00 recording, which roughly doubles the weekly
    backfill. IB Gateway's nightly restart is ridden out by reconnecting."""
    ny = pd.Timestamp(now_utc).tz_convert(NY)
    t = pd.Timestamp(f"{ny.date()} {stop}", tz=NY)
    if ny.weekday() < 5 and t <= ny < pd.Timestamp(f"{ny.date()} 20:05", tz=NY):
        return ny.timestamp()   # started inside a recording day (a late retry, a start by hand): do nothing
    if t <= ny:
        t += pd.Timedelta(days=1)
    while t.weekday() >= 5:
        t += pd.Timedelta(days=1)
    return t.timestamp()


def eod_day(now_utc: datetime) -> str:
    """The session the end-of-day bars are for: the latest weekday whose 20:00 New York has passed. A run that
    starts after midnight (a retry) or at the weekend (the Friday run started again) still means that session,
    not the calendar day it happens to start on."""
    ny = pd.Timestamp(now_utc).tz_convert(NY)
    d = ny.normalize() if ny.hour >= 20 else ny.normalize() - pd.Timedelta(days=1)
    while d.weekday() >= 5:
        d -= pd.Timedelta(days=1)
    return d.strftime("%Y-%m-%d")


def eod_stop(now: float, stop_at: float, share: float = 0.5) -> float:
    """The bars get at most ``share`` of the run, so the movers backfill always has the rest (the Friday list of
    ~4,500 names would otherwise take the whole run)."""
    return now + max(0.0, stop_at - now) * share


def eod_symbols(root: Path, day: str, cfg: dict, crawler=None) -> list[str]:
    """Names for the end-of-day 1-minute bars, in priority order:
    1. every name the recorder streamed today (its Level 1 file),
    2. tickers with crawler news today (``eod_news_max``, default 300, on Fridays; ``eod_news_max_weeknight``,
       default 60, Monday-Thursday: on 9 Dec ~385 names took 3.5 hours and left the movers backfill 3),
    3. extra tickers in ``config/orderflow_eod_tickers.txt`` (one a line),
    4. on Fridays only, every crawler ticker note (``config/crawler_tickers.txt``, ~4,400 names): the Friday run lasts
       the weekend, so the whole list fits (2 requests a name at 12 s = about 30 hours).
    """
    syms: list[str] = []

    def add(xs):
        for x in xs:
            x = str(x).split("#")[0].strip().upper()
            if x and x != "TJX" and x not in seen:
                seen.add(x)
                syms.append(x)
    seen: set[str] = set()
    try:
        import pyarrow.parquet as pq   # the symbol column only: a full day's Level 1 is over a million rows
        d = root / day
        files = ([d / "l1.parquet"] if (d / "l1.parquet").exists() else []) + sorted((d / "l1").glob("part-*.parquet"))
        names: set[str] = set()
        for f in files:
            names |= set(pq.read_table(f, columns=["symbol"]).column("symbol").to_pylist())
        add(sorted(n for n in names if n))
    except Exception:
        pass
    try:
        from tradebot.orderflow import watchlist as wl
        cr = crawler
        if cr is None:
            from tradebot.crawler.client import Crawler
            cr = Crawler()
        src, _ = wl.crawler_sources(cr, day, pd.Timestamp(f"{day} 00:00", tz=NY).isoformat(), 1.0)
        friday = pd.Timestamp(day).weekday() == 4
        # weeknights: news names capped so the bars don't eat the movers backfill's night (Friday run has the weekend)
        cap = int(cfg.get("eod_news_max", 300) if friday else cfg.get("eod_news_max_weeknight", 60))
        add([r[0] for r in (src.get("news") or [])][:cap])
    except Exception:
        pass
    base = Path(__file__).resolve().parents[3]
    files = [cfg.get("eod_tickers", "config/orderflow_eod_tickers.txt")]
    if pd.Timestamp(day).weekday() == 4:
        files.append(cfg.get("eod_friday_tickers", "config/crawler_tickers.txt"))
    for f in files:
        f = Path(f) if Path(f).is_absolute() else base / f
        if f.exists():
            add(f.read_text().splitlines())
    return syms


def main(root: str, cfg: dict | None = None, limit: int | None = None) -> dict:
    from ib_async import IB
    cfg = {**DEFAULTS, **(cfg or {})}
    port = int(os.environ.get("ORDERFLOW_PORT", "4002"))
    bf = Backfill(IB(), root, cfg, host=os.environ.get("IBKR_HOST", "127.0.0.1"), port=port)
    movers = Path(cfg["movers"])
    if not movers.is_absolute():
        movers = Path(__file__).resolve().parents[3] / movers
    queue = load_queue(movers, int(cfg["per_day"]), cfg["since"], bf.progress, float(cfg.get("clean_gap", 0.20)),
                       str(cfg.get("holdout", "2025-12-01")))
    if limit:
        queue = queue[:limit]
    try:   # how each name-day was chosen, for the research pool (gap = no hindsight, move = hindsight)
        bf.hist.mkdir(parents=True, exist_ok=True)
        picks(movers, int(cfg["per_day"]), cfg["since"], float(cfg.get("clean_gap", 0.20)))[
            ["date", "symbol", "pick", "gap", "gap_rank", "rank"]].to_csv(bf.hist / "picks.csv", index=False)
    except Exception as e:
        log.warning("picks.csv: %s", e)
    def phase(name: str, **kw) -> None:   # progress marker so a failed night shows where it stopped
        bf.hist.mkdir(parents=True, exist_ok=True)
        (bf.hist / "status.json").write_text(json.dumps(
            {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), "running": True, "phase": name,
             "queue": len(queue), "finished": sum(1 for v in bf.progress.values() if v.get("final")), **kw},
            indent=1, default=str))
    phase("connecting")
    # ONE stop for the whole run, fixed at the start. It used to be worked out again after the bars, so a bars phase
    # that ended at 03:30 gave the movers phase the NEXT night's stop and it ran on into the recording day.
    start = datetime.now(timezone.utc)
    stop_at = stop_time(start, cfg["stop"])
    bf.ib.RequestTimeout = float(cfg.get("request_timeout", 120))   # a request IBKR never answers must not hang the run
    bf.ensure()
    try:
        eod = None
        if cfg.get("eod", True):
            day = eod_day(start)
            try:
                syms = eod_symbols(Path(root), day, cfg)
                phase("eod", eod_names=len(syms), eod_day=day)
                eod = bf.eod(day, syms, eod_stop(time.time(), stop_at, float(cfg.get("eod_share", 0.5))))
            except Exception as e:
                eod = {"error": f"{type(e).__name__}: {e}"}
        phase("movers", eod=eod)
        st = bf.run(stop_at, queue)
        st["eod"] = eod
    finally:
        bf.ib.disconnect()
    try:   # pooled tape evidence over everything backfilled so far (history/study.md)
        from tradebot.orderflow import history_study
        st["study"] = history_study.run(root)
    except Exception as e:
        st["study"] = {"error": f"{type(e).__name__}: {e}"}
    try:   # compact daily files for the research loop (mirrored to paper-log server/orderflow_pool/)
        from tradebot.orderflow import pool
        st["pool"] = pool.export(root)
    except Exception as e:
        st["pool"] = {"error": f"{type(e).__name__}: {e}"}
    (bf.hist / "status.json").write_text(json.dumps(st, indent=1, default=str))
    return st
