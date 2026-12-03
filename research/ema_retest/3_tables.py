"""Turn the aggregated results into one table: per variant, per test period. Usage: python 3_tables.py <work_dir> <tag>"""
import sys, numpy as np, pandas as pd
import engine as G
WORK, TAG = sys.argv[1], sys.argv[2]
z = np.load(f"{WORK}/agg_{TAG}.npz"); days, week = z["days"], z["week"]
wk_first = pd.Series(days).groupby(week).first().values
PER = {"y18_21": (20180101, 20211231), "y22_24": (20220101, 20241231), "y25_26": (20250101, 20261231), "y22_26": (20220101, 20261231)}
rows = []
for grp in ("stock", "etf"):
    a = z[grp]
    if a.ndim != 3: continue
    for c in range(G.NCFG):
        t, li, f, d, e, x = G.cfg_parts(c)
        r = dict(grp=grp, cfg=c, tf=G.TFS[t][0], ema=int(G.EMAS[li]), filt=G.FNAMES[f], side="long" if d == 0 else "short", entry=G.ENAMES[e], exit=G.XNAMES[x])
        for p, (lo, hi) in PER.items():
            m = (wk_first >= lo) & (wk_first <= hi); b = a[c, m]
            n = b[:, 0].sum()
            if n == 0: r.update({f"n_{p}": 0}); continue
            # weekly-clustered t-stat on the per-trade mean: sum over weeks of (sum_net - mean*n)
            mean = b[:, 1].sum() / n; resid = b[:, 1] - mean * b[:, 0]
            se = np.sqrt((resid ** 2).sum()) / n
            r.update({f"n_{p}": int(n), f"net_{p}": 100 * mean, f"gross_{p}": 100 * b[:, 2].sum() / n, f"win_{p}": 100 * b[:, 3].sum() / n,
                      f"t_{p}": mean / se if se > 0 else 0, f"hold_{p}": 5 * b[:, 4].sum() / n, f"wk_{p}": n / m.sum()})
        rows.append(r)
df = pd.DataFrame(rows)
df.to_parquet(f"{WORK}/table_{TAG}.parquet")
print(len(df), df.n_y22_26.sum())
