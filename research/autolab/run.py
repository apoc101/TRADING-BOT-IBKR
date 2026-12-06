"""Run the research loop once: test every idea in families.py that is not in the ledger yet.

    python research/autolab/run.py                  # all new ideas, both tiers
    python research/autolab/run.py --only lockup_short --tiers main

An idea that is already in the ledger is never re-run (re-running until it
passes would defeat the ledger). Change the idea => give it a new name.
"""
from __future__ import annotations

import argparse
import datetime as dt
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import controls
from controls import PASS, already_run, counts, mirror_ledger, restore_ledger, run_family
from context import write_context
from data import build_panel, funds
from engine import Market
from families import FAMILIES, clear_cache, tier_mask
from report import write_reports
from shadow import run_shadow
from publish import publish


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--tiers", default="main,small")
    ap.add_argument("--max-age-days", type=float, default=7.0)
    ap.add_argument("--no-publish", action="store_true", help="do not push results to paper-log/autolab/")
    a = ap.parse_args()
    sys.stdout.reconfigure(line_buffering=True)   # progress survives a kill
    restore_ledger()
    today = dt.date.today().isoformat()
    todo = [(f, t) for f in FAMILIES for t in a.tiers.split(",")
            if (not a.only or f.name in a.only.split(",")) and not already_run(f.name, t)]
    mkt = Market(build_panel(a.max_age_days), funds())
    if not todo:
        print("Nothing new to test: every idea in families.py is already in the ledger.")
    print(f"panel {mkt.T} days x {mkt.N} stocks, to {mkt.dates[-1].date()}")
    done = []
    for fam, tier in todo:
        r = run_family(mkt, fam, tier, tier_mask(mkt, tier), today)
        done.append(r)
        print(f"{fam.name:24s} {tier:5s} {r['verdict']:8s} oos trades {r.get('oos_trades', 0):5d} "
              f"net {100 * r.get('oos_net', float('nan')):+.2f}%  stopped at: {r['failed_at']}")
    clear_cache()
    fwd = run_shadow(mkt)
    print("forward log:", len(fwd), "ideas,", sum(s["closed_trades"] for s in fwd), "closed trades on new data")
    clear_cache()
    ctx = write_context(mkt, today)
    print("market:", ctx["market"].get("regime"), "| paper trades:", ctx["paper"]["reclaim"]["trades"] + ctx["paper"]["squeeze"]["trades"])
    try:
        import scenario_report
        sc = scenario_report.build(mkt, today)
        n = sc["now"]
        print(f"scenario now: VIX {n['vix']}, S&P trend {n['spy_trend']}, S&P vol {n['spy_vol']}, movers {n['movers']}")
    except Exception as e:
        print("scenario report skipped:", e)
    try:                                   # today's switch table for the bot's forward testing and the dashboard
        import switch_state
        st = switch_state.build(mkt)
        print("switcher:", st["cell"], "|", sum(x["on"] for x in st["strategies"]), "strategies on")
    except Exception as e:
        print("switch state skipped:", e)
    try:                                   # the same book as a capped 5-slot account: what it would hold now
        import switch_capped
        ac = switch_capped.build(mkt)
        print("switcher account:", ", ".join(f"{p['sym']} {p['dir']}" for p in ac["positions"]) or "flat",
              f"| GBP {ac['value_gbp']:,}")
    except Exception as e:
        print("switch account skipped:", e)
    clear_cache()
    write_reports(today, done)
    mirror_ledger()
    if not a.no_publish:
        publish(today)
    print(counts())


if __name__ == "__main__":
    main()
