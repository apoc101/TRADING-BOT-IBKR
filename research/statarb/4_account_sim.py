"""£1,000 account run of the best-looking variant (s-score long only) against random entries and SPY.

Three slots of a third of the account each; each day free slots take the most stretched signals
(or random universe stocks for the benchmark), same exits, IBKR $1 minimum fee plus slippage per order.
Also prints the edge over random per trade with a day-clustered t-stat.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, MIN_FEE, OUT, SLIP, Data, score, tstat

D = Data()
res = pickle.load(open(CACHE / "trades.pkl", "rb"))
S = pickle.load(open(CACHE / "signals.pkl", "rb"))[0]
START_USD, SLOTS = 1270.0, 3


def sim(tr: pd.DataFrame, lo: str, hi: str, rank: pd.Series | None, seed: int = 0) -> tuple[float, int, float]:
    s = score(D, tr)
    s = s[(s.date >= lo) & (s.date <= hi)].copy()
    rng = np.random.default_rng(seed)
    s["rank"] = rank.reindex(s.index) if rank is not None else rng.random(len(s))
    cash, open_, n, fees = START_USD, [], 0, 0.0
    for t, g in s.sort_values("rank").groupby("t_in"):
        for p in [p for p in open_ if p[0] <= t]:
            open_.remove(p)
            f = MIN_FEE + SLIP * p[1]
            cash += p[1] - f
            fees += f
        held = {p[2] for p in open_}
        for r in g.itertuples():
            if len(open_) >= SLOTS or r.sym in held:
                continue
            equity = cash + sum(p[3] for p in open_)
            size = min(cash, equity / SLOTS)
            if size < 100:
                break
            f = MIN_FEE + SLIP * size
            cash -= size
            fees += f
            open_.append((r.t_out, (size - f) * (1 + r.r_long), r.sym, size))
            held.add(r.sym)
            n += 1
    return cash + sum(p[1] for p in open_), n, fees


if __name__ == "__main__":
    rows = []
    for name in ["sscore -1.25", "sscore -2.0", "resid5 -3.0", "pairs dist top20", "pairs coint top20"]:
        tr = res[name]
        for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
            s = score(D, tr)
            s = s[(s.date >= lo) & (s.date <= hi)]
            # edge over random: each trade minus the average universe stock over the same days
            U = D.univ.to_numpy()
            Cf = pd.DataFrame(D.C).ffill().to_numpy()
            sc = np.array([D.col[x] for x in D.stocks])
            mk = np.array([np.nanmean(Cf[b, sc[U[a]]] / D.C[a, sc[U[a]]] - 1) for a, b in zip(s.t_in, s.t_out)])
            ex = s.r_long - mk
            rows.append(dict(strategy=name, period=lab, trades=len(s), edge_vs_market=round(ex.mean() * 100, 3),
                             t=round(tstat(ex, s.date), 2)))
    e = pd.DataFrame(rows)
    print(e.to_string(index=False))
    e.to_csv(OUT / "edge_vs_market.csv", index=False)

    tr = res["sscore -1.25"]
    sc_ = score(D, tr)
    rank = pd.Series(S.to_numpy()[sc_.t_in, [S.columns.get_loc(x) for x in sc_.sym]], index=sc_.index)
    # benchmark: every universe stock is a candidate each day, held 12 days
    rows = []
    spy = D.c["SPY"]
    for lab, (lo, hi) in {"design 2017-2021": DESIGN, "check 2022-Nov 2025": CHECK}.items():
        end, n, fees = sim(tr, lo, hi, rank)
        rnd = [sim(tr, lo, hi, None, seed=k)[0] for k in range(200)]   # same signals, random pick among them
        yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
        w = spy.loc[lo:hi]
        rows.append({"period": lab, "strategy end $": round(end), "strategy %/yr": round(((end / START_USD) ** (1 / yrs) - 1) * 100, 1),
                     "trades": n, "fees $": round(fees),
                     "random pick of signals, median end $": round(float(np.median(rnd))),
                     "SPY buy and hold end $": round(START_USD * w.iloc[-1] / w.iloc[0]),
                     "SPY %/yr": round(((w.iloc[-1] / w.iloc[0]) ** (1 / yrs) - 1) * 100, 1)})
    a = pd.DataFrame(rows)
    print(a.T.to_string())
    a.to_csv(OUT / "account_sim.csv", index=False)
