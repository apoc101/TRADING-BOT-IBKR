"""v14 (switch table learned on real IBKR borrow fees) against v1 with its trades re-priced at real fees, on the
capped accounts: GBP 2,000, no deposits, to end Nov 2025, evidence-floor stakes; 5 and 10 slots; from 2023 and 2022
(fee history starts Dec 2021). Also v1 at flat fees for reference. Descriptive."""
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
b1 = sb.book(mkt, 0.005, L, 3)
books = {"v1_flat_fees": b1, "v1_real_fees": sb._real_fee(b1), "v14": sb.book(mkt, 0.005, L, 3, extra="realfee")}
for name, b in books.items():
    e = b["expect"].to_numpy(); n = np.nan_to_num(b["cell_n"].to_numpy())
    c = np.clip(0.05 * e / 0.02, 0.025, 0.10); size = np.where(n >= 20, c, np.minimum(c, 0.05))
    t = b[(b.entry_date >= "2022-01-01") & (b.entry_date < END)]
    h = b[b.entry_date >= END]
    lg = t[t.side > 0]; sh = t[t.side < 0]
    out[name] = {"trades_2022_nov2025": len(t), "net": round(float(t.net.mean()), 4),
                 "longs": [len(lg), round(float(lg.net.mean()), 4)], "shorts": [len(sh), round(float(sh.net.mean()), 4)],
                 "holdout": [len(h), round(float(h.net.mean()), 4)],
                 "by_year": {str(y): [len(g), round(float(g.net.mean()), 4)] for y, g in b.groupby(b.entry_date.dt.year) if y >= 2021}}
    for start in ("2023-01-01", "2022-01-01"):
        for slots in (5, 10):
            a = sc.account(mkt, b, start=start, end=END, dep=0, size=size, slots=slots)
            wk = (a["value_gbp"] / 2000.0) ** (5 / a["days"]) - 1
            out[name][f"{start[:4]} {slots} slots"] = {"per_week": round(wk * 100, 2), "fall": float(a["worst_fall"]),
                                                      "taken": a["trades_taken"]}
    print(name, json.dumps(out[name], default=float), flush=True)
(HERE / "reports" / "switch_v14_compare.json").write_text(json.dumps(out, indent=1, default=float))
