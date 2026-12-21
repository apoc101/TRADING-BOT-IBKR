"""Report step for the limit retest (no ledger writes): per idea, fill rate / missed-trade returns on the walk-forward
picks, and for book families (own simulator) the same settings run with market vs limit execution, 2021 to the
holdout. Writes <OUT>/fills.json."""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import pandas as pd
import limit_retest as L
from data import load_shared, funds
from engine import Market, HOLDOUT_START
from families import BY_NAME, clear_cache

import controls
controls.LEDGER = L._scratch_ledger(Path(os.environ.get("LIMIT_RETEST_WORK", Path.home() / "limit-retest-work")))
mkt = Market(load_shared(1e9), funds())
ideas = [json.loads(x) for x in (L.OUT / "ledger" / "ideas.jsonl").read_text().splitlines() if x.strip()]
outp = L.OUT / "fills.json"
out = json.loads(outp.read_text()) if outp.exists() else {}
import switchbook
_pool = switchbook.pool
switchbook.pool = lambda m, parts=None, tag="switch_pool": _pool(m, parts, f"{tag}-lim-{L.MODE['name']}" if L.engine.simulate is L.simulate_limit else tag)
for r in ideas:
    base, mode = r["family"].rsplit("__", 1)
    k = f"{base}|{r['tier']}|{mode}"
    if k in out:
        continue
    fam = BY_NAME[base]
    vf = L._variant_family(fam, mode)
    picks = {int(y): p for y, p in (r.get("picks") or {}).items()}
    if getattr(fam, "trades", None):
        res = {}
        for p in {json.dumps(v, sort_keys=True, default=str): v for v in picks.values()}.values():
            row = {}
            for m in ("market", mode):
                if m == "market":
                    L.engine.simulate = L.ORIG_SIMULATE
                    for mm in list(sys.modules.values()):
                        if mm is not None and getattr(mm, "simulate", None) is L.simulate_limit:
                            mm.simulate = L.ORIG_SIMULATE
                else:
                    L.MODE["name"] = m; L._patch_simulate()
                tr = fam.trades(mkt, r["tier"], p, pd.Timestamp("2021-01-01"), HOLDOUT_START)
                row[m] = {"n": len(tr), "gross": float(tr.gross.mean()), "net": float(tr.net.mean())}
                clear_cache(keep_borrow=True)
            res[json.dumps(p, sort_keys=True, default=str)] = row
        out[k] = {"book": res}
    else:
        L.engine.simulate = L.ORIG_SIMULATE
        out[k] = L.fill_report(mkt, vf, r["tier"], mode, picks)
        clear_cache(keep_borrow=True)
    print(k, out[k], flush=True)
    outp.write_text(json.dumps(out, indent=1, default=str))
