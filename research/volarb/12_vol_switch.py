"""Volatility as the switch. The account holds SPY in three equal slots. When the market is in a stress state and a
stat arb bounce signal fires, a slot sells SPY, buys the stock at the next open, holds `hold` days, then goes back to SPY.
Costs: 0.1% a side on every stock and SPY order. 60 random-pick runs. Also writes the daily regime series.
Usage: python 12_vol_switch.py <daily_signals.pkl> <yahoo_json_dir> <regime_out.csv>"""
import sys, pickle, numpy as np, pandas as pd
from common import yahoo
d = pickle.load(open(sys.argv[1], "rb")); o, c = d["o"], d["c"]; idx = c.index; n = len(idx)
YD = sys.argv[2]
spy = yahoo(f"{YD}/SPY.json").reindex(idx).ffill(); vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(idx).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(idx).ffill()
rv10 = np.log(spy["c"]).diff().rolling(10).std() * 252 ** .5 * 100
reg = pd.DataFrame({"vix": vix, "vix3m": v3, "vix_over_vix3m": (vix / v3).round(4), "spy_realised_vol_10d": rv10.round(2),
                    "state": np.select([vix >= 30, vix >= 25, vix > v3, vix >= 20], ["panic", "stress", "stress", "elevated"], "calm")})
reg.to_csv(sys.argv[3], index_label="date")
O, C = o.to_numpy(), c.to_numpy(); SO, SC = spy["o"].to_numpy(), spy["c"].to_numpy()
COST = 0.001; SLOTS = 3
def run(M, hold, seed, i0, i1, core=True):
    rng = np.random.default_rng(seed); val = np.full(SLOTS, 1 / SLOTS); busy = np.zeros(SLOTS, int); col = np.full(SLOTS, -1); eq = []; ntr = 0
    for t in range(i0, i1):
        # mark to today's close
        for s in range(SLOTS):
            if col[s] >= 0:
                p0, p1 = C[t - 1, col[s]], C[t, col[s]]
                if not (np.isnan(p0) or np.isnan(p1)): val[s] *= p1 / p0
                if t >= busy[s]: val[s] *= (1 - COST) * ((1 - COST) if core else 1); col[s] = -1      # sell stock, buy SPY back at the close
            elif core: val[s] *= SC[t] / SC[t - 1]
        eq.append(val.sum())
        cand = np.flatnonzero(M[t]) if t + 1 < n else []
        free = [s for s in range(SLOTS) if col[s] < 0]
        if len(cand) and free:
            cand = [x for x in cand if x not in set(col) and not np.isnan(O[t + 1, x]) and not np.isnan(C[t + 1, x])]
            pick = rng.choice(cand, size=min(len(free), len(cand)), replace=False) if cand else []
            for s, x in zip(free, pick):
                # tomorrow: SPY sold at the open, stock bought at the open; first day's move is open to close
                if core: val[s] *= SO[t + 1] / SC[t] * (1 - COST)
                val[s] *= (1 - COST) * C[t + 1, x] / O[t + 1, x]
                col[s] = x; busy[s] = t + hold; ntr += 1
                # undo the double count: the marking loop tomorrow would apply close-to-close, so pre-divide
                val[s] /= C[t + 1, x] / C[t, x] if not np.isnan(C[t, x]) else 1
    eq = pd.Series(eq); yrs = len(eq) / 252
    return eq.iloc[-1] ** (1 / yrs) - 1, (eq / eq.cummax() - 1).min(), ntr / yrs
PER = {"2016-20": ("2016-06-01", "2020-12-31"), "2021-25": ("2021-01-01", "2025-07-31"), "whole": ("2016-06-01", "2025-07-31")}
rows = []
for key in [("5-day drop 2 sd behind peers", "VIX over 30"), ("5-day drop 2 sd behind peers", "VIX over 25"), ("5-day drop 2 sd behind peers", "VIX above VIX3M"),
            ("5-day drop 2 sd behind peers", "VIX over 20"), ("5-day drop 2 sd behind peers", "any day"), ("any stock", "VIX over 30"), ("any stock", "VIX over 25")]:
    M = d["sig"][key].to_numpy()
    for hold in (3, 5):
        for pn, (a, b) in PER.items():
            i0, i1 = idx.searchsorted(pd.Timestamp(a)) + 1, idx.searchsorted(pd.Timestamp(b)) - 6
            R = np.array([run(M, hold, s, i0, i1) for s in range(40)]); Rc = np.array([run(M, hold, s, i0, i1, core=False) for s in range(40)])
            x = pd.Series(SC[i0:i1]); yrs = len(x) / 252
            rows.append(dict(rule=" @ ".join(key), hold=hold, period=pn, with_spy_core=round(np.median(R[:, 0]) * 100, 1), p10=round(np.percentile(R[:, 0], 10) * 100, 1),
                             p90=round(np.percentile(R[:, 0], 90) * 100, 1), worst_fall=round(np.median(R[:, 1]) * 100), trades_yr=round(np.median(R[:, 2])),
                             cash_core=round(np.median(Rc[:, 0]) * 100, 1), cash_core_fall=round(np.median(Rc[:, 1]) * 100),
                             spy=round(((x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1) * 100, 1), spy_fall=round((x / x.cummax() - 1).min() * 100),
                             beat_spy_runs=round((R[:, 0] > (x.iloc[-1] / x.iloc[0]) ** (1 / yrs) - 1).mean() * 100)))
        print(pd.DataFrame(rows[-3:]).to_string(index=False, header=len(rows) == 3), flush=True)
pd.DataFrame(rows).to_csv("out_vol_switch.csv", index=False)
