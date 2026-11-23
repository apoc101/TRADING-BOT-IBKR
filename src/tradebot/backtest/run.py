"""Run the daily history test and print the results against the pass marks.

    python -m tradebot.backtest.run                 # history test, holdout stays hidden
    python -m tradebot.backtest.run --holdout       # the one-off unseen-data test

The last `holdout_months` of data are cut off before anything is computed
unless --holdout is given. Only use --holdout once the rules are final.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.backtest import metrics, outcomes
from tradebot.backtest.simulate import Result, Settings, simulate
from tradebot.config import load_rulebook
from tradebot.data import yahoo
from tradebot.scoring.engine import Panel, build_panel

RESULTS = yahoo.ROOT / "results"


def random_runs(panel: Panel, out, rules: dict, st: Settings, real: Result, n: int, seed: int = 7) -> pd.DataFrame:
    """Same account, same exits, same number of buys, but random stocks on random days."""
    dates = panel.close.index
    t0 = int(np.searchsorted(dates, pd.Timestamp(st.start)))
    counts = np.zeros(len(dates), dtype=int)
    per_day = real.trades.groupby("entry_date").size()
    counts[dates.get_indexer(per_day.index) - 1] = per_day.to_numpy()   # signal day = day before entry
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        plan = counts.copy()
        plan[t0:-1] = rng.permutation(plan[t0:-1])
        rows.append(metrics.summarise(simulate(panel, out, rules, st, random_plan=(plan, rng))))
    return pd.DataFrame(rows)


def percentile(value: float, sample: pd.Series) -> float:
    return float((sample < value).mean() * 100)


def signal_study(panel: Panel, out, rules: dict, start: str, round_trip_cost: float) -> pd.DataFrame:
    """Every possible trade, ignoring the account: does a higher score mean a better trade?"""
    dates = panel.close.index
    t0 = int(np.searchsorted(dates, pd.Timestamp(start)))
    R = out.gross_return - round_trip_cost
    ok = panel.eligible.to_numpy() & out.valid & ~panel.is_lse.to_numpy()[None, :]
    ok[:t0] = False
    sc, kind = panel.score.to_numpy(), panel.setup_kind.to_numpy()
    weak = panel.weak_market.to_numpy()[:, None] & np.ones_like(ok)
    g, uni = rules["gates"]["weak_market"], rules["universe"]["us_core"]
    signal = ok & np.where(weak, sc >= g["score_threshold"], sc >= uni["score_threshold"])
    groups = {"Every tradeable stock, every day": ok, "Rulebook buy signals": signal,
              "Score under 50": ok & (sc < 50), "Score 50 to 69": ok & (sc >= 50) & (sc < 70),
              "Score 70 to 79": ok & (sc >= 70) & (sc < 80), "Score 80 to 89": ok & (sc >= 80) & (sc < 90),
              "Score 90 and over": ok & (sc >= 90),
              "Dip setup": ok & (kind == 1), "Breakout setup": ok & (kind == 2),
              "Strong market": ok & ~weak, "Weak market": ok & weak}
    for name, pts in panel.checks.items():
        v = pts.to_numpy()
        groups[f"Check passed in full: {name}"] = ok & (v == np.nanmax(v))
    rows = []
    for name, m in groups.items():
        r = R[m]
        rows.append({"group": name, "trades": int(m.sum()), "avg_trade_pct": round(r.mean() * 100, 3),
                     "win_rate_pct": round((r > 0).mean() * 100, 1),
                     "profit_factor": round(r[r > 0].sum() / -r[r <= 0].sum(), 2)})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", action="store_true", help="run on the hidden last 12 months (one-off)")
    ap.add_argument("--random-runs", type=int, default=200)
    ap.add_argument("--start-gbp", type=float, default=1000)
    args = ap.parse_args()

    rules = load_rulebook()
    data = yahoo.load()
    last = data["Close"][yahoo.MARKET].dropna().index[-1]
    cut = last - pd.DateOffset(months=rules["pass_marks"]["holdout_months"])
    if args.holdout:
        end, start, label = None, str((cut + pd.Timedelta(days=1)).date()), "holdout"
    else:
        end, label = str(cut.date()), "history"
        start = str((cut - pd.DateOffset(years=10)).date())
    panel = build_panel(data, rules, end=end)
    out = outcomes.compute(panel, rules)
    base = Settings(start_gbp=args.start_gbp, start=start)

    variants = {
        "Rulebook as written": base,
        "Starting with £500": replace(base, start_gbp=500),
        "Starting with £10,000": replace(base, start_gbp=10_000),
        "No 3x or inverse trackers": replace(base, allow_leveraged=False, allow_inverse=False),
        "No weak-market gate": replace(base, use_weak_market_gate=False),
        "Only buy when a setup is present": replace(base, require_setup=True),
        "No pause or stop levels": replace(base, use_risk_limits=False),
        "Stop level never restarted": replace(base, restart_after_days=None),
    }
    results = {name: simulate(panel, out, rules, st) for name, st in variants.items()}
    summary = pd.DataFrame({name: metrics.summarise(r) for name, r in results.items()}).T
    main_res, main_sum = results["Rulebook as written"], metrics.summarise(results["Rulebook as written"])

    rnd = random_runs(panel, out, rules, base, main_res, args.random_runs)
    pct = {k: percentile(main_sum[k], rnd[k]) for k in ["avg_trade_pct", "profit_factor", "total_return_pct"]}
    marks = metrics.pass_marks(main_sum, pct["avg_trade_pct"], rules)
    study = signal_study(panel, out, rules, start, round_trip_cost=0.0032)
    spy = data["Close"][yahoo.MARKET].reindex(main_res.equity.index)

    pd.set_option("display.width", 220, "display.max_columns", 30)
    print(f"\n=== {label}: {start} to {panel.close.index[-1].date()} ===\n")
    print(marks.to_string(index=False), "\n")
    print(summary.to_string(), "\n")
    print(metrics.by_year(main_res).to_string(), "\n")
    print("Random-entry runs:", rnd[["avg_trade_pct", "profit_factor", "total_return_pct", "max_drawdown_pct"]]
          .describe().loc[["mean", "5%" if False else "min", "50%", "max"]].round(2).to_string(), "\n", pct, "\n")
    print(study.to_string(index=False), "\n")
    print("S&P 500 buy and hold over the same period: "
          f"{(spy.iloc[-1] / spy.iloc[0] - 1) * 100:.0f}%")

    folder = RESULTS / label
    folder.mkdir(parents=True, exist_ok=True)
    marks.to_csv(folder / "pass_marks.csv", index=False)
    summary.to_csv(folder / "variants.csv")
    metrics.by_year(main_res).to_csv(folder / "by_year.csv")
    study.to_csv(folder / "signal_study.csv", index=False)
    rnd.to_csv(folder / "random_runs.csv", index=False)
    main_res.trades.to_csv(folder / "trades.csv", index=False)
    pd.DataFrame({"account_usd": main_res.equity, "spy": spy}).to_csv(folder / "equity.csv")
    (folder / "meta.json").write_text(json.dumps({
        "period": [start, str(panel.close.index[-1].date())], "random_percentiles": pct,
        "symbols": int(panel.close.shape[1]), "stop_level_trips": [str(d.date()) for d in main_res.stop_events],
        "skipped": main_res.skipped, "exit_reasons": main_res.trades.reason.value_counts().to_dict(),
        "leveraged_trades": int(main_res.trades.leveraged.sum())}, indent=2))


if __name__ == "__main__":
    main()
