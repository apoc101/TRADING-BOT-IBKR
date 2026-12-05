"""Intraday test bed: 5-minute bars for each day's biggest opening gappers, and an opening-range simulator.

Built for "Stocks in Play" (Zarattini, Barbon & Aziz; James's link, backlog B008): trade the 5-minute opening
range breakout only on the day's stocks with the heaviest first-5-minute volume.

How it avoids look-ahead and keeps the download small:
  - candidates are picked at the open from data known then: each day the 60 liquid stocks with the largest
    opening gap (|open / previous close - 1|), price $5+, 1m+ shares/day, ATR $0.50+ (the paper's filters)
  - their regular-session 5-minute bars come in ONE Alpaca request per day (about 2,500 requests in all)
  - "relative volume" = first-bar volume / average daily volume of the 14 days before (a stand-in for the
    paper's first-5-minute relative volume, which needs every stock's first bar every day)
Limits: the paper ranks the whole market; this ranks gappers only. Stocks in play without a gap are missed.
"""
from __future__ import annotations

import datetime as dt
import os
import time
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

from data import CACHE, SHARED, _headers
from engine import DATA_START, Market, fees_pct

NY = ZoneInfo("America/New_York")
TOP_GAPPERS = 60
BARS = 78
SLIP_OPEN = 0.0005     # extra spread/slippage per side in the first minutes of the session


def _atr_raw(mkt: Market) -> np.ndarray:
    def f():
        df = mkt.df
        pc = df["close"].shift(1)
        tr = np.maximum(np.maximum(df["high"] - df["low"], (df["high"] - pc).abs()), (df["low"] - pc).abs())
        atr = tr.rolling(14, min_periods=10).mean().shift(1)          # known before today's open
        ratio = (df["rclose"] / df["close"]).shift(1)                 # adjusted -> real dollars
        return (atr * ratio).to_numpy("float64")
    from families import _memo
    return _memo(mkt, "atr_raw", f)


def _avg_raw_volume(mkt: Market) -> np.ndarray:
    def f():
        df = mkt.df
        raw_vol = df["volume"] * df["close"] / df["rclose"]
        return raw_vol.rolling(14, min_periods=10).mean().shift(1).to_numpy("float64")
    from families import _memo
    return _memo(mkt, "avgvol_raw", f)


def candidates(mkt: Market) -> pd.DataFrame:
    """Each day's top gappers among eligible stocks, using only what is known at 9:30 New York."""
    pc = mkt.df["close"].shift(1).to_numpy("float64")
    gap = mkt.o / pc - 1
    rc_prev = mkt.df["rclose"].shift(1).to_numpy("float64")
    elig = ((mkt.main | mkt.small) & (np.nan_to_num(rc_prev) >= 5) & (np.nan_to_num(_avg_raw_volume(mkt)) >= 1e6)
            & (np.nan_to_num(_atr_raw(mkt)) >= 0.5) & np.isfinite(gap))
    elig = np.vstack([elig[:1] & False, elig[:-1]]) | elig      # tier masks are end-of-day; use yesterday's or today's
    elig &= (np.nan_to_num(rc_prev) >= 5) & np.isfinite(gap)
    rows = []
    a = mkt.idx(DATA_START)
    for t in range(a, mkt.T):
        cols = np.nonzero(elig[t])[0]
        if len(cols) == 0:
            continue
        g = np.abs(gap[t, cols])
        pick = cols[np.argsort(-g)[:TOP_GAPPERS]]
        rows += [(t, n) for n in pick]
    return pd.DataFrame(rows, columns=["ti", "ni"])


def _session(day: pd.Timestamp):
    o = dt.datetime(day.year, day.month, day.day, 9, 30, tzinfo=NY)
    return o.astimezone(dt.timezone.utc), (o + dt.timedelta(hours=6, minutes=30)).astimezone(dt.timezone.utc)


def _fetch_day(args):
    day, syms = args
    start, end = _session(day)
    out = {}
    tok = None
    while True:
        p = {"symbols": ",".join(syms), "timeframe": "5Min", "start": start.isoformat().replace("+00:00", "Z"),
             "end": end.isoformat().replace("+00:00", "Z"), "adjustment": "raw", "feed": "sip", "limit": 10000}
        if tok:
            p["page_token"] = tok
        d = {}
        for _ in range(8):
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=_headers(), timeout=60)
                if r.status_code == 429:
                    time.sleep(5); continue
                d = r.json(); break
            except Exception:
                time.sleep(3)
        for s, bars in (d.get("bars") or {}).items():
            arr = out.setdefault(s, np.full((BARS, 5), np.nan, dtype="float32"))
            for b in bars:
                ts = pd.Timestamp(b["t"]).tz_convert(NY)
                k = (ts.hour * 60 + ts.minute - 570) // 5
                if 0 <= k < BARS:
                    arr[k] = (b["o"], b["h"], b["l"], b["c"], b["v"])
        tok = d.get("next_page_token")
        if not tok:
            return day, out


def load_bars(mkt: Market, cands: pd.DataFrame, max_age_days: float = 30) -> np.ndarray:
    """5-minute bars [K, 78, (o,h,l,c,v)] aligned with `cands`. Cached; only missing days are downloaded."""
    path = CACHE / "gappers_5min.npz"
    have = {}
    for src in (path, SHARED / "gappers_5min.npz"):
        if src.exists():
            z = np.load(src, allow_pickle=False)
            have = {(str(d), str(s)): b for d, s, b in zip(z["day"], z["sym"], z["bars"])}
            break
    days = mkt.dates[cands["ti"].to_numpy()]
    syms = mkt.cols[cands["ni"].to_numpy()]
    keys = [(str(d.date()), str(s)) for d, s in zip(days, syms)]
    todo = {}
    for (d, s) in keys:
        if (d, s) not in have:
            todo.setdefault(d, []).append(s)
    if todo:
        print(f"intraday: downloading {len(todo)} days of 5-minute bars", flush=True)
        jobs = [(pd.Timestamp(d), ss) for d, ss in sorted(todo.items())]
        with ThreadPoolExecutor(4) as ex:
            for j, (day, got) in enumerate(ex.map(_fetch_day, jobs)):
                for s in todo[str(day.date())]:
                    have[(str(day.date()), s)] = got.get(s, np.full((BARS, 5), np.nan, dtype="float32"))
                if j % 250 == 0:
                    print(f"  {j}/{len(jobs)} days", flush=True)
        ks = list(have)
        arrays = dict(day=np.array([k[0] for k in ks]), sym=np.array([k[1] for k in ks]),
                      bars=np.stack([have[k] for k in ks]))
        CACHE.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(path, **arrays)
        try:
            np.savez_compressed(SHARED / "gappers_5min.npz", **arrays)
        except OSError as e:
            print("shared intraday copy skipped:", e)
    return np.stack([have[k] for k in keys])


def orb(mkt: Market, cands: pd.DataFrame, bars: np.ndarray, stop_atr: float, slip: np.ndarray) -> pd.DataFrame:
    """5-minute opening range breakout on every candidate. One row per candidate that triggered."""
    o0, h0, l0, c0, v0 = (bars[:, 0, i] for i in range(5))
    ti, ni = cands["ti"].to_numpy(), cands["ni"].to_numpy()
    atr = _atr_raw(mkt)[ti, ni]
    rv = v0 / _avg_raw_volume(mkt)[ti, ni]
    side = np.where(c0 > o0, 1, np.where(c0 < o0, -1, 0))
    H, L, O, C = bars[:, 1:, 1], bars[:, 1:, 2], bars[:, 1:, 0], bars[:, 1:, 3]
    out = []
    for i in range(len(cands)):
        s = side[i]
        if s == 0 or not np.isfinite(atr[i]) or not np.isfinite(h0[i]):
            continue
        lvl = h0[i] if s > 0 else l0[i]
        trig = (H[i] >= lvl) if s > 0 else (L[i] <= lvl)
        trig &= np.isfinite(H[i])
        if not trig.any():
            continue
        k = int(trig.argmax())
        entry = max(lvl, O[i, k]) if s > 0 else min(lvl, O[i, k])
        stop = entry - s * stop_atr * atr[i]
        exit_px = None
        for j in range(k, H.shape[1]):
            if not np.isfinite(L[i, j]):
                continue
            hit = (L[i, j] <= stop) if s > 0 else (H[i, j] >= stop)
            if hit:
                gap_through = (O[i, j] <= stop) if s > 0 else (O[i, j] >= stop)
                exit_px = O[i, j] if (gap_through and j > k) else stop
                break
        if exit_px is None:
            last = C[i][np.isfinite(C[i])]
            exit_px = last[-1] if len(last) else entry
        gross = s * (exit_px / entry - 1)
        cost = fees_pct(np.array([entry]))[0] + 2 * (slip[i] + SLIP_OPEN)
        out.append((ti[i], ni[i], s, rv[i], gross, gross - cost))
    df = pd.DataFrame(out, columns=["ti", "ni", "side", "rv", "gross", "net"])
    df["entry_date"] = mkt.dates[df["ti"].to_numpy()]
    df["sym"] = mkt.cols[df["ni"].to_numpy()]
    df["days"] = 0.5      # intraday: flat by the close; the account sim frees the slot the next day
    return df
