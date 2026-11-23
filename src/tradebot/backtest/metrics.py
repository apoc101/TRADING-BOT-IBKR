"""Summary numbers for a backtest, and the rulebook's pass marks."""
from __future__ import annotations

import numpy as np
import pandas as pd

from tradebot.backtest.simulate import Result


def summarise(res: Result) -> dict:
    eq, tr = res.equity.dropna(), res.trades
    years = (eq.index[-1] - eq.index[0]).days / 365.25
    dd = eq / eq.cummax() - 1
    out = {"trades": len(tr), "years": round(years, 2),
           "start": round(eq.iloc[0], 2), "end": round(eq.iloc[-1], 2),
           "total_return_pct": round((eq.iloc[-1] / eq.iloc[0] - 1) * 100, 1),
           "cagr_pct": round(((eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1) * 100, 2),
           "max_drawdown_pct": round(-dd.min() * 100, 1),
           "stop_level_trips": len(res.stop_events), "pauses": len(res.pause_events)}
    if len(tr):
        wins, losses = tr.pnl[tr.pnl > 0].sum(), -tr.pnl[tr.pnl <= 0].sum()
        out |= {"avg_trade_pct": round(tr.ret.mean() * 100, 3),
                "median_trade_pct": round(tr.ret.median() * 100, 3),
                "win_rate_pct": round((tr.pnl > 0).mean() * 100, 1),
                "profit_factor": round(wins / losses, 2) if losses else float("inf"),
                "fees_usd": round(tr.fees.sum(), 2),
                "avg_days_held": round(tr.days.mean(), 1)}
    return out


def by_year(res: Result) -> pd.DataFrame:
    eq = res.equity.dropna()
    yearly = eq.groupby(eq.index.year).agg(["first", "last"])
    prev = yearly["last"].shift(1).fillna(eq.iloc[0])
    table = pd.DataFrame({"return_pct": (yearly["last"] / prev - 1) * 100})
    dd = eq / eq.cummax() - 1
    table["worst_drawdown_pct"] = -dd.groupby(dd.index.year).min() * 100
    if len(res.trades):
        g = res.trades.groupby(res.trades.exit_date.dt.year)
        table["trades"] = g.size()
        table["avg_trade_pct"] = g.ret.mean() * 100
        table["win_rate_pct"] = g.apply(lambda x: (x.pnl > 0).mean() * 100)
    return table.round(2)


def pass_marks(summary: dict, random_percentile: float, rules: dict) -> pd.DataFrame:
    pm = rules["pass_marks"]
    rows = [
        ("Average profit per trade after costs", f"at least {pm['min_avg_profit_per_trade_pct']}%",
         f"{summary.get('avg_trade_pct', float('nan')):.2f}%",
         summary.get("avg_trade_pct", -1) >= pm["min_avg_profit_per_trade_pct"]),
        ("Money won per $1 lost", f"at least {pm['min_profit_factor']}",
         f"{summary.get('profit_factor', float('nan')):.2f}",
         summary.get("profit_factor", 0) >= pm["min_profit_factor"]),
        ("Versus random buying", f"better than {pm['random_entry_percentile']} in 100",
         f"better than {random_percentile:.0f} in 100", random_percentile >= pm["random_entry_percentile"]),
        ("Worst fall from a high", f"under {pm['max_drawdown_pct']}%",
         f"{summary['max_drawdown_pct']:.1f}%", summary["max_drawdown_pct"] < pm["max_drawdown_pct"]),
    ]
    return pd.DataFrame(rows, columns=["pass_mark", "needed", "result", "passed"])
