"""James's benchmark account (set 5 Dec 2026), so ideas compare like for like with the movers lab's crash short.

GBP 2,000 on the first trading day of 2023, plus GBP 250 on the first trading day of every later month.
Each position takes 5% of equity (cash + open stakes at cost) at the entry open; at most 5 open at once.
IBKR Tiered is re-priced at the real position size (trade nets assume $500 a trade). Positions are marked to
market at each close for the worst fall. Benchmark from the movers lab (research/movers/crash_short_deposits.py):
GBP 36,825 on 4 Dec 2026 (13,750 paid in, worst fall 26%); GBP 15,694 at end Nov 2025 on 10,500 paid in.

Inside the research loop this runs on test years only (entries before HOLDOUT_START): the holdout stays shut,
so the like-for-like number is the end-Nov-2025 value.

Usage: python research/autolab/deposit_sim.py [family ...]   # default: the crash-odds ideas + benchmark rule
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from engine import HOLDOUT_START, TRADE_USD, fees_pct  # noqa: E402

FX = 1.27
START = "2023-01-01"
BENCH_NOV25 = (15694.0, 10500.0)


def deposit_sim(mkt, trades: pd.DataFrame, side: int, start=START, end=HOLDOUT_START,
                gbp=2000.0, dep=250.0, frac=0.05, slots=5, fx=FX) -> dict:
    if trades.empty:
        return {"end": gbp, "paid_in": gbp, "gain": 0.0, "worst_fall": 0.0, "taken": 0}
    t0, t1 = mkt.idx(start), mkt.idx(end)
    tr = trades[(trades["ti"] + 1 >= t0) & (trades["ti"] + 1 < t1)].sort_values("ti")
    ei = tr["ti"].to_numpy() + 1
    xi = np.maximum(tr["ti"].to_numpy() + tr["days"].to_numpy(), ei)
    ni = tr["ni"].to_numpy()
    net = tr["net"].to_numpy()
    sides = tr["side"].to_numpy() if "side" in tr else None      # mixed long/short books
    raw = mkt.rc[tr["ti"].to_numpy(), ni]
    raw = np.where(np.isfinite(raw) & (raw > 0), raw, mkt.o[ei, ni])
    by_day: dict[int, list[int]] = {}
    for k, e in enumerate(ei):
        by_day.setdefault(int(e), []).append(k)

    cash, paid, last_m = gbp, gbp, None
    open_pos: list[tuple[int, float, int]] = []   # (exit index, stake GBP, trade k)
    curve, taken, pnl = [], 0, []
    last_day = int(min(max(xi.max(), t1 - 1), mkt.T - 1))
    for d in range(t0, last_day + 1):
        m = (mkt.dates[d].year, mkt.dates[d].month)
        if last_m is not None and m != last_m and d < t1:
            cash += dep; paid += dep
        last_m = m
        for k in by_day.get(d, []):
            if len(open_pos) >= slots:
                continue
            equity = cash + sum(s for _, s, _ in open_pos)
            stake = frac * equity
            if stake < 20 or stake > cash:
                continue
            adj = fees_pct(np.array([raw[k]]), TRADE_USD)[0] - fees_pct(np.array([raw[k]]), stake * fx)[0]
            cash -= stake
            open_pos.append((int(xi[k]), stake, k))
            pnl.append((k, stake, net[k] + adj))
            taken += 1
        mark = cash
        still = []
        r_by_k = {k: r for k, _, r in pnl}
        for x, s, k in open_pos:
            if x <= d:
                cash += s * (1 + r_by_k[k]); mark += s * (1 + r_by_k[k])
            else:
                c = mkt.c[d, ni[k]]; e = mkt.o[ei[k], ni[k]]
                sd = sides[k] if sides is not None else side
                r = sd * (c / e - 1) if np.isfinite(c) and e > 0 else 0.0
                mark += s * (1 + r)
                still.append((x, s, k))
        open_pos = still
        curve.append(mark)
    curve = np.array(curve)
    fall = float((curve / np.maximum.accumulate(curve) - 1).min())
    gains = np.array([s * r for _, s, r in pnl])
    return {"end": float(curve[-1]), "paid_in": paid, "gain": float(curve[-1] - paid), "worst_fall": fall,
            "taken": taken, "worst_trade_gbp": float(gains.min()) if len(gains) else 0.0,
            "best5_share": float(np.sort(gains)[-5:].sum() / gains.sum()) if gains.sum() > 0 else None,
            "end_date": str(mkt.dates[last_day].date())}


def main():
    from data import build_panel, funds
    from engine import Market
    from families import BY_NAME
    from scenario_report import _oos_from_picks
    mkt = Market(build_panel(1e9), funds())
    want = set(sys.argv[1:]) or {"crash_odds_short", "crash_odds_short_v2"}
    rows = [json.loads(l) for l in open(HERE / "ledger" / "ideas.jsonl")]
    out = {}
    for r in rows:
        if r.get("family") not in want or not r.get("picks"):
            continue
        fam = BY_NAME[r["family"]]
        oos = _oos_from_picks(mkt, fam, r["tier"], r["picks"])
        out[f"{r['family']} {r['tier']} (walk-forward picks)"] = deposit_sim(mkt, oos, r["side"])
    if "crash_odds_short" in want:
        fam = BY_NAME["crash_odds_short"]
        p = {"min_odds": 0.03, "hold": 5, "stop": None}
        tr = fam.trades(mkt, "small", p, None, HOLDOUT_START)
        out["benchmark rule on loop refits (3%+, hold 5, small)"] = deposit_sim(mkt, tr, -1)
    for k, v in out.items():
        print(f"{k:58s} end £{v['end']:,.0f} paid £{v['paid_in']:,.0f} gain £{v['gain']:,.0f} "
              f"fall {v['worst_fall']:.0%} taken {v['taken']} worst £{v['worst_trade_gbp']:,.0f} "
              f"best5 {v['best5_share'] if v['best5_share'] is None else round(v['best5_share'], 2)}")
    print(f"movers benchmark at end Nov 2025: £{BENCH_NOV25[0]:,.0f} on £{BENCH_NOV25[1]:,.0f} paid in")
    (HERE / "reports").mkdir(exist_ok=True)
    (HERE / "reports" / "deposit_sim.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
