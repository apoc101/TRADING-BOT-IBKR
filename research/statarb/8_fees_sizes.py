"""How much do fee plan and account size matter? Account-level runs of the best candidate
(quiet 5-day drop of 2+ sd against same-sector, similar-size peers), three equal slots, most stretched first.

Fee plans: IBKR fixed ($0.005/share, $1 minimum) and IBKR tiered ($0.0035/share, $0.35 minimum, plus about
$0.003/share exchange and clearing), both with 0.05% slippage per side; shares priced at $80 for the
per-share part. Benchmarks: the same account in SPY, and the same number of trades picked at random from
all universe stocks on the same days (median of 100 runs).
"""
import pickle
import sys

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, PANEL, SLIP, TAG, Data, score

PX = 80.0
PLANS = {"fixed $1 min": lambda v: max(1.0, 0.005 * v / PX) + SLIP * v,
         "tiered $0.35 min": lambda v: max(0.35, 0.0035 * v / PX) + 0.003 * v / PX + SLIP * v,
         "no fees": lambda v: 0.0}
SLOTS = 3


def sim(s: pd.DataFrame, start: float, fee) -> tuple[float, int, float]:
    """s: trades with t_in, t_out, sym, r_long, rank (lowest first)."""
    cash, open_, n, fees = start, [], 0, 0.0
    for t, g in s.sort_values("rank").groupby("t_in"):
        for p in [p for p in open_ if p[0] <= t]:
            open_.remove(p)
            f = fee(p[1])
            cash += p[1] - f
            fees += f
        held = {p[2] for p in open_}
        for r in g.itertuples():
            if len(open_) >= SLOTS or r.sym in held:
                continue
            size = min(cash, (cash + sum(p[3] for p in open_)) / SLOTS)
            if size < 50:
                break
            f = fee(size)
            cash -= size
            fees += f
            open_.append((r.t_out, (size - f) * (1 + r.r_long), r.sym, size))
            held.add(r.sym)
            n += 1
    return cash + sum(p[1] for p in open_), n, fees


def run(D: Data, s: pd.DataFrame, label: str, starts=(1270, 2540, 6350, 12700)) -> pd.DataFrame:
    rng = np.random.default_rng(0)
    U = D.univ.to_numpy()
    sc = np.array([D.col[x] for x in D.stocks])
    Cf = pd.DataFrame(D.C).ffill().to_numpy()
    rows = []
    for lab, (lo, hi) in {"design 2017-2021": DESIGN, "check 2022-Nov 2025": CHECK}.items():
        p = s[(s.date >= lo) & (s.date <= hi)]
        yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
        spy = D.c["SPY"].loc[lo:hi]
        spy_yr = ((spy.iloc[-1] / spy.iloc[0]) ** (1 / yrs) - 1) * 100
        # random benchmark: same entry days and holding times, random universe stock
        rnd_sets = []
        for k in range(100):
            q = p[["t_in", "t_out"]].copy()
            jj = np.array([rng.choice(sc[U[a]]) for a in q.t_in])
            q["sym"] = jj
            q["r_long"] = Cf[q.t_out.to_numpy(), jj] / D.C[q.t_in.to_numpy(), jj] - 1
            q["rank"] = rng.random(len(q))
            rnd_sets.append(q.dropna())
        for plan, fee in PLANS.items():
            for start in starts:
                end, n, fees = sim(p, start, fee)
                rnd = np.median([sim(q, start, fee)[0] for q in rnd_sets[:40 if start != starts[0] else 100]])
                cagr = lambda e: round(((e / start) ** (1 / yrs) - 1) * 100, 1)
                rows.append({"test": label, "period": lab, "fees": plan, "account £": round(start / 1.27),
                             "trade £": round(start / 1.27 / SLOTS), "trades/yr": round(n / yrs),
                             "strategy %/yr": cagr(end), "random stocks %/yr": cagr(rnd),
                             "SPY %/yr": round(spy_yr, 1), "fees % of account/yr": round(fees / yrs / start * 100, 1)})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    D = Data()
    keep = pickle.load(open(CACHE / f"peer_trades{TAG}.pkl", "rb"))
    s = keep[("size", 2.0, "buy")]
    s = s[~s.loud].copy()
    s["rank"] = np.random.default_rng(1).random(len(s))     # signals are all 2+ sd; take them in random order
    df = run(D, s, ("small and mid caps" if PANEL == "smid" else "S&P 500") + ", quiet drop vs similar-size peers")
    df.to_csv(OUT / f"fees_sizes{TAG}.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500)
    print(df.drop(columns="test").to_string(index=False))
