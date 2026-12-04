"""Big-mover event table with technical driver features (no look-ahead).

Event: stock closes >= +MOVE vs the previous close on relative volume >= RVOL.
Everything in a row is known at the close of the event day t. Outcomes start at
the OPEN of t+1 (see outcomes in study.py).

Usage: python -I research/movers/events.py   (reads the shared autolab panel)
Writes ~/.cache/movers/events.parquet
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autolab import data as ad  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
MOVE = 0.15        # close-to-close gain that counts as a big mover
RVOL = 2.0         # day volume / median of the previous 20 days
PEERS = 10         # most-correlated stocks used for the sympathy check
CORR_DAYS = 120


def load():
    p = ad.load_shared(max_age_days=30)
    if p is None:
        raise SystemExit("no shared panel; run research/autolab first")
    return p


def build(p: dict, funds: set, first_ti: int = 260) -> pd.DataFrame:
    """Event rows for every day index >= first_ti (the nightly run passes the last day only)."""
    c, o, h, l, v, rc = (p[k] for k in ("close", "open", "high", "low", "volume", "rclose"))
    dates, cols = c.index, np.array(c.columns)
    C, O, H, L, V, RC = (x.to_numpy(dtype="float64") for x in (c, o, h, l, v, rc))
    T, N = C.shape
    prev = np.vstack([np.full((1, N), np.nan), C[:-1]])
    ret = C / prev - 1
    # split / reverse-split detector: the raw/adjusted ratio jumps on the split day
    ratio = RC / C
    rprev = np.vstack([np.full((1, N), np.nan), ratio[:-1]])
    rjump = ratio / rprev
    revsplit_day = rjump > 1.8           # raw price jumped vs adjusted: reverse split
    fwdsplit_day = rjump < 0.55
    vol_med = v.shift(1).rolling(20, min_periods=10).median().to_numpy()
    rvol = V / vol_med
    dv = (c * v).shift(1).rolling(20, min_periods=10).median().to_numpy()

    sig = (ret >= MOVE) & (rvol >= RVOL) & np.isfinite(prev) & (RC >= 0.5)
    sig &= ~revsplit_day & ~fwdsplit_day
    sig[:, np.isin(cols, list(funds) + ["TJX"])] = False
    sig[:max(first_ti, 260)] = False      # one year warm-up
    # drop artefacts from reverse splits Alpaca missed: the low sits above the midpoint of the move AND
    # dollar volume did not jump (a missed split multiplies the price but divides the share volume).
    # A real gap-and-hold frenzy (EVRL, 4 Dec 2026) has the high low but a huge dollar-volume jump, so it stays.
    dv_today = C * V
    sig &= ~((L > prev + 0.5 * (C - prev)) & (dv_today < 3 * dv))
    ti, ni = np.nonzero(sig)
    print("events", len(ti))

    first = np.argmax(np.isfinite(C), axis=0)            # first bar = listing proxy
    hi252 = h.shift(1).rolling(252, min_periods=60).max().to_numpy()
    hi60 = h.shift(1).rolling(60, min_periods=40).max().to_numpy()
    lo20 = l.shift(1).rolling(20, min_periods=15).min().to_numpy()
    hi20 = h.shift(1).rolling(20, min_periods=15).max().to_numpy()
    c5 = c.shift(6).to_numpy(); c20 = c.shift(21).to_numpy(); c60 = c.shift(61).to_numpy()
    sma50 = c.shift(1).rolling(50, min_periods=40).mean().to_numpy()
    sma200 = c.shift(1).rolling(200, min_periods=150).mean().to_numpy()
    # recent reverse split within 30 trading days before t
    rs_recent = pd.DataFrame(revsplit_day).rolling(30, min_periods=1).max().shift(1).fillna(0).to_numpy() > 0
    spy = cols.tolist().index("SPY") if "SPY" in cols else None
    movers_today = sig.sum(axis=1)
    lr = np.log(C / prev)
    fundmask = np.isin(cols, list(funds) + ["SPY"])

    rows = []
    for k, (t, n) in enumerate(zip(ti, ni)):
        # sympathy: median same-day return of the stock's most-correlated liquid names
        w0 = max(t - CORR_DAYS, 1)
        x = lr[w0:t, n]
        peer_ret = np.nan
        peer_corr = np.nan
        if np.isfinite(x).sum() >= 60:
            cand = np.flatnonzero((dv[t] >= 2e6) & ~fundmask)
            cand = cand[cand != n]
            Y = lr[w0:t, cand]
            keep = np.isfinite(Y).sum(0) >= 0.9 * (t - w0)
            cand, Y = cand[keep], Y[:, keep]
            if len(cand) > 50:
                m = np.isfinite(x)
                xx = x[m] - x[m].mean()
                Ym = Y[m]
                Ym = np.nan_to_num(Ym - np.nanmean(Ym, 0))
                corr = (xx @ Ym) / (np.sqrt((xx ** 2).sum() * (Ym ** 2).sum(0)) + 1e-12)
                top = np.argsort(-corr)[:PEERS]
                peer_ret = float(np.nanmedian(ret[t, cand[top]]))
                peer_corr = float(np.mean(corr[top]))
        rng = H[t, n] - L[t, n]
        rows.append(dict(
            date=dates[t], sym=cols[n], ti=t, ni=n,
            ret=ret[t, n], gap=O[t, n] / prev[t, n] - 1, intraday=C[t, n] / O[t, n] - 1,
            clv=(C[t, n] - L[t, n]) / rng if rng > 0 else 0.5,
            fade_from_high=C[t, n] / H[t, n] - 1,
            rvol=rvol[t, n], dollar_vol=dv[t, n], raw_close=RC[t, n],
            ret5=prev[t, n] / c5[t, n] - 1, ret20=prev[t, n] / c20[t, n] - 1, ret60=prev[t, n] / c60[t, n] - 1,
            brk252=C[t, n] > hi252[t, n], brk60=C[t, n] > hi60[t, n],
            dist252=prev[t, n] / hi252[t, n] - 1,
            base20=(hi20[t, n] - lo20[t, n]) / prev[t, n],
            above50=prev[t, n] > sma50[t, n], above200=prev[t, n] > sma200[t, n],
            days_listed=t - first[n], rs_recent=bool(rs_recent[t, n]),
            spy_ret=ret[t, spy] if spy is not None else np.nan,
            peer_ret=peer_ret, peer_corr=peer_corr, movers_today=int(movers_today[t]),
        ))
        if k % 5000 == 0:
            print(k, flush=True)
    return pd.DataFrame(rows)


def main():
    ev = build(load(), ad.funds())
    OUT.mkdir(parents=True, exist_ok=True)
    ev.to_parquet(OUT / "events.parquet")
    print(ev.describe().T.to_string())


if __name__ == "__main__":
    main()
