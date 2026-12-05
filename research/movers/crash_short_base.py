"""Cache every scored liquid in-play stock-day for the short-picker work (5 Dec 2026).

Rows: in-play names, $0.50+ raw close, $1m+/day, from 2022. Columns: the 64 direction features, frozen 2017-21
crash/squeeze odds (trained on the original $1+ rows), price band, 20-day median dollar volume, and the
5/10-day short results before costs (gross) plus entry price. Writes ~/.cache/movers/crash_base.parquet and
research/movers/borrow_symbols.txt (names ever in the day's top 10 by score or crash odds, $2+ and $3m+/day,
for the borrow-history download).
Usage: python -I research/movers/crash_short_base.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import direction as di  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402


def main():
    B = di.build(live=True, min_price=0.5)
    C, O, RC, dv, ti, ni, XM, up, dn, d, cols, dates, names = (B[k] for k in (
        "C", "O", "RC", "dv", "ti", "ni", "XM", "up", "dn", "d", "cols", "dates", "names"))
    H, L, V = (B["p"][k].to_numpy("float64") for k in ("high", "low", "volume"))
    rc, dvv = RC[ti, ni], dv[ti, ni]
    from sklearn.ensemble import HistGradientBoostingClassifier
    train = (d <= di.DESIGN_END) & (rc >= 1.0)
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    pu = HistGradientBoostingClassifier(**kw).fit(XM[train], up[train]).predict_proba(XM)[:, 1]
    pdn = HistGradientBoostingClassifier(**kw).fit(XM[train], dn[train]).predict_proba(XM)[:, 1]
    keep = d > di.DESIGN_END
    df = pd.DataFrame(XM[keep], columns=names)
    df.insert(0, "date", d[keep])
    df.insert(1, "t", ti[keep])
    df.insert(2, "n", ni[keep])
    df.insert(3, "symbol", cols[ni[keep]])
    df["raw_close"], df["dv20"] = rc[keep], dvv[keep]
    df["p_up15"], df["p_down15"] = pu[keep], pdn[keep]
    df["sc"] = np.log(df.p_up15 + 1e-6) - np.log(df.p_down15 + 1e-6)
    df["volume"] = V[df.t, df.n]
    nT = len(dates)
    t0, n0 = df.t.to_numpy(), df.n.to_numpy()
    ok = t0 + 1 < nT
    ep = np.where(ok, O[np.minimum(t0 + 1, nT - 1), n0], np.nan)
    df["entry_adj"] = ep
    df["entry_raw"] = ep * RC[t0, n0] / C[t0, n0]
    for h in (5, 10):
        okh = t0 + h < nT
        df[f"gross{h}"] = np.where(okh, 1 - C[np.minimum(t0 + h, nT - 1), n0] / ep, np.nan)
        hi = np.full(len(df), np.nan)
        lo = np.full(len(df), np.nan)
        idx = np.flatnonzero(okh)
        hi[idx] = np.max(np.stack([H[t0[idx] + k, n0[idx]] for k in range(1, h + 1)]), axis=0)
        lo[idx] = np.min(np.stack([L[t0[idx] + k, n0[idx]] for k in range(1, h + 1)]), axis=0)
        df[f"max_up{h}"] = hi / ep - 1
        df[f"max_down{h}"] = lo / ep - 1
    df.to_parquet(OUT / "crash_base.parquet")
    liq = df[(df.raw_close >= 2) & (df.dv20 >= 3e6)].copy()
    liq["rs"] = liq.groupby("t").sc.rank(method="first")
    liq["ro"] = liq.groupby("t").p_down15.rank(ascending=False, method="first")
    syms = sorted(set(liq.symbol[(liq.rs <= 10) | (liq.ro <= 10)]))
    Path(__file__).with_name("borrow_symbols.txt").write_text("\n".join(syms) + "\n")
    print(f"rows {len(df)}, liquid $2+ rows {len(liq)}, borrow symbols {len(syms)}")


if __name__ == "__main__":
    main()
