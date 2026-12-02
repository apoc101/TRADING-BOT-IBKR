"""Year-by-year returns of the leading ETF variants vs SPY and the always-invested version (at ~1,000 GBP)."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import importlib  # noqa: E402

t = importlib.import_module("2_etf_tests")
from engine import Costs, simulate, stats  # noqa: E402

costs = Costs(slippage=0.0003)
s, e = "2006-01-01", "2025-11-21"
spy = pd.DataFrame({"SPY": 1.0}, index=t.signal_days(t.C.index, "M"))
curves = {"SPY": simulate(t.C, t.O, spy, 1270, costs, band=10, start=s, end=e).equity}
for key in ["A 12m TSMOM, 12 core ETFs, 10% vol", "I TQQQ on QQQ 12m trend, 35% vol", "K UPRO/TQQQ/TMF/GLD 12m, 40% vol"]:
    kw = t.VARIANTS[key]
    curves[key[:1]] = simulate(t.C, t.O, t.tsmom_weights(**kw), 1270, costs, start=s, end=e).equity
    curves[key[:1] + " always"] = simulate(t.C, t.O, t.tsmom_weights(**kw, mode="always"), 1270, costs, start=s, end=e).equity
eq = pd.DataFrame(curves)
yr = eq.resample("YE").last().pct_change()
yr.iloc[0] = eq.resample("YE").last().iloc[0] / eq.iloc[0] - 1
print((yr * 100).round(1).to_string())
full = pd.DataFrame({k: stats(v) for k, v in curves.items()}).T
print((full * 100).round(1).to_string())
out = Path(__file__).resolve().parent / "out"
(yr * 100).round(2).to_csv(out / "yearly.csv")
full.to_csv(out / "full_period.csv")
eq.to_csv(out / "equity_curves.csv")
