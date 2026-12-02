"""Account simulation for chosen variants: GBP 1,000 cash account, 3 slots (~GBP 333 each), at most
one new position per stock, lowest RSI first when more signals than free slots. Entry at the open
after the signal, exit at the open the rule says. Fees: IBKR Tiered + slippage per trade size.
Marked to market at each close. Benchmarks: SPY buy-and-hold, and the same account taking random
eligible stocks on the same days with the same holding periods (20 runs).
"""
import sys

import numpy as np
import pandas as pd

from common import DESIGN_END, ETFS, OUT, earnings_near, fee_frac, load_daily, membership_mask

d = load_daily()
c, o, v = d["c"], d["o"], d["v"]
idx = c.index
T = len(idx)
stocks = [s for s in c.columns if s not in ETFS and s != "TJX"]
Cv, Ov = c[stocks].values, o[stocks].values
col = {s: i for i, s in enumerate(stocks)}
trades = pd.read_pickle(OUT.parents[2] / "data" / "cache" / "rsifg" / "trades.pkl")

mem = membership_mask(idx, pd.Index(stocks))
C = c[stocks]
elig = (mem & (C > 5) & ((C * v[stocks]).rolling(20).mean() > 10e6) & ~earnings_near(idx, pd.Index(stocks))).values


def simulate(tr: pd.DataFrame, start: str, end: str, capital=1000.0, slots=3, rng=None):
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)].copy()
    tr["e"] = idx.get_indexer(tr["date"]) + 1
    tr["x"] = np.minimum(tr["e"] + np.maximum(tr["held"], 1), T - 1)
    tr["j"] = tr["symbol"].map(col)
    by_day = {e: g.sort_values("rsi") for e, g in tr.groupby("e")}
    s0, s1 = idx.get_indexer([pd.Timestamp(start)], method="bfill")[0], idx.get_indexer([pd.Timestamp(end)], method="ffill")[0]
    cash, pos, eq, n = capital, [], [], 0
    for t in range(s0, s1 + 1):
        keep = []
        for p in pos:  # exits at today's open
            if p["x"] == t:
                px = Ov[t, p["j"]]
                if np.isnan(px):
                    px = p["last"]
                cash += p["sh"] * px - p["fee_out"]
            else:
                keep.append(p)
        pos = keep
        if t in by_day and len(pos) < slots:
            held_syms = {p["j"] for p in pos}
            g = by_day[t]
            for r in g.itertuples():
                if len(pos) >= slots:
                    break
                j = r.j
                if rng is not None:  # random-matched control: random eligible stock on the signal day
                    pool = np.flatnonzero(elig[t - 1])
                    j = int(rng.choice(pool))
                if j in held_syms or np.isnan(Ov[t, j]):
                    continue
                equity = cash + sum(p["sh"] * p["last"] for p in pos)
                size = min(max(equity / slots, 300.0), cash)  # GBP 300 floor per trade
                if size < 300:
                    continue
                px = Ov[t, j]
                sh = size / px  # fractional shares for the value sim; fees use whole-share maths
                fee = fee_frac(np.array([px]), size)[0] / 2 * size
                cash -= size + fee
                pos.append({"j": j, "sh": sh, "x": int(r.x), "last": px, "fee_out": fee})
                held_syms.add(j)
                n += 1
        for p in pos:
            if not np.isnan(Cv[t, p["j"]]):
                p["last"] = Cv[t, p["j"]]
        eq.append(cash + sum(p["sh"] * p["last"] for p in pos))
    eq = pd.Series(eq, index=idx[s0:s1 + 1])
    yrs = len(eq) / 252
    cagr = (eq.iloc[-1] / capital) ** (1 / yrs) - 1
    dd = (eq / eq.cummax() - 1).min()
    return {"cagr_%": round(100 * cagr, 1), "max_fall_%": round(100 * dd, 1), "trades_per_yr": round(n / yrs, 1)}, eq


def spy(start, end):
    s = c["SPY"].loc[start:end]
    yrs = len(s) / 252
    return round(100 * ((s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1), 1), round(100 * (s / s.cummax() - 1).min(), 1)


X = "RSI2>70 or close>5d avg, max 10d"
VARIANTS = [("RSI2<10", "any", "none", "fixed 5d"), ("RSI2<10", "F&G<45 fear", "none", "fixed 5d"),
            ("RSI2<10", "F&G<25 extreme fear", "none", "fixed 5d"), ("RSI14<30", "any", "above 200d", X),
            ("RSI14<30", "F&G<45 fear", "above 200d", X), ("RSI14<30", "F&G<25 extreme fear", "above 200d", X),
            ("RSI7<20", "F&G<25 extreme fear", "above 200d", X), ("RSI2<5", "F&G>75 extreme greed", "above 200d", "fixed 5d")]
PERIODS = {"design 2016-21": ("2016-03-01", DESIGN_END), "check 2022-Nov26": ("2022-01-01", "2026-11-30")}
rows = []
for k in VARIANTS:
    rec = dict(zip(["entry", "fear_greed", "trend", "exit"], k))
    for pn, (a, b) in PERIODS.items():
        res, _ = simulate(trades[k], a, b)
        rec |= {f"{pn} {m}": val for m, val in res.items()}
        rnd = [simulate(trades[k], a, b, rng=np.random.default_rng(s))[0]["cagr_%"] for s in range(5)]
        rec[f"{pn} random_cagr_%"] = round(float(np.mean(rnd)), 1)
        rec[f"{pn} SPY_cagr_%"], rec[f"{pn} SPY_max_fall_%"] = spy(a, b)
    rows.append(rec)
    print(rec, flush=True)
pd.DataFrame(rows).to_csv(OUT / "account.csv", index=False)
