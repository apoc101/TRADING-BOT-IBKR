"""Re-run limit-retest ideas that hold SHORTS under real IBKR borrow fees (research loop's rerun_amend.py rule),
with the same limit/auction execution. Nothing is added to the ideas/trials ledger: one row per idea and mode goes
to <OUT>/ledger/amendments.jsonl, as the loop does for its own void-rule re-runs. Holdout never opened.

    python research/autolab/limit_retest_amend.py
"""
import datetime as dt, json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import limit_retest as L
import rerun_amend as RA

SHORTS = [("extension_short", "small"), ("lottery_short", "main"), ("dilution_short", "small"),
          ("late_results_short", "small"), ("short_into_rally_short", "small"), ("daytime_reversal_short", "small"),
          ("inventory_glut_short", "small"), ("holder_selldown_short", "main"), ("goodwill_bloat_short", "small"),
          ("crash_drift_short", "small"), ("lottery_short", "small"),
          ("strategy_switch_book", "main"), ("smallcap_fade_short_book", "small")]


def sim(mkt, ti, ni, rule, mode=None):
    out = L.simulate_limit(mkt, ti, ni, rule, mode)
    if rule.side >= 0 or not len(out):
        return out
    F = RA.fee_panel(mkt)
    adj = np.zeros(len(out))
    for i, (t, n, d) in enumerate(zip(out["ti"].to_numpy(), out["ni"].to_numpy(), np.maximum(out["days"].to_numpy(), 1))):
        w = F[t: min(t + 1 + int(d), mkt.T), n]
        w = w[np.isfinite(w)]
        if len(w):
            adj[i] = (rule.borrow - float(w.mean())) * d * 1.45 / 365.0
    out = out.copy(); out["net"] = out["net"].to_numpy() + adj
    return out


def main():
    import controls
    work = Path(os.environ.get("LIMIT_RETEST_WORK", Path.home() / "limit-retest-work"))
    controls.LEDGER = L._scratch_ledger(work)
    captured = []
    controls._append = lambda name, row: captured.append((name, row))
    real_rows = controls._rows
    controls._rows = lambda name: ([{"family": f, "tier": t, "result": {"params": None, "trades": 0, "net": None}}
                                    for f, t in L.TODO] if name == "holdout_opens.jsonl" else real_rows(name))
    from data import load_shared, funds
    from engine import Market
    from families import BY_NAME, clear_cache, tier_mask
    import engine, switchbook
    _pool = switchbook.pool
    switchbook.pool = lambda m, parts=None, tag="switch_pool": _pool(m, parts, f"{tag}-limrb-{L.MODE['name']}")
    mkt = Market(load_shared(1e9), funds())
    outp = L.OUT / "ledger" / "amendments.jsonl"
    done = {(r["family"], r["tier"]) for r in map(json.loads, outp.read_text().splitlines())} if outp.exists() else set()
    for mode in ("auction", "rest"):
        L.MODE["name"] = mode
        engine.simulate = sim
        for m in list(sys.modules.values()):
            if m is not None and getattr(m, "simulate", None) in (L.ORIG_SIMULATE, L.simulate_limit, RA._orig_simulate):
                m.simulate = sim
        for name, tier in SHORTS:
            vf = L._variant_family(BY_NAME[name], mode)
            if (vf.name, tier) in done:
                continue
            L.TODO[:] = [(vf.name, tier)]
            captured.clear()
            try:
                r = controls.run_family(mkt, vf, tier, tier_mask(mkt, tier), dt.date.today().isoformat())
            except Exception as e:
                print("failed", vf.name, tier, e, flush=True); continue
            finally:
                clear_cache(keep_borrow=True)
            g = r.get("gates") or {}
            row = {"date": dt.date.today().isoformat(), "family": vf.name, "tier": tier,
                   "new_verdict": "PASS 1-7 (holdout not opened)" if r["verdict"] == "WATCH" else r["verdict"],
                   "failed_gates": [k for k, v in g.items() if v is False], "oos_trades": r.get("oos_trades"),
                   "oos_net": r.get("oos_net"), "dsr": r.get("dsr"), "account_5pct": r.get("account_5pct"),
                   "why": "real IBKR borrow on shorts (rerun_amend rule) on top of the limit execution"}
            with open(outp, "a") as fh:
                fh.write(json.dumps(row, default=float) + "\n")
            print(f"{mode:7s} {name:28s} {tier:5s} {row['new_verdict']:8s} n {r.get('oos_trades', 0):5d} "
                  f"net {100 * (r.get('oos_net') or float('nan')):+.2f}% fails {row['failed_gates']}", flush=True)


if __name__ == "__main__":
    main()
