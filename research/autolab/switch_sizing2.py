"""Confidence sizing stress test (James 6 Dec 22:48 / 22:52). Rules fixed before the run; same v1 picks, only
the stake changes. Each rule is compared with a FLAT stake at the same average size (does sizing add anything
beyond betting more?).
  C  expected gain:       5% x expected / 2%, kept 2.5-10%                       (the 22:50 result)
  D  uncertainty-cut:     lower = expected - spread / sqrt(cell trades + k); 5% x lower / 1%, kept 2.5-10%
  E  quarter Kelly:       0.25 x expected / spread^2, kept 2.5-10%
(spread = the strategy's trade-by-trade standard deviation on earlier years; all inputs walk-forward.)
Tests: (1) benchmark deposit account to end Nov 2025 and to date with worst fall; (2) each calendar year
2021-2025 on its own, GBP 2,000 at the start, no deposits; (3) luck test: shuffle the stakes between trades
within each year 200 times, share of shuffles that end higher than the real rule; (4) shrinkage k = 10, 30, 100."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import build_panel, funds
from engine import Market
from controls import HOLDOUT_START
import switchbook as sb, switch_capped as sc

mkt = Market(build_panel(7.0), funds())
END = str(HOLDOUT_START.date())


def rules(b, k):
    e = b["expect"].to_numpy(); sd = np.nan_to_num(b["part_sd"].to_numpy(), nan=0.2)
    n = np.nan_to_num(b["cell_n"].to_numpy())
    return {"C expected gain": np.clip(0.05 * e / 0.02, 0.025, 0.10),
            "D uncertainty-cut": np.clip(0.05 * (e - sd / np.sqrt(n + k)) / 0.01, 0.025, 0.10),
            "E quarter Kelly": np.clip(0.25 * e / np.maximum(sd, 0.01) ** 2, 0.025, 0.10)}


out = {}
for k in (30, 10, 100):
    b = sb.book(mkt, 0.005, ("vix", "spy_trend", "movers"), 3, k=k)
    res = {}
    flat = sc.account(mkt, b, end=END)
    res["flat 5%"] = {"to_nov_2025": flat["value_gbp"], "fall": flat["worst_fall"]}
    for name, s in rules(b, k).items():
        a = sc.account(mkt, b, size=s, end=END); full = sc.account(mkt, b, size=s)
        avg = float(np.mean(s)); ctl = sc.account(mkt, b, frac=avg, end=END)
        r = {"avg_stake": round(avg, 4), "to_nov_2025": a["value_gbp"], "fall": a["worst_fall"],
             "to_date": full["value_gbp"], "fall_to_date": full["worst_fall"],
             "flat_same_avg": ctl["value_gbp"], "flat_fall": ctl["worst_fall"]}
        if k == 30:
            yrs = {}
            for y in range(2021, 2026):
                e = END if y == 2025 else f"{y + 1}-01-01"
                ya = sc.account(mkt, b, size=s, start=f"{y}-01-01", end=e, dep=0)
                yc = sc.account(mkt, b, frac=avg, start=f"{y}-01-01", end=e, dep=0)
                yrs[y] = {"rule": round(ya["value_gbp"] / 2000 - 1, 3), "flat_same_avg": round(yc["value_gbp"] / 2000 - 1, 3),
                          "rule_fall": ya["worst_fall"]}
            r["years"] = yrs
            rng = np.random.default_rng(1); yr = b["entry_date"].dt.year.to_numpy(); beat = 0
            for _ in range(200):
                sh = s.copy()
                for y in np.unique(yr):
                    m = yr == y; sh[m] = rng.permutation(sh[m])
                beat += sc.account(mkt, b, size=sh, end=END)["value_gbp"] >= a["value_gbp"]
            r["luck_p"] = round(beat / 200, 3)
        res[name] = r
        print(k, name, {kk: v for kk, v in r.items() if kk != "years"}, flush=True)
        if "years" in r:
            print("   years", r["years"], flush=True)
    out[f"k={k}"] = res
(HERE / "reports" / "switch_sizing2.json").write_text(json.dumps(out, indent=1, default=float))
