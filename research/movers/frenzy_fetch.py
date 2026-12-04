"""EVRL-style test, step 1: candidates and extended-hours 15-minute bars.

Candidate day d: a low-share-count stock (SEC shares outstanding <= 20m, filed
within the last ~400 days) whose raw volume over d-1 and d together is at least
0.25x its shares outstanding. That is a superset of every day on which the frenzy
trigger (extended-hours volume >= k x shares, k >= 0.25) can fire, so the test
counts every candidate, not only the winners.

Bars: Alpaca SIP 15-min, raw prices, from 16:00 ET on d-1 (after-hours) to 20:00
ET on d. Cached per day in ~/.cache/movers/frenzy_bars/.
Usage: python -I research/movers/frenzy_fetch.py
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autolab import data as ad  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
BARS = OUT / "frenzy_bars"
K_MIN, MAX_SHARES = 0.25, 20e6
LAST_DAY = pd.Timestamp("2025-11-28")      # holdout from 2025-12-01 stays locked
MIN_GAP = 1.0 / 2.6


def shares_matrix(dates, cols):
    sh = pd.read_csv(OUT / "sec" / "shares.csv.gz", usecols=["ticker", "filed", "shares"])
    sh["filed"] = pd.to_datetime(sh.filed, errors="coerce")
    sh = sh.dropna().sort_values("filed")
    S = np.full((len(dates), len(cols)), np.nan)
    ci = {c: i for i, c in enumerate(cols)}
    for t, g in sh.groupby("ticker"):
        j = ci.get(t)
        if j is None:
            continue
        idx = dates.searchsorted(g.filed.values)
        for a, (i, v) in enumerate(zip(idx, g.shares.values)):
            S[i:i + 400, j] = v        # stale after ~400 trading days
    return S


def candidates():
    p = ad.load_shared(30)
    dates, cols = p["close"].index, np.array(p["close"].columns)
    C, RC, V = (p[k].to_numpy("float64") for k in ("close", "rclose", "volume"))
    rawv = V * C / RC
    S = shares_matrix(dates, list(cols))
    two = np.vstack([np.zeros((1, len(cols))), rawv[:-1]]) + rawv
    bad = np.isin(cols, list(ad.funds()) + ["TJX"])
    m = (S <= MAX_SHARES) & (S > 1e5) & (two >= K_MIN * S) & (RC >= 0.3) & ~bad[None, :]
    m[:260] = False
    m[dates > LAST_DAY] = False
    ti, ni = np.nonzero(m)
    return pd.DataFrame({"date": dates[ti], "prev": dates[ti - 1], "sym": cols[ni], "ti": ti, "ni": ni,
                         "shares": S[ti, ni]})


_last = [0.0]


def get(params):
    h = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    for i in range(8):
        w = MIN_GAP - (time.time() - _last[0])
        if w > 0:
            time.sleep(w)
        _last[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=params, headers=h, timeout=60)
            if r.status_code == 429:
                time.sleep(10); continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            print("  retry", e, flush=True)
            time.sleep(2 ** i)
    raise RuntimeError("bars API gave up")


def et(day, hhmm):
    return pd.Timestamp(f"{pd.Timestamp(day).date()} {hhmm}", tz="America/New_York").tz_convert("UTC")


def fetch(day, prev, syms):
    path = BARS / f"{pd.Timestamp(day).date()}.parquet"
    if path.exists():
        return
    rows = []
    for i in range(0, len(syms), 100):
        tok = None
        while True:
            q = {"symbols": ",".join(syms[i:i + 100]), "timeframe": "15Min", "feed": "sip",
                 "adjustment": "raw", "limit": 10000,
                 "start": et(prev, "16:00").isoformat(), "end": et(day, "20:00").isoformat()}
            if tok:
                q["page_token"] = tok
            d = get(q)
            for s, bars in (d.get("bars") or {}).items():
                rows += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
            tok = d.get("next_page_token")
            if not tok:
                break
    df = pd.DataFrame(rows, columns=["sym", "t", "o", "h", "l", "c", "v"])
    df.to_parquet(path)


def main():
    BARS.mkdir(parents=True, exist_ok=True)
    cand = candidates()
    cand.to_parquet(OUT / "frenzy_candidates.parquet")
    print("candidates", len(cand), "days", cand.date.nunique(), flush=True)
    for j, (day, g) in enumerate(cand.groupby("date")):
        fetch(day, g.prev.iloc[0], sorted(g.sym.unique()))
        if j % 100 == 0:
            print(j, day.date(), len(g), flush=True)
    print("done")


if __name__ == "__main__":
    main()
