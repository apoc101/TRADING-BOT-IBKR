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
    ap.add_argument("--force-daily", action="store_true", help="re-run the once-per-panel-date jobs anyway")
    a = ap.parse_args()
    sys.stdout.reconfigure(line_buffering=True)   # progress survives a kill
    if not (Path(__file__).parent / "ledger" / "ideas.jsonl").exists():   # fresh clone: the ledger and reports
        import datasrc                                                    # live on the results branch, not in
        datasrc.pull_results()                                            # the code repo (see datasrc.py)
    restore_ledger()
    today = dt.date.today().isoformat()
    tiers = a.tiers.split(",")
    # A bare run tests only ideas with no ledger rows at all; a family already judged on one tier (e.g. the book
    # families, run with --tiers main) is never extended to another tier unless --only names it (11 Dec slip).
    todo = [(f, t) for f in FAMILIES for t in tiers
            if (f.name in a.only.split(",") if a.only else not any(already_run(f.name, x) for x in ("main", "small")))
            and not already_run(f.name, t)]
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
    # The forward log, market context, scenario report, switcher tables and the day's signals file only change when
    # the price panel gains a day, so they run once per panel date (audit 11 Dec, James approved), not every round.
    import json as _json
    panel_date = str(mkt.dates[-1].date())
    state_p = Path(__file__).parent / "reports" / "daily_state.json"
    state = _json.loads(state_p.read_text()) if state_p.exists() else {}
    if state.get("panel_date") == panel_date and not a.force_daily:
        print(f"daily jobs: already done for panel date {panel_date} at {state.get('done_at')}; skipped")
    else:
        fwd = run_shadow(mkt)
        print("forward log:", len(fwd), "ideas,", sum(s["closed_trades"] for s in fwd), "closed trades on new data")
        import shadow as _sh
        day, n = _sh.write_signals(mkt, [Path(__file__).parent / "reports" / "signals",
                                         Path("/mnt/project-files/autolab/signals")])
        print(f"signals file: {n} rows for {day}")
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
        # The panel and caches stay in this process's memory even after del (OOM kills 14-16 Dec), so hand the rest
        # to a fresh process: os.execv replaces this one, then switch tables, the daily-state stamp and publish run.
        write_reports(today, done)
        mirror_ledger()
        import os
        sys.stdout.flush()
        os.execv(sys.executable, [sys.executable, str(Path(__file__).with_name("daily_finish.py")), panel_date,
                                  today, str(a.max_age_days)] + (["--no-publish"] if a.no_publish else []))
    clear_cache()
    write_reports(today, done)
    mirror_ledger()
    if not a.no_publish:
        publish(today)
    print(counts())


if __name__ == "__main__":
    main()
