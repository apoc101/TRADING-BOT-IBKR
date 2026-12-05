"""Scenario results for every idea in the ledger (what works when), for James and the allocator.

Reads ledger/ideas.jsonl. Ideas tested since 5 Dec 2026 carry their scenario table; for older ideas the
out-of-sample trades are rebuilt from the recorded walk-forward picks (no ledger line is changed, nothing is
re-judged). Writes reports/scenarios.json and reports/scenarios.md.

  scenarios.json: {updated, now: {...today's bands...}, layers: {layer: [bands]}, min_trades,
                   ideas: [{family, tier, side, verdict, oos_trades, oos_net, scenarios: {layer: {band: {n, net, win, thin}}}}]}
"""
from __future__ import annotations

import json
import shutil

import pandas as pd

import scenarios
from controls import HERE, _rows
from report import FILES
from engine import HOLDOUT_START, events, simulate

OUT = HERE / "reports"


def _oos_from_picks(mkt, fam, tier, picks):
    parts = []
    cache = {}
    for y, p in picks.items():
        key = json.dumps(p, sort_keys=True, default=str)
        if key not in cache:
            if getattr(fam, "trades", None):
                cache[key] = fam.trades(mkt, tier, p, None, HOLDOUT_START)
            else:
                rule = fam.rule(tier, p)
                ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold)
                cache[key] = simulate(mkt, ti, ni, rule)
        tr = cache[key]
        t0, t1 = pd.Timestamp(f"{y}-01-01"), min(pd.Timestamp(f"{int(y) + 1}-01-01"), HOLDOUT_START)
        parts.append(tr[(tr["entry_date"] >= t0) & (tr["entry_date"] < t1)])
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def build(mkt, today: str) -> dict:
    from families import BY_NAME
    prev = {}
    p = OUT / "scenarios.json"
    if p.exists():
        try:
            prev = {(r["family"], r["tier"]): r for r in json.loads(p.read_text()).get("ideas", [])}
        except Exception:
            prev = {}
    ideas = []
    for r in _rows("ideas.jsonl"):
        key = (r["family"], r["tier"])
        sc = r.get("scenarios")
        if not sc or "error" in sc:
            if key in prev and prev[key].get("scenarios"):
                sc = prev[key]["scenarios"]                       # rebuilt in an earlier round
            elif r.get("picks") and r["family"] in BY_NAME:
                try:
                    sc = scenarios.table(mkt, _oos_from_picks(mkt, BY_NAME[r["family"]], r["tier"], r["picks"]))
                except Exception as e:
                    sc = {"error": str(e)}
            else:
                sc = {}
        ideas.append({"family": r["family"], "tier": r["tier"], "side": r.get("side"), "verdict": r.get("verdict"),
                      "oos_trades": r.get("oos_trades"), "oos_net": r.get("oos_net"), "scenarios": sc})
    out = {"updated": today, "now": scenarios.today(mkt), "layers": scenarios.LAYERS,
           "min_trades": scenarios.MIN_TRADES, "ideas": ideas}
    OUT.mkdir(exist_ok=True)
    p.write_text(json.dumps(out, indent=1, default=str))
    now = out["now"]
    L = ["# What works when: every tested idea by scenario", "",
         "Net per trade (out-of-sample 2021-Nov 2025, after costs) split by scenario bands that were fixed in advance "
         "(see scenarios.py). Reporting only: a band that looks good here is a lead, not a rule. A rule that says "
         "\"only trade when X\" has to be stated first and pass the gates as its own idea. * = under "
         f"{scenarios.MIN_TRADES} trades, too thin to read.", "",
         f"**Scenario now** (as of {now['as_of']}): VIX {now['vix']} ({now['vix_level']}), S&P trend {now['spy_trend']}, "
         f"S&P volatility {now['spy_vol']}, 20%+ movers {now['movers']} ({now['movers_5d_avg']}/day).", ""]
    # leads: ideas whose result in TODAY's bands clears the pass mark with enough trades
    leads = []
    for r in ideas:
        sc = r["scenarios"] or {}
        if "error" in sc or not sc:
            continue
        cells = [(k, now[k], sc.get(k, {}).get(now[k])) for k in ("vix", "spy_trend", "spy_vol", "movers")]
        if all(v and v["n"] >= 100 and v["net"] is not None and v["net"] >= 0.005 for _, _, v in cells):
            leads.append((min(v["net"] for _, _, v in cells), r, cells))
    L += ["## Ideas that cleared +0.5%/trade in every one of today's market bands (100+ trades each)", ""]
    if leads:
        for _, r, cells in sorted(leads, key=lambda x: -x[0]):
            L.append(f"- {r['family']} ({r['tier']}, {r['verdict']}): " + ", ".join(
                f"{k} {b} {100 * v['net']:+.2f}% ({v['n']})" for k, b, v in cells))
    else:
        L.append("None.")
    L.append("")
    for r in sorted(ideas, key=lambda r: -(r["oos_net"] if r["oos_net"] is not None else -9)):
        sc = r["scenarios"] or {}
        if not sc or "error" in sc or not r.get("oos_trades"):
            continue
        net = f"{100 * r['oos_net']:+.2f}%" if r["oos_net"] is not None else "n/a"
        L += [f"### {r['family']} ({r['tier']}): {r['verdict']}, {net} over {r['oos_trades']} trades", "",
              scenarios.markdown(sc), ""]
    (OUT / "scenarios.md").write_text("\n".join(L) + "\n")
    try:
        (FILES / "reports").mkdir(parents=True, exist_ok=True)
        for f in ("scenarios.json", "scenarios.md"):
            shutil.copy(OUT / f, FILES / "reports" / f)
    except OSError as e:
        print("scenario mirror skipped:", e)
    return out
