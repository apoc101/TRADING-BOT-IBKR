"""Strategy switcher, forward test. Records only: it never places an order.

James, 6 Dec 2026: run the research loop's strategy switcher (research/autolab/switchbook.py,
`strategy_switch_book`) in real time across the bots, fully in the loop. The switcher holds a pool of
already-tested strategies ("parts"). Each is switched ON only in market conditions where it paid on
earlier data. Each day it takes at most 3 new trades, the ones with the best expected result, one per stock.

Who does what:
- The research loop publishes paper-log autolab/switch_today.json every round: the market conditions the
  next session opens in, and for each part its settings, whether it is on, and its expected net per trade.
- NIGHTLY, after the close (post-day analysis, with the shadow strategies): `nightly()` downloads about
  480 sessions of daily bars for liquid stocks, runs each part's own research signal code on them, and
  stores today's candidates in shadow/switch_candidates.json. It also scores earlier picks whose holding
  period has ended, with the research simulator (next-open entry, IBKR Tiered fees, spread, borrow).
- PRE-MARKET, 09:00-09:29 New York (the paper trader's pre-market pass): `finalize()` takes the candidates
  from parts that are on, ranks them by expected net, keeps one per stock and the top 3, and records them
  in days/<date>/setups.jsonl and shadow/switch_setups.csv. If no pre-market pass runs, that day has no
  picks: nothing is filled in afterwards.

Parts the bot cannot compute yet (they need a model or data the nightly step doesn't have) are taken from
the research loop's own `signals` list when its file is for the same session, otherwise shown as not wired.
Output for the dashboard and the reviewer: shadow/switch.json.
"""
from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.config import load_rulebook
from tradebot.pipeline import decide, setups, shadow

NAME = "strategy_switch_book"
NY = "America/New_York"
LONG_DAYS = 700                 # calendar days of history: the 1-year-high idea looks back ~380 sessions
MIN_DOLLAR_VOL, MIN_PRICE = 1e6, 3.0      # the loosest universe any part uses (reverse split: $1m+/day, $3+)
FUTURE_DAYS = 45                # session dates added ahead, so month-end and year-end ideas know the calendar
CAND_VERSION = 3                # raised when the bot learns to compute another part: unfixed candidates are then redone
MAX_AGE_DAYS = 5                # candidates older than this are never finalised
NEAR_WIDE = 25                     # the research loop cuts its watch lists at 25 names: a full list means "nearly everything"
COLS = ["signal_date", "rank", "symbol", "side", "part", "tier", "params", "expected_net_pct", "cell", "source",
        "easy_to_borrow", "borrow_per_year", "status", "entry_date", "days", "gross_pct", "net_pct", "scored_on",
        "account", "stake_gbp", "start_open_pct", "fee_extra_pct",
        # borrow evidence for shorts, taken when the pick is fixed (pre-Monday audit, 6 Dec 2026)
        "shortable", "ibkr_available", "ibkr_fee_pct", "borrowable", "account_why",
        # substitute_for: an account-only pick that took the place of a short with no borrow. late: fixed after the open.
        "substitute_for", "late",
        "borrow_source", "borrow_as_of",
        # the research loop's confidence numbers and two shadow stakes, logged only (James, 6 Dec 2026: the account
        # stakes by stake_floor_pct, see finalize); open_*: the move and quoted spread at the first pass after the open
        "conf_past_trades", "conf_spread_pct", "conf_lower_bound_pct", "stake_gain_pct", "stake_gain_gbp",
        "stake_floor_pct", "stake_floor_gbp", "conf_source", "open_move_pct", "open_spread_pct",
        # stake_gbp is what the account put on (James, 6 Dec 2026: the evidence-floor stake); the flat 5% beside it
        "stake_flat_gbp",
        # the 10-slot account recorded beside the 5-slot one (James, 7 Dec 2026): same picks and rules, 10 open at most
        "account10", "stake10_gbp", "fee_extra10_pct", "account10_why"]
TEXT_COLS = ("signal_date", "borrow_source", "borrow_as_of", "symbol", "side", "part", "tier", "params", "cell", "source", "status", "entry_date", "scored_on",
             "account_why", "substitute_for", "conf_source", "account10_why")
NOT_WIRED = {
    "crash_odds_short": "needs the crash-odds model; taken from the research loop's own signals when they are for the same day",
    "ext_volume_gap_fade_short": "decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)",
}
DEFAULT_BORROW = {"main": 0.03, "small": 0.10}


# ---------- inputs ----------
def read_switch(state: Path) -> dict | None:
    """The research loop's switch table (autolab/switch_today.json), or None if it isn't there or is malformed."""
    try:
        d = json.loads((Path(state) / "autolab" / "switch_today.json").read_text())
    except (OSError, ValueError):
        return None
    return d if isinstance(d, dict) and isinstance(d.get("strategies"), list) else None


def fetch_bars(symbols: list[str], start: str, end: str, adjustment: str, headers: dict, tries: int = 10) -> dict:
    """Daily bars for up to 100 symbols. Unlike autolab's fetch, a request that keeps failing raises: a silent
    gap would look like "no signal"."""
    import time

    import requests
    got: dict = {s: [] for s in symbols}
    tok = None
    while True:
        p = {"symbols": ",".join(symbols), "timeframe": "1Day", "start": start, "end": end, "adjustment": adjustment,
             "feed": "sip", "limit": 10000}
        if tok:
            p["page_token"] = tok
        d = None
        for i in range(tries):
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=headers, timeout=60)
                if r.status_code == 200:
                    d = r.json()
                    break
            except requests.RequestException:
                pass
            time.sleep(min(3 + 2 * i, 15))
        if d is None:
            raise RuntimeError("Alpaca daily bars kept failing")
        for s, bars in (d.get("bars") or {}).items():
            got[s] += [(b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = d.get("next_page_token")
        if not tok:
            break
    return {s: (np.array([b[0] for b in v], dtype="datetime64[D]"), np.array([b[1:] for b in v], dtype="float32"))
            for s, v in got.items() if v}


def liquid(p: dict) -> list[str]:
    """Stocks any part could trade today: 20-day median traded value $1m+ and a raw price of $3+ (plus SPY)."""
    dv = (p["close"] * p["volume"]).rolling(20, min_periods=15).median().iloc[-1]
    ok = (dv >= MIN_DOLLAR_VOL) & (p["rclose"].iloc[-1] >= MIN_PRICE)
    return sorted(set(ok[ok].index) | {"SPY"})


def long_panel(now: pd.Timestamp, symbols: list[str]) -> dict:
    """About 480 sessions of daily bars (adjusted, plus the raw close) for `symbols`."""
    from concurrent.futures import ThreadPoolExecutor
    shadow._research_path()
    import data as ad
    start = (now - pd.Timedelta(days=LONG_DAYS)).strftime("%Y-%m-%dT00:00:00Z")
    end = (now - pd.Timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")
    chunks = [symbols[i:i + 100] for i in range(0, len(symbols), 100)]
    got = {}
    for adj in ("all", "raw"):
        bars: dict = {}
        with ThreadPoolExecutor(4) as ex:
            for g in ex.map(lambda c: fetch_bars(c, start, end, adj, ad._headers()), chunks):
                bars.update(g)
        got[adj] = bars
    keep = sorted(set(got["all"]) & set(got["raw"]))
    adj, raw = {s: got["all"][s] for s in keep}, {s: got["raw"][s] for s in keep}
    p = {k: ad._wide(adj, i) for i, k in enumerate(("open", "high", "low", "close", "volume"), start=1)}
    p["rclose"] = ad._wide(raw, 4).reindex(index=p["close"].index, columns=p["close"].columns)
    return p


def future_sessions(now: pd.Timestamp) -> list[pd.Timestamp]:
    """Trading days after today, from Alpaca's calendar."""
    import requests
    shadow._research_path()
    import data as ad
    d0 = now.tz_convert(NY).date()
    r = requests.get("https://paper-api.alpaca.markets/v2/calendar", headers=ad._headers(), timeout=30,
                     params={"start": str(d0), "end": str(d0 + pd.Timedelta(days=FUTURE_DAYS))})
    r.raise_for_status()
    # today is included: with_future() drops anything not after the panel's last bar, and a run before the open
    # (a morning redo) must still see today as a session or month ends and year ends shift by a day
    return [pd.Timestamp(x["date"]) for x in r.json() if pd.Timestamp(x["date"]).date() >= d0]


def with_future(p: dict, future: list[pd.Timestamp]) -> dict:
    """The panel with empty rows for coming sessions. Signals for today are unchanged (every indicator looks
    back), but ideas that fire "N days before month end / year end" can now see where those days fall."""
    last = p["close"].index[-1]
    idx = p["close"].index.append(pd.DatetimeIndex([d for d in future if d > last]))
    return {k: v.reindex(idx) for k, v in p.items()}


# ---------- nightly: candidates ----------
def _rule(fam, name: str, tier: str, side: int, params: dict):
    shadow._research_path()
    from engine import Rule
    if fam is not None and name not in NOT_WIRED:
        return fam.rule(tier, params)
    from families import SLIP
    borrow = (getattr(fam, "borrow", None) or DEFAULT_BORROW).get(tier, 0.10) if side < 0 else 0.0
    return Rule(side=side, hold=int(params.get("hold", 5)), stop=params.get("stop"), target=params.get("target"),
                slip=SLIP.get(tier, 0.0015), borrow=borrow)


def borrow_fees(symbols: set[str]) -> dict:
    """Latest IBKR borrow fee per stock as a yearly fraction (0.25 = 25% a year), from the shared short-side data.
    Best effort: an empty dict if the data can't be read."""
    try:
        from tradebot.data import shortdata
        b = shortdata.borrow()
        b = b[b["symbol"].isin(symbols)].sort_values("date").groupby("symbol")["fee"].last()
        return {str(k): round(float(v) / 100, 4) for k, v in b.items() if pd.notna(v)}
    except Exception:                                          # noqa: BLE001
        return {}


def _tick(sym) -> str:
    """One spelling for share classes: IBKR's file writes "BRK B", Alpaca and the crawler "BRK.B"."""
    return str(sym).strip().upper().replace(" ", ".").replace("/", ".")


def borrow_table(symbols: list[str]) -> dict | None:
    """IBKR's latest public lending list for `symbols`: {"as_of": date, "ibkr": {symbol: [fee % a year, shares] or None}}.
    None for a symbol means IBKR's list does not show it, so it has no shares to lend. Returns None if the list
    can't be read (then nothing is known, and nothing is guessed)."""
    try:
        from tradebot.data import shortdata
        b = shortdata.borrow()
        b = b[b["date"] == b["date"].max()]
        if len(b) < 1000:                                       # a broken or partial file must not read as "nothing to lend"
            return None
        have = {_tick(r.symbol): [None if pd.isna(r.fee) else round(float(r.fee), 4), None if pd.isna(r.available) else int(r.available)]
                for r in b.itertuples()}
        return {"as_of": str(pd.Timestamp(b["date"].max()).date()), "listed": len(have), "source": "nightly",
                "ibkr": {s_: have.get(_tick(s_)) for s_ in symbols}}
    except Exception:                                          # noqa: BLE001
        return None


def read_borrow_table(state: Path) -> dict:
    try:
        d = json.loads((Path(state) / "shadow" / "switch_borrow.json").read_text())
        return d if isinstance(d, dict) and isinstance(d.get("ibkr"), dict) else {}
    except (OSError, ValueError):
        return {}


LIVE_MAX_AGE_MIN = 360             # the crawler refuses a copy older than this too; past it the nightly list is used


def live_borrow(symbols: list[str], client=None) -> dict | None:
    """IBKR's lending list for `symbols` from the crawler's hourly copy, in the shape of `borrow_table`, with the
    time the copy was read. None when the crawler is not set up, fails, answers oddly or is too old: the caller
    then keeps the nightly list. Never raises."""
    if not symbols:
        return None
    try:
        if client is None:
            from tradebot.crawler.client import Crawler
            client = Crawler(timeout=10)
        if not getattr(client, "configured", True):
            return None
        body = client.borrow(sorted({_tick(s_) for s_ in symbols}))
        age = body.get("age_minutes")
        if age is None or float(age) > LIVE_MAX_AGE_MIN or not body.get("as_of"):
            return None
        got = {}
        for x in body.get("items") or []:
            if not isinstance(x.get("listed"), bool) or not x.get("symbol"):
                continue                                        # an item without a clear answer says nothing
            fee, av = x.get("fee_pct_year"), x.get("available_shares")
            got[_tick(x["symbol"])] = [None if fee is None else round(float(fee), 4), None if av is None else int(av)] if x["listed"] else None
        ibkr = {s_: got[_tick(s_)] for s_ in symbols if _tick(s_) in got}
        if not ibkr:
            return None
        return {"as_of": str(body["as_of"]), "age_minutes": int(float(age)), "ibkr_file_time": body.get("ibkr_file_time"),
                "source": "crawler", "ibkr": ibkr}
    except Exception as e:                                     # noqa: BLE001 - the picks never wait on the crawler
        print(f"live borrow not read: {type(e).__name__}")
        return None


def refresh_borrow(state: Path, symbols: list[str], live=live_borrow) -> dict:
    """The stored lending list with the crawler's fresher rows laid over it for `symbols`. `live` maps each such
    symbol to the time its row was read; the result is saved, so the dashboard and the record show the same thing."""
    table = read_borrow_table(state)
    fresh = live(list(symbols)) if live and symbols else None
    if fresh:
        table = {**table, "ibkr": {**(table.get("ibkr") or {}), **fresh["ibkr"]},
                 "live": {**(table.get("live") or {}), **{s_: fresh["as_of"] for s_ in fresh["ibkr"]}},
                 "live_as_of": fresh["as_of"], "ibkr_file_time": fresh.get("ibkr_file_time")}
        try:
            (Path(state) / "shadow").mkdir(parents=True, exist_ok=True)
            (Path(state) / "shadow" / "switch_borrow.json").write_text(json.dumps(table, separators=(",", ":"), sort_keys=True))
        except OSError:
            pass
    return table


def hold_days(hold) -> float:
    """Calendar days a position of `hold` sessions is borrowed for (weekends are charged too)."""
    return float(hold or 5) * 7 / 5


def borrow_cost_pct(fee_pct_year, hold) -> float | None:
    return None if fee_pct_year is None else round(float(fee_pct_year) * hold_days(hold) / 365, 2)


def fee_too_dear(c: dict) -> str | None:
    """Why the account passes on a short for its borrow fee, or None. The expected result already paid the flat
    rate the tests assumed, so only the fee above that rate counts against it."""
    fee, exp = c.get("ibkr_fee_pct"), c.get("expected_net_pct")
    if fee is None or exp is None:
        return None
    hold = (c.get("settings") or {}).get("hold")
    extra = borrow_cost_pct(max(float(fee) - 100 * float(c.get("borrow_flat_per_year") or 0), 0.0), hold)
    if extra >= float(exp):
        return (f"borrow fee too high: IBKR charges {float(fee):,.0f}% a year, about {borrow_cost_pct(fee, hold):.1f}% over the hold, "
                f"more than the expected +{float(exp):.1f}%")
    return None


def annotate(sel: dict, table: dict) -> dict:
    """Put the lending list's figures on provisional short picks, so the page shows the real fee before 2:01 PM."""
    for c in sel.get("picks") or []:
        if c.get("side") == "short":
            c.update({k: v for k, v in borrow_evidence(c["symbol"], table).items() if k != "shortable"})
            c["borrow_warning"] = ("IBKR's lending list shows no shares to borrow" if c.get("borrowable") is False
                                   else fee_too_dear(c))      # what the account would do at 2:01 PM on these figures
    return sel


SIZING_COLS = ("conf_past_trades", "conf_spread_pct", "conf_lower_bound_pct", "stake_gain_pct", "stake_floor_pct", "conf_source")


def sizing(conf, expected_net_pct, past_trades) -> dict:
    """The research loop's confidence numbers for a strategy today, in percent (logged only; the account stays flat).

    `conf` is the row's `confidence` block in autolab/switch_today.json: past_trades in today's conditions, spread
    (the strategy's trade-by-trade spread on earlier years), lower_bound (expected minus spread / sqrt(trades + 30))
    and two stakes as a share of the account: stake_expected_gain = 5% x expected / 2%, held between 2.5% and 10%,
    and stake_with_evidence_floor = the same, but never over 5% with fewer than 20 past trades. Where the research
    file has no block yet, the two stakes are worked out here by the same rule (`conf_source` = bot)."""
    conf = conf if isinstance(conf, dict) else {}
    pct = lambda x: None if x is None else round(100 * float(x), 3)  # noqa: E731
    n = conf.get("past_trades", past_trades)
    gain, floor = conf.get("stake_expected_gain"), conf.get("stake_with_evidence_floor")
    src = "research" if gain is not None and floor is not None else "bot"
    if expected_net_pct is not None:
        if gain is None:
            gain = min(0.10, max(0.025, 0.05 * (float(expected_net_pct) / 100) / 0.02))
        if floor is None:
            floor = 0.05 if n is None else gain if n >= 20 else min(gain, 0.05)     # trade count unknown: the flat 5%
    return {"conf_past_trades": n, "conf_spread_pct": pct(conf.get("spread")), "conf_lower_bound_pct": pct(conf.get("lower_bound")),
            "stake_gain_pct": pct(gain), "stake_floor_pct": pct(floor), "conf_source": src}


def borrow_evidence(sym: str, table: dict, alp=None) -> dict:
    """What is known about borrowing `sym` when its short is fixed. `borrowable` is IBKR's view (the account is an
    IBKR margin account): True = on IBKR's list with shares, False = not on it or none left, None = not known.
    `shortable` and `easy_to_borrow` are Alpaca's flags at that moment, recorded beside it."""
    out = {"shortable": None, "ibkr_available": None, "ibkr_fee_pct": None, "borrowable": None,
           "borrow_source": None, "borrow_as_of": None}
    if sym in (table.get("ibkr") or {}):
        row = table["ibkr"][sym]
        at = (table.get("live") or {}).get(sym)
        out.update(borrow_source="crawler" if at else "nightly", borrow_as_of=at or table.get("as_of"))
        if row is None:
            out.update(ibkr_available=0, borrowable=False)
        else:
            out.update(ibkr_fee_pct=row[0], ibkr_available=row[1], borrowable=bool(row[1] and row[1] > 0))
    if alp is not None:
        try:
            a = alp.asset(sym)
            out.update(shortable=bool(a.get("shortable")), easy_to_borrow=bool(a.get("easy_to_borrow")))
        except Exception:                                      # noqa: BLE001 - unknown stays unknown
            pass
    return out


def _year_start(day: pd.Timestamp) -> pd.Timestamp:
    """Where the research pool restarts its "one open trade per stock" chain: each 1 January (2026: 1 Dec 2025)."""
    shadow._research_path()
    from engine import HOLDOUT_START
    return HOLDOUT_START if day.year == HOLDOUT_START.year + 1 else pd.Timestamp(f"{day.year}-01-01")


def read_chain(state: Path) -> dict:
    """Last kept signal per part and stock (shadow/switch_chain.json): {"part|tier": {symbol: "YYYY-MM-DD"}}."""
    try:
        d = json.loads((Path(state) / "shadow" / "switch_chain.json").read_text())
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def squeeze_signals(mkt, today_idx: int, tier: str) -> list[tuple[str, int, float]]:
    """Today's signals of the live squeeze-short rule (src/tradebot/squeeze/rules.py, config/squeeze.yaml), worked out
    exactly as the research loop's SqueezeShortLive family does: a close 3x its 10-day low on $5m+ traded, then
    3 sessions with no new high, short at the next open. Returns (symbol, column, run's highest high); the stop is
    set from that high once the entry price is known. Tier "main" keeps only the $20m+/day stocks."""
    import yaml
    from tradebot.squeeze import rules as R
    cfg = yaml.safe_load((Path(__file__).resolve().parents[3] / "config" / "squeeze.yaml").read_text())
    f, st = cfg["find"], cfg["stall"]
    T = today_idx + 1
    c, h, v = mkt.c[:T], mkt.h[:T], (mkt.v if hasattr(mkt, "v") else mkt.df["volume"].to_numpy("float64"))[:T]
    L = f["lookback_days"]
    base = pd.DataFrame(c).rolling(L, min_periods=L).min().shift(1).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        run = c / base - 1
        cand = (run >= f["event_run"]) & (c * v >= f["min_dollar_volume"]) & mkt.stock
    lo = max(0, T - st["max_wait_days"] - f["event_gap_days"] - 2)
    out = []
    for n in np.nonzero(cand[lo:].any(0))[0]:
        last = -10**9
        for t in np.nonzero(cand[:, n])[0]:
            if t - last <= f["event_gap_days"]:
                continue
            last = t
            if run[t, n] < f["min_run"] or t < lo:
                continue
            s_ = R.stall_state(np.nan_to_num(h[:, n]), np.nan_to_num(c[:, n]), int(t), float(base[t, n]), float(run[t, n]),
                               st["days_without_new_high"], st)
            if s_["status"] != "signal":
                continue
            if not (np.isfinite(mkt.rc[today_idx, n]) and mkt.rc[today_idx, n] >= f["min_price"]):
                continue
            if tier == "main" and not mkt.main[today_idx, n]:
                continue
            out.append((str(mkt.cols[n]), int(n), float(s_["peak"])))
    return out


def squeeze_stop(entry: float, peak: float) -> float:
    """The squeeze rule's stop as a fraction above the entry (just above the run's high, between 5% and 50%)."""
    import yaml
    from tradebot.squeeze import rules as R
    trd = yaml.safe_load((Path(__file__).resolve().parents[3] / "config" / "squeeze.yaml").read_text())["trade"]
    return R.stop_price(entry, peak, trd) / entry - 1


def candidates(mkt, today_idx: int, sw: dict, borrow: dict | None = None,
               chain: dict | None = None, insider=None) -> tuple[list[dict], list[dict], dict]:
    """Run every part the bot can compute, at the research loop's settings, and keep today's new signals.

    `mkt` includes future session rows; `today_idx` is the last real session. Mirrors the research pool: a part
    never opens a second trade in a stock while its earlier one is still inside its holding period (the stock is
    busy for hold + 1 sessions after a kept signal), and the chain restarts each year.

    The chain is NOT rebuilt from recomputed history each night: past signals of ranked ideas (top-k lists) change
    with today's universe, and a sliding window changes which signals count as kept. `chain` is the stored record of
    kept signals; a part missing from it is started once from a recompute back to the year start.
    `insider` is the crawler's stored insider buys (insiderbook.buys), for the insiders-and-buybacks book.
    Returns (candidates, one status row per part, the updated chain)."""
    shadow._research_path()
    from engine import events
    day = mkt.dates[today_idx]
    today = str(day.date())
    lo = _year_start(day)
    chain = {k: dict(v) for k, v in (chain or {}).items()}
    cands, parts = [], []
    for row in sw["strategies"]:
        name, tier, p = row.get("strategy"), row.get("tier"), row.get("settings")
        st = {"strategy": name, "tier": tier, "side": row.get("side"), "wired": "bot", "why": None, "candidates": []}
        parts.append(st)
        fam = shadow.family("autolab", name)
        st["idea"] = getattr(fam, "idea", None)                 # the research loop's one-line description, for the Scanner
        if name == "squeeze_short_live_rule" and isinstance(p, dict) and "hold" in p:
            try:
                for sym, n, peak in squeeze_signals(mkt, today_idx, tier):
                    st["candidates"].append(sym)
                    cands.append({"strategy": name, "tier": tier, "side": "short", "symbol": sym, "settings": {**p, "peak": round(peak, 4)},
                                  "close": round(float(mkt.c[today_idx, n]), 4),
                                  "dollar_vol_m": round(float(mkt.dollar_vol.iloc[today_idx, n]) / 1e6, 2),
                                  "easy_to_borrow": None if borrow is None else borrow.get(sym)})
            except Exception as e:                              # noqa: BLE001
                st["wired"], st["why"] = "error", f"{type(e).__name__}: {e}"
            continue
        if name == "insider_buyback_book_long" and isinstance(p, dict):
            try:                                                # from the crawler's live Form 4 feed (insiderbook.py)
                from tradebot.pipeline import insiderbook
                key = f"{name}|{tier}"
                last = chain.setdefault(key, {})
                sigs, near = insiderbook.signals(mkt, today_idx, insider, insiderbook.sec_shares())
                st["why"], st["bot_near"] = insiderbook.WAITING, near
                for x in sigs:
                    sym, hold = x["symbol"], int(x["settings"]["hold"])
                    prev = last.get(sym)
                    if prev is not None and prev < today and pd.Timestamp(prev) >= lo:
                        t0 = int(mkt.dates.searchsorted(pd.Timestamp(prev)))
                        if today_idx < t0 + hold + 1:           # still inside the earlier trade's holding period
                            continue
                    last[sym] = today
                    st["candidates"].append(sym)
                    cands.append({"strategy": name, "tier": tier, "side": "buy", "symbol": sym, "settings": x["settings"],
                                  "close": round(float(mkt.c[today_idx, x["n"]]), 4),
                                  "dollar_vol_m": round(float(mkt.dollar_vol.iloc[today_idx, x["n"]]) / 1e6, 2),
                                  "easy_to_borrow": None, "insider_value10_usd": x["value10_usd"],
                                  "market_cap_usd": x["cap_usd"], "cap_source": x["cap_source"], "ret20_pct": x["ret20_pct"]})
            except Exception as e:                              # noqa: BLE001
                st["wired"], st["why"] = "error", f"{type(e).__name__}: {e}"
            continue
        if name in NOT_WIRED or fam is None or getattr(fam, "signal", None) is None:
            st["wired"] = "not wired"
            st["why"] = NOT_WIRED.get(name) or ("research code is not on main yet" if fam is None else "uses its own simulator")
            continue
        if not isinstance(p, dict) or "hold" not in p:
            st["wired"], st["why"] = "not wired", "no settings published"
            continue
        key = f"{name}|{tier}"
        try:
            rule = fam.rule(tier, p)
            sig = fam.sig(mkt, tier, p)
            if key not in chain:                                # first night for this part: start the record
                hi = mkt.dates[today_idx + 1] if today_idx + 1 < mkt.T else day + pd.Timedelta(days=1)
                ti, ni = events(mkt, sig, rule.hold, lo=lo, hi=hi)          # kept signals before today
                chain[key] = {str(mkt.cols[n]): str(mkt.dates[t].date()) for t, n in zip(ti, ni) if t < today_idx}
            last = chain[key]
            kept = []
            for n in np.nonzero(sig[today_idx])[0]:
                sym = str(mkt.cols[n])
                prev = last.get(sym)
                if prev is not None and prev < today and pd.Timestamp(prev) >= lo:
                    t0 = int(mkt.dates.searchsorted(pd.Timestamp(prev)))
                    if today_idx < t0 + rule.hold + 1:          # still inside the earlier trade's holding period
                        continue
                kept.append((sym, int(n)))
        except Exception as e:                                  # noqa: BLE001 - one part must not stop the others
            st["wired"], st["why"] = "error", f"{type(e).__name__}: {e}"
            continue
        for sym, n in kept:
            last[sym] = today
            st["candidates"].append(sym)
            cands.append({"strategy": name, "tier": tier, "side": "short" if fam.side < 0 else "buy", "symbol": sym,
                          "settings": p, "close": round(float(mkt.c[today_idx, n]), 4),
                          "dollar_vol_m": round(float(mkt.dollar_vol.iloc[today_idx, n]) / 1e6, 2),
                          "easy_to_borrow": None if borrow is None or fam.side > 0 else borrow.get(sym)})
    return cands, parts, chain


def near_closes(mkt, sw: dict) -> dict:
    """Last close of each stock on the research loop's watch lists (`near`) and signal lists, so the Scanner can show
    its move since."""
    col = {str(c): i for i, c in enumerate(mkt.cols)}
    out = {}
    for row in sw.get("strategies") or []:
        near, sigs = row.get("near"), row.get("signals")
        names = (near if isinstance(near, list) and len(near) < NEAR_WIDE else []) + (sigs if isinstance(sigs, list) else [])
        for sym in map(str, names):
            v = float(mkt.c[mkt.T - 1, col[sym]]) if sym in col else float("nan")
            if np.isfinite(v):
                out[sym] = round(v, 4)
    return out


# ---------- choosing the day's picks ----------
def choose(cand_file: dict, sw: dict | None, rules: dict) -> dict:
    """Candidates from parts that are on, ranked by expected net, one per stock, top N.

    Uses the research file's on/off table. If that file is for the same session as the candidates, its own
    `signals` lists fill in the parts the bot can't compute, and are compared with the bot's for the rest."""
    sig_day = cand_file["signal_date"]
    out = {"signal_date": sig_day, "research_as_of": None if not sw else sw.get("as_of"), "conditions": None, "cell": None,
           "stale_conditions": True, "max_new": 3, "picks": [], "skipped": [], "parts": [], "agreement": None, "spare": []}
    if not sw:
        out["note"] = "The research loop has not published its switch table, so no picks can be made."
        return out
    fresh = sw.get("as_of") == sig_day
    out.update(conditions=sw.get("conditions"), cell=sw.get("cell"), stale_conditions=not fresh,
               max_new=int((sw.get("rule") or {}).get("max_new_trades_a_day", 3)))
    status = {(p["strategy"], p["tier"]): p for p in cand_file.get("parts", [])}
    pool, same, checked = [], 0, 0
    for row in sw["strategies"]:
        key = (row.get("strategy"), row.get("tier"))
        st = dict(status.get(key) or {"strategy": key[0], "tier": key[1], "side": row.get("side"), "wired": "not wired",
                                      "why": "not in the bot's candidates", "candidates": []})
        exp = row.get("expected_net")
        st.update(on=bool(row.get("on")), expected_net_pct=None if exp is None else round(100 * float(exp), 2),
                  past_trades=row.get("past_trades_in_these_conditions"), settings=row.get("settings"))
        st["sizing"] = None if exp is None else sizing(row.get("confidence"), st["expected_net_pct"], st["past_trades"])
        theirs = row.get("signals") if fresh and isinstance(row.get("signals"), list) else None
        near = row.get("near") if fresh and isinstance(row.get("near"), list) else None
        st["near"], st["near_wide"] = None, False
        if near is not None and len(near) >= NEAR_WIDE:         # a cut-off slice of the whole market is not a watch list
            st["near_wide"] = True
        elif near is not None:
            st["near"] = sorted({str(x) for x in near})
        if st["wired"] == "bot":
            mine = [c for c in cand_file["candidates"] if (c["strategy"], c["tier"]) == key]
            if theirs is not None:
                checked += 1
                same += set(theirs) == {c["symbol"] for c in mine}
                st["research_signals"] = sorted(theirs)
        elif theirs is not None:                                # a part only the research loop can compute today
            side = "short" if str(row.get("side")).startswith("short") else "buy"
            mine = [{"strategy": key[0], "tier": key[1], "side": side, "symbol": str(s), "settings": row.get("settings"),
                     "easy_to_borrow": None} for s in theirs]
            st.update(wired="research", why=None, candidates=sorted(map(str, theirs)))
        else:
            mine = []
        out["parts"].append(st)
        if st["on"] and exp is not None:
            flat = float(row.get("borrow_flat_per_year") or 0.0)
            pool += [{**c, "expected_net_pct": st["expected_net_pct"], "sizing": st["sizing"],
                      "borrow_flat_per_year": flat if c["side"] == "short" else 0.0,
                      "source": "research" if st["wired"] == "research" else "bot"} for c in mine]
    out["agreement"] = None if not checked else {"parts_checked": checked, "same": int(same)}
    pool.sort(key=lambda c: (-c["expected_net_pct"], c["strategy"], c["tier"], c["symbol"]))
    seen, opps = set(), []
    closes = cand_file.get("near_close") or {}
    for c in pool:
        if c["symbol"] in seen:
            continue
        seen.add(c["symbol"])
        why = decide.excluded(c["symbol"], rules)
        o = {k: c.get(k) for k in ("symbol", "side", "strategy", "tier", "expected_net_pct", "close")}
        o["close"] = o["close"] if o["close"] is not None else closes.get(c["symbol"])
        o.update({k: (c.get("sizing") or {}).get(k) for k in ("conf_lower_bound_pct", "stake_gain_pct", "stake_floor_pct")})
        if why:
            out["skipped"].append({**c, "why": why})
            continue
        if len(out["picks"]) < out["max_new"]:
            out["picks"].append({**c, "rank": len(out["picks"]) + 1})
            opps.append({**o, "stage": "pick", "rank": len(out["picks"])})
        else:
            opps.append({**o, "stage": "signal", "rank": None})   # a real signal, beyond the daily limit
            out["spare"].append(dict(c))
    for st in sorted((x for x in out["parts"] if x["on"] and x["expected_net_pct"] is not None and x.get("near")),
                     key=lambda x: (-x["expected_net_pct"], x["strategy"], x["tier"])):
        for sym in st["near"]:
            if sym in seen or decide.excluded(sym, rules):
                continue
            seen.add(sym)
            opps.append({"symbol": sym, "side": "short" if str(st.get("side")).startswith("short") else "buy",
                         "strategy": st["strategy"], "tier": st["tier"], "expected_net_pct": st["expected_net_pct"],
                         "close": closes.get(sym), "stage": "near", "rank": None})
    out["opportunities"] = opps
    out["near_rule"] = sw.get("near_rule")
    out["parts"].sort(key=lambda s: (not s["on"], -(s["expected_net_pct"] if s["expected_net_pct"] is not None else -1e9)))
    return out


# ---------- scoring and the record ----------
START_FILE = Path(__file__).resolve().parents[3] / "config" / "switcher_start.json"


def _start_file() -> dict:
    try:
        return json.loads(START_FILE.read_text())
    except (OSError, ValueError):
        return {}


def _carried(r: dict, acct: dict) -> bool:
    """Is this starting position one the capped account carries in?"""
    return bool(acct.get("carry_in", True)) and r.get("stake_gbp") is not None


def starting_book() -> pd.DataFrame:
    """The positions the switcher already held when the forward test began (James, 6 Dec 2026: start from the
    book it would hold now, not from empty). Entered before the test, so marked source "start"."""
    d = _start_file()
    acct = d.get("account") or {}
    rows = [{"signal_date": r["signal_date"], "symbol": r["symbol"], "side": r["side"], "part": r["part"], "tier": r["tier"],
             "params": json.dumps({"hold": r["hold"], "stop": r.get("stop")}), "expected_net_pct": r.get("expected_net_pct"),
             "source": "start", "borrow_per_year": r.get("borrow_per_year"), "status": "open", "entry_date": r["entry_date"],
             "account": _carried(r, acct), "stake_gbp": r.get("stake_gbp") if _carried(r, acct) else None,
             "start_open_pct": r.get("open_pct_at_start") if _carried(r, acct) else None}
            for r in d.get("positions", [])]
    # text columns no starting row fills must not be float (all-NaN): pandas 3 refuses to write a date into them
    return pd.DataFrame(rows).reindex(columns=COLS).astype({c: object for c in TEXT_COLS})


def _apply_start(led: pd.DataFrame) -> pd.DataFrame:
    """The start file decides which starting positions the account carries in, and at what stake. Re-applied on
    every load so a correction to that file reaches a ledger that was already written."""
    d = _start_file()
    acct = d.get("account") or {}
    key = {(r["symbol"], r["side"], r["part"], r["tier"], r["signal_date"]): r for r in d.get("positions", [])}
    if not key or led.empty:
        return led
    led = led.copy()
    for c in ("account", "stake_gbp", "start_open_pct"):
        led[c] = led[c].astype(object)
    for i, r in led[led["source"] == "start"].iterrows():
        p = key.get((r["symbol"], r["side"], r["part"], r["tier"], r["signal_date"]))
        if p is None:
            continue
        if r["status"] == "open":
            led.at[i, "params"] = json.dumps({"hold": p["hold"], "stop": p.get("stop")})
        on = _carried(p, acct)
        led.at[i, "account"] = on
        led.at[i, "stake_gbp"] = p.get("stake_gbp") if on else None
        led.at[i, "start_open_pct"] = p.get("open_pct_at_start") if on else None
    return led


BENCH_FILE = "benchmark_setups.csv"


def _flags(led: pd.DataFrame) -> pd.DataFrame:
    """Keep the 10-slot account's flag as True / False / blank however pandas stored it."""
    led["account10"] = led["account10"].map(lambda v: None if pd.isna(v) else _is_acct(v)).astype(object)
    return led


def _ledger(state: Path, name: str = "switch_setups.csv") -> pd.DataFrame:
    f = Path(state) / "shadow" / name
    if name == BENCH_FILE and not f.exists():                  # the benchmark account starts empty, like the switcher's
        return pd.DataFrame(columns=COLS).astype({c: object for c in TEXT_COLS})
    if f.exists():
        led = pd.read_csv(f, dtype={"symbol": str, "signal_date": str, "entry_date": str, "scored_on": str, "status": str,
                                    "source": str, "part": str, "tier": str, "side": str})
        return _apply_start(_flags(led.reindex(columns=COLS).astype({c: object for c in TEXT_COLS})))
    return starting_book()


def _acct_pct(side: str, pct, start_open_pct) -> float | None:
    """The result the account counts for a position. A position carried in at the start is valued from the
    4 Dec close, not from its entry: `start_open_pct` is what it had already made or lost by then."""
    pct, g0 = pd.to_numeric(pct, errors="coerce"), pd.to_numeric(start_open_pct, errors="coerce")
    if pd.isna(pct):
        return None
    if pd.isna(g0):
        return float(pct)
    s = -1 if side == "short" else 1
    return float(s * ((1 + s * pct / 100) / (1 + s * g0 / 100) - 1) * 100)


def score(mkt, led: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Mark every open pick with the research simulator (next-open entry, stop, exit at the close of the last
    holding day, IBKR Tiered fees, spread, borrow). Returns the ledger with finished picks closed, and the open book."""
    shadow._research_path()
    from engine import Rule, fees_pct, simulate
    from families import SLIP
    col = {s: i for i, s in enumerate(mkt.cols)}
    today = str(mkt.dates[-1].date())
    led, book = led.copy(), []
    for i, r in led[led["status"] == "open"].iterrows():
        d = pd.Timestamp(r["signal_date"])
        ti = int(mkt.dates.searchsorted(d))
        if r["symbol"] not in col or ti >= mkt.T or mkt.dates[ti] != d:
            book.append({"symbol": r["symbol"], "side": r["side"], "part": r["part"], "tier": r["tier"], "source": r["source"],
                         "entry_date": r["entry_date"] if isinstance(r["entry_date"], str) else None, "note": "no price data"})
            continue
        params = json.loads(r["params"])
        side = -1 if r["side"] == "short" else 1
        fam = shadow.family("autolab", r["part"])
        try:
            rule = replace(fam.rule(r["tier"], params), hold=int(params["hold"]), stop=params.get("stop"))
        except Exception:                                       # noqa: BLE001 - a part the bot has no code or settings for
            rule = Rule(side=side, hold=int(params.get("hold", 5)), stop=params.get("stop"), target=params.get("target"),
                        slip=SLIP.get(r["tier"], 0.0015), borrow=DEFAULT_BORROW.get(r["tier"], 0.10) if side < 0 else 0.0)
        b = pd.to_numeric(r.get("borrow_per_year"), errors="coerce")
        if side < 0 and pd.notna(b) and b > rule.borrow:        # the dearer of the family rate, the flat rate and the fee
            rule = replace(rule, borrow=float(b))
        seen = mkt.T - 1 - ti                                   # sessions of data since the entry day, inclusive
        row = {"symbol": r["symbol"], "side": r["side"], "part": r["part"], "tier": r["tier"], "source": r["source"],
               "expected_net_pct": None if pd.isna(r["expected_net_pct"]) else float(r["expected_net_pct"]),
               "hold": rule.hold, "stop_pct": None if not rule.stop else round(100 * rule.stop, 1),
               "account": _is_acct(r.get("account")), "stake_gbp": None if pd.isna(r.get("stake_gbp")) else float(r["stake_gbp"]),
               "start_open_pct": None if pd.isna(r.get("start_open_pct")) else float(r["start_open_pct"]),
               "account10": _is_acct(r.get("account10")), "stake10_gbp": None if pd.isna(r.get("stake10_gbp")) else float(r["stake10_gbp"])}
        if seen < 1:
            book.append({**row, "entry_date": None, "note": "enters at the next open"})
            continue
        n = col[r["symbol"]]
        if params.get("peak") and not rule.stop and np.isfinite(mkt.o[ti + 1, n]) and mkt.o[ti + 1, n] > 0:
            rule = replace(rule, stop=squeeze_stop(float(mkt.o[ti + 1, n]), float(params["peak"])))   # the squeeze rule's own stop
            row["stop_pct"] = round(100 * rule.stop, 1)
        tr = simulate(mkt, np.array([ti]), np.array([n]), rule)
        if tr.empty:
            led.loc[i, ["status", "scored_on"]] = ["not entered", today]
            continue
        t = tr.iloc[0]
        entry_date = str(pd.Timestamp(t["entry_date"]).date())
        # a position that is still open is marked at the latest close; any other result means its stop or target
        # was hit on the latest bar itself (days == seen), which the day count alone cannot show
        mark = side * (float(mkt.c[-1, n]) / float(mkt.o[ti + 1, n]) - 1)
        hit_today = np.isfinite(mark) and abs(float(t["gross"]) - mark) > 1e-9
        if seen >= rule.hold or int(t["days"]) < seen or hit_today:   # holding period over, or stopped out
            led.loc[i, ["status", "entry_date", "days", "gross_pct", "net_pct", "scored_on"]] = [
                "closed", entry_date, int(t["days"]), round(100 * t["gross"], 3), round(100 * t["net"], 3), today]
            for key in ("", "10"):
                stake = pd.to_numeric(r.get(f"stake{key}_gbp"), errors="coerce")
                if not (_is_acct(r.get(f"account{key}")) and pd.notna(stake) and stake > 0):
                    continue
                # net_pct uses the research trade size ($500). The account's real stake is smaller, and IBKR's
                # $0.35 minimum per order then costs more: charge the difference to the account.
                raw = float(mkt.rc[ti, n]) if np.isfinite(mkt.rc[ti, n]) and mkt.rc[ti, n] > 0 else float(mkt.o[ti + 1, n])
                usd = float(stake) * float(_start_account().get("usd_per_gbp", 1.27))
                led.loc[i, f"fee_extra{key}_pct"] = round(100 * float(fees_pct(np.array([raw]), usd)[0] - fees_pct(np.array([raw]))[0]), 3)
            continue
        led.loc[i, "entry_date"] = entry_date
        book.append({**row, "entry_date": entry_date, "entry": round(float(mkt.o[ti + 1, n]), 4), "last": round(float(mkt.c[-1, n]), 4),
                     "open_pct": round(100 * float(t["gross"]), 2), "sessions_held": seen, "sessions_left": rule.hold - seen})
        if book[-1]["account"]:                                 # what the account counts: from the 4 Dec close if carried in
            book[-1]["acct_pct"] = round(_acct_pct(r["side"], book[-1]["open_pct"], r.get("start_open_pct")), 2)
    both = {b["symbol"] for b in book} if book else set()
    sides = {s: {b["side"] for b in book if b["symbol"] == s} for s in both}
    for b in book:
        if len(sides[b["symbol"]]) > 1:
            b["flag"] = "held long and short at once by two different strategies"
    book.sort(key=lambda b: (b.get("sessions_left") is None, b.get("sessions_left") or 0, b["symbol"]))
    return led, book


def _tri(v) -> str:
    """A stored True / False / blank as "yes", "no" or "unknown"."""
    t = str(v).strip().lower()
    return "yes" if t in ("true", "1", "1.0") else "no" if t in ("false", "0", "0.0") else "unknown"


def _is_acct(v) -> bool:
    return str(v).strip().lower() in ("true", "1", "1.0")      # a flag column that was all blank is stored as 1.0 / 0.0


def _start_account() -> dict:
    try:
        return json.loads(START_FILE.read_text()).get("account") or {}
    except (OSError, ValueError):
        return {}


def _sync_book(book: list[dict], led: pd.DataFrame) -> list[dict]:
    """Make a stored open book agree with the ledger on which positions the account holds (the start file may have
    been corrected since the book was written)."""
    key = {(r["symbol"], r["side"], r["part"], r["tier"]): r for _, r in led[led["status"] == "open"].iterrows()}
    out = []
    for b in book:
        b = dict(b)
        r = key.get((b.get("symbol"), b.get("side"), b.get("part"), b.get("tier")))
        if r is not None:
            on = _is_acct(r.get("account"))
            b["account"] = on
            b["stake_gbp"] = float(r["stake_gbp"]) if on and pd.notna(r.get("stake_gbp")) else None
            b["start_open_pct"] = float(r["start_open_pct"]) if on and pd.notna(r.get("start_open_pct")) else None
            b.pop("acct_pct", None)
            if on and b.get("open_pct") is not None:
                b["acct_pct"] = round(_acct_pct(b["side"], b["open_pct"], b["start_open_pct"]), 2)
            b["account10"] = _is_acct(r.get("account10"))
            b["stake10_gbp"] = float(r["stake10_gbp"]) if b["account10"] and pd.notna(r.get("stake10_gbp")) else None
        out.append(b)
    return out


def account(led: pd.DataFrame, book: list[dict], today, key: str = "") -> dict | None:
    """The capped account that runs beside the full record. James, 6 Dec 2026: it starts at £2,000 at the 4 Dec close,
    with £250 added at the start of each month from January 2027; 2.5-10% of the account per position (the evidence-floor
    stake; flat 5% before 7 Dec 2026 and for the benchmark), at most 5 open.
    In pounds; currency moves are ignored, as in the research sim.

    `key="10"` is the 10-slot account recorded beside it (James, 7 Dec 2026): the same start, deposits, picks, stake
    rule, skips and fees, but up to `account.wide.max_open` positions (ledger columns account10, stake10_gbp...)."""
    a = _start_account()
    if key:
        a = {**a, **a["wide"]} if isinstance(a.get("wide"), dict) else {}
    flag, stake_col, fee_col = f"account{key}", f"stake{key}_gbp", f"fee_extra{key}_pct"
    if not a or flag not in led:
        return None
    mine = led[led[flag].map(_is_acct).astype(bool)]
    closed = mine[mine["status"] == "closed"]
    realised = 0.0
    for _, r in closed.iterrows():
        stake = pd.to_numeric(r[stake_col], errors="coerce")
        gross, net = pd.to_numeric(r["gross_pct"], errors="coerce"), pd.to_numeric(r["net_pct"], errors="coerce")
        if pd.isna(stake) or pd.isna(net):
            continue
        counted = _acct_pct(r["side"], gross, r.get("start_open_pct"))
        extra = pd.to_numeric(r.get(fee_col), errors="coerce")                          # fees at the account's real stake
        realised += stake * ((net if counted is None else counted - (gross - net)) - (0.0 if pd.isna(extra) else extra)) / 100
    held = [b for b in book if b.get(flag)]
    marks = sum((b.get("acct_pct", b.get("open_pct")) or 0.0) / 100 * (b.get(stake_col) or 0.0) for b in held)
    start, t = pd.Timestamp("2026-12-04"), pd.Timestamp(today)
    months = max((t.year - start.year) * 12 + t.month - start.month, 0)         # first deposit January 2027, then monthly
    deposits = months * a.get("monthly_deposit_gbp", 0)
    other = led[(led["source"] != "start") & ~led[flag].map(_is_acct).astype(bool)]
    why_col = f"account{key}_why"
    return {"value_gbp": round(a["value_gbp"] + deposits + realised + marks, 2), "paid_in_gbp": round(a["paid_in_gbp"] + deposits, 2),
            "start_value_gbp": a["value_gbp"], "since_start_gbp": round(realised + marks, 2),
            "open": len(held), "max_open": a.get("max_open", 5), "stake_pct": a.get("stake_pct", 5), "rule": a.get("rule"),
            "carried_in": int((mine["source"] == "start").sum()),
            "closed": int(len(closed)), "closed_new": int((closed["source"] != "start").sum()),
            "passed_over": [{"signal_date": r["signal_date"], "symbol": r["symbol"], "side": r["side"], "part": r["part"], "tier": r["tier"],
                             "why": r.get(why_col) if isinstance(r.get(why_col), str) else None}
                            for r in other.tail(15).iloc[::-1].to_dict("records")]}


def _is_sub(v) -> bool:
    return isinstance(v, str) and bool(v.strip())


def record(led: pd.DataFrame) -> dict:
    led = led[~led["substitute_for"].map(_is_sub).astype(bool)]              # the all-signals record is the research rule: no substitutes
    closed = led[led["status"] == "closed"]
    net = pd.to_numeric(closed["net_pct"], errors="coerce")

    def grp(col):
        return [{"name": k, "closed": int(len(g)), "net_pct": round(float(pd.to_numeric(g["net_pct"]).mean()), 2),
                 "wins": int((pd.to_numeric(g["net_pct"]) > 0).sum())} for k, g in closed.groupby(col)]
    recent = closed.sort_values(["scored_on", "entry_date"], ascending=False).head(40)
    fwd = closed[closed["source"] != "start"]
    fnet = pd.to_numeric(fwd["net_pct"], errors="coerce")
    return {"since": None if led.empty else str(led["signal_date"].min()), "setups": int(len(led)),
            "started_with": int((led["source"] == "start").sum()),
            "new_picks": int((led["source"] != "start").sum()), "new_closed": int(len(fwd)),
            "new_net_pct": None if fwd.empty else round(float(fnet.mean()), 2),
            "open": int((led["status"] == "open").sum()), "closed": int(len(closed)),
            "net_pct": None if closed.empty else round(float(net.mean()), 2), "wins": int((net > 0).sum()),
            "by_part": grp("part") if len(closed) else [], "by_side": grp("side") if len(closed) else [],
            # live short picks split by whether IBKR's list showed shares when the pick was fixed (the honest subset)
            "new_shorts_by_borrow": [{"borrowable": k, "picks": int(len(g)), "closed": int((g["status"] == "closed").sum()),
                                      "net_pct": None if not (g["status"] == "closed").any()
                                      else round(float(pd.to_numeric(g.loc[g["status"] == "closed", "net_pct"]).mean()), 2)}
                                     for k, g in led[(led["source"] != "start") & (led["side"] == "short")]
                                     .assign(_b=lambda x: x["borrowable"].map(_tri)).groupby("_b")],
            "recent": [{k: (None if pd.isna(v) else v) for k, v in r.items()}
                       for r in recent[["signal_date", "rank", "symbol", "side", "part", "tier", "expected_net_pct", "status",
                                        "entry_date", "days", "net_pct", "easy_to_borrow", "source"]].to_dict("records")]}


def _write(state: Path, sel: dict, led: pd.DataFrame, now: pd.Timestamp, **extra) -> dict:
    out = {**sel, **extra, "updated": now.isoformat(), "record": record(led),
           "account": account(led, extra.get("book") or [], now.tz_convert(NY).date()),
           "account10": account(led, extra.get("book") or [], now.tz_convert(NY).date(), "10"),
           "start": {"as_of": "2026-12-04", "note": "The record starts from the positions the switcher would already have held "
                                                    "at the 4 Dec 2026 close (marked start). Picks made live are counted separately. "
                                                    "The account starts at £2,000; positions it carries in count from that close."},
           "note_records_only": "Records only. Nothing is traded; shorts would need a margin account and borrow."}
    d = Path(state) / "shadow"
    d.mkdir(parents=True, exist_ok=True)
    (d / "switch.json").write_text(json.dumps(out, indent=1, default=str))
    return out


EQUITY_COLS = ["date", "value_gbp", "paid_in_gbp", "since_start_gbp", "open", "closed", "all_open", "all_closed", "all_net_pct",
               "benchmark_gbp", "value10_gbp", "open10", "closed10"]


def _equity(state: Path, day: str, out: dict) -> dict:
    """One row per session in shadow/switch_equity.csv: the account's value at that close, so its path can be drawn
    and set against the benchmark later. A rerun for the same session replaces its row."""
    a, r = out.get("account"), out.get("record") or {}
    if not a:
        return out
    f = Path(state) / "shadow" / "switch_equity.csv"
    row = {"date": day, "value_gbp": a["value_gbp"], "paid_in_gbp": a["paid_in_gbp"], "since_start_gbp": a["since_start_gbp"],
           "open": a["open"], "closed": a["closed"], "all_open": r.get("open"), "all_closed": r.get("closed"), "all_net_pct": r.get("net_pct"),
           "benchmark_gbp": ((out.get("benchmark") or {}).get("account") or {}).get("value_gbp")
           if not (out.get("benchmark") or {}).get("waiting") else None,
           **{f"{k}10": (out.get("account10") or {}).get(v) for k, v in (("value", "value_gbp"), ("open", "open"), ("closed", "closed"))}}
    row["value10_gbp"] = row.pop("value10")
    try:
        old = pd.read_csv(f, dtype={"date": str}) if f.exists() else pd.DataFrame(columns=EQUITY_COLS)
        old = old[old["date"] != day]
        new = pd.DataFrame([row]).reindex(columns=EQUITY_COLS)
        (new if old.empty else pd.concat([old, new], ignore_index=True)).sort_values("date").to_csv(f, index=False)
    except Exception as e:                                     # noqa: BLE001 - a history file must never stop the night
        print(f"switch_equity.csv not updated: {type(e).__name__}: {e}")
    return out


def _archive(state: Path, today: str, out: dict) -> None:
    """Keep the day's decision as it stood when the picks were fixed (shadow/switch_days/<date>.json): conditions,
    which strategies were on and what each expected, the picks, the signals beyond the daily limit, the watch list
    and the account. switch.json is overwritten every run; this is the copy the forward test is judged on."""
    keep = ("signal_date", "research_as_of", "conditions", "cell", "stale_conditions", "max_new", "picks", "skipped",
            "opportunities", "agreement", "finalized_at", "finalized_late", "entry_date", "account", "borrow_as_of")
    day = {k: out.get(k) for k in keep}
    day["parts"] = [{k: p.get(k) for k in ("strategy", "tier", "side", "on", "expected_net_pct", "past_trades", "wired", "why",
                                           "candidates", "near", "settings")} for p in out.get("parts") or []]
    try:
        d = Path(state) / "shadow" / "switch_days"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{today}.json").write_text(json.dumps(day, indent=1, default=str))
    except Exception as e:                                     # noqa: BLE001
        print(f"switch_days/{today}.json not written: {type(e).__name__}: {e}")


def _session_done(state: Path, day: str) -> bool:
    """Are the candidates for session `day` (or a later one) already made and usable? A night on which a part
    failed is redone by the next run, unless that session's picks have already been fixed."""
    try:
        c = json.loads((state / "shadow" / "switch_candidates.json").read_text())
    except (OSError, ValueError):
        return False
    made = c.get("signal_date")
    if made is None or made < day:
        return False
    if made > day or (c.get("version") == CAND_VERSION and not any(p.get("wired") == "error" for p in c.get("parts", []))):
        return True
    try:
        prev = json.loads((state / "shadow" / "switch.json").read_text())
        if prev.get("finalized") and prev.get("signal_date") == made:
            return True                                         # picks already fixed from it: leave it alone
    except (OSError, ValueError):
        pass
    led = _ledger(state)
    return bool(((led["signal_date"] == made) & (led["source"] != "start")).any())


def nightly(state: Path, now: pd.Timestamp, short_panel: dict, build_long=long_panel, calendar=future_sessions,
            funds: set | None = None, fees=borrow_fees, lending=None, live=live_borrow) -> dict | None:
    """After the close: score earlier picks, work out today's candidates, show tomorrow's provisional picks."""
    state = Path(state)
    sw = read_switch(state)
    if sw is None:
        return None
    if _session_done(state, str(now.tz_convert(NY).date())):
        print("Strategy switcher already ran tonight.")
        return None
    led = _ledger(state)
    bled = _ledger(state, BENCH_FILE)
    syms = sorted(set(liquid(short_panel)) | set(led.loc[led["status"] == "open", "symbol"])
                  | set(bled.loc[bled["status"] == "open", "symbol"]))
    table = lending(syms) if lending else None                  # IBKR's lending list, for tomorrow's pre-market step
    if table:
        (state / "shadow").mkdir(parents=True, exist_ok=True)
        (state / "shadow" / "switch_borrow.json").write_text(json.dumps(table, separators=(",", ":"), sort_keys=True))
    p = build_long(now, syms)
    mkt = shadow.market(p, funds or set())
    day = str(mkt.dates[-1].date())
    shorts = set(led.loc[(led["status"] == "open") & (led["side"] == "short"), "symbol"])
    for sym, fee in (fees(shorts) if shorts else {}).items():   # charge the dearer of the flat rate and the IBKR fee
        m = (led["status"] == "open") & (led["side"] == "short") & (led["symbol"] == sym)
        led.loc[m, "borrow_per_year"] = np.fmax(pd.to_numeric(led.loc[m, "borrow_per_year"], errors="coerce"), fee)
    led, book = score(mkt, led)
    led = open_facts(state, led)
    (state / "shadow").mkdir(parents=True, exist_ok=True)
    led.reindex(columns=COLS).to_csv(state / "shadow" / "switch_setups.csv", index=False)
    try:
        bench = bench_nightly(state, mkt, sw, day)
    except Exception as e:                                     # noqa: BLE001
        bench = {"waiting": f"benchmark account failed tonight: {type(e).__name__}: {e}", "account": None, "signals": 0}
    try:                                                       # the pre-market gap fade: tomorrow's universe, today's cross-check
        from tradebot.pipeline import extfade
        try:                                                    # today's scan against the crawler's 09:00 list, before
            from tradebot.crawler.client import Crawler        # the universe moves on to tomorrow's
            extfade.crawler_check(state, Crawler())
        except Exception as e:  # noqa: BLE001
            print(f"pre-market gap fade: crawler check skipped ({type(e).__name__}: {e})")
        extfade.save_universe(state, mkt)
        extfade.compare(state, sw)
    except Exception as e:  # noqa: BLE001 - records only; must not stop the switcher's own step
        print(f"pre-market gap fade: universe not saved ({type(e).__name__}: {e})")
    if _session_done(state, day):                              # weekend or holiday rerun: this session is already done
        prev = {}
        try:
            prev = json.loads((state / "shadow" / "switch.json").read_text())
        except (OSError, ValueError):
            pass
        sel = {k: v for k, v in prev.items() if k not in ("record", "updated", "book", "benchmark")} or {"picks": [], "parts": []}
        if not prev.get("finalized"):                           # picks not fixed yet: show them against the newest research
            try:                                                # table and watch list, as the 2:01 PM UK step will
                cand_file = json.loads((state / "shadow" / "switch_candidates.json").read_text())
                if cand_file.get("signal_date") == day:
                    cand_file["near_close"] = near_closes(mkt, sw)
                    (state / "shadow" / "switch_candidates.json").write_text(json.dumps(cand_file, indent=1, default=str))
                    sel = {**sel, **choose(cand_file, sw, load_rulebook())}
                    sel.pop("spare", None)
                    tb = refresh_borrow(state, [c["symbol"] for c in sel.get("picks") or [] if c["side"] == "short"], live)
                    sel = {**annotate(sel, tb), "borrow_as_of": tb.get("as_of"), "borrow_live_as_of": tb.get("live_as_of")}
            except (OSError, ValueError):
                pass
        return _equity(state, day, _write(state, sel, led, now, book=book, book_as_of=day, benchmark=bench))
    mkt_cal = shadow.market(with_future(p, calendar(now)), funds or set())
    today_idx = mkt.T - 1
    if today_idx + 1 >= mkt_cal.T:
        raise RuntimeError("no trading calendar after the last price bar; month-end and year-end ideas would misfire")
    chain = read_chain(state)
    chain = {k: {s_: d for s_, d in v.items() if d < day} for k, v in chain.items()}      # a redo of the same session starts clean
    try:                                                       # the crawler's insider buys, for the insiders book
        from tradebot.pipeline import insiderbook
        ins = insiderbook.buys(state / "crawler", now)
    except Exception as e:                                     # noqa: BLE001 - records only
        print(f"insider book: crawler feed not read ({type(e).__name__}: {e})")
        ins = None
    cands, parts, chain = candidates(mkt_cal, today_idx, sw, shadow._borrow(state, day), chain, insider=ins)
    failed = {f"{x['strategy']}|{x['tier']}" for x in parts if x["wired"] == "error"}
    (state / "shadow" / "switch_chain.json").write_text(json.dumps({k: v for k, v in chain.items() if k not in failed}, indent=0, sort_keys=True))
    cand_file = {"signal_date": day, "for_session": str(mkt_cal.dates[today_idx + 1].date()), "made": now.isoformat(),
                 "version": CAND_VERSION,
                 "candidates": cands, "parts": parts, "near_close": near_closes(mkt, sw)}
    (state / "shadow" / "switch_candidates.json").write_text(json.dumps(cand_file, indent=1, default=str))
    sel = choose(cand_file, sw, load_rulebook())
    tb = refresh_borrow(state, [c["symbol"] for c in sel.get("picks") or [] if c["side"] == "short"], live)
    return _equity(state, day, _write(state, annotate(sel, tb), led, now, finalized=False,
                                      borrow_as_of=tb.get("as_of"), borrow_live_as_of=tb.get("live_as_of"), book=book, book_as_of=day, benchmark=bench))


# ---------- the benchmark account (James, 5 Dec 2026: the crash-odds short base rule is the one to beat) ----------
BENCH_WAIT = ("Waiting for the research loop to publish the benchmark rule's daily signals "
              "(`benchmark` in autolab/switch_today.json: crash-odds short, 3%+ odds, 5-day hold).")


def bench_finalize(state: Path, sw: dict | None, sig_day: str, today, table: dict, alp=None, late: bool = False) -> int:
    """Record the benchmark rule's signals for today in its own ledger (shadow/benchmark_setups.csv), on the same
    account terms as the switcher: GBP 2,000 from the 4 Dec close, 5% a position, 5 open at most, and no short that
    IBKR's list shows no shares for. Signals come from the research loop (the crash-odds model lives there).
    Returns the number of rows added. Records only."""
    b = (sw or {}).get("benchmark")
    if not isinstance(b, dict) or not isinstance(b.get("signals"), list) or (sw or {}).get("as_of") != sig_day:
        return 0
    led = _ledger(state, BENCH_FILE)
    if (led["signal_date"] == sig_day).any():
        return 0
    p = b.get("settings") or {"min_odds": 0.03, "hold": 5, "stop": None}
    need = bool(_start_account().get("require_borrow", False))
    held = set(led.loc[(led["status"] == "open") & led["account"].map(_is_acct).astype(bool), "symbol"])
    acct = account(led, [], today)
    rules, rows = load_rulebook(), []
    for i, sym in enumerate(map(str, b["signals"][: int(b.get("max_new_trades_a_day", 3))])):
        if decide.excluded(sym, rules):
            continue
        ev = borrow_evidence(sym, table, alp)
        taken, why = False, None
        if need and ev.get("borrowable") is False:
            why = "IBKR's lending list shows no shares to borrow"
        elif need and fee_too_dear({**ev, "expected_net_pct": b.get("expected_net_pct"), "settings": p,
                                    "borrow_flat_per_year": b.get("borrow_flat_per_year")}):
            why = fee_too_dear({**ev, "expected_net_pct": b.get("expected_net_pct"), "settings": p,
                                "borrow_flat_per_year": b.get("borrow_flat_per_year")})
        elif acct and len(held) < acct["max_open"] and sym not in held:
            taken = True
            held.add(sym)
        else:
            why = "already holds this stock" if sym in held else "all slots are full"
        rows.append({"signal_date": sig_day, "rank": i + 1, "symbol": sym, "side": "short", "part": b.get("strategy", "crash_odds_short"),
                     "tier": b.get("tier", "small"), "params": json.dumps(p), "source": "benchmark",
                     # the benchmark's own rule: the dearer of the flat rate and the stock's fee (IBKR's, when the list shows one)
                     "borrow_per_year": max(float(b.get("borrow_flat_per_year") or 0), float(ev.get("ibkr_fee_pct") or 0) / 100) or None,
                     "status": "open", "account": taken,
                     "stake_gbp": round(acct["value_gbp"] * acct["stake_pct"] / 100, 2) if taken and acct else None,
                     "shortable": ev.get("shortable"), "easy_to_borrow": ev.get("easy_to_borrow"), "ibkr_available": ev.get("ibkr_available"),
                     "ibkr_fee_pct": ev.get("ibkr_fee_pct"), "borrowable": ev.get("borrowable"), "account_why": why, "late": late or None,
                     "borrow_source": ev.get("borrow_source"), "borrow_as_of": ev.get("borrow_as_of")})
    if rows:
        led = pd.concat([led, pd.DataFrame(rows)], ignore_index=True)
        (Path(state) / "shadow").mkdir(parents=True, exist_ok=True)
        led.reindex(columns=COLS).to_csv(Path(state) / "shadow" / BENCH_FILE, index=False)
    return len(rows)


def bench_nightly(state: Path, mkt, sw: dict | None, day: str) -> dict:
    """Score the benchmark ledger with the same simulator and return its account for the dashboard."""
    led = _ledger(state, BENCH_FILE)
    if led.empty:
        published = isinstance((sw or {}).get("benchmark"), dict)
        return {"waiting": None if published else BENCH_WAIT, "account": account(led, [], day), "signals": 0}
    led, book = score(mkt, led)
    led.reindex(columns=COLS).to_csv(Path(state) / "shadow" / BENCH_FILE, index=False)
    a = account(led, book, day)
    return {"waiting": None, "account": a, "signals": int(len(led)), "open": [b for b in book if b.get("account")]}


def finalize(state: Path, now: pd.Timestamp, alp=None, late: bool = False, live=live_borrow) -> dict | None:
    """Before the open: fix the day's picks and record them. Returns None if there is nothing to do.
    `alp` (the broker client), when given, adds Alpaca's shortable flag to each short pick.
    `late` marks picks fixed just after the open because no pre-market pass ran (same inputs, no hindsight:
    the candidates are last night's and the entry is still scored at the official open).

    When the account skips a short for lack of borrow, the next spare signal that it can take stands in for it
    in the account only (`substitute_for`); the all-signals record keeps the research rule's top picks."""
    state = Path(state)
    try:
        cand_file = json.loads((state / "shadow" / "switch_candidates.json").read_text())
    except (OSError, ValueError):
        return None
    sig_day = cand_file.get("signal_date")
    today = now.tz_convert(NY).date()
    if not sig_day or not pd.Timestamp(sig_day).date() < today <= (pd.Timestamp(sig_day) + pd.Timedelta(days=MAX_AGE_DAYS)).date():
        return None
    # only on the session right after the signal: a missed day is never filled in later from an open already gone
    if cand_file.get("for_session") and cand_file["for_session"] != str(today):
        return None
    led = _ledger(state)
    if ((led["signal_date"] == sig_day) & (led["source"] != "start")).any():
        return None
    prev = {}
    try:
        prev = json.loads((state / "shadow" / "switch.json").read_text())
        if prev.get("finalized") and prev.get("signal_date") == sig_day:
            return None
    except (OSError, ValueError):
        pass
    sel = choose(cand_file, read_switch(state), load_rulebook())
    etb = shadow._borrow(state, sig_day) or {}
    spare_ = list(sel.get("spare") or [])
    bsig = [str(x) for x in ((read_switch(state) or {}).get("benchmark") or {}).get("signals") or []][:5] \
        if isinstance((read_switch(state) or {}).get("benchmark"), dict) else []
    table = refresh_borrow(state, sorted({c["symbol"] for c in list(sel["picks"]) + spare_ if c["side"] == "short"} | set(bsig)), live)
    skip_dear = bool(_start_account().get("skip_if_borrow_costs_more_than_edge", True))
    need_borrow = bool(_start_account().get("require_borrow", False))
    book = _sync_book(list(prev.get("book") or []), led)
    acct = account(led, book, today)
    held = set(led.loc[(led["status"] == "open") & led["account"].map(_is_acct).astype(bool), "symbol"])    # from the ledger, not the page
    rows, recs = [], []
    spare, subs = list(sel.pop("spare", [])), []
    past = {(x.get("strategy"), x.get("tier")): x.get("past_trades") for x in sel.get("parts") or []}
    by_evidence = _start_account().get("stake_rule", "evidence_floor") == "evidence_floor"
    acct10 = account(led, book, today, "10")                    # recorded beside the main account; never changes it
    held10 = set(led.loc[(led["status"] == "open") & led["account10"].map(_is_acct).astype(bool), "symbol"])
    BORROW_WHY = ("IBKR", "one share", "borrow fee")

    def take(c, a, held_, key, allowed=True) -> None:
        """Whether account `key` ("" = 5 slots, "10" = 10 slots) takes this pick, and at what stake."""
        flag, stake_col, why = f"account{key}", f"stake{key}_gbp", f"account{key}_why"
        c[flag], c[stake_col] = False, None
        if not a:
            return
        pct_ = c.get("stake_floor_pct") if by_evidence and c.get("stake_floor_pct") is not None else a["stake_pct"]
        stake = round(a["value_gbp"] * pct_ / 100, 2)
        stake_usd = stake * float(_start_account().get("usd_per_gbp", 1.27))
        if not allowed:
            c[why] = "a stand-in for a pick this account did not skip"
        elif need_borrow and c["side"] == "short" and c.get("borrowable") is False:
            c[why] = "IBKR's lending list shows no shares to borrow"
        elif skip_dear and c["side"] == "short" and fee_too_dear(c):
            c[why] = fee_too_dear(c)
        elif c["side"] == "short" and c.get("close") and float(c["close"]) > stake_usd:
            # a short can't be a fraction of a share at IBKR: one share already costs more than the stake
            c[why] = f"one share (${float(c['close']):,.0f}) costs more than the stake (${stake_usd:,.0f}); shorts can't be part shares"
        elif len(held_) < a["max_open"] and c["symbol"] not in held_:
            held_.add(c["symbol"])
            c[flag], c[stake_col] = True, stake
        else:
            c[why] = "already holds this stock" if c["symbol"] in held_ else f"all {a['max_open']} slots are full"

    def consider(c, sub_for=None, sub_ok=(True, True)) -> bool:
        """Record one pick. A substitute is only recorded if an account that skipped the original can take it."""
        p = c.get("settings") or {}
        if c["side"] == "short":                                # borrow evidence at the moment the pick is fixed
            ev = borrow_evidence(c["symbol"], table, alp)
            if ev.get("easy_to_borrow") is None:
                ev.pop("easy_to_borrow", None)
            c.update(ev)
        sz = c.pop("sizing", None) or sizing(None, c.get("expected_net_pct"), past.get((c["strategy"], c["tier"])))
        c.update(sz)                                            # the research loop's confidence numbers; logged only
        for k in ("gain", "floor"):                             # what the two shadow stakes would put on; sizes nothing
            c[f"stake_{k}_gbp"] = None if not acct or sz[f"stake_{k}_pct"] is None else round(acct["value_gbp"] * sz[f"stake_{k}_pct"] / 100, 2)
        # James, 6 Dec 2026: the account stakes by expected gain with the 20-trade floor; flat 5% and no-floor are logged beside it
        c["stake_flat_gbp"] = round(acct["value_gbp"] * acct["stake_pct"] / 100, 2) if acct else None
        snap = (set(held), set(held10))
        take(c, acct, held, "", sub_ok[0])
        take(c, acct10, held10, "10", sub_ok[1])
        if sub_for is not None:
            if not (c["account"] or c["account10"]):
                held.clear(), held.update(snap[0]), held10.clear(), held10.update(snap[1])
                for k in ("account_why", "account10_why"):
                    c.pop(k, None)
                return False                                # a stand-in neither account can take: try the next
            c["substitute_for"] = sub_for
        book.append({"symbol": c["symbol"], "side": c["side"], "part": c["strategy"], "tier": c["tier"], "source": c["source"],
                     "expected_net_pct": c["expected_net_pct"], "hold": p.get("hold"), "entry_date": str(today),
                     "note": "entered at today's open", "account": c["account"], "stake_gbp": c["stake_gbp"],
                     "account10": c["account10"], "stake10_gbp": c["stake10_gbp"]})
        if c["side"] == "short":
            c["borrow_per_year"] = c.get("borrow_flat_per_year") or None     # the nightly step raises it to the IBKR fee if dearer
            if c.get("easy_to_borrow") is None:
                c["easy_to_borrow"] = etb.get(c["symbol"])
        part = f"{c['strategy']}"
        recs.append(setups.make(NAME, c["symbol"], c["side"], stop_pct=None if p.get("stop") is None else 100 * p["stop"],
                                evidence={"part": part, "tier": c["tier"], "rank": c["rank"], "expected_net_pct": c["expected_net_pct"],
                                          "signal_date": sig_day, "entry": "today's open", "hold": p.get("hold"), "settings": p,
                                          "conditions": sel["conditions"], "stale_conditions": sel["stale_conditions"],
                                          "source": c["source"], "easy_to_borrow": c.get("easy_to_borrow"),
                                          "borrow_per_year": c.get("borrow_per_year"),
                                          "shortable": c.get("shortable"), "ibkr_available": c.get("ibkr_available"),
                                          "ibkr_fee_pct": c.get("ibkr_fee_pct"), "borrowable": c.get("borrowable"),
                                          "borrow_source": c.get("borrow_source"), "borrow_as_of": c.get("borrow_as_of"),
                                          "account": c["account"], "stake_gbp": c["stake_gbp"], "account_why": c.get("account_why"),
                                          "substitute_for": c.get("substitute_for"), "late": late,
                                          **{k: c.get(k) for k in SIZING_COLS},
                                          "stake_gain_gbp": c.get("stake_gain_gbp"), "stake_floor_gbp": c.get("stake_floor_gbp"),
                                          "stake_flat_gbp": c.get("stake_flat_gbp"),
                                          "account10": c["account10"], "stake10_gbp": c["stake10_gbp"], "account10_why": c.get("account10_why"),
                                          "needs": ["margin"] if c["side"] == "short" else []}))
        rows.append({"signal_date": sig_day, "rank": c["rank"], "symbol": c["symbol"], "side": c["side"], "part": part,
                     "tier": c["tier"], "params": json.dumps(p), "expected_net_pct": c["expected_net_pct"], "cell": sel["cell"],
                     "source": c["source"], "easy_to_borrow": c.get("easy_to_borrow"),
                     "borrow_per_year": c.get("borrow_per_year"), "status": "open",
                     "account": c["account"], "stake_gbp": c["stake_gbp"],
                     "shortable": c.get("shortable"), "ibkr_available": c.get("ibkr_available"),
                     "ibkr_fee_pct": c.get("ibkr_fee_pct"), "borrowable": c.get("borrowable"), "account_why": c.get("account_why"),
                     "substitute_for": c.get("substitute_for"), "late": late or None,
                     **{k: c.get(k) for k in SIZING_COLS},
                     "stake_gain_gbp": c.get("stake_gain_gbp"), "stake_floor_gbp": c.get("stake_floor_gbp"),
                     "stake_flat_gbp": c.get("stake_flat_gbp"),
                     "account10": c["account10"], "stake10_gbp": c["stake10_gbp"], "account10_why": c.get("account10_why"),
                     "borrow_source": c.get("borrow_source"), "borrow_as_of": c.get("borrow_as_of")})
        return True

    for c in list(sel["picks"]):
        consider(c)
        skipped = ((c.get("account_why") or "").startswith(BORROW_WHY) and bool(acct),
                   (c.get("account10_why") or "").startswith(BORROW_WHY) and bool(acct10))
        if any(skipped):
            while spare:                                        # the next spare signal an account can take stands in
                n = spare.pop(0)
                n["rank"] = len(sel["picks"]) + len(subs) + 1
                if consider(n, sub_for=c["symbol"], sub_ok=skipped):
                    subs.append(n)
                    break
    sel["picks"] += subs
    for c in sel["skipped"]:
        recs.append(setups.make(NAME, c["symbol"], c["side"], eligible=False,
                                evidence={"part": c["strategy"], "tier": c["tier"], "signal_date": sig_day, "skipped": c["why"]}))
    if recs:
        day_dir = state / "days" / str(today)
        day_dir.mkdir(parents=True, exist_ok=True)
        setups.record(day_dir, recs, now.tz_convert(NY))
    if rows:
        led = _flags(pd.concat([led, pd.DataFrame(rows)], ignore_index=True))
        (state / "shadow").mkdir(parents=True, exist_ok=True)
        led.reindex(columns=COLS).to_csv(state / "shadow" / "switch_setups.csv", index=False)
    bench = prev.get("benchmark")
    try:
        if bench_finalize(state, read_switch(state), sig_day, today, table, alp, late) and isinstance(bench, dict):
            bench = {**bench, "waiting": None}
    except Exception as e:                                     # noqa: BLE001 - the benchmark must never stop the picks
        print(f"benchmark account not updated: {type(e).__name__}: {e}")
    out = _write(state, sel, led, now, benchmark=bench, finalized=True, finalized_at=now.tz_convert(NY).strftime("%Y-%m-%d %H:%M"),
                 entry_date=str(today), book=book, book_as_of=prev.get("book_as_of"), borrow_as_of=table.get("as_of"), borrow_live_as_of=table.get("live_as_of"),
                 finalized_late=late)
    _archive(state, str(today), out)
    return out


# ---------- live price re-check of the day's candidates (records only) ----------
RECHECK_COLS = ["date", "at", "phase", "bar", "symbol", "side", "strategy", "tier", "stage", "rank_v1", "expected_net_pct",
                "signal_close", "live", "live_at", "live_age_min", "move_pct", "score_minus", "rank_minus", "score_plus",
                "rank_plus", "shortable", "easy_to_borrow", "tradable", "halt_min_ago",
                # the quoted spread (IEX only: often wider than the whole market's) and the confidence numbers
                "spread_pct", "lower_bound_pct", "stake_gain_pct", "stake_floor_pct"]


def open_facts(state: Path, led: pd.DataFrame) -> pd.DataFrame:
    """Copy onto each pick what the first pass after its open saw: the overnight move in the trade's direction
    and the quoted spread (from shadow/switch_intraday.csv). Blank where that pass had no price; never guessed."""
    f = Path(state) / "shadow" / "switch_intraday.csv"
    if led.empty or not f.exists() or not f.stat().st_size:
        return led
    try:
        log = pd.read_csv(f, dtype={"date": str, "symbol": str, "phase": str})
    except (OSError, ValueError):
        return led
    first = log[log["phase"] == "open"].drop_duplicates(["date", "symbol"]).set_index(["date", "symbol"])
    for i, r in led.iterrows():
        key = (str(r.get("entry_date")), str(r.get("symbol")))
        if key in first.index and pd.isna(r.get("open_move_pct")) and pd.isna(r.get("open_spread_pct")):
            led.loc[i, "open_move_pct"] = first.loc[key].get("move_pct")
            led.loc[i, "open_spread_pct"] = first.loc[key].get("spread_pct")
    return led


def _ranks(rows: list[dict], key: str) -> dict:
    """Rank 1 = highest `key`; a row with no value ranks last. Ties keep the version 1 order."""
    order = sorted(range(len(rows)), key=lambda i: (rows[i].get(key) is None, -(rows[i].get(key) or 0.0), i))
    return {i: n + 1 for n, i in enumerate(order)}


def recheck(state: Path, now: pd.Timestamp, alp, phase: str = "scan", bar: int | None = None, halts: dict | None = None) -> list[dict]:
    """Compare every candidate on today's list (not only the top picks) with the live price, and log it.

    James, 6 Dec 2026: a pick is chosen on the signal close, so by the open and through the day the price may have
    already made (or undone) the move. This only RECORDS what a live re-check would have said; the picks and the
    account's entries stay on version 1 (top 3 at the open). One row per candidate per pass in
    shadow/switch_intraday.csv:
      move_pct     the move since the signal close in the trade's direction (a short that has fallen is positive)
      score_minus  expected net minus that move (the move has used up some of the expected result) and its rank
      score_plus   expected net plus that move (the move is confirmation) and its rank
    Shorts also carry the broker's shortable / easy-to-borrow flags at that time. `halts` maps a symbol to the time
    of its latest trading halt in the news feed, if any. Returns the rows written."""
    state = Path(state)
    try:
        s = json.loads((state / "shadow" / "switch.json").read_text())
    except (OSError, ValueError):
        return []
    today = str(now.tz_convert(NY).date())
    if not s.get("finalized") or s.get("entry_date") != today:
        return []
    cands = [o for o in s.get("opportunities") or [] if o.get("stage") in ("pick", "signal") and o.get("symbol")]
    if not cands:
        return []
    quotes, trades = alp.latest(sorted({o["symbol"] for o in cands}))
    rows = []
    for i, o in enumerate(cands):
        sym, short = o["symbol"], o.get("side") == "short"
        t, q = trades.get(sym) or {}, quotes.get(sym) or {}
        live, at = t.get("p"), t.get("t")
        if not live and q.get("bp") and q.get("ap"):             # no trade on IEX yet: the middle of the quote
            live, at = (float(q["bp"]) + float(q["ap"])) / 2, q.get("t")
        close, exp = o.get("close"), o.get("expected_net_pct")
        move = None if not live or not close else round((float(live) / float(close) - 1) * (-100 if short else 100), 2)
        age = None
        try:
            age = None if not at else round((now - pd.Timestamp(at)).total_seconds() / 60, 1)
        except (ValueError, TypeError):
            pass
        r = {"date": today, "at": now.tz_convert(NY).strftime("%H:%M"), "phase": phase, "bar": bar, "symbol": sym,
             "side": o.get("side"), "strategy": o.get("strategy"), "tier": o.get("tier"), "stage": o.get("stage"), "rank_v1": i + 1,
             "expected_net_pct": exp, "signal_close": close, "live": None if not live else round(float(live), 4), "live_at": at,
             "live_age_min": age, "move_pct": move,
             "score_minus": None if move is None or exp is None else round(exp - move, 2),
             "score_plus": None if move is None or exp is None else round(exp + move, 2),
             "shortable": None, "easy_to_borrow": None, "tradable": None, "halt_min_ago": None,
             "spread_pct": None, "lower_bound_pct": o.get("conf_lower_bound_pct"), "stake_gain_pct": o.get("stake_gain_pct"),
             "stake_floor_pct": o.get("stake_floor_pct")}
        try:
            bid, ask = float(q.get("bp") or 0), float(q.get("ap") or 0)
            if bid > 0 and ask >= bid:
                r["spread_pct"] = round(200 * (ask - bid) / (ask + bid), 3)
        except (ValueError, TypeError):
            pass
        if short:
            try:
                a = alp.asset(sym)
                r.update(shortable=bool(a.get("shortable")), easy_to_borrow=bool(a.get("easy_to_borrow")), tradable=bool(a.get("tradable")))
            except Exception:  # noqa: BLE001 - a missing flag is recorded as unknown, never guessed
                pass
        h = (halts or {}).get(sym)
        if h is not None:
            try:
                r["halt_min_ago"] = round((now - pd.Timestamp(h)).total_seconds() / 60, 1)
            except (ValueError, TypeError):
                pass
        rows.append(r)
    for key, col in (("score_minus", "rank_minus"), ("score_plus", "rank_plus")):
        for i, n in _ranks(rows, key).items():
            rows[i][col] = n
    f = state / "shadow" / "switch_intraday.csv"
    new = pd.DataFrame(rows).reindex(columns=RECHECK_COLS)
    if f.exists() and f.stat().st_size and f.open().readline().strip().split(",") != RECHECK_COLS:
        pd.read_csv(f, dtype=str).reindex(columns=RECHECK_COLS).to_csv(f, index=False)       # a log from before a column was added
    new.to_csv(f, mode="a", index=False, header=not f.exists() or f.stat().st_size == 0)
    return rows


def report_md(s: dict | None) -> str:
    if not s:
        return ""
    f = lambda x: "-" if x is None else f"{x:+.2f}%"
    c = s.get("conditions") or {}
    L = ["# Strategy switcher (forward test, records only)", "",
         f"Signals from {s.get('signal_date')}. Conditions: VIX {c.get('vix')}, S&P trend {c.get('spy_trend')}, movers {c.get('movers')}"
         + (" (from an older research file)" if s.get("stale_conditions") else "") + ".", "",
         ("Picks for the next open" if not s.get("finalized") else f"Picks tracked from the open on {s.get('entry_date')}")
         + (": none." if not s.get("picks") else ":"), ""]
    for p in s.get("picks", []):
        L.append(f"{p['rank']}. {p['symbol']} ({p['side']}) from {p['strategy']} {p['tier']}, expected {f(p['expected_net_pct'])}")
    r = s.get("record") or {}
    L += ["", f"Record (started on {(s.get('start') or {}).get('as_of')} with {r.get('started_with', 0)} positions already held): "
              f"{r.get('closed', 0)} closed at {f(r.get('net_pct'))} a trade, {r.get('open', 0)} open; "
              f"picks made live: {r.get('new_picks', 0)}, closed {r.get('new_closed', 0)} at {f(r.get('new_net_pct'))}.", "",
          "| Strategy | Tier | Side | On | Expected | Source | Candidates |", "|---|---|---|---|---|---|---|"]
    for p in s.get("parts", []):
        L.append(f"| {p['strategy']} | {p['tier']} | {p.get('side')} | {'ON' if p.get('on') else 'off'} | {f(p.get('expected_net_pct'))} | "
                 f"{p['wired']}{' (' + p['why'] + ')' if p.get('why') else ''} | {', '.join(p.get('candidates') or []) or '-'} |")
    return "\n".join(L) + "\n"


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default="paper-log")
    a = ap.parse_args()
    now = pd.Timestamp.now(tz="UTC")
    if shadow.market_open():
        print("Market still open; the strategy switcher runs after the close.")
        return
    if read_switch(Path(a.state)) is None:
        print("No switch table from the research loop (autolab/switch_today.json); nothing to do.")
        return
    p, funds = shadow.panel(now)                                # the shadow step's download, reused from the runner's disk
    s = nightly(Path(a.state), now, p, funds=funds, lending=borrow_table)
    if s is not None:
        (Path(a.state) / "shadow" / "switch.md").write_text(report_md(s))
        print(report_md(s))


if __name__ == "__main__":
    main()
