"""Drift after news-like days. Event = a day the stock moved 3+ sd against its sector ETF on 2x+ usual
volume ("loud"), or 4+ sd on 3x+ ("very loud"), or a loud day that opened with a 2+ sd gap (earnings-like,
since results come out overnight). Buy at that day's close and hold 5 to 60 trading days.
Edge = return minus the average universe stock over the same days; t-stat clustered by entry month.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, SIZES, Data, cost

D = Data()
T = len(D.dates)
st = D.stocks
SEC = pickle.load(open(CACHE / "signals.pkl", "rb"))[2]
R = D.ret[st]
etf_ret = pd.DataFrame({s: D.ret[e] if isinstance(e, str) else np.nan for s, e in SEC.ffill().iloc[-1].items()})[st]
ex = R - etf_ret
sd = ex.rolling(60, min_periods=40).std().shift(1)
z = (ex / sd).to_numpy()
vr = (D.v[st] / D.v[st].rolling(60).median().shift(1)).to_numpy()
gap = ((D.o[st] / D.c[st].shift(1) - 1) / sd).to_numpy()
U = D.univ.to_numpy()
sc = np.array([D.col[x] for x in st])
C = D.C[:, sc]
Cf = pd.DataFrame(C).ffill().to_numpy()
month = D.dates.to_period("M")

EVENTS = {
    "loud": lambda s: (s * z > 3) & (vr > 2),
    "very loud": lambda s: (s * z > 4) & (vr > 3),
    "loud with gap": lambda s: (s * z > 3) & (vr > 2) & (s * gap > 2),
}
rows = []
for name, f in EVENTS.items():
    for direction, s in (("jump", 1), ("drop", -1)):
        ev = f(s) & U
        for H in (5, 10, 20, 40, 60):
            ts, js = np.nonzero(ev[: T - H - 1])
            last = {}
            keep = []
            for t, j in zip(ts, js):                      # one event per stock per 20 days
                if t - last.get(j, -99) >= 20:
                    keep.append((t, j))
                    last[j] = t
            t_in = np.array([k[0] for k in keep])
            j = np.array([k[1] for k in keep])
            r = Cf[t_in + H, j] / C[t_in, j] - 1
            with np.errstate(invalid="ignore"):
                mk = np.array([np.nanmean(Cf[a + H, U[a]] / C[a, U[a]] - 1) for a in t_in])
            df = pd.DataFrame(dict(date=D.dates[t_in], m=month[t_in], r=r, edge=r - mk)).dropna()
            for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
                p = df[(df.date >= lo) & (df.date <= hi)]
                g = p.groupby("m").edge.mean()
                yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
                rows.append(dict(event=name, direction=direction, hold=H, period=lab, events=len(p),
                                 per_year=round(len(p) / yrs), raw=round(p.r.mean() * 100, 2),
                                 edge=round(p.edge.mean() * 100, 2),
                                 t=round(g.mean() / g.std(ddof=1) * np.sqrt(len(g)), 2),
                                 win_vs_mkt=round((p.edge > 0).mean() * 100, 1),
                                 **{f"net {k}": round((p.r.mean() - cost(2, v)) * 100, 2) for k, v in SIZES.items() if k != "£500"}))
out = pd.DataFrame(rows)
out.to_csv(OUT / "drift.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(out.to_string(index=False))
