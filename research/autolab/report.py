"""Plain-English write-ups of the ledger: a round report, the running scoreboard and proposals."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

from controls import HERE, PASS, _rows, counts

OUT = HERE / "reports"
FILES = Path("/mnt/project-files/autolab/")


def pct(x, d=2):
    return "n/a" if x is None else f"{100 * x:+.{d}f}%"


def line(r):
    acct = r.get("account") or {}
    return (f"| {r['family']} | {r['tier']} | {r['verdict']} | {r.get('oos_trades', 0)} | "
            f"{pct(r.get('oos_net'))} | {pct(r.get('random_net')) if 'random_net' in r else '-'} | "
            f"{r.get('dsr', float('nan')):.2f} | {pct(acct.get('per_week'), 2) if acct else '-'} | {r['failed_at'] or '-'} |")


HEAD = ("| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |\n"
        "|---|---|---|---|---|---|---|---|---|")


def write_reports(today, done):
    OUT.mkdir(exist_ok=True)
    ideas = _rows("ideas.jsonl")
    c = counts()
    tally = (f"Project-wide count: {c['historic_ideas'] + c['external_ideas'] + c['loop_ideas']} ideas and about "
             f"{c['historic_variants'] + c['external_variants'] + c['loop_variants']:,} settings tested "
             f"({c['loop_ideas']} ideas / {c['loop_variants']} settings by this loop, "
             f"{c['external_ideas']} / {c['external_variants']} by other threads' studies).")
    if not done:
        prev = OUT / "latest.json"
        if prev.exists():
            done_rows = json.loads(prev.read_text()).get("round", [])
        else:
            done_rows = []
    if done:
        body = [f"# Research loop round, {today}", "", tally, "",
                "Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. "
                f"Pass mark {pct(PASS['net_per_trade'], 1)}/trade, {PASS['min_trades']}+ trades. "
                "\"main\" = $20m+/day traded and $5+ (stand-in for >$1bn); \"small\" = $3m-$20m/day, backtest only.", "",
                HEAD] + [line(r) for r in done] + ["", "## Detail", ""]
        for r in done:
            body += [f"### {r['family']} ({r['tier']}): {r['verdict']}", r["idea"], ""]
            if r.get("by_year"):
                body.append("By test year (trades, net/trade): " + ", ".join(
                    f"{y}: {n} / {pct(m)}" for y, (n, m) in sorted(r["by_year"].items())))
            if r.get("account"):
                a = r["account"]
                body.append(f"3-slot ~£1k account: {pct(a['per_year'], 1)}/yr, {pct(a['per_week'])}/week, "
                            f"worst fall {pct(a['worst_fall'], 0)}, {a['taken']} trades taken.")
            if r.get("holdout"):
                h = r["holdout"]
                body.append(f"Locked final year ({h['from']} to {h['to']}): {h['trades']} trades, {pct(h['net'])} net/trade.")
            if r.get("scenarios") and "error" not in r["scenarios"]:
                import scenarios
                body += ["", "By scenario (bands fixed in advance; * = under 30 trades):", "", scenarios.markdown(r["scenarios"])]
            body.append("")
        (OUT / f"round-{today}.md").write_text("\n".join(body))
    board = ["# Research loop scoreboard", "", tally, "", HEAD] + [line(r) for r in ideas]
    (OUT / "scoreboard.md").write_text("\n".join(board) + "\n")
    props = [r for r in ideas if r["verdict"] in ("PROPOSE", "WATCH")]
    pb = ["# Proposals for James", "",
          "PROPOSE = passed every gate including the locked final year. WATCH = passed every gate that could be "
          "judged, but the final year had too few trades. Neither is traded until James approves.", ""]
    pb += ([HEAD] + [line(r) for r in props]) if props else ["None yet."]
    (OUT / "proposals.md").write_text("\n".join(pb) + "\n")
    n_all = c["historic_ideas"] + c["external_ideas"] + c["loop_ideas"]
    rnd = done if done else done_rows
    if props:
        headline = (f"RESEARCH: {len(props)} idea(s) awaiting James: "
                    + ", ".join(f"{r['family']} ({r['tier']}, {r['verdict']})" for r in props))
    else:
        headline = (f"RESEARCH: no idea has passed yet ({n_all} tested project-wide). "
                    + (f"Last round {len(rnd)} tested, best {max(rnd, key=lambda r: r.get('oos_net') or -9)['family']}." if rnd else ""))
    latest = {"updated": today, "headline": headline, "counts": c, "pass_mark": PASS,
              "round": [{k: r.get(k) for k in ("family", "tier", "verdict", "oos_trades", "oos_net", "failed_at")} for r in done] if done else done_rows,
              "proposals": [{k: r.get(k) for k in ("family", "tier", "verdict", "idea", "picks", "oos_trades", "oos_net",
                                                    "random_net", "dsr", "account", "holdout", "by_year")} for r in props]}
    (OUT / "latest.json").write_text(json.dumps(latest, indent=1, default=str))
    try:   # a copy for the Obsidian vault (seed folder until the vault repo exists)
        vault = Path("/mnt/project-files/obsidian-vault-seed/06 Research/")
        if vault.exists():
            (vault / "Research loop scoreboard.md").write_text(
                "Updated by the nightly research loop. Code: repo `research/autolab`.\n\n" + "\n".join(board) + "\n")
    except OSError:
        pass
    try:
        (FILES / "reports").mkdir(parents=True, exist_ok=True)
        for p in list(OUT.glob("*.md")) + list(OUT.glob("*.json")):
            shutil.copy(p, FILES / "reports" / p.name)
    except OSError as e:
        print("report mirror skipped:", e)
