"""Six stat arb scoring systems for the daily peer bounce, fitted on 2017-2021 and tested on 2022-Nov 2025.

Pool: every S&P 500 member-day whose 5-day move is at least 1 sd below its same-sector, similar-size peers.
Trade: buy at that close, hold 5 trading days. Edge = return minus the average universe stock.
Features known at the close: stretch (5-day gap in sd), 20-day gap, today's share of the drop, quiet flag,
volume against usual, number of stocks 2+ sd out of line that day, SPY volatility rank, SPY 5-day return,
the stock's volatility, beta and size ranks, distance below its one-year high, earnings within the last
5 or next 3 days (SEC filing dates; names missing from that file count as no earnings).

Systems
  A hand points    transparent 0-100 points from what earlier tests showed (weights were chosen after
                   seeing both periods, so its check result is not a clean test)
  B band points    each feature in five bands, points = the band's design-period edge, summed
  C regression     ridge regression on the standardised features
  D boosted trees  gradient-boosted trees (small, shallow), lets features interact
  E stress only    number of stocks out of line that day
  F stretch only   the size of the gap (the original signal)
Scores are turned into 0-100 by design-period rank. Account test: trades scoring 95+, three slots,
IBKR tiered fees, against the same days with random stocks and against SPY.
"""
import importlib.util
import pickle

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

from common import CACHE, CHECK, DESIGN, OUT

spec = importlib.util.spec_from_file_location("peers", "6_peers.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
spec = importlib.util.spec_from_file_location("fs", "8_fees_sizes.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
D, U, st, T = P.D, P.U, P.st, P.T
sc = np.array([D.col[x] for x in st])
C = D.C[:, sc]
Cf = pd.DataFrame(C).ffill().to_numpy()
z5, LOUD = pickle.load(open(CACHE / "size_peer_signals.pkl", "rb"))
H = 5
Cf_all = pd.DataFrame(D.C).ffill().to_numpy()

rel = pd.DataFrame(P.R - P.peer_returns("size"))
sd = rel.rolling(60, min_periods=40).std()
z20 = (rel.rolling(20).sum() / (sd.shift(20) * np.sqrt(20))).to_numpy()
last1 = (rel / sd.shift(1)).to_numpy()
ret = D.ret[st]
Um = D.univ
VOLR = ret.rolling(60).std().where(Um).rank(axis=1, pct=True).to_numpy()
spy_r = D.ret["SPY"]
BETAR = (ret.rolling(252, min_periods=120).cov(spy_r).div(spy_r.rolling(252, min_periods=120).var(), axis=0)).where(Um).rank(axis=1, pct=True).to_numpy()
SIZER = (D.c[st] * D.v[st]).rolling(60).median().where(Um).rank(axis=1, pct=True).to_numpy()
HIGH = (D.c[st] / D.c[st].rolling(252, min_periods=120).max() - 1).to_numpy()
VOLX = (D.v[st].rolling(5).mean() / D.v[st].rolling(60).median().shift(5)).to_numpy()
spy = D.c["SPY"]
MVOL = spy.pct_change().rolling(20).std().rolling(252).rank(pct=True).to_numpy()
SPY5 = spy.pct_change(5).to_numpy()
NSIG = ((z5 < -2) & U & ~LOUD).sum(1)
ed = pd.read_csv("/mnt/project-files/reference-data/earnings_dates_2015_2025.csv", parse_dates=["date"])
ed["ticker"] = ed.ticker.str.replace("-", ".")
E0 = np.zeros((T, len(st)), dtype=bool)
col = {s: i for i, s in enumerate(st)}
ti = np.searchsorted(D.dates, ed.date.to_numpy())
for t_, s_ in zip(ti, ed.ticker):
    if s_ in col and t_ < T:
        E0[max(0, t_ - 3): min(T, t_ + 6), col[s_]] = True      # 3 days before to 5 days after the filing

pool = (z5 < -1) & U
pool[: 300] = False
pool[T - H - 1:] = False
ts, js = np.nonzero(pool)
df = pd.DataFrame(dict(t_in=ts, t_out=ts + H, j=js))
df["sym"] = np.array(st)[js]
df["date"] = D.dates[ts]
df["r_long"] = Cf[ts + H, js] / C[ts, js] - 1
with np.errstate(invalid="ignore"):
    mk = np.array([np.nanmean(np.where(U[t], Cf[t + H] / C[t] - 1, np.nan)) for t in range(T - H)])
df["edge"] = df.r_long - mk[ts]
feats = dict(stretch=-z5[ts, js], gap20=-z20[ts, js], today=-last1[ts, js], quiet=(~LOUD[ts, js]).astype(float),
             volx=VOLX[ts, js], crowd=NSIG[ts].astype(float), mvol=MVOL[ts], spy5=SPY5[ts], volrank=VOLR[ts, js],
             betarank=BETAR[ts, js], sizerank=SIZER[ts, js], high=HIGH[ts, js], earnings=E0[ts, js].astype(float))
for k, v in feats.items():
    df[k] = v
FE = list(feats)
df = df.dropna(subset=["r_long", "edge"]).reset_index(drop=True)
df = df[(df.date >= DESIGN[0]) & (df.date <= CHECK[1])].reset_index(drop=True)
df["period"] = np.where(df.date <= DESIGN[1], "design", "check")
des = df.period == "design"
X = df[FE].copy()
med = X[des].median()
X = X.fillna(med)
lo, hi = X[des].quantile(0.01), X[des].quantile(0.99)
Xc = X.clip(lo, hi, axis=1)
Z = (Xc - Xc[des].mean()) / Xc[des].std()
y = df.edge.clip(-0.15, 0.15)

raw = {}
a = np.zeros(len(df))                                          # A: hand points
a += np.select([df.crowd >= 25, df.crowd >= 15], [40, 20], 0)
a += np.where(df.mvol >= 0.85, 10, 0)
a += np.where(df.quiet > 0, 20, 0)
a += np.select([df.stretch >= 2.5, df.stretch >= 2], [20, 15], 0)
a += np.where(df.earnings > 0, 0, 10)
raw["A hand points"] = a
b = np.zeros(len(df))                                          # B: band points
for f in FE:
    q = np.unique(X.loc[des, f].quantile([0.2, 0.4, 0.6, 0.8]).to_numpy())
    band = np.searchsorted(q, X[f].to_numpy())
    pts = pd.Series(y[des].to_numpy()).groupby(band[des.to_numpy()]).mean()
    b += pd.Series(band).map(pts).fillna(0).to_numpy()
raw["B band points"] = b
ridge = Ridge(alpha=100.0).fit(Z[des], y[des])
raw["C regression"] = ridge.predict(Z)
gbt = HistGradientBoostingRegressor(max_depth=3, max_iter=150, learning_rate=0.05, min_samples_leaf=500,
                                    l2_regularization=1.0, random_state=0).fit(Xc[des], y[des])
raw["D boosted trees"] = gbt.predict(Xc)
raw["E stress only"] = df.crowd.to_numpy() + df.mvol.fillna(0).to_numpy() * 0.01
raw["F stretch only"] = df.stretch.to_numpy()
coef = pd.Series(ridge.coef_ * 100, index=FE).round(3)
print("ridge: edge points per 1 sd of each feature\n", coef.to_string(), flush=True)

nd = {p: (pd.Timestamp(b_) - pd.Timestamp(a_)).days / 365.25 for p, (a_, b_) in {"design": DESIGN, "check": CHECK}.items()}
rows, arows = [], []
rng = np.random.default_rng(0)
tier, nofee = F.PLANS["tiered $0.35 min"], F.PLANS["no fees"]
for name, r in raw.items():
    ref = np.sort(r[des.to_numpy()])
    s = np.searchsorted(ref, r, side="right") / len(ref) * 100
    df["score"] = s
    for per in ("design", "check"):
        p = df[df.period == per]
        for lab, lo_, hi_ in (("under 50", 0, 50), ("50-80", 50, 80), ("80-90", 80, 90), ("90-95", 90, 95), ("95-99", 95, 99), ("99+", 99, 101)):
            g = p[(p.score >= lo_) & (p.score < hi_)]
            if len(g) < 30:
                continue
            d_ = g.edge.groupby(g.date.to_numpy()).mean()
            rows.append(dict(system=name, period=per, score=lab, trades_yr=round(len(g) / nd[per]),
                             days_yr=round(g.date.nunique() / nd[per]), edge=round(g.edge.mean() * 100, 2),
                             t=round(d_.mean() / d_.std(ddof=1) * np.sqrt(len(d_)), 1),
                             raw=round(g.r_long.mean() * 100, 2), win=round((g.r_long > 0).mean() * 100, 1)))
        for cut in (90, 95):
            g = p[p.score >= cut].copy()
            g["rank"] = -g.score
            spy_c = spy.loc[DESIGN[0]:DESIGN[1]] if per == "design" else spy.loc[CHECK[0]:CHECK[1]]
            for start in (1270, 12700):
                end, n, fees = F.sim(g, start, tier)
                end0 = F.sim(g, start, nofee)[0]
                ctl = []
                for k in range(40):
                    q = g[["t_in", "t_out"]].copy()
                    jj = np.array([rng.choice(sc[U[t]]) for t in q.t_in])
                    q["sym"], q["rank"] = jj, rng.random(len(q))
                    q["r_long"] = pd.DataFrame(D.C).ffill().to_numpy()[q.t_out.to_numpy(), jj] / D.C[q.t_in.to_numpy(), jj] - 1 if False else Cf_all[q.t_out.to_numpy(), jj] / D.C[q.t_in.to_numpy(), jj] - 1
                    ctl.append(F.sim(q.dropna(), start, tier)[0])
                cg = lambda e: round(((e / start) ** (1 / nd[per]) - 1) * 100, 1)
                arows.append({"system": name, "period": per, "min score": cut, "account £": round(start / 1.27),
                              "trades/yr": round(n / nd[per]), "strategy %/yr": cg(end), "no fees %/yr": cg(end0),
                              "random stocks %/yr": cg(np.median(ctl)), "beats random runs %": round((end > np.array(ctl)).mean() * 100),
                              "SPY %/yr": round(((spy_c.iloc[-1] / spy_c.iloc[0]) ** (1 / nd[per]) - 1) * 100, 1)})
    print(name, "done", flush=True)
a_, b_ = pd.DataFrame(rows), pd.DataFrame(arows)
a_.to_csv(OUT / "scores_bands.csv", index=False)
b_.to_csv(OUT / "scores_account.csv", index=False)
coef.to_csv(OUT / "scores_regression_weights.csv")
pd.set_option("display.width", 250, "display.max_rows", 500)
w = a_.pivot_table(index=["system", "score"], columns="period", values=["edge", "t", "trades_yr", "days_yr"], sort=False)
print(w[[("edge", "design"), ("edge", "check"), ("t", "check"), ("trades_yr", "check"), ("days_yr", "check")]].to_string())
print(b_.to_string(index=False))
