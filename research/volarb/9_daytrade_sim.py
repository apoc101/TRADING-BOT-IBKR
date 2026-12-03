"""£1,000 account simulation for the day-trading candidates: three slots, enter at a set time of day,
sell at the close `k` days later (0 = same day). 60 random-pick runs per rule, plus random stocks at the same times.
Usage: python 9_daytrade_sim.py <dt_signals.pkl> <yahoo_json_dir>"""
import sys, pickle, numpy as np, pandas as pd
from common import yahoo
d = pickle.load(open(sys.argv[1], "rb")); c = d["c"]; idx = c.index; n = len(idx)
spy = yahoo(f"{sys.argv[2]}/SPY.json")["c"].reindex(idx).ffill()
START, SLOTS, SLIP = 1270.0, 3, 0.0005
RULES = [("0935", "up 5%+ on the day, earnings", 3), ("0935", "up 5%+ on the day, earnings", 2), ("0945", "up 3%+ on the day, earnings", 2),
         ("1000", "gapped up 3%+ at the open, earnings, still above the open", 3), ("1000", "up 3%+ on the day, earnings", 0),
         ("1000", "3%+ behind peers, no earnings", 0), ("1000", "3%+ behind peers, no earnings", 2),
         ("1000", "down 3%+ WITH peers (peers down 2%+), no earnings", 3), ("1000", "3%+ behind peers, no earnings, fear day", 2)]
def sim(M, G, EL, k, fee, seed, a, b, rnd):
    rng = np.random.default_rng(seed); i0, i1 = idx.searchsorted(pd.Timestamp(a)), idx.searchsorted(pd.Timestamp(b)) - 4
    cash = START; pos = []; eq = []; pn = []
    for t in range(i0, i1):
        free = SLOTS - len(pos)                      # slots still held from earlier days stay busy
        if free > 0 and M[t].any():
            cand = np.flatnonzero((EL[t] if rnd else M[t]) & ~np.isnan(G[t]))
            held = {p[0] for p in pos}; cand = [x for x in cand if x not in held]
            value = cash + sum(p[1] for p in pos)
            if cand:
                for col in rng.choice(cand, size=min(free, len(cand)), replace=False):
                    budget = min(value / SLOTS, cash)
                    if budget < 50: break
                    out = (budget - fee) * (1 - SLIP) * (1 + G[t, col]) * (1 - SLIP) - fee
                    cash -= budget; pos.append((col, budget, t + k, out)); pn.append(out / budget - 1)
        keep = []
        for p in pos:                                # sold at the close on the exit day
            if t >= p[2]: cash += p[3]
            else: keep.append(p)
        pos = keep; eq.append(cash + sum(p[1] for p in pos))
    eq = pd.Series(eq); yrs = len(eq) / 252
    return (eq.iloc[-1] / START) ** (1 / yrs) - 1, (eq / eq.cummax() - 1).min(), len(pn) / yrs, np.mean(pn) if pn else np.nan
PER = {"2016-20": ("2016-06-01", "2020-12-31"), "2021-25": ("2021-01-01", "2025-07-31")}
rows = []
for t, name, k in RULES:
    M = d["sig"][(t, name)].to_numpy(); EL = (d["elig"] & d["ent"][t].notna()).to_numpy()
    G = ((d["c5"] / d["ent"][t]) * (c.shift(-k) / c) - 1).to_numpy()
    for pn_, (a, b) in PER.items():
        R = np.array([sim(M, G, EL, k, 0.35, s, a, b, False) for s in range(60)]); Rr = np.array([sim(M, G, EL, k, 0.35, s, a, b, True) for s in range(60)])
        x = spy.loc[a:b]
        rows.append(dict(time=t, rule=name[:45], hold_days=k, period=pn_, yearly=round(np.median(R[:, 0]) * 100, 1), p10=round(np.percentile(R[:, 0], 10) * 100, 1),
                         p90=round(np.percentile(R[:, 0], 90) * 100, 1), worst_fall=round(np.median(R[:, 1]) * 100), trades_yr=round(np.median(R[:, 2])),
                         avg_trade=round(np.nanmedian(R[:, 3]) * 100, 2), random_same_times=round(np.median(Rr[:, 0]) * 100, 1),
                         beats_random=round((R[:, 0] > np.median(Rr[:, 0])).mean() * 100), spy=round(((x.iloc[-1] / x.iloc[0]) ** (252 / len(x)) - 1) * 100, 1)))
    print(pd.DataFrame(rows[-2:]).to_string(index=False, header=len(rows) == 2), flush=True)
pd.DataFrame(rows).to_csv("out_daytrade_sim.csv", index=False)
