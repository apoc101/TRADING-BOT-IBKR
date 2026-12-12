"""Pre-registered sizing test (James 6 Dec 22:12: bigger positions only in the right conditions and on the bot's
confidence). Same v1 book, same 5-slot account on the benchmark deposit schedule; only the stake changes:
  A flat 5% (version 1)
  B audit rule: 10% if expected net >= 3% AND 20+ earlier trades in today's conditions AND (long, or estimated
    borrow < 25%/yr), else 5%
  C stake scaled by expected net: 5% x expected/2%, kept between 2.5% and 10%
Reported to end Nov 2025 (test years only) and to date (includes the seen holdout year), with worst fall."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import build_panel, funds
from engine import Market
from controls import HOLDOUT_START
import switchbook as sb, switch_capped as sc, borrow_est

mkt = Market(build_panel(7.0), funds())
b = sb.book(mkt, 0.005, ("vix", "spy_trend", "movers"), 3)
fee = borrow_est.estimate(mkt, b["ti"].to_numpy().astype(int), b["ni"].to_numpy().astype(int))
cheap = (b["side"].to_numpy() > 0) | (np.nan_to_num(fee, nan=999) < 25)
high = (b["expect"].to_numpy() >= 0.03) & (np.nan_to_num(b["cell_n"].to_numpy()) >= 20) & cheap
sizes = {"A flat 5%": None,
         "B audit rule (10% when confident)": np.where(high, 0.10, 0.05),
         "C scaled by expected net (2.5-10%)": np.clip(0.05 * b["expect"].to_numpy() / 0.02, 0.025, 0.10)}
out = {"high_share": round(float(high.mean()), 3)}
print(f"confident (rule B) on {high.mean():.0%} of picks")
for k, s in sizes.items():
    r1 = sc.account(mkt, b, size=s, end=str(HOLDOUT_START.date()))
    r2 = sc.account(mkt, b, size=s)
    out[k] = {"to_nov_2025": r1["value_gbp"], "fall_to_nov_2025": r1["worst_fall"], "to_date": r2["value_gbp"],
              "fall_to_date": r2["worst_fall"], "paid_in_nov_2025": r1["paid_in_gbp"], "paid_in_to_date": r2["paid_in_gbp"]}
    print(k, out[k])
(HERE / "reports" / "switch_sizing.json").write_text(json.dumps(out, indent=1))

# control: is C better only because its average stake is bigger? Flat stake at C's average, and at B's average.
for k in ("B audit rule (10% when confident)", "C scaled by expected net (2.5-10%)"):
    f = float(np.mean(sizes[k]))
    r1 = sc.account(mkt, b, frac=f, end=str(HOLDOUT_START.date())); r2 = sc.account(mkt, b, frac=f)
    out[f"control flat {f:.1%}"] = {"to_nov_2025": r1["value_gbp"], "fall_to_nov_2025": r1["worst_fall"],
                                    "to_date": r2["value_gbp"], "fall_to_date": r2["worst_fall"]}
    print(f"control flat {f:.1%}", out[f"control flat {f:.1%}"])
(HERE / "reports" / "switch_sizing.json").write_text(json.dumps(out, indent=1, default=float))
