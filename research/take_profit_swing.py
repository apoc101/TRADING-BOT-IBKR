"""Fixed take-profit exits on swing trades: every possible trade, rulebook v1 signals against any stock on any day."""
import copy, pickle, warnings
import numpy as np, pandas as pd
from tradebot.config import load_rulebook
from tradebot.scoring.engine import build_panel
from tradebot.backtest import outcomes
warnings.filterwarnings("ignore"); pd.set_option("display.width", 220)
rules = load_rulebook(); d = pickle.load(open("data/cache/daily.pkl", "rb"))
panel = build_panel(d, rules, end="2025-11-21")
dates = panel.close.index; t0 = np.searchsorted(dates, pd.Timestamp("2015-11-23"))
sc = panel.score.to_numpy(); weak = panel.weak_market.to_numpy()[:, None]
COST = 0.0032
rows = []
for label, ex in {
    "Rulebook v1: target 3 ranges, stop 2 ranges, move stop to entry, 10 days": {},
    "+5% target, stop 2 ranges, 10 days": dict(target_pct=5, breakeven_after_atr=None),
    "+10% target, stop 2 ranges, 10 days": dict(target_pct=10, breakeven_after_atr=None),
    "+5% target, no stop, 10 days": dict(target_pct=5, breakeven_after_atr=None, stop_atr=999),
    "+10% target, no stop, 10 days": dict(target_pct=10, breakeven_after_atr=None, stop_atr=999),
    "+5% target, stop 4 ranges, 40 days": dict(target_pct=5, breakeven_after_atr=None, stop_atr=4, time_limit_days=40),
    "+10% target, stop 4 ranges, 40 days": dict(target_pct=10, breakeven_after_atr=None, stop_atr=4, time_limit_days=40),
    "+10% target, no stop, 40 days": dict(target_pct=10, breakeven_after_atr=None, stop_atr=999, time_limit_days=40),
}.items():
    r = copy.deepcopy(rules); r["exits"].update(ex)
    out = outcomes.compute(panel, r)
    ok = panel.eligible.to_numpy() & out.valid & ~panel.is_lse.to_numpy()[None, :]; ok[:t0] = False
    sig = ok & np.where(weak, sc >= 80, sc >= 70)
    R = out.gross_return - COST
    for who, m in [("rulebook signals", sig), ("any stock, any day", ok)]:
        x = R[m]; hit = (out.reason[m] == 2)
        rows.append({"exit": label, "entries": who, "trades": int(m.sum()), "target_hit_%": hit.mean() * 100,
                     "avg_win_%": x[x > 0].mean() * 100, "avg_loss_%": x[x <= 0].mean() * 100, "win_%": (x > 0).mean() * 100,
                     "worst_5%_of_trades_%": np.quantile(x, 0.05) * 100, "avg_net_%": x.mean() * 100,
                     "won_per_1_lost": x[x > 0].sum() / -x[x <= 0].sum()})
print(pd.DataFrame(rows).round(2).to_string(index=False))
