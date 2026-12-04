"""News and filing event study: run every idea in news_families.py through the autolab referee.

    AUTOLAB_DIR=research/autolab SEC_DIR=<research-data checkout>/sec python research/newsevents/run.py

Size tiers use real market caps (SEC shares outstanding x raw close), not dollar-volume stand-ins:
  main   $1bn+ market cap, price $5+, $20m+/day traded (the live bot's universe stand-in)
  small  $300m-$1bn market cap, price $5+, $2m+/day traded (BACKTEST ONLY, per James 4 Dec 2026)
Funds, ETNs and SPAC shells are excluded, and TJX never appears.

Trials go to this folder's ledger/ (its own files, so it never races the nightly autolab run);
the luck bar counts the project's historic ideas, autolab's ideas and these together.
Outputs: reports/latest.json, reports/report.md, plus a copy in project files.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(Path(os.environ.get("AUTOLAB_DIR", ROOT / "research" / "autolab")).resolve()))
sys.path.insert(0, str(HERE))

import controls                                    # noqa: E402  (autolab)
from data import build_panel, funds                # noqa: E402
from engine import HOLDOUT_START, Market, simulate, events  # noqa: E402
import news_families as nf                         # noqa: E402
import sec_events as se                            # noqa: E402

LEDGER = HERE / "ledger"
REPORTS = HERE / "reports"
SHARE = Path(os.environ.get("NEWS_SHARE", "/mnt/project-files/backtesting-data/2026-12-04 news history/"))
AUTOLAB_MIRROR = Path("/mnt/project-files/autolab/ledger/")


def use_own_ledger():
    """Point autolab's ledger functions at this study's files; count autolab's ideas too."""
    LEDGER.mkdir(exist_ok=True)
    if not (LEDGER / "historic.json").exists():
        shutil.copy(Path(controls.LEDGER) / "historic.json", LEDGER / "historic.json")
    controls.LEDGER = LEDGER
    own = controls.counts

    def counts():
        c = own()
        try:
            rows = [json.loads(x) for x in (AUTOLAB_MIRROR / "ideas.jsonl").read_text().splitlines() if x.strip()]
            c["loop_ideas"] += len({(r["family"], r["tier"]) for r in rows})
        except OSError:
            pass
        return c
    controls.counts = counts


def size_tiers(mkt: Market, sec: Path):
    shares = se.shares_matrix(sec, mkt.dates, mkt.cols)
    mcap = shares * mkt.rc
    mkt.mcap = mcap
    dv = mkt.dollar_vol.to_numpy()
    px = mkt.rc >= 5.0
    with np.errstate(invalid="ignore"):
        mkt.main = mkt.main & (mcap >= 1e9)
        mkt.small = px & (dv >= 2e6) & (mcap >= 3e8) & (mcap < 1e9) & mkt.stock
    return mcap


def describe(mkt: Market, fam, tier: str) -> list[dict]:
    """Every setting over the discovery years: net % per trade and trades a year (for ranking)."""
    rows = []
    years = (HOLDOUT_START - pd.Timestamp("2017-01-01")).days / 365.25
    for p in fam.variants():
        rule = fam.rule(tier, p)
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold)
        tr = simulate(mkt, ti, ni, rule)
        if tr.empty:
            rows.append({"family": fam.name, "tier": tier, "params": p, "trades": 0})
            continue
        rows.append({"family": fam.name, "tier": tier, "params": p, "trades": len(tr),
                     "per_year": len(tr) / years, "net": float(tr["net"].mean()),
                     "gross": float(tr["gross"].mean()), "median_net": float(tr["net"].median()),
                     "win": float((tr["net"] > 0).mean())})
    return rows


def pct(x):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{100 * x:+.2f}%"


def write_report(today, results, table, notes):
    REPORTS.mkdir(exist_ok=True)
    out = {"made": today, "results": results, "all_settings": table, "notes": notes}
    (REPORTS / "latest.json").write_text(json.dumps(out, indent=1, default=str))
    L = [f"# News and filing event study ({today})", "",
         "Each idea went through the autolab referee: settings chosen on past years only, judged on the next "
         "year (2021-2025), 300+ trades, +0.5%/trade after IBKR Tiered fees and spread, steady years, beats "
         "random stocks, deflated Sharpe, small account, then the locked holdout (Dec 2025 on).", ""]
    L += ["## Verdicts", "", "| Idea | Tier | Verdict | Stopped at | Test trades | Trades/yr | Net/trade | Win rate |",
          "|---|---|---|---|---|---|---|---|"]
    for r in results:
        L.append(f"| {r['family']} | {r['tier']} | {r['verdict']} | {r.get('failed_at') or ''} | {r.get('oos_trades', 0)} | "
                 f"{r.get('trades_per_year', 0):.0f} | {pct(r.get('oos_net'))} | {pct(r.get('oos_win_rate'))} |")
    t = pd.DataFrame([x for x in table if x.get("trades")])
    if not t.empty:
        t = t.sort_values("net", ascending=False)
        L += ["", "## Every setting, 2017 to Nov 2025, ranked by net % per trade (in-sample, for ranking only)", "",
              "| Idea | Tier | Settings | Trades | Per year | Net/trade | Gross | Win |", "|---|---|---|---|---|---|---|---|"]
        for _, x in t.head(40).iterrows():
            L.append(f"| {x['family']} | {x['tier']} | {json.dumps(x['params'])} | {x['trades']} | {x['per_year']:.0f} | "
                     f"{pct(x['net'])} | {pct(x['gross'])} | {100 * x['win']:.0f}% |")
    L += ["", "## Notes", ""] + [f"- {n}" for n in notes]
    (REPORTS / "report.md").write_text("\n".join(L) + "\n")
    try:
        SHARE.mkdir(parents=True, exist_ok=True)
        for f in ("latest.json", "report.md"):
            shutil.copy(REPORTS / f, SHARE / f"event_study_{f}")
    except OSError as e:
        print("project-files copy skipped:", e)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--tiers", default="main,small")
    ap.add_argument("--max-age-days", type=float, default=30.0)
    a = ap.parse_args()
    sec = Path(os.environ.get("SEC_DIR", ROOT / "sec"))
    today = dt.date.today().isoformat()
    use_own_ledger()
    mkt = Market(build_panel(a.max_age_days), funds())
    print(f"panel {mkt.T} days x {mkt.N} stocks, {mkt.dates[0].date()} to {mkt.dates[-1].date()}", flush=True)
    size_tiers(mkt, sec)
    print("tier sizes on the last day:", int(mkt.main[-1].sum()), "main,", int(mkt.small[-1].sum()), "small", flush=True)
    nf.CTX.update(k8=se.load_8k(sec, mkt.dates, mkt.cols), ins=se.load_insider(sec, mkt.dates, mkt.cols))
    print(f"8-Ks matched: {len(nf.CTX['k8'])}, insider rows matched: {len(nf.CTX['ins'])}", flush=True)
    results, table = [], []
    for fam in nf.FAMILIES:
        if a.only and fam.name not in a.only.split(","):
            continue
        for tier in a.tiers.split(","):
            mask = mkt.main if tier == "main" else mkt.small
            table += describe(mkt, fam, tier)
            if controls.already_run(fam.name, tier):
                prev = [r for r in controls._rows("ideas.jsonl") if r["family"] == fam.name and r["tier"] == tier]
                results.append(prev[-1]); continue
            r = controls.run_family(mkt, fam, tier, mask, today)
            results.append(r)
            print(f"{fam.name:32s} {tier:5s} {r['verdict']:8s} oos {r.get('oos_trades', 0):5d} "
                  f"net {pct(r.get('oos_net'))}  stopped at: {r['failed_at']}", flush=True)
    notes = [
        "Survivorship: companies that later delisted are kept where their old symbol is known (from their Form 4s) "
        "and Alpaca still has its bars; those without insider filings or bars are still missing, which mildly "
        "flatters longs and understates shorts.",
        "Insider data runs to 31 Mar 2026 (SEC has not published later quarters), so insider holdouts are short.",
        "Timing is point in time: 8-K acceptance time and Form 4 filing date; entry is the next open after the "
        "reaction day's close. Daily bars only, so the first-day move is never captured.",
        "Shorts pay 3%/yr borrow (main) or 10%/yr (small); many small-cap shorts would be hard to borrow in practice.",
        "Alpaca headline news only goes back to 29 Apr 2026, inside the locked holdout, so headline types are "
        "measured going forward by the news lab, not here.",
    ]
    write_report(today, results, table, notes)
    print(controls.counts())


if __name__ == "__main__":
    main()
