"""Expected-gain stake with an evidence floor (James 6 Dec 22:48): full expected-gain stake only with 20+ earlier trades in the market conditions, otherwise at most 5%. Compared with plain expected-gain stakes and a flat stake of the same average."""
import sys; sys.path.insert(0, "/home/user/trading-bot-ibkr/research/autolab")
import numpy as np
from data import build_panel, funds
from engine import Market
from controls import HOLDOUT_START
import switchbook as sb, switch_capped as sc
mkt = Market(build_panel(7.0), funds()); END = str(HOLDOUT_START.date())
b = sb.book(mkt, 0.005, ("vix", "spy_trend", "movers"), 3)
e = b["expect"].to_numpy(); n = np.nan_to_num(b["cell_n"].to_numpy())
C = np.clip(0.05 * e / 0.02, 0.025, 0.10)
F = np.where(n >= 20, C, np.minimum(C, 0.05))
print("share of picks with 20+ past trades in their conditions:", round(float((n >= 20).mean()), 3))
for name, s in (("C", C), ("F evidence floor", F)):
    a = sc.account(mkt, b, size=s, end=END); full = sc.account(mkt, b, size=s); avg = float(s.mean())
    ctl = sc.account(mkt, b, frac=avg, end=END)
    yrs = {}
    for y in range(2021, 2026):
        en = END if y == 2025 else f"{y+1}-01-01"
        yrs[y] = (round(sc.account(mkt, b, size=s, start=f"{y}-01-01", end=en, dep=0)["value_gbp"] / 2000 - 1, 3),
                  round(sc.account(mkt, b, frac=avg, start=f"{y}-01-01", end=en, dep=0)["value_gbp"] / 2000 - 1, 3))
    rng = np.random.default_rng(1); yr = b["entry_date"].dt.year.to_numpy(); beat = 0
    for _ in range(200):
        sh = s.copy()
        for y in np.unique(yr):
            m = yr == y; sh[m] = rng.permutation(sh[m])
        beat += sc.account(mkt, b, size=sh, end=END)["value_gbp"] >= a["value_gbp"]
    print(name, "avg", round(avg, 4), "to Nov 2025", a["value_gbp"], "fall", a["worst_fall"], "| to date", full["value_gbp"], full["worst_fall"],
          "| flat same avg", ctl["value_gbp"], ctl["worst_fall"], "| luck p", beat / 200, "| years (rule, flat)", yrs, flush=True)
