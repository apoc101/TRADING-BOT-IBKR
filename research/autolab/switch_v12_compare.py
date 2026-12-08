"""v12 (v1 pool + 9 rare-event long parts) against v1 on the capped accounts: GBP 2,000, no deposits, to end
Nov 2025, evidence-floor stakes; 5 and 10 slots; from 2023 and from 2021. Descriptive."""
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
out = {}
for name, kw in (("v1", {}), ("v12", {"extra": "rare_longs"}), ("v13", {"extra": "new_boss"})):
    b = sb.book(mkt, 0.005, L, 3, **kw)
    e = b["expect"].to_numpy(); n = np.nan_to_num(b["cell_n"].to_numpy())
    c = np.clip(0.05 * e / 0.02, 0.025, 0.10); size = np.where(n >= 20, c, np.minimum(c, 0.05))
    t = b[(b.entry_date >= "2021-01-01") & (b.entry_date < END)]
    lg = t[t.side > 0]; sh = t[t.side < 0]
    out[name] = {"trades": len(t), "net": round(float(t.net.mean()), 4), "longs": [len(lg), round(float(lg.net.mean()), 4)],
                 "shorts": [len(sh), round(float(sh.net.mean()), 4)]}
    if name != "v1":
        new = t[t.part.isin([f"{a}|{b_}" for a, b_ in __import__("families").RareLongBook.PARTS])]
        out[name]["new_parts_taken"] = new.groupby("part").net.agg(["size", "mean"]).round(3).to_dict("index")
    for start in ("2023-01-01", "2021-01-01"):
        for slots in (5, 10):
            a = sc.account(mkt, b, start=start, end=END, dep=0, size=size, slots=slots)
            wk = (a["value_gbp"] / 2000.0) ** (5 / a["days"]) - 1
            out[name][f"{start[:4]} {slots} slots"] = {"per_week": round(wk * 100, 2), "fall": float(a["worst_fall"]),
                                                      "in_use": a["avg_capital_in_use"], "taken": a["trades_taken"]}
    print(name, json.dumps(out[name], default=float), flush=True)
(HERE / "reports" / "switch_v12_compare.json").write_text(json.dumps(out, indent=1, default=float))
