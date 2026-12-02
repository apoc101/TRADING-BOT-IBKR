"""30-minute Alpaca bars (regular session, unadjusted) for the 250 highest-beta, most volatile small and
mid caps, 2019 to Nov 2026.

Alpaca's free plan returns about a month of intraday bars per request whatever the bar size, so the full
1,117-stock list over 11 years would take about nine hours. This takes the 250 names with the highest
combined rank of one-year beta to SPY and 60-day volatility (medians over 2019-2025, among stocks that
normally pass the $5 and $10m-a-day screen). Choosing them on full-period beta is a mild hindsight choice
of universe; the test itself ranks beta point in time. One file per stock under
data/cache/statarb/smid30/, so a stopped run resumes.
"""
import importlib.util
import pickle
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from common import CACHE, ETFS, ROOT

spec = importlib.util.spec_from_file_location("dl", ROOT / "research" / "alpaca" / "1_download.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)
OUTD = CACHE / "smid30"
START = "2019-01-01"


def pick(daily) -> list[str]:
    c, v = daily["c"], daily["v"]
    st = [s for s in c.columns if s not in ETFS]
    r = c.pct_change(fill_method=None).loc[START:"2025-11-21"]
    spy = r["SPY"]
    beta = (r[st].rolling(252, min_periods=120).cov(spy).div(spy.rolling(252, min_periods=120).var(), axis=0)).median()
    vol = r[st].rolling(60).std().median()
    dv = (c[st] * v[st]).loc[START:"2025-11-21"].rolling(20).median()
    ok = ((dv > 10e6) & (c[st].loc[START:"2025-11-21"] > 5)).mean() > 0.5
    score = (beta.rank(pct=True) + vol.rank(pct=True))[ok]
    return list(score.sort_values(ascending=False).index[:250])


def fetch(sym: str, days, dmap) -> None:
    f = OUTD / f"{sym}.npz"
    if f.exists():
        return
    params = dict(symbols=sym, timeframe="30Min", start=START, end="2026-11-30", limit=10000,
                  adjustment="raw", feed="sip", sort="asc")
    C = np.full((len(days), 13), np.nan, dtype=np.float32)
    V = np.zeros((len(days), 13), dtype=np.float32)
    O = np.full(len(days), np.nan, dtype=np.float32)
    while True:
        js = dl.get(params)
        bs = (js.get("bars") or {}).get(sym, [])
        if bs:
            t = pd.to_datetime([b["t"] for b in bs], utc=True).tz_convert("America/New_York")
            mins = np.asarray(t.hour * 60 + t.minute)
            slot = (mins - 570) // 30
            di = np.array([dmap.get(x, -1) for x in t.normalize().tz_localize(None)])
            ok = (mins >= 570) & (mins < 960) & (di >= 0)
            C[di[ok], slot[ok]] = np.array([b["c"] for b in bs], dtype=np.float32)[ok]
            V[di[ok], slot[ok]] = np.array([b["v"] for b in bs], dtype=np.float32)[ok]
            first = ok & (slot == 0)
            O[di[first]] = np.array([b["o"] for b in bs], dtype=np.float32)[first]
        tok = js.get("next_page_token")
        if not tok:
            break
        params["page_token"] = tok
    np.savez_compressed(f, C=C, V=V, O=O)
    print(sym, len(list(OUTD.glob("*.npz"))), flush=True)


if __name__ == "__main__":
    OUTD.mkdir(exist_ok=True)
    daily = pickle.load(open(CACHE / "daily_smid.pkl", "rb"))
    days = daily["c"].index
    dmap = {d: i for i, d in enumerate(days)}
    syms = pick(daily)
    pickle.dump(syms, open(OUTD / "symbols.pkl", "wb"))
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(lambda s: fetch(s, days, dmap), syms))
    print("done")
