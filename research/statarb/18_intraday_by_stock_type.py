"""Intraday gap events (16_intraday_events.py) split by the stock's own volatility, beta and size.

Volatility = 60-day daily standard deviation, ranked against all universe stocks the day before.
Beta = one-year beta to SPY, known the day before.
Size = 60-day median dollar volume rank (stand-in for market value). Edge = side-adjusted return minus
the sector's; shown to the close and for 60 minutes, design 2017-2021 / check 2022-21 Nov 2025.
"""
import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, Data

D = Data()
ev = pd.read_pickle(CACHE / "intraday_events.pkl")
ev = ev[(ev.date >= DESIGN[0]) & (ev.date <= CHECK[1])].copy()
ev["period"] = np.where(ev.date <= DESIGN[1], "design", "check")
st = D.stocks
U = D.univ
vol = D.ret[st].rolling(60).std().where(U).rank(axis=1, pct=True).shift(1).to_numpy()
dv = (D.c[st] * D.v[st]).rolling(60).median().where(U).rank(axis=1, pct=True).shift(1).to_numpy()
sd = D.ret[st].rolling(60).std().shift(1).to_numpy()
ev["volrank_stock"] = vol[ev.t, ev.j]
ev["sizerank"] = dv[ev.t, ev.j]
ev["dailysd"] = sd[ev.t, ev.j]
spy_r = D.ret["SPY"]
beta = (D.ret[st].rolling(252, min_periods=120).cov(spy_r).div(spy_r.rolling(252, min_periods=120).var(), axis=0)).shift(1)
ev["beta"] = beta.to_numpy()[ev.t, ev.j]
ev["betarank"] = beta.where(U).rank(axis=1, pct=True).to_numpy()[ev.t, ev.j]
rows = []
CUTS = {"calmest fifth": ev.volrank_stock < 0.2, "middle": (ev.volrank_stock >= 0.2) & (ev.volrank_stock < 0.8),
        "wildest fifth": ev.volrank_stock >= 0.8, "wildest 5%": ev.volrank_stock >= 0.95,
        "smallest fifth": ev.sizerank < 0.2, "largest fifth": ev.sizerank >= 0.8,
        "smallest fifth and wildest fifth": (ev.sizerank < 0.2) & (ev.volrank_stock >= 0.8),
        "lowest-beta fifth": ev.betarank < 0.2, "highest-beta fifth": ev.betarank >= 0.8,
        "highest-beta 5%": ev.betarank >= 0.95, "beta above 1.5": ev.beta > 1.5, "beta above 2": ev.beta > 2,
        "highest-beta fifth and smallest fifth": (ev.betarank >= 0.8) & (ev.sizerank < 0.2),
        "daily move over 3%": ev.dailysd > 0.03, "daily move over 4%": ev.dailysd > 0.04}
for name, m in CUTS.items():
    for per in ("design", "check"):
        g = ev[m & (ev.period == per)]
        if len(g) < 50:
            continue
        nd = ev[ev.period == per].date.nunique()
        rows.append(dict(group=name, period=per, per_day=round(len(g) / nd, 1),
                         edge60=round(g.e60.mean() * 100, 3), edge_close=round(g.eclose.mean() * 100, 3),
                         raw_close=round(g.rclose.mean() * 100, 3), win=round((g.rclose > 0).mean() * 100, 1),
                         typical_move=round(g.rclose.abs().median() * 100, 2)))
out = pd.DataFrame(rows)
out.to_csv(OUT / "intraday_by_stock_type.csv", index=False)
pd.set_option("display.width", 200)
print(out.to_string(index=False))
