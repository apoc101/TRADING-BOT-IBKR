"""The pre-market gap fade (switcher part `ext_volume_gap_fade_short`): the bot's own list, under cross-check.

The research idea (research/autolab families.ExtHoursFade, extended.py, ext_study.features): short a stock that is
gapping up before the open on extreme out-of-hours volume. Decided at 09:00 New York from

  ext_ratio  (after-hours volume the evening before, bars starting 17:00-19:59, plus pre-market volume today,
             bars starting 04:00-08:59) as a share of the stock's average daily volume over the last 14 sessions
             (the 16:00 hour is left out: it carries the closing-auction prints)
  pm_gap     the last pre-market price before 09:00 against the previous close (raw, unadjusted prices)

for stocks that were in the size tier at the previous close. A signal needs ext_ratio >= `ext` and pm_gap >= `gap`
(and under `gap_max`, where the settings have one); the settings come from the research loop's switch table.

Two steps:
  universe()  after the close: every stock in the two size tiers with its average volume and raw close
              -> shadow/switch_extfade_universe.json
  scan()      in a pre-market pass from 09:15 New York: 15-minute consolidated bars for those stocks from 17:00 the
              evening before to 09:00 -> shadow/switch_extfade.json and one line per day in switch_extfade_log.csv

Timing: the free data plan holds consolidated bars back 15 minutes, so the 08:45-09:00 bar is first available at
09:15. The scan therefore runs in the pass after the picks are fixed (09:01). For now it is RECORDS ONLY and adds
no picks: the list is compared with the research loop's own for the same day (`compare`), and it is switched on
only once the two agree. Known differences from the research rule, none of which can be known at 09:15: the
research rule drops a stock whose open is more than 50% away from the pre-market price or has no open.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

NY = "America/New_York"
NAME = "ext_volume_gap_fade_short"
TIERS = ("small", "main")
AVG_DAYS, AVG_MIN = 14, 10
READY_MIN = 15                  # minutes after 09:00 New York before the last pre-market bar can be fetched
CHUNK = 400                     # symbols per request: few of them trade out of hours, so pages stay small
MAX_AGE_DAYS = 5
NEAR = 0.75                     # watch list: within 25% of both thresholds


def universe(mkt) -> dict:
    """Stocks in a size tier at the panel's last close, with what the 09:00 decision needs from daily data."""
    t = mkt.T - 1
    raw_vol = mkt.df["volume"] * mkt.df["close"] / mkt.df["rclose"]            # volume in today's (unadjusted) shares
    avg = raw_vol.rolling(AVG_DAYS, min_periods=AVG_MIN).mean().iloc[t].to_numpy("float64")
    out = {}
    for tier in TIERS:
        mask = mkt.main[t] if tier == "main" else mkt.small[t]
        for n in np.flatnonzero(mask):
            a, c = float(avg[n]), float(mkt.rc[t, n])
            if np.isfinite(a) and a > 0 and np.isfinite(c) and c > 0:
                out[str(mkt.cols[n])] = {"tier": tier, "avg_vol": round(a, 1), "prev_close": round(c, 4)}
    return {"signal_date": str(mkt.dates[t].date()), "stocks": out}


def save_universe(state: Path, mkt) -> dict:
    u = universe(mkt)
    d = Path(state) / "shadow"
    d.mkdir(parents=True, exist_ok=True)
    (d / "switch_extfade_universe.json").write_text(json.dumps(u, separators=(",", ":")))
    return u


def settings(sw: dict | None) -> dict:
    """tier -> the research loop's settings and on/off for this part."""
    out = {}
    for row in (sw or {}).get("strategies") or []:
        if row.get("strategy") == NAME and isinstance(row.get("settings"), dict):
            out[row.get("tier")] = {"settings": row["settings"], "on": bool(row.get("on")),
                                    "expected_net": row.get("expected_net")}
    return out


def fetch(alp, symbols: list[str], start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """15-minute consolidated bars (raw prices) as rows: symbol, t (UTC), c, v."""
    rows = []
    for i in range(0, len(symbols), CHUNK):
        params = {"symbols": ",".join(symbols[i:i + CHUNK]), "timeframe": "15Min", "start": start.isoformat(),
                  "end": end.isoformat(), "limit": 10000, "feed": "sip", "adjustment": "raw", "sort": "asc"}
        while True:
            js = alp.bars_page(params)
            for sym, bs in (js.get("bars") or {}).items():
                rows += [(sym, b["t"], b["c"], b["v"]) for b in bs]
            if not js.get("next_page_token"):
                break
            params["page_token"] = js["next_page_token"]
    df = pd.DataFrame(rows, columns=["symbol", "t", "c", "v"])
    df["t"] = pd.to_datetime(df["t"], utc=True)
    return df


def features(bars: pd.DataFrame, stocks: dict, prev_day: str, day: str) -> pd.DataFrame:
    """Per stock: ah_late (17:00-19:59 the evening before), pm_vol and pm_px (04:00-08:59 today), ext_ratio, pm_gap."""
    if not len(bars):
        return pd.DataFrame(columns=["symbol", "tier", "ah_late", "pm_vol", "pm_px", "prev_close", "avg_vol", "ext_ratio", "pm_gap"])
    ny = bars["t"].dt.tz_convert(NY)
    b = bars.assign(d=ny.dt.strftime("%Y-%m-%d"), h=ny.dt.hour).sort_values(["symbol", "t"])
    ah = b[(b["d"] == prev_day) & (b["h"] >= 17) & (b["h"] <= 19)].groupby("symbol")["v"].sum()
    pm = b[(b["d"] == day) & (b["h"] >= 4) & (b["h"] <= 8)].groupby("symbol").agg(pm_vol=("v", "sum"), pm_px=("c", "last"))
    rows = []
    for sym in sorted(set(ah.index) | set(pm.index)):
        s = stocks.get(sym)
        if not s:
            continue
        a = float(ah.get(sym, 0.0))
        pv = float(pm["pm_vol"].get(sym, 0.0)) if sym in pm.index else 0.0
        px = float(pm["pm_px"][sym]) if sym in pm.index else None
        rows.append({"symbol": sym, "tier": s["tier"], "ah_late": a, "pm_vol": pv, "pm_px": px, "prev_close": s["prev_close"],
                     "avg_vol": s["avg_vol"], "ext_ratio": round((a + pv) / s["avg_vol"], 4),
                     "pm_gap": None if px is None else round(px / s["prev_close"] - 1, 4)})
    return pd.DataFrame(rows)


def passes(r: dict, p: dict, loosen: float = 1.0) -> bool:
    """The research rule for a fade short: enough out-of-hours volume and a big enough gap UP."""
    if r.get("pm_gap") is None or r.get("ext_ratio") is None:
        return False
    if r["ext_ratio"] < p["ext"] * loosen or r["pm_gap"] < p["gap"] * loosen:
        return False
    return not (p.get("gap_max") and r["pm_gap"] >= p["gap_max"])


def ready(now: pd.Timestamp) -> bool:
    n = now.tz_convert(NY)
    return n.hour == 9 and READY_MIN <= n.minute < 30


def scan(state: Path, now: pd.Timestamp, alp, sw: dict | None, excluded=(), force: bool = False) -> dict | None:
    """The day's list, once, in a pre-market pass from 09:15 New York. Returns None when there is nothing to do."""
    state = Path(state)
    out_f = state / "shadow" / "switch_extfade.json"
    today = str(now.tz_convert(NY).date())
    if not force and not ready(now):
        return None
    try:
        u = json.loads((state / "shadow" / "switch_extfade_universe.json").read_text())
    except (OSError, ValueError):
        return None
    prev_day = u.get("signal_date")
    if not prev_day or not prev_day < today <= str((pd.Timestamp(prev_day) + pd.Timedelta(days=MAX_AGE_DAYS)).date()):
        return None
    try:
        if json.loads(out_f.read_text()).get("for_session") == today:
            return None                                         # already made today
    except (OSError, ValueError):
        pass
    cfg = settings(sw)
    stocks = {s: v for s, v in u["stocks"].items() if s not in set(excluded)}
    start = pd.Timestamp(f"{prev_day} 17:00", tz=NY).tz_convert("UTC")
    end = pd.Timestamp(f"{today} 08:59:59", tz=NY).tz_convert("UTC")
    F = features(fetch(alp, sorted(stocks), start, end), stocks, prev_day, today)
    sig, near = [], []
    for r in F.to_dict("records"):
        r = {k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in r.items()}
        p = (cfg.get(r["tier"]) or {}).get("settings")
        if not p:
            continue
        row = {**r, "on": cfg[r["tier"]]["on"], "suspect": bool(r["pm_gap"] is not None and r["pm_gap"] > 3.0)}
        if passes(r, p):
            sig.append(row)
        elif passes(r, p, NEAR):
            near.append(row)
    key = lambda r: (-(r["ext_ratio"] or 0), r["symbol"])  # noqa: E731
    out = {"for_session": today, "signal_date": prev_day, "made": now.isoformat(), "status": "cross-check: adds no picks yet",
           "settings": {t: v["settings"] for t, v in cfg.items()}, "on": {t: v["on"] for t, v in cfg.items()},
           "universe": len(stocks), "active_out_of_hours": int(len(F)), "signals": sorted(sig, key=key),
           "near": sorted(near, key=key)[:25],
           # every universe stock 10%+ up before 09:00, for the nightly check against the crawler's whole-market list
           "gappers": sorted(({"symbol": r["symbol"], "tier": r["tier"], "pm_gap": r["pm_gap"], "pm_px": r["pm_px"]}
                              for r in F.to_dict("records") if r.get("pm_gap") is not None
                              and np.isfinite(r["pm_gap"]) and r["pm_gap"] >= GAPPER), key=lambda r: (-r["pm_gap"], r["symbol"]))}
    out_f.write_text(json.dumps(out, indent=1, default=str))
    log = state / "shadow" / "switch_extfade_log.csv"
    line = pd.DataFrame([{"date": today, "at": now.tz_convert(NY).strftime("%H:%M"), "universe": len(stocks),
                          "active": int(len(F)), **{f"{t}_signals": " ".join(r["symbol"] for r in out["signals"] if r["tier"] == t)
                                                    for t in TIERS}}])
    line.to_csv(log, mode="a", index=False, header=not log.exists() or log.stat().st_size == 0)
    return out


def compare(state: Path, sw: dict | None) -> dict | None:
    """Nightly: the bot's logged list against the research loop's for the same entry day, whenever that arrives
    (`ext_signals` in autolab/switch_today.json: {"entry_date": ..., "small": [...], "main": [...]}). Appends to
    shadow/switch_extfade_check.csv and returns the comparison; None while there is nothing to compare."""
    state = Path(state)
    theirs = (sw or {}).get("ext_signals")
    if not isinstance(theirs, dict) or not theirs.get("entry_date"):
        return None
    # the research list for a day arrives a night or more after the bot's, so the bot's side comes from its daily log
    try:
        log = pd.read_csv(state / "shadow" / "switch_extfade_log.csv", dtype=str).fillna("")
    except (OSError, ValueError):
        return None
    row = log[log["date"] == str(theirs["entry_date"])]
    if row.empty:
        return None
    row = row.iloc[-1]
    mine = {"for_session": row["date"],
            "signals": [{"symbol": x, "tier": t} for t in TIERS for x in str(row.get(f"{t}_signals", "")).split()]}
    f = state / "shadow" / "switch_extfade_check.csv"
    done = set(pd.read_csv(f, dtype=str)["date"]) if f.exists() and f.stat().st_size else set()
    rows, res = [], {"date": mine["for_session"], "tiers": {}}
    for t in TIERS:
        if not isinstance(theirs.get(t), list):
            continue
        a, b = {r["symbol"] for r in mine["signals"] if r["tier"] == t}, {str(x) for x in theirs[t]}
        res["tiers"][t] = {"bot": sorted(a), "research": sorted(b), "same": a == b}
        rows.append({"date": mine["for_session"], "tier": t, "bot": " ".join(sorted(a)), "research": " ".join(sorted(b)),
                     "both": len(a & b), "bot_only": " ".join(sorted(a - b)), "research_only": " ".join(sorted(b - a)),
                     "same": a == b})
    if rows and mine["for_session"] not in done:
        pd.DataFrame(rows).to_csv(f, mode="a", index=False, header=not f.exists() or f.stat().st_size == 0)
    return res if rows else None


GAPPER = 0.10                   # the crawler's whole-market list starts at 10% up at 09:00
CRAWLER_FILE = "switch_extfade_crawler.csv"


def crawler_check(state: Path, crawler, tol: float = 0.02) -> dict | None:
    """After the close: the bot's 09:00 gappers (stocks 10%+ up in its own scan, `gappers` in switch_extfade.json)
    against the crawler's whole-market 09:00 list (/api/bot/premarket) for the same day, limited to the stocks the
    scan covered. Both read the last trade before 09:00 against the previous close, so they should agree; a stock
    within `tol` of the 10% line on either side is counted as a borderline, not a miss. Appends one row a day to
    shadow/switch_extfade_crawler.csv. Records only; None when there is nothing to compare yet."""
    state = Path(state)
    try:
        mine = json.loads((state / "shadow" / "switch_extfade.json").read_text())
        u = json.loads((state / "shadow" / "switch_extfade_universe.json").read_text())
    except (OSError, ValueError):
        return None
    day = mine.get("for_session")
    if not day or not isinstance(mine.get("gappers"), list) or u.get("signal_date") != mine.get("signal_date"):
        return None                                             # an old scan, or the universe was already moved on
    f = state / "shadow" / CRAWLER_FILE
    if f.exists() and f.stat().st_size and day in set(pd.read_csv(f, dtype=str)["date"]):
        return None
    if crawler is None or not getattr(crawler, "configured", False):
        return None
    body = crawler.get("/api/bot/premarket", date=day)
    if not isinstance(body, dict) or body.get("complete") is not True or not isinstance(body.get("gaps"), list):
        return None                                             # not finished (or not recorded): try again tomorrow night
    covered = set(u.get("stocks") or {})
    ours = {r["symbol"]: float(r["pm_gap"]) for r in mine["gappers"]}
    theirs = {}
    for r in body["gaps"]:
        sym = str(r.get("symbol") or "").upper()
        try:
            g = float(r.get("gap"))
        except (TypeError, ValueError):
            continue
        if sym in covered and np.isfinite(g):
            theirs[sym] = g
    a, b = set(ours), {x for x, g in theirs.items() if g >= GAPPER}
    near_line = lambda x, g: abs(g - GAPPER) <= tol  # noqa: E731
    bot_only = sorted(x for x in a - b if not near_line(x, ours[x]))
    crawler_only = sorted(x for x in b - a if not near_line(x, theirs[x]))
    both = sorted(a & b)
    diffs = [abs(ours[x] - theirs[x]) for x in both]
    row = {"date": day, "covered": len(covered), "bot": len(a), "crawler": len(b), "both": len(both),
           "bot_only": " ".join(bot_only), "crawler_only": " ".join(crawler_only),
           "borderline": len((a ^ b)) - len(bot_only) - len(crawler_only),
           "median_gap_diff_pct": round(100 * float(np.median(diffs)), 2) if diffs else None,
           "same": not bot_only and not crawler_only}
    pd.DataFrame([row]).to_csv(f, mode="a", index=False, header=not f.exists() or f.stat().st_size == 0)
    return row


def agreement(state: Path) -> dict | None:
    """How the cross-check stands: days compared and days on which every tier matched."""
    f = Path(state) / "shadow" / "switch_extfade_check.csv"
    if not f.exists() or not f.stat().st_size:
        return None
    df = pd.read_csv(f, dtype=str)
    by_day = df.assign(ok=df["same"].str.lower() == "true").groupby("date")["ok"].all()
    return {"days": int(len(by_day)), "days_same": int(by_day.sum()), "last": str(by_day.index.max())}
