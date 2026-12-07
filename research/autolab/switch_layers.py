"""Each candidate condition layer on its own against v1 (descriptive; the gated trial is strategy_switch_v11):
per-trade net on test years 2021 to Nov 2025 and the 5-slot flat 5% account from 2023 and 2021."""
import sys, json; sys.path.insert(0, "/home/user/trading-bot-ibkr/research/autolab")
import pandas as pd
from data import build_panel, funds
from engine import Market
import switchbook as sb, switch_capped as sc
mkt = Market(build_panel(7.0), funds())
SETS = {"v1 vix+trend+movers": ("vix", "spy_trend", "movers"),
        "+ stock volatility": ("vix", "spy_trend", "movers", "stock_vol"),
        "+ follow-through": ("vix", "spy_trend", "movers", "follow"),
        "+ short interest": ("vix", "spy_trend", "movers", "si"),
        "S&P volatility for trend": ("vix", "movers", "spy_vol")}
out = {}
for k, L in SETS.items():
    b = sb.book(mkt, 0.005, L, 3)
    t = b[(b.entry_date >= "2021-01-01") & (b.entry_date < "2025-12-01")]
    r = {"trades": int(len(t)), "net": float(t.net.mean()),
         "by_year": {str(y): [int(len(g)), float(g.net.mean())] for y, g in t.groupby(t.entry_date.dt.year)}}
    for st in ("2023-01-01", "2021-01-01"):
        a = sc.account(mkt, b, start=st, dep=0, end="2025-11-30")
        r["acct_" + st[:4]] = {"gbp": a["value_gbp"], "fall": a["worst_fall"]}
    out[k] = r
    print(k, json.dumps(r, default=str), flush=True)
json.dump(out, open("reports/switch_layers.json", "w"), indent=1, default=str)
