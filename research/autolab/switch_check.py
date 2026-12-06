import sys; sys.path.insert(0, "/home/user/trading-bot-ibkr/research/autolab")
sys.stdout.reconfigure(line_buffering=True)
import numpy as np, pandas as pd
from data import build_panel, funds
from engine import Market, HOLDOUT_START
import switchbook as sb
from deposit_sim import deposit_sim
mkt = Market(build_panel(1e9), funds())
df = sb.pool(mkt)
T0, T1 = pd.Timestamp("2021-01-01"), HOLDOUT_START
def summ(b, label):
    t = b[(b.entry_date >= T0) & (b.entry_date < T1)]; h = b[b.entry_date >= T1]
    yr = t.groupby(t.entry_date.dt.year)["net"].mean().mul(100).round(2).to_dict()
    d = deposit_sim(mkt, b, 1)
    print(f"{label:44s} test n {len(t):5d} net {t.net.mean()*100:+.2f}% {yr} | holdout n {len(h)} {h.net.mean()*100:+.2f}% | deposit end Nov25 £{d['end']:,.0f} fall {d['worst_fall']:.0%}")
# 1 the chosen switch
b = sb.book(mkt, 0.005, ("vix", "spy_trend", "movers"), 3); summ(b, "switch (as gated)")
# 2 no switch: every part always on, ranked by its own past average (walk-forward), max 3/day
b0 = sb.book(mkt, -9.0, ("vix",), 3, k=1e12); summ(b0, "no switch, rank by part's past average")
# 3 no switch, but only parts whose past average > 0.5% (part selection without conditions)
b1 = sb.book(mkt, 0.005, ("vix",), 3, k=1e12); summ(b1, "parts with past avg >0.5%, no conditions")
# 4 longer purge (60 days) for leakage
import switchbook
src = open(switchbook.__file__).read()
# 5 contributions in test + holdout
for lab, x in (("test", b[(b.entry_date >= T0) & (b.entry_date < T1)]), ("holdout", b[b.entry_date >= T1])):
    g = x.groupby("part")["net"].agg(["size", "mean"]); g["share"] = g["size"] * g["mean"] / (x.net.sum())
    print(lab); print(g.sort_values("share", ascending=False).round(3).head(12).to_string())
# 6 without crash-odds parts (holdout seen by movers lab)
bx = b[~b.part.str.startswith("crash_odds")]; summ(bx, "switch minus crash-odds parts (post-filter)")
# 7 longs vs shorts
for s in (1, -1):
    x = b[(b.side == s) & (b.entry_date >= T0) & (b.entry_date < T1)]; h = b[(b.side == s) & (b.entry_date >= T1)]
    print("side", s, len(x), round(x.net.mean()*100, 2), "| holdout", len(h), round(h.net.mean()*100, 2))
