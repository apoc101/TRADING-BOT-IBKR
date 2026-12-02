"""Intraday stat arb: base results, what predicts the bounce, and a stat arb score.

Events from 16_intraday_events.py. Edge = side-adjusted return minus the sector's over the same minutes;
raw = the trade's own return. Costs per round trip on IBKR tiered: 0.31% at £300 and 0.16% at £1,000
(0.05% slippage a side included). Design 2017-2021, check 2022 to 21 Nov 2025.

Score: fitted on design only. Each feature is cut into five equal bands; a band's points are its average
60-minute edge in the design years; an event's score is the sum of its points across features, rescaled
0 to 100 by design-period rank. The check years then show whether higher scores earn more.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT

COST = {"£300": 0.0031, "£1,000": 0.0016}
ev = pd.read_pickle(CACHE / "intraday_events.pkl")
ev = ev[(ev.date >= DESIGN[0]) & (ev.date <= CHECK[1])].copy()
ev["period"] = np.where(ev.date <= DESIGN[1], "design", "check")
ev["absz"] = ev.z.abs()
ev["with_day"] = ev.zday * np.sign(ev.z)          # positive: the 30-minute gap extends the day's gap
ev["mkt_with"] = ev.mkt30 * ev.side               # market's 30-minute move in the trade's favour so far
ev["z5_with"] = -ev.z5 * ev.side                  # yesterday's daily gap pointing the same way as the trade
ev["side_name"] = np.where(ev.side > 0, "buy", "short")
ndays = ev.groupby("period").date.nunique()


def tday(x, d):
    g = x.groupby(d.to_numpy()).mean()
    return g.mean() / g.std(ddof=1) * np.sqrt(len(g))


rows = []
for (per, side), g in ev.groupby(["period", "side_name"]):
    for h in ("30", "60", "close"):
        rows.append(dict(period=per, side=side, hold=h, events=len(g), per_day=round(len(g) / ndays[per], 1),
                         edge=round(g[f"e{h}"].mean() * 100, 3), t=round(tday(g[f"e{h}"], g.date), 1),
                         raw=round(g[f"r{h}"].mean() * 100, 3), win=round((g[f"r{h}"] > 0).mean() * 100, 1),
                         **{f"net {k}": round((g[f"r{h}"].mean() - c) * 100, 3) for k, c in COST.items()}))
base = pd.DataFrame(rows)
base.to_csv(OUT / "intraday_base.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(base.to_string(index=False))

FEATS = ["absz", "with_day", "volx", "mkt_with", "crowd", "bar", "z5_with", "volrank", "price"]
des = ev[ev.period == "design"]
points, cuts, frows = {}, {}, []
for f in FEATS:
    q = np.unique(des[f].quantile([0.2, 0.4, 0.6, 0.8]).to_numpy())
    cuts[f] = q
    band = np.searchsorted(q, ev[f].to_numpy())
    band = np.where(ev[f].isna(), -1, band)
    ev[f + "_band"] = band
    pts = ev[ev.period == "design"].groupby(f + "_band").e60.mean()
    points[f] = pts
    for per in ("design", "check"):
        p = ev[ev.period == per].groupby(f + "_band").e60.agg(["mean", "size"])
        for b_, r in p.iterrows():
            if b_ >= 0:
                frows.append(dict(feature=f, band=int(b_) + 1, period=per, edge60=round(r["mean"] * 100, 3), events=int(r["size"])))
feat = pd.DataFrame(frows).pivot_table(index=["feature", "band"], columns="period", values="edge60", sort=False)[["design", "check"]]
feat.to_csv(OUT / "intraday_features.csv")
print(feat.to_string())

ev["pts"] = sum(ev[f + "_band"].map(points[f]).fillna(0) for f in FEATS)
ref = np.sort(ev.loc[ev.period == "design", "pts"].to_numpy())
ev["score"] = np.searchsorted(ref, ev.pts.to_numpy()) / len(ref) * 100
srows = []
for per in ("design", "check"):
    p = ev[ev.period == per]
    for lo, hi in ((0, 50), (50, 80), (80, 90), (90, 95), (95, 99), (99, 100.01)):
        g = p[(p.score >= lo) & (p.score < hi)]
        if len(g) < 30:
            continue
        for h in ("30", "60", "close"):
            srows.append(dict(period=per, score=f"{lo}-{min(hi, 100):.0f}", hold=h, events=len(g),
                              per_day=round(len(g) / ndays[per], 1), edge=round(g[f"e{h}"].mean() * 100, 3),
                              t=round(tday(g[f"e{h}"], g.date), 1), raw=round(g[f"r{h}"].mean() * 100, 3),
                              win=round((g[f"r{h}"] > 0).mean() * 100, 1),
                              **{f"net {k}": round((g[f"r{h}"].mean() - c) * 100, 3) for k, c in COST.items()}))
sc = pd.DataFrame(srows)
sc.to_csv(OUT / "intraday_score.csv", index=False)
print(sc.to_string(index=False))
pickle.dump((cuts, points), open(CACHE / "intraday_score_model.pkl", "wb"))
ev.to_pickle(CACHE / "intraday_events_scored.pkl")
