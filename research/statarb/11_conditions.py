"""When is the quiet peer bounce strongest, and does holding longer keep the edge with fewer trades?

Signal as before: quiet 5-day drop of 2+ sd against same-sector, similar-size peers (S&P 500 panel).
One trade per stock at a time, bought at the signal close, held a fixed 5, 10 or 20 days.
Conditions known at entry: SPY 20-day realised volatility ranked against the last year, SPY 5-day return,
how stretched the stock is, how many stocks signal that day, the stock's own 60-day volatility rank.
Edge = return minus the average universe stock over the same days; t clustered by entry day.
"""
import importlib.util
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, tstat

spec = importlib.util.spec_from_file_location("peers", "6_peers.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
D, U, st, T = P.D, P.U, P.st, P.T
sc = np.array([D.col[x] for x in st])
C = D.C[:, sc]
Cf = pd.DataFrame(C).ffill().to_numpy()
z5, LOUD = pickle.load(open(CACHE / "size_peer_signals.pkl", "rb"))

spy = D.c["SPY"]
vol20 = spy.pct_change().rolling(20).std() * np.sqrt(252)
VOLRANK = vol20.rolling(252).rank(pct=True).to_numpy()            # 1 = most volatile of the last year
SPY5 = spy.pct_change(5).to_numpy()
own = pd.DataFrame(D.ret[st].to_numpy()).rolling(60).std()
OWNRANK = own.rank(axis=1, pct=True).to_numpy()                   # 1 = most volatile stock that day
sig = (z5 < -2) & U & ~LOUD
NSIG = sig.sum(1)


def build(H: int) -> pd.DataFrame:
    rows = []
    for j in range(len(st)):
        free = 0
        for t in np.flatnonzero(sig[:, j]):
            if t < free or t + H >= T:
                continue
            free = t + H
            rows.append((t, t + H, j))
    df = pd.DataFrame(rows, columns=["t_in", "t_out", "j"])
    df["sym"] = np.array(st)[df.j]
    df["r_long"] = Cf[df.t_out, df.j] / C[df.t_in, df.j] - 1
    with np.errstate(invalid="ignore"):
        mk = {(a, b): np.nanmean(np.where(U[a], Cf[b] / C[a] - 1, np.nan)) for a, b in set(zip(df.t_in, df.t_out))}
    df["edge"] = df.r_long - [mk[k] for k in zip(df.t_in, df.t_out)]
    df["date"] = D.dates[df.t_in]
    df["z"] = z5[df.t_in, df.j]
    df["volrank"] = VOLRANK[df.t_in]
    df["spy5"] = SPY5[df.t_in]
    df["nsig"] = NSIG[df.t_in]
    df["ownrank"] = OWNRANK[df.t_in, df.j]
    return df.dropna(subset=["r_long", "edge", "volrank"])


if __name__ == "__main__":
    rows = []
    trades = {H: build(H) for H in (5, 10, 20)}
    pickle.dump(trades, open(CACHE / "cond_trades.pkl", "wb"))
    CUTS = {
        "all": lambda d: d.z < 0,
        "market vol: calm third": lambda d: d.volrank < 1 / 3,
        "market vol: middle third": lambda d: (d.volrank >= 1 / 3) & (d.volrank < 2 / 3),
        "market vol: stormy third": lambda d: d.volrank >= 2 / 3,
        "market vol: top 15%": lambda d: d.volrank >= 0.85,
        "SPY fell 2%+ in 5 days": lambda d: d.spy5 < -0.02,
        "SPY flat (-2% to +2%)": lambda d: (d.spy5 >= -0.02) & (d.spy5 <= 0.02),
        "SPY rose 2%+ in 5 days": lambda d: d.spy5 > 0.02,
        "stretch 2 to 2.5 sd": lambda d: d.z > -2.5,
        "stretch 2.5 to 3 sd": lambda d: (d.z <= -2.5) & (d.z > -3),
        "stretch beyond 3 sd": lambda d: d.z <= -3,
        "few signals that day (under 10)": lambda d: d.nsig < 10,
        "many signals that day (25+)": lambda d: d.nsig >= 25,
        "calm stocks (bottom third)": lambda d: d.ownrank < 1 / 3,
        "wild stocks (top third)": lambda d: d.ownrank >= 2 / 3,
        "stormy market + wild stock": lambda d: (d.volrank >= 2 / 3) & (d.ownrank >= 2 / 3),
        "stormy market + SPY fell 2%+": lambda d: (d.volrank >= 2 / 3) & (d.spy5 < -0.02),
    }
    for H, df in trades.items():
        for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
            p = df[(df.date >= lo) & (df.date <= hi)]
            yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
            for name, f in CUTS.items():
                g = p[f(p)]
                if len(g) < 30:
                    continue
                rows.append(dict(hold=H, cut=name, period=lab, trades=len(g), per_year=round(len(g) / yrs),
                                 raw=round(g.r_long.mean() * 100, 2), edge=round(g.edge.mean() * 100, 2),
                                 t=round(tstat(g.edge, g.date), 2), win=round((g.edge > 0).mean() * 100, 1)))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "conditions.csv", index=False)
    w = out.pivot_table(index=["hold", "cut"], columns="period", values=["edge", "t", "per_year"], sort=False)
    pd.set_option("display.width", 250, "display.max_rows", 500)
    print(w[[("edge", "design"), ("t", "design"), ("edge", "check"), ("t", "check"), ("per_year", "check")]].to_string())
