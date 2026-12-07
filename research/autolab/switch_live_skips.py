"""First live day (7 Dec 2026): both picks were skipped by the account's real-world rules (SLGL: one share costs
more than the stake; BNAI: borrow fee above the expected gain). How much do those rules cost on history?
v1 picks, GBP 2,000, no deposits, to end Nov 2025, evidence-floor stakes. Borrow = borrow_est model fee (%/yr)
over the hold in calendar days; skipped when it is at least the expected gain. Descriptive, not a gated trial."""
import json, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from data import build_panel, funds
from engine import Market
from controls import HOLDOUT_START
import switchbook as sb, switch_capped as sc, borrow_est

mkt = Market(build_panel(7.0), funds()); END = str(HOLDOUT_START.date())
b = sb.book(mkt, 0.005, ("vix", "spy_trend", "movers"), 3)
e = b["expect"].to_numpy(); n = np.nan_to_num(b["cell_n"].to_numpy())
c = np.clip(0.05 * e / 0.02, 0.025, 0.10); size = np.where(n >= 20, c, np.minimum(c, 0.05))
sh = (b["side"] < 0).to_numpy(); fee = np.zeros(len(b))
fee[sh] = np.nan_to_num(borrow_est.estimate(mkt, b["ti"].to_numpy().astype(int)[sh], b["ni"].to_numpy().astype(int)[sh]), nan=0.0)
borrow_est.release()
dear = sh & (fee / 100 * b["hold"].to_numpy() * 7 / 5 / 365 >= e)
print("shorts", int(sh.sum()), "of", len(b), "| borrow above expected gain:", int(dear.sum()), flush=True)
out = {}
for start in ("2023-01-01", "2021-01-01"):
    for slots in (5, 10):
        for name, kw in (("as tested", {}), ("share-price rule", {"whole_short": True}), ("borrow rule", {"skip": dear}),
                         ("both rules", {"whole_short": True, "skip": dear})):
            a = sc.account(mkt, b, start=start, end=END, dep=0, size=size, slots=slots, **kw)
            wk = (a["value_gbp"] / 2000.0) ** (5 / a["days"]) - 1
            r = {"per_week": round(wk * 100, 2), "fall": a["worst_fall"], "taken": a["trades_taken"],
                 "no_fit": a["skipped_share_above_stake"], "barred": a["skipped_barred"]}
            out[f"{start[:4]} {slots} slots {name}"] = r
            print(f"{start[:4]} {slots:2d} slots {name:18s} {r}", flush=True)
(HERE / "reports" / "switch_live_skips.json").write_text(json.dumps(out, indent=1, default=float))
