"""Earnings filter on the daily EMA retest trades. Usage: python 4_earnings_filter.py <archive_5min_dir> <work_dir> <earnings_csv>
Earnings dates are SEC 8-K item 2.02 filing days (current tickers only, to Aug 2025), so the comparison is
restricted to covered tickers and entries up to 1 Aug 2025. Scheduled dates are known in advance in practice."""
import sys, numpy as np, pandas as pd
import engine as G
ARCH, WORK, ECSV = sys.argv[1:4]
days = np.unique(np.load(f"{ARCH}/SPY.npz")["date"])
e = pd.read_csv(ECSV); e["d"] = e.date.str.replace("-", "").astype(int)
ed = {s: np.unique(np.searchsorted(days, g.d.values)) for s, g in e.groupby("ticker")}
t = pd.read_parquet(f"{WORK}/trades_dall.parquet")
t = t[t.sym.isin(ed) & (t.d0 <= 20250801) & (t.d0 >= 20180101)].copy()
i0 = np.searchsorted(days, t.d0.values); i1 = np.searchsorted(days, t.d1.values)
nxt = np.empty(len(t)); prv = np.empty(len(t))
for s, ix in t.groupby("sym").indices.items():
    a = ed[s]; p = np.searchsorted(a, i0[ix])            # first earnings day >= entry day
    nxt[ix] = np.where(p < len(a), a[np.minimum(p, len(a)-1)] - i0[ix], 999)
    prv[ix] = np.where(p > 0, i0[ix] - a[np.maximum(p-1, 0)], 999)
t["to_next"] = nxt; t["since"] = prv; t["spans"] = (nxt <= (i1 - i0))
t["per"] = np.where(t.d0 < 20220101, "y18_21", np.where(t.d0 < 20250101, "y22_24", "y25"))
t["wk"] = i0 // 5
F = {"all": np.ones(len(t), bool), "no_earn_next10": t.to_next > 10, "no_earn_next20": t.to_next > 20,
     "no_earn_next10_or_last3": (t.to_next > 10) & (t.since > 3), "earn_within10": t.to_next <= 10, "held_through_earn": t.spans.values}
rows = []
for name, m in F.items():
    for (cfg, per), g in t[m].groupby(["cfg", "per"]):
        w = g.groupby("wk").net.agg(["sum", "size"]); mean = g.net.mean(); se = np.sqrt(((w["sum"] - mean * w["size"]) ** 2).sum()) / len(g)
        rows.append(dict(filt=name, cfg=int(cfg), per=per, n=len(g), net=100 * mean, gross=100 * g.gross.mean(), win=100 * (g.net > 0).mean(), t=mean / se))
r = pd.DataFrame(rows)
p = pd.DataFrame([G.cfg_parts(c) for c in r.cfg], columns="t li f d e x".split())
r["ema"] = G.EMAS[p.li.values]; r["trend"] = [G.FNAMES[i] for i in p.f]; r["entry"] = [G.ENAMES[i] for i in p.e]; r["exit"] = [G.XNAMES[i] for i in p.x]
r.to_csv(f"{WORK}/earnings_filter.csv", index=False)
t.to_parquet(f"{WORK}/trades_dall_earn.parquet")
