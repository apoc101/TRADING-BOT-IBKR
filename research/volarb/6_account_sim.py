"""£1,000 account simulation for the round-2 lead candidates. Three slots of a third of the account each;
signals known at the close, bought at the next open, sold at the close after `hold` days.
Signals are picked at random when there are more than free slots, so each rule is run 200 times.
Usage: python 6_account_sim.py <signals.pkl> <yahoo_json_dir> [out.csv] [holds e.g. 3,5] [fees e.g. 0.35] [rule name filter]"""
import sys, pickle, numpy as np, pandas as pd
from common import yahoo
d = pickle.load(open(sys.argv[1], "rb")); o, c, elig = d["o"], d["c"], d["elig"]
O, C = o.to_numpy(), c.to_numpy(); idx = c.index; n = len(idx)
spy = yahoo(f"{sys.argv[2]}/SPY.json")["c"].reindex(idx).ffill()
START = 1270.0; SLOTS = 3; SLIP = 0.0005
def sim(mask, hold, min_fee, seed, a, b, random_pick=None):
    rng = np.random.default_rng(seed); M = mask.to_numpy(); EL = elig.to_numpy()
    i0, i1 = idx.searchsorted(pd.Timestamp(a)), idx.searchsorted(pd.Timestamp(b))
    cash = START; pos = []   # (col, shares, exit_i)
    eq = []; ntr = 0; pnl = []
    for t in range(i0, i1):
        # exits at today's close
        keep = []
        for col, sh, ex, cost in pos:
            px = C[t, col]
            if t >= ex or np.isnan(px):
                if np.isnan(px): px = C[:t + 1, col][~np.isnan(C[:t + 1, col])][-1]
                val = sh * px * (1 - SLIP) - max(min_fee, 0.0035 * sh)
                cash += val; pnl.append(val / cost - 1); ntr += 1
            else: keep.append((col, sh, ex, cost))
        pos = keep
        value = cash + sum(sh * (C[t, col] if not np.isnan(C[t, col]) else 0) for col, sh, ex, cost in pos)
        eq.append(value)
        # entries at tomorrow's open from today's signals
        free = SLOTS - len(pos)
        if free > 0 and t + 1 < n:
            cand = np.flatnonzero(M[t] if random_pick is None else EL[t])
            if random_pick is not None and not M[t].any(): cand = cand[:0]   # matched timing: only enter on days the rule had a signal
            held = {p_[0] for p_ in pos}
            cand = [x for x in cand if x not in held and not np.isnan(O[t + 1, x])]
            if cand:
                for col in rng.choice(cand, size=min(free, len(cand)), replace=False):
                    budget = min(value / SLOTS, cash)
                    if budget < 50: break
                    fee = max(min_fee, 0.0035 * budget / O[t + 1, col])
                    sh = (budget - fee) / (O[t + 1, col] * (1 + SLIP))
                    cash -= budget; pos.append((col, sh, t + hold, budget))
    eq = pd.Series(eq, index=idx[i0:i1]); yrs = len(eq) / 252
    return eq.iloc[-1], (eq.iloc[-1] / START) ** (1 / yrs) - 1, (eq / eq.cummax() - 1).min(), ntr, np.mean(pnl) if pnl else np.nan
PER = {"2016-2020": ("2016-06-01", "2020-12-31"), "2021-Jul25": ("2021-01-01", "2025-07-31")}
rows = []
OUTF = sys.argv[3] if len(sys.argv) > 3 else "out_account_sim.csv"
HOLDS = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else [5, 10]
FEES = [float(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else [0.35, 1.0]
WANT = sys.argv[6].split("|") if len(sys.argv) > 6 else None
for name, mask in d["sig"].items():
    if WANT and not any(w == (name if isinstance(name, str) else " @ ".join(name)) for w in WANT): continue
    for hold in HOLDS:
        for fee in FEES:
            for pn, (a, b) in PER.items():
                R = np.array([sim(mask, hold, fee, s, a, b) for s in range(60)])
                Rr = np.array([sim(mask, hold, fee, s, a, b, random_pick=True) for s in range(60)])
                s0, s1 = spy.loc[a:b].iloc[0], spy.loc[a:b].iloc[-1]; yrs = len(spy.loc[a:b]) / 252
                rows.append(dict(rule=name if isinstance(name, str) else " @ ".join(name), hold=hold, min_fee=fee, period=pn, cagr_med=round(np.median(R[:, 1]) * 100, 1), cagr_p10=round(np.percentile(R[:, 1], 10) * 100, 1),
                                 cagr_p90=round(np.percentile(R[:, 1], 90) * 100, 1), worst_fall_med=round(np.median(R[:, 2]) * 100), trades_yr=round(np.median(R[:, 3]) / yrs),
                                 avg_trade=round(np.nanmedian(R[:, 4]) * 100, 2), random_same_days_cagr=round(np.median(Rr[:, 1]) * 100, 1),
                                 beats_random_runs=round((R[:, 1] > np.median(Rr[:, 1])).mean() * 100), spy_cagr=round(((s1 / s0) ** (1 / yrs) - 1) * 100, 1)))
        print(pd.DataFrame(rows[-2 * len(FEES):]).to_string(index=False, header=False), flush=True)
pd.DataFrame(rows).to_csv(OUTF, index=False)
