"""Index core plus stress-day bounces, at account level on IBKR tiered fees.

The account holds SPY. On a "stress" day it sells a slice of SPY for each free slot and buys a stock showing
the quiet peer-bounce signal (5-day move 2+ sd below same-sector, similar-size peers, no loud day), holds it
H days, then puts the money back into SPY. Stress definitions:
  crowded25 / crowded15   25+ / 15+ stocks signal that day
  stormy                  SPY 20-day realised volatility in the top 15% of the last year
  always                  any day with a signal (SPY is just where idle money waits)
Delay 1 = cash account rule: sale money is usable the next day, so the buy happens one close later and
money coming back waits a day in cash. Delay 0 = switch at the same close (needs settled spare cash or margin).
Stocks are drawn at random from that day's signals (30 runs) and, as the control, at random from all
universe stocks on the same days. Fees: tiered on every order; slippage 0.05% a side on stocks, 0.01% on SPY.
"""
import importlib.util
import pickle
import sys

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT

spec = importlib.util.spec_from_file_location("peers", "6_peers.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
D, U, st, T = P.D, P.U, P.st, P.T
sc = np.array([D.col[x] for x in st])
Cf = pd.DataFrame(D.C[:, sc]).ffill().to_numpy()
z5, LOUD = pickle.load(open(CACHE / "size_peer_signals.pkl", "rb"))
SIG = (z5 < -2) & U & ~LOUD
NSIG = SIG.sum(1)
spy = D.c["SPY"].to_numpy()
vol20 = pd.Series(spy).pct_change().rolling(20).std()
VOLRANK = vol20.rolling(252).rank(pct=True).to_numpy()
STRESS = {"crowded25": NSIG >= 25, "crowded15": NSIG >= 15, "stormy": (VOLRANK >= 0.85) & (NSIG > 0),
          "always": NSIG > 0}
PX = 80.0


def fee(v: float, slip: float) -> float:
    return max(0.35, 0.0035 * v / PX) + 0.003 * v / PX + slip * v


def sim(lo: int, hi: int, stress: np.ndarray, H: int, K: int, start: float, delay: int, rng, control: bool):
    spy_units = (start - fee(start, 1e-4)) / spy[lo]
    cash, pending, intents, pos = 0.0, [], [], []          # pending: (day, amount); intents: (day, j, amount)
    switches, curve = 0, []
    for t in range(lo, hi + 1):
        cash += sum(a for d, a in pending if d <= t)
        pending = [(d, a) for d, a in pending if d > t]
        for p in [p for p in pos if p[0] <= t]:            # exits
            pos.remove(p)
            v = p[2] * Cf[t, p[1]]
            pending.append((t + delay, v - fee(v, 5e-4)))
        if delay == 0:
            cash += sum(a for d, a in pending if d <= t)
            pending = [(d, a) for d, a in pending if d > t]
        for it in [i for i in intents if i[0] <= t]:        # delayed buys
            intents.remove(it)
            v = it[2]
            cash -= v
            pos.append((t + H, it[1], (v - fee(v, 5e-4)) / Cf[t, it[1]]))
        equity = cash + sum(a for _, a in pending) + spy_units * spy[t] + sum(p[2] * Cf[t, p[1]] for p in pos)
        free = K - len(pos) - len(intents)
        if stress[t] and free > 0 and t + delay + H <= hi:
            held = {p[1] for p in pos} | {i[1] for i in intents}
            cand = np.flatnonzero(U[t] if control else SIG[t])
            cand = [j for j in cand if j not in held and not np.isnan(Cf[t, j])]
            n = min(free, len(cand)) if not control else min(free, int(NSIG[t]), len(cand))
            if n > 0:
                for j in rng.choice(cand, size=n, replace=False):
                    v = min(equity / K, cash + spy_units * spy[t])
                    if v < 50:
                        break
                    need = max(0.0, v - cash)               # sell SPY for what spare cash does not cover
                    if need > 0:
                        spy_units -= need / spy[t]
                        got = need - fee(need, 1e-4)
                        if delay:
                            pending.append((t + delay, got))
                            cash_now = v - need
                            cash -= cash_now
                            pending.append((t + delay, cash_now))
                            v = got + cash_now
                        else:
                            cash += got
                            v = min(v, cash)
                    if delay:
                        intents.append((t + delay, int(j), v))
                    else:
                        cash -= v
                        pos.append((t + H, int(j), (v - fee(v, 5e-4)) / Cf[t, j]))
                    switches += 1
        idle = cash - sum(i[2] for i in intents if i[0] <= t + 0) if delay == 0 else cash - 0
        if delay and intents:
            idle = 0.0                                      # cash is waiting for tomorrow's buys
        if idle > 50:                                       # money back into SPY
            spy_units += (idle - fee(idle, 1e-4)) / spy[t]
            cash -= idle
        curve.append(cash + sum(a for _, a in pending) + spy_units * spy[t] + sum(p[2] * Cf[t, p[1]] for p in pos))
    c = np.array(curve)
    return c[-1], switches, float((c / np.maximum.accumulate(c) - 1).min())


if __name__ == "__main__":
    rows = []
    idx = lambda d: int(np.searchsorted(D.dates, pd.Timestamp(d)))
    for lab, (a, b) in {"design 2017-2021": DESIGN, "check 2022-Nov 2025": CHECK}.items():
        lo, hi = idx(a), idx(b) - 1
        yrs = (D.dates[hi] - D.dates[lo]).days / 365.25
        spy_c = spy[lo:hi + 1]
        spy_yr = ((spy_c[-1] / spy_c[0]) ** (1 / yrs) - 1) * 100
        spy_dd = (spy_c / np.maximum.accumulate(spy_c) - 1).min() * 100
        for name, stress in STRESS.items():
            for H in (5, 10, 20):
                for delay in (1, 0):
                    for start, K in ((1270, 3), (12700, 3), (12700, 10)):
                        if delay == 0 and start == 1270:
                            continue
                        res = [sim(lo, hi, stress, H, K, start, delay, np.random.default_rng(s), False) for s in range(30)]
                        ctl = [sim(lo, hi, stress, H, K, start, delay, np.random.default_rng(100 + s), True) for s in range(30)]
                        g = lambda e: ((e / start) ** (1 / yrs) - 1) * 100
                        r = np.array([g(x[0]) for x in res])
                        cr = np.array([g(x[0]) for x in ctl])
                        rows.append({"stress": name, "hold": H, "delay": delay, "account £": round(start / 1.27), "slots": K,
                                     "period": lab, "switches/yr": round(np.mean([x[1] for x in res]) / yrs),
                                     "strategy %/yr": round(np.median(r), 1), "low": round(r.min(), 1), "high": round(r.max(), 1),
                                     "random stocks %/yr": round(np.median(cr), 1), "SPY %/yr": round(spy_yr, 1),
                                     "runs beating SPY %": round((r > spy_yr).mean() * 100),
                                     "worst fall %": round(np.median([x[2] for x in res]) * 100), "SPY worst fall %": round(spy_dd)})
            print(name, lab, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "core_overlay.csv", index=False)
    pd.set_option("display.width", 260, "display.max_rows", 500)
    print(df.to_string(index=False))
