"""After-hours and pre-market activity for every liquid US stock (James's idea, 5 Dec 2026).

For each trading day t and stock, from Alpaca 1-hour SIP bars (raw prices, not split-adjusted):
  ah_vol   volume in the previous evening's after-hours (bars starting 16:00-19:00 New York on day t-1)
  pm_vol   pre-market volume on day t (bars starting 04:00-08:00, i.e. up to 09:00 New York = 2 PM UK)
  pm_px    last pre-market price before 09:00 (close of the last bar that started before 09:00)
  pm_hi / pm_lo   pre-market high and low up to 09:00
Everything is known by 09:00 New York, before the open. The 09:00-09:30 half hour is NOT used (the hourly bar
that starts at 09:00 includes regular-session trades).

Download: one multi-symbol request set per day for the pre-open window, 2020 onward (~15k requests, ~1.5 h). Only at weekends or outside US hours.
"""
from __future__ import annotations

import datetime as _dt
import time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from data import CACHE, SHARED, _headers

NY = ZoneInfo("America/New_York")
START = "2020-01-02"   # first day of the original download; extend_back() fills 2017-2019
FIELDS = ("ah_vol", "pm_vol", "pm_px", "pm_hi", "pm_lo", "ah16")


_LOCK = __import__("threading").Lock()
_LAST = [0.0]


def _get(p):
    """One request, paced to ~3/s across threads (free plan: 200/min, shared key)."""
    for _ in range(10):
        with _LOCK:
            wait = _LAST[0] + 0.31 - time.time()
            if wait > 0:
                time.sleep(wait)
            _LAST[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=_headers(), timeout=90)
            if r.status_code == 429:
                time.sleep(5); continue
            if r.status_code == 400:
                return None
            return r.json()
        except Exception:
            time.sleep(3)
    return {}


def _fetch_window(chunk, start, end):
    """Hourly bars for many symbols over one short window (previous evening to 09:00 New York).
    The API pages by bar count, so asking per day for the pre-open window only is ~10x fewer
    requests than full-history-per-symbol (which returns ~256 bars a page)."""
    got = {}
    tok = None
    while True:
        p = {"symbols": ",".join(chunk), "timeframe": "1Hour", "start": start, "end": end,
             "adjustment": "raw", "feed": "sip", "limit": 10000}
        if tok:
            p["page_token"] = tok
        d = _get(p)
        if d is None:                      # a bad symbol in the batch: split it
            if len(chunk) == 1:
                return got
            h = len(chunk) // 2
            got.update(_fetch_window(chunk[:h], start, end)); got.update(_fetch_window(chunk[h:], start, end))
            return got
        for s, bars in (d.get("bars") or {}).items():
            got.setdefault(s, []).extend((b["t"], b["h"], b["l"], b["c"], b["v"]) for b in bars)
        tok = d.get("next_page_token")
        if not tok:
            return got


def _day(t, syms, dates):
    """(symbol -> (ah_vol, pm_vol, pm_px, pm_hi, pm_lo)) for trading day index t."""
    prev, day = dates[t - 1], dates[t]
    start = (prev + pd.Timedelta(hours=16)).tz_localize(NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    end = (day + pd.Timedelta(hours=8, minutes=59)).tz_localize(NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}
    for i in range(0, len(syms), 1000):
        for s, bars in _fetch_window(syms[i:i + 1000], start, end).items():
            ah = pv = a16 = 0.0; px = np.nan; hi = -np.inf; lo = np.inf; seen_pm = False
            for ts, h, l, c, v in sorted(bars):
                ny = _dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(NY)
                d0 = pd.Timestamp(ny.date())
                if d0 == prev and 16 <= ny.hour <= 19:
                    ah += v
                    if ny.hour == 16:
                        a16 += v
                elif d0 == day and 4 <= ny.hour <= 8:
                    pv += v; px = c; hi = max(hi, h); lo = min(lo, l); seen_pm = True
            out[s] = (ah, pv, px, hi if seen_pm else np.nan, lo if seen_pm else np.nan, a16)
    return t, out


def _aggregate(dates, s_days, hours, a, dmap):
    """Per trading day: (ah_vol from previous evening, pm_vol, pm_px, pm_hi, pm_lo)."""
    T = len(dates)
    res = np.full((T, 5), np.nan, dtype="float32")
    idx = np.array([dmap.get(d, -1) for d in s_days])
    pm = (hours >= 4) & (hours <= 8) & (idx >= 0)
    ah = (hours >= 16) & (hours <= 19) & (idx >= 0)
    if pm.any():
        df = pd.DataFrame({"i": idx[pm], "h": hours[pm], "hi": a[pm, 1], "lo": a[pm, 2], "c": a[pm, 3], "v": a[pm, 4]})
        g = df.sort_values(["i", "h"]).groupby("i")
        res[g.size().index, 1] = g["v"].sum().values
        res[g.size().index, 2] = g["c"].last().values
        res[g.size().index, 3] = g["hi"].max().values
        res[g.size().index, 4] = g["lo"].min().values
    if ah.any():
        df = pd.DataFrame({"i": idx[ah] + 1, "v": a[ah, 4]})     # evening of day t-1 belongs to day t
        df = df[df["i"] < T]
        g = df.groupby("i")["v"].sum()
        res[g.index, 0] = g.values
    return res


def _us_hours_now() -> bool:
    now = pd.Timestamp.now(NY)
    return now.weekday() < 5 and 9 <= now.hour < 17


def _top_up(mkt, z, path):
    """Add trading days that arrived after the cache was built (about 25 requests a day), so the forward log
    can score extended-hours ideas on new data. Skipped during US market hours (shared Alpaca key)."""
    old_dates = pd.to_datetime(z["dates"])
    have = np.isfinite(z["pm_vol"]).any(1)
    last = old_dates[have].max()
    today = pd.Timestamp.now("UTC").tz_localize(None).normalize()
    new_t = [t for t in range(1, mkt.T) if last < mkt.dates[t] < today]
    if not new_t or _us_hours_now():
        return z
    syms = list(z["symbols"]); pos = {s: j for j, s in enumerate(syms)}
    act = mkt.main | mkt.small
    out = {k: np.full((mkt.T, len(syms)), np.nan, dtype="float32") for k in FIELDS}
    ri = mkt.dates.get_indexer(old_dates); ok = ri >= 0
    for k in FIELDS:
        out[k][ri[ok]] = z[k][ok]
    for t in new_t:
        _, got = _day(t, [s for s in mkt.cols[act[t] | act[t - 1]] if s in pos], mkt.dates)
        for s, vals in got.items():
            for f, k in enumerate(FIELDS):
                out[k][t, pos[s]] = vals[f]
    z = dict(dates=mkt.dates.values.astype("datetime64[D]"), symbols=np.array(syms), **out)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **z)
    try:
        np.savez_compressed(SHARED / "extended_hours.npz", **z)
    except OSError:
        pass
    print(f"extended hours: added {len(new_t)} new day(s)", flush=True)
    return z


def build(mkt, max_age_days: float = 1e9) -> dict:
    path = CACHE / "extended_hours.npz"
    for src in (path, SHARED / "extended_hours.npz"):
        if src.exists() and time.time() - src.stat().st_mtime < max_age_days * 86400:
            z = dict(np.load(src, allow_pickle=False))
            z = _top_up(mkt, z, path)
            cols = list(z["symbols"]); dates = pd.to_datetime(z["dates"])
            out = {}
            for k in FIELDS:
                full = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
                ci = np.array([list(mkt.cols).index(c) if c in set(mkt.cols) else -1 for c in cols])
                ri = mkt.dates.get_indexer(dates)
                ok_r = ri >= 0; ok_c = ci >= 0
                full[np.ix_(ri[ok_r], ci[ok_c])] = z[k][np.ix_(ok_r, ok_c)]
                out[k] = full
            return out
    a = max(mkt.idx(START), 1)
    act = mkt.main | mkt.small
    uni = np.nonzero(act[a:].any(0))[0]
    syms = list(mkt.cols[uni])
    pos = {s: j for j, s in enumerate(syms)}
    dates = mkt.dates
    res = {k: np.full((mkt.T, len(syms)), np.nan, dtype="float32") for k in FIELDS}
    today = pd.Timestamp.now("UTC").tz_localize(None).normalize()
    days = [t for t in range(a, mkt.T) if dates[t] < today]
    print(f"extended hours: {len(syms)} symbols, {len(days)} days", flush=True)
    part = CACHE / "extended_hours_partial.npz"
    done = np.zeros(mkt.T, bool)
    if part.exists():
        z = np.load(part, allow_pickle=False)
        if list(z["symbols"]) == syms and len(z["done"]) == mkt.T:
            done = z["done"].copy()
            for k in FIELDS:
                if k in z:
                    res[k] = z[k].copy()
    days = [t for t in days if not done[t]]
    print(f"  {len(days)} days still to fetch", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        jobs = ex.map(lambda t: _day(t, list(mkt.cols[act[t] | act[t - 1]]), dates), days)
        for j, (t, out) in enumerate(jobs):
            for s, vals in out.items():
                if s in pos:
                    for f, k in enumerate(FIELDS):
                        res[k][t, pos[s]] = vals[f]
            done[t] = True
            if j % 50 == 0:
                print(f"  {j}/{len(days)} days, {time.time() - t0:.0f}s", flush=True)
                np.savez(part, done=done, symbols=np.array(syms), **res)
    arrays = dict(dates=dates.values.astype("datetime64[D]"), symbols=np.array(syms), **res)
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    try:
        np.savez_compressed(SHARED / "extended_hours.npz", **arrays)
    except OSError as e:
        print("shared copy skipped:", e)
    return build(mkt, 1e9)


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
    from data import build_panel, funds
    from engine import Market
    m = Market(build_panel(7), funds())
    e = build(m, 0)
    print({k: int(np.isfinite(v).sum()) for k, v in e.items()})


def extend_back(mkt, start: str = "2017-01-03"):
    """Fill earlier trading days (before the cache's first day) into the existing cache, resumable."""
    path = CACHE / "extended_hours.npz"
    z = dict(np.load(path, allow_pickle=False))
    syms = list(z["symbols"]); pos = {s: j for j, s in enumerate(syms)}
    act = mkt.main | mkt.small
    extra = [s for s in mkt.cols[np.nonzero(act[mkt.idx(start):mkt.idx(START)].any(0))[0]] if s not in pos]
    syms += extra; pos = {s: j for j, s in enumerate(syms)}
    old_dates = pd.to_datetime(z["dates"]); ri = mkt.dates.get_indexer(old_dates); ok = ri >= 0
    res = {k: np.full((mkt.T, len(syms)), np.nan, dtype="float32") for k in FIELDS}
    for k in FIELDS:
        res[k][ri[ok], :len(z["symbols"])] = z[k][ok]
    part = CACHE / "extended_back_partial.npz"
    done = np.zeros(mkt.T, bool)
    if part.exists():
        p = np.load(part, allow_pickle=False)
        if list(p["symbols"]) == syms:
            done = p["done"].copy()
            for k in FIELDS:
                m = done[:, None] & np.ones((1, len(syms)), bool)
                res[k][m] = p[k][m]
    days = [t for t in range(max(mkt.idx(start), 1), mkt.idx(START)) if not done[t]]
    print(f"extend back: {len(days)} days, {len(syms)} symbols ({len(extra)} new)", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(3) as ex:
        jobs = ex.map(lambda t: _day(t, [s for s in mkt.cols[act[t] | act[t - 1]] if s in pos], mkt.dates), days)
        for j, (t, out) in enumerate(jobs):
            for s, vals in out.items():
                for f, k in enumerate(FIELDS):
                    res[k][t, pos[s]] = vals[f]
            done[t] = True
            if j % 50 == 0:
                print(f"  {j}/{len(days)} days, {time.time() - t0:.0f}s", flush=True)
                np.savez(part, done=done, symbols=np.array(syms), **res)
    arrays = dict(dates=mkt.dates.values.astype("datetime64[D]"), symbols=np.array(syms), **res)
    np.savez_compressed(path, **arrays)
    try:
        np.savez_compressed(SHARED / "extended_hours.npz", **arrays)
    except OSError as e:
        print("shared copy skipped:", e)
    part.unlink(missing_ok=True)
    print("extend back: done", flush=True)
