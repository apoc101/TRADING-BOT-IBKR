"""Cache every scored in-play stock-day for the short-picker work (5 Dec 2026).

Rows: in-play names, $0.50+ raw close, $1m+/day, from 2018. Columns:
  - the 64 direction features
  - frozen crash/squeeze odds (trees trained once on 2017-21 $1+ rows: in-sample before 2022)
  - walk-forward crash/squeeze odds p_down15_wf / p_up15_wf: rows of year y scored by trees trained only on
    $1+ rows dated before y (5-day purge); empty for 2018 (no earlier data)
  - size and volume: raw close, 20-day median dollar volume, shares outstanding (SEC, point in time by filing date),
    market cap, turnover, share-count change over 90 and 365 days
  - 5/10-day short results before costs, with the worst move against and the best move for
Writes ~/.cache/movers/crash_base.parquet and research/movers/borrow_symbols.txt (names ever in the day's top 10
by score or crash odds, $2+ and $3m+/day, since 2022, for the borrow-history download).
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

KW = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)


def shares_matrix(dates, cols):
    df = pd.read_csv(OUT / "sec" / "shares.csv.gz", parse_dates=["filed"])
    df = df[df.shares > 0].sort_values("filed")
    col = {s: i for i, s in enumerate(cols)}
    out = np.full((len(dates), len(cols)), np.nan)
    for tk, g in df.groupby("ticker"):
        j = col.get(tk)
        if j is None:
            continue
        rows = dates.searchsorted(g.filed.values)
        s = pd.Series(g.shares.values, index=rows).groupby(level=0).last()
        s = s[s.index < len(dates)]
        ser = pd.Series(np.nan, index=range(len(dates)))
        ser.loc[s.index] = s.values
        out[:, j] = ser.ffill().values
    return out


def main():
    from sklearn.ensemble import HistGradientBoostingClassifier
    B = di.build(live=True, min_price=0.5)
    C, O, RC, dv, ti, ni, XM, up, dn, d, cols, dates, names = (B[k] for k in (
        "C", "O", "RC", "dv", "ti", "ni", "XM", "up", "dn", "d", "cols", "dates", "names"))
    H, L, V = (B["p"][k].to_numpy("float64") for k in ("high", "low", "volume"))
    rc, dvv = RC[ti, ni], dv[ti, ni]
    d = pd.DatetimeIndex(d)
    # frozen odds
    train = (d <= di.DESIGN_END) & (rc >= 1.0)
    pu = HistGradientBoostingClassifier(**KW).fit(XM[train], up[train]).predict_proba(XM)[:, 1]
    pdn = HistGradientBoostingClassifier(**KW).fit(XM[train], dn[train]).predict_proba(XM)[:, 1]
    # walk-forward odds
    pu_wf = np.full(len(d), np.nan)
    pdn_wf = np.full(len(d), np.nan)
    for y in range(2019, dates[-1].year + 1):
        cut = pd.Timestamp(f"{y}-01-01")
        tr = (d < cut - pd.Timedelta(days=7)) & (rc >= 1.0)
        te = (d >= cut) & (d < pd.Timestamp(f"{y + 1}-01-01"))
        if tr.sum() < 5000 or te.sum() == 0:
            continue
        pu_wf[te] = HistGradientBoostingClassifier(**KW).fit(XM[tr], up[tr]).predict_proba(XM[te])[:, 1]
        pdn_wf[te] = HistGradientBoostingClassifier(**KW).fit(XM[tr], dn[tr]).predict_proba(XM[te])[:, 1]
        print(f"walk-forward {y}: train {int(tr.sum())}, scored {int(te.sum())}", flush=True)
    keep = d >= pd.Timestamp("2018-01-01")
    df = pd.DataFrame(XM[keep], columns=names)
    df.insert(0, "date", d[keep])
    df.insert(1, "t", ti[keep])
    df.insert(2, "n", ni[keep])
    df.insert(3, "symbol", cols[ni[keep]])
    df["raw_close"], df["dv20"] = rc[keep], dvv[keep]
    df["p_up15"], df["p_down15"] = pu[keep], pdn[keep]
    df["p_up15_wf"], df["p_down15_wf"] = pu_wf[keep], pdn_wf[keep]
    df["sc"] = np.log(df.p_up15 + 1e-6) - np.log(df.p_down15 + 1e-6)
    df["sc_wf"] = np.log(df.p_up15_wf + 1e-6) - np.log(df.p_down15_wf + 1e-6)
    t0, n0 = df.t.to_numpy(), df.n.to_numpy()
    df["volume"] = V[t0, n0]
    S = shares_matrix(dates, cols)
    df["shares"] = S[t0, n0]
    df["shares_chg90"] = S[t0, n0] / S[np.maximum(t0 - 63, 0), n0] - 1
    df["shares_chg365"] = S[t0, n0] / S[np.maximum(t0 - 252, 0), n0] - 1
    df["mcap"] = df.shares * df.raw_close
    vol20 = pd.DataFrame(V).rolling(20, min_periods=10).mean().to_numpy()
    df["turnover1"] = df.volume / df.shares
    df["turnover20"] = vol20[t0, n0] / df.shares
    df["vol_5_20"] = pd.DataFrame(V).rolling(5).mean().to_numpy()[t0, n0] / vol20[t0, n0]
    nT = len(dates)
    ok = t0 + 1 < nT
    ep = np.where(ok, O[np.minimum(t0 + 1, nT - 1), n0], np.nan)
    df["entry_adj"] = ep
    df["entry_raw"] = ep * RC[t0, n0] / C[t0, n0]
    df["gap_next"] = ep / C[t0, n0] - 1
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
    liq = df[(df.raw_close >= 2) & (df.dv20 >= 3e6) & (df.date >= "2022-01-01")].copy()
    liq["rs"] = liq.groupby("t").sc.rank(method="first")
    liq["ro"] = liq.groupby("t").p_down15.rank(ascending=False, method="first")
    syms = sorted(set(liq.symbol[(liq.rs <= 10) | (liq.ro <= 10)]))
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
    from tradebot.data import datarepo   # the list follows the results folders (TRADEBOT_DATA_DIR)
    out = datarepo.local("research/movers/borrow_symbols.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(syms) + "\n")
    print(f"rows {len(df)}, liquid $2+ rows since 2022 {len(liq)}, borrow symbols {len(syms)}, "
          f"shares known {df.shares.notna().mean():.0%}")


if __name__ == "__main__":
    main()


def realign(df: pd.DataFrame) -> pd.DataFrame:
    """crash_base.parquet stores panel positions (t, n) from the day it was built. The shared panel gains new
    listings and days, which shift them, so re-map t and n by date and symbol against today's panel (8 Dec fix)."""
    p = __import__("autolab.data", fromlist=["load_shared"]).load_shared(30)
    df = df.copy()
    df["t"] = p["close"].index.get_indexer(pd.to_datetime(df.date))
    df["n"] = pd.Index(p["close"].columns).get_indexer(df.symbol)
    return df[(df.t >= 0) & (df.n >= 0)].copy()
