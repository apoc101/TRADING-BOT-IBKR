"""Gap to 2% a week (James 6 Dec 23:54): what each lever does to the switcher account's weekly return.
v1 picks, GBP 2,000 on 1 Jan 2023, NO deposits, to end Nov 2025 (test years), fees at the real stake.
Base = 5 slots, evidence-floor stakes (5% x expected/2%, 2.5-10%, max 5% under 20 past trades), no leverage.
Each row changes one thing. %/week = compound weekly growth. Descriptive: levers are not gated trials."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import build_panel, funds
from engine import Market
from controls import HOLDOUT_START
import switchbook as sb, switch_capped as sc

mkt = Market(build_panel(7.0), funds()); END = str(HOLDOUT_START.date()); L = ("vix", "spy_trend", "movers")


def stakes(b, mult=1.0, cap=0.10):
    e = b["expect"].to_numpy(); n = np.nan_to_num(b["cell_n"].to_numpy())
    c = np.clip(0.05 * e / 0.02, 0.025, 0.10)
    return np.minimum(np.where(n >= 20, c, np.minimum(c, 0.05)) * mult, cap)


START = sys.argv[1] if len(sys.argv) > 1 else "2023-01-01"


def run(name, b, **kw):
    a = sc.account(mkt, b, start=START, end=END, dep=0, **kw)
    wk = (a["value_gbp"] / kw.get("gbp", 2000.0)) ** (5 / a["days"]) - 1
    r = {"per_week": round(wk * 100, 2), "fall": a["worst_fall"], "capital_in_use": a["avg_capital_in_use"],
         "slots_used": a["avg_slots_used"], "taken": a["trades_taken"], "skipped_full": a["skipped_slots_full"]}
    print(f"{name:52s} {r}", flush=True); out[name] = r


out = {}
b3 = sb.book(mkt, 0.005, L, 3)
run("flat 5%, 5 slots (the old account)", b3)
run("BASE evidence-floor stakes, 5 slots", b3, size=stakes(b3))
for s in (10, 20, 40):
    run(f"{s} slots", b3, size=stakes(b3), slots=s)
b10 = sb.book(mkt, 0.005, L, 10)
for s in (10, 20, 40):
    run(f"{s} slots, up to 10 new trades a day", b10, size=stakes(b10), slots=s)
for m, cap in ((2, 0.20), (3, 0.30)):
    run(f"stakes x{m} (max {cap:.0%}), 5 slots", b3, size=stakes(b3, m, cap))
    run(f"stakes x{m} (max {cap:.0%}), 10 slots, 10 a day, margin 2x", b10, size=stakes(b10, m, cap), slots=10, lev=2.0)
run("20 slots, 10 a day, margin 1.5x", b10, size=stakes(b10), slots=20, lev=1.5)
run("40 slots, 10 a day, stakes x2, margin 2x", b10, size=stakes(b10, 2, 0.20), slots=40, lev=2.0)
for g in (10000.0, 50000.0):
    run(f"BASE at GBP {g:,.0f} (fee drag)", b3, size=stakes(b3), gbp=g)
(HERE / "reports" / f"switch_levers_{START[:4]}.json").write_text(json.dumps(out, indent=1, default=float))
