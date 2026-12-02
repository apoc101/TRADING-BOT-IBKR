"""Would a news filter help? Split each buy signal into quiet drops and loud drops.

Loud = in the five days up to the signal the stock had a day that moved more than 3 standard
deviations against its sector ETF on more than twice its usual volume (almost always news:
earnings, guidance, deals). Quiet = no such day. Edge = trade return minus the average universe
stock over the same days, t-stat clustered by entry day.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, SIZES, Data, cost, score, tstat

D = Data()
res = pickle.load(open(CACHE / "trades.pkl", "rb"))
SEC = pickle.load(open(CACHE / "signals.pkl", "rb"))[2]

st = D.stocks
R = D.ret[st]
etf_ret = pd.DataFrame({s: D.ret[e].reindex(D.dates) if isinstance(e, str) else np.nan
                        for s, e in SEC.ffill().iloc[-1].items()})[st]
ex = R - etf_ret                                     # move against the sector (latest sector map; fine for a tag)
z = ex / ex.rolling(60).std().shift(1)
vr = D.v[st] / D.v[st].rolling(60).median().shift(1)
loud_day = (z.abs() > 3) & (vr > 2)
LOUD = loud_day.rolling(5).max().fillna(0).astype(bool).to_numpy()
LOUD2 = ((z.abs() > 4) & (vr > 3)).rolling(5).max().fillna(0).astype(bool).to_numpy()
ci = {s: i for i, s in enumerate(st)}
U = D.univ.to_numpy()
Cf = pd.DataFrame(D.C).ffill().to_numpy()
sc = np.array([D.col[x] for x in st])

rows = []
for name in ["sscore -1.25", "sscore -2.0", "sscore -2.5", "resid5 -2.0", "resid5 -3.0", "pairs dist top20", "pairs coint top20"]:
    s = score(D, res[name])
    j = s.sym.map(ci).to_numpy()
    s["loud"] = LOUD[s.t_in.to_numpy(), j]
    s["very_loud"] = LOUD2[s.t_in.to_numpy(), j]
    s["mk"] = [np.nanmean(Cf[b, sc[U[a]]] / D.C[a, sc[U[a]]] - 1) for a, b in zip(s.t_in, s.t_out)]
    s["edge"] = s.r_long - s.mk
    for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
        p = s[(s.date >= lo) & (s.date <= hi)]
        for tag, g in [("all", p), ("quiet", p[~p.loud]), ("loud", p[p.loud]), ("very loud", p[p.very_loud])]:
            if len(g) < 20:
                continue
            rows.append(dict(strategy=name, period=lab, group=tag, trades=len(g), share=round(len(g) / len(p) * 100),
                             gross=round(g.r_long.mean() * 100, 3), edge=round(g.edge.mean() * 100, 3),
                             t=round(tstat(g.edge, g.date), 2), win=round((g.r_long > 0).mean() * 100, 1),
                             worst5pct=round(g.r_long.quantile(0.05) * 100, 1),
                             **{f"net {k}": round((g.r_long.mean() - cost(2, v)) * 100, 3) for k, v in SIZES.items()}))
df = pd.DataFrame(rows)
df.to_csv(OUT / "news_proxy.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(df.to_string(index=False))
