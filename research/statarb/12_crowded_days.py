"""The bounce on days when many stocks are stretched at once ("crowded" days), at account level.

From 11_conditions.py: the quiet peer bounce is several times stronger on days when 25+ S&P 500 stocks
signal together. Here: per-trade edge by crowd threshold and year, the number of separate days behind it,
and a three-slot account on IBKR tiered fees against SPY and against random stocks bought on the same days.
"""
import importlib.util
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, SLIP, Data, tstat

spec = importlib.util.spec_from_file_location("fs", "8_fees_sizes.py")
F = importlib.util.module_from_spec(spec)
spec.loader.exec_module(F)
D = Data()
trades = pickle.load(open(CACHE / "cond_trades.pkl", "rb"))
U = D.univ.to_numpy()
sc = np.array([D.col[x] for x in D.stocks])
Cf = pd.DataFrame(D.C).ffill().to_numpy()
tier = F.PLANS["tiered $0.35 min"]
PERIODS = {"design 2017-2021": DESIGN, "check 2022-Nov 2025": CHECK}

rows, yrrows, acct = [], [], []
for H in (5, 10, 20):
    df = trades[H]
    for N in (10, 15, 25, 40, 60):
        g0 = df[df.nsig >= N]
        for lab, (lo, hi) in PERIODS.items():
            g = g0[(g0.date >= lo) & (g0.date <= hi)]
            if len(g) < 30:
                continue
            yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
            rows.append(dict(hold=H, min_signals=N, period=lab, trades_yr=round(len(g) / yrs),
                             days_yr=round(g.date.nunique() / yrs, 1), raw=round(g.r_long.mean() * 100, 2),
                             edge=round(g.edge.mean() * 100, 2), t=round(tstat(g.edge, g.date), 2),
                             day_win=round((g.groupby("date").edge.mean() > 0).mean() * 100)))
            rng = np.random.default_rng(0)
            g = g.copy()
            g["rank"] = g.z                                    # most stretched first
            spy = D.c["SPY"].loc[lo:hi]
            for start in (1270, 2540, 12700):
                end, n, fees = F.sim(g, start, tier)
                end0 = F.sim(g, start, F.PLANS["no fees"])[0]
                rnd = []
                for k in range(60):
                    q = g[["t_in", "t_out"]].copy()
                    jj = np.array([rng.choice(sc[U[a]]) for a in q.t_in])
                    q["sym"], q["rank"] = jj, rng.random(len(q))
                    q["r_long"] = Cf[q.t_out.to_numpy(), jj] / D.C[q.t_in.to_numpy(), jj] - 1
                    rnd.append(F.sim(q.dropna(), start, tier)[0])
                c = lambda e: round(((e / start) ** (1 / yrs) - 1) * 100, 1)
                acct.append({"hold": H, "min_signals": N, "period": lab, "account £": round(start / 1.27),
                             "trades/yr": round(n / yrs), "strategy %/yr": c(end), "no fees %/yr": c(end0),
                             "random %/yr": c(np.median(rnd)), "beats random runs %": round((end > np.array(rnd)).mean() * 100),
                             "SPY %/yr": round(((spy.iloc[-1] / spy.iloc[0]) ** (1 / yrs) - 1) * 100, 1)})
        if N == 25:
            y = g0.groupby(g0.date.dt.year).agg(trades=("edge", "size"), days=("date", "nunique"),
                                                edge=("edge", "mean"), raw=("r_long", "mean"))
            y["hold"] = H
            yrrows.append(y.reset_index())
a, b, c_ = pd.DataFrame(rows), pd.concat(yrrows), pd.DataFrame(acct)
a.to_csv(OUT / "crowded_edge.csv", index=False)
b.to_csv(OUT / "crowded_by_year.csv", index=False)
c_.to_csv(OUT / "crowded_account.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(a.to_string(index=False))
print((b.assign(edge=(b.edge * 100).round(2), raw=(b.raw * 100).round(2))).to_string(index=False))
print(c_.to_string(index=False))
