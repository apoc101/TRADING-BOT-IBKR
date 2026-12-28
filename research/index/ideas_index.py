"""One index of every strategy idea tested in this project, across all research threads.

Why: ideas are tested by several threads (the research loop "autolab", the news and filing event study,
the movers lab, older one-off studies), each with its own ledger. Before testing something new, a session
should be able to see in one place whether it (or its mirror) was already tested, what killed it, and which
near misses exist anywhere. This script only READS those ledgers and writes a summary. It never changes a
ledger, a verdict or a trading rule.

Usage:
    python -I research/index/ideas_index.py                 # write the index (project files + repo copy)
    python -I research/index/ideas_index.py --search gap fade   # list past ideas matching all words

Writes research-index/ideas_index.{md,json} in project files (and research/index/ in the repo with --repo).
"""
from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PF = Path(os.environ.get("PROJECT_FILES", "/mnt/project-files/"))
OUT = PF / "research-index"

# Each source: (name, candidate paths; the longest readable copy wins, since mirrors can lag)
AUTOLAB_LEDGERS = [PF / "autolab" / "ledger", ROOT / "research" / "autolab" / "ledger"]
AUTOLAB_REPORTS = [PF / "autolab" / "reports", ROOT / "research" / "autolab" / "reports"]
NEWS_LEDGERS = [PF / "backtesting-data" / "2026-12-04 news history" / "ledger", ROOT / "research" / "newsevents" / "ledger"]
MOVERS = [PF / "movers-research", ROOT / "research" / "movers" / "ledger"]
# Ledgers other threads keep with the same gates (the research loop's list of them)
EXTERNAL = [PF / "autolab" / "ledger" / "external.json", ROOT / "research" / "autolab" / "ledger" / "external.json"]

# Rough themes, so the same underlying effect tested under different names shows up together.
THEMES = [
    ("fade/short of an overextended or distressed stock", -1,
     r"short|fade|deadcat|lottery|extension|squeeze|reverse_split|dilution|lockup|crash|breakdown|gap_fail"),
    ("dip / rebound / capitulation long", 1, r"dip|rebound|reclaim|washout|capitulation|tax_loss|bounce|new_low"),
    ("breakout / momentum long", 1, r"breakout|new_high|gap_hold|momentum|orb|in_play|coil|accumulation|gap_long|ext_volume_gap_long"),
    ("ownership / filing event (insider, buyback, splits, 8-K)", 0, r"insider|buyback|split|8k|filing|news_"),
    ("calendar / seasonal", 0, r"season|month|calendar|january|tax_loss|overnight"),
    ("volume / attention", 0, r"volume|attention|quiet|ext_"),
]


def _read_jsonl(paths: list[Path], name: str) -> list[dict]:
    best: list[dict] = []
    for d in paths:
        f = d / name
        try:
            rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        except (OSError, ValueError):
            continue
        if len(rows) > len(best):
            best = rows
    return best


def _read_json(paths: list[Path], name: str):
    for d in paths:
        try:
            return json.loads((d / name).read_text())
        except (OSError, ValueError):
            continue
    return None


def themes_of(family: str, side: int | None) -> list[str]:
    out = []
    for label, s, pat in THEMES:
        if re.search(pat, family) and (s == 0 or side is None or s == side):
            out.append(label)
    return out or ["other"]


def _external() -> tuple[list[tuple[str, list[Path]]], list[dict]]:
    """Other threads' ledgers from external.json: (gated ledgers with an ideas.jsonl, summary rows for the search)."""
    cfg = None
    for f in EXTERNAL:
        try:
            cfg = json.loads(f.read_text())
            break
        except (OSError, ValueError):
            continue
    gated, summaries = [], []
    known = {str(p).rstrip("/") for p in NEWS_LEDGERS + MOVERS}
    for led in (cfg or {}).get("ledgers", []):
        d = Path(led.get("path", ""))
        if not led.get("path") or str(d).rstrip("/") in known:
            continue
        name = re.sub(r"\s*\(thread:.*\)\s*$", "", led.get("name", d.name)).strip().lower()
        if led.get("format") == "summary":
            summaries += [dict(r, source=name) for r in _read_jsonl([d], "trials.jsonl")]
        else:
            gated.append((name, [d]))
    return gated, summaries


def collect() -> dict:
    ideas = []
    ext_gated, ext_summaries = _external()
    for src, paths in [("autolab", AUTOLAB_LEDGERS), ("news/filing study", NEWS_LEDGERS)] + ext_gated:
        for r in _read_jsonl(paths, "ideas.jsonl"):
            acct = r.get("account") or {}
            ideas.append({
                "source": src, "date": r.get("date"), "family": r.get("family"), "tier": r.get("tier"),
                "side": r.get("side"), "verdict": r.get("verdict"), "failed_at": r.get("failed_at"),
                "oos_trades": r.get("oos_trades"), "oos_net": r.get("oos_net"),
                "trades_per_year": r.get("trades_per_year"), "account_per_year": acct.get("per_year"),
                "worst_fall": acct.get("worst_fall"), "idea": r.get("idea", ""),
            })
    for i in ideas:
        i["themes"] = themes_of(i["family"] or "", i["side"])
    historic = (_read_json(AUTOLAB_LEDGERS, "historic.json") or {}).get("studies", [])
    movers = _read_jsonl(MOVERS, "trials.jsonl")
    backlog = _read_jsonl(AUTOLAB_LEDGERS, "idea_backlog.jsonl")
    forward = _read_json(AUTOLAB_REPORTS, "forward.json") or []
    return {"ideas": ideas, "historic": historic, "movers": movers, "backlog": backlog, "forward": forward,
            "other_studies": ext_summaries}


def near_misses(ideas: list[dict]) -> list[dict]:
    """Failed only on evidence (trade count, luck, steadiness) while clearing +0.5%/trade net."""
    soft = ("luck", "too few", "steady")
    rows = [i for i in ideas if i["verdict"] != "PASS" and (i["oos_net"] or 0) >= 0.005
            and any(s in (i["failed_at"] or "") for s in soft)]
    return sorted(rows, key=lambda i: -(i["oos_net"] or 0))


def _pct(x, d=2):
    return "" if x is None else f"{x * 100:+.{d}f}%"


def render(data: dict) -> str:
    ideas = data["ideas"]
    n_hist = sum(s.get("ideas", 0) for s in data["historic"])
    n_mov = sum(t.get("ideas", 0) for t in data["movers"])
    families = {i["family"] for i in ideas}
    out = ["# Every strategy idea tested, all threads",
           "",
           "Built by `research/index/ideas_index.py` (read-only summary of the ledgers; it changes nothing).",
           f"Gated ideas: {len(families)} families / {len(ideas)} family-tier tests "
           f"(autolab, news/filing study and other threads' gated ledgers); older studies {n_hist} ideas; "
           f"movers lab {n_mov} ideas; other studies {sum(t.get('ideas', 0) for t in data.get('other_studies', []))} ideas. "
           f"Passes: {sum(i['verdict'] == 'PASS' for i in ideas)}.",
           "",
           "## Near misses anywhere (cleared +0.5%/trade, failed only on evidence)",
           "",
           "| idea | tier | side | source | test trades | net/trade | trades/yr | account/yr | worst fall | failed at |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for i in near_misses(ideas):
        side = "long (cash OK)" if i["side"] == 1 else "short (margin)"
        out.append(f"| {i['family']} | {i['tier']} | {side} | {i['source']} | {i['oos_trades']} | {_pct(i['oos_net'])} | "
                   f"{i['trades_per_year'] or ''} | {_pct(i['account_per_year'], 0)} | {_pct(i['worst_fall'], 0)} | {i['failed_at']} |")
    out += ["", "Rare but large ones (failed only on the 300-trade count) can never pass alone; the way to "
            "test them is one pooled 'event book' idea, counted once in the luck bar.", "",
            "## By theme (same effect under different names)", "",
            "| theme | tests | best net/trade (test years) | families |", "|---|---|---|---|"]
    for label, _, _ in THEMES + [("other", 0, "")]:
        rows = [i for i in ideas if label in i["themes"]]
        if not rows:
            continue
        best = max(rows, key=lambda i: i["oos_net"] or -9)
        fams = ", ".join(sorted({i["family"] for i in rows}))
        out.append(f"| {label} | {len(rows)} | {_pct(best['oos_net'])} ({best['family']} {best['tier']}) | {fams} |")
    fwd = [f for f in data["forward"] if f.get("near_miss")]
    if fwd:
        out += ["", "## Near misses on new data (autolab forward log)", "",
                "| idea | tier | since | backtest net | closed trades | live net |", "|---|---|---|---|---|---|"]
        for f in fwd:
            out.append(f"| {f['family']} | {f['tier']} | {f.get('since')} | {_pct(f.get('backtest_net'))} | "
                       f"{f.get('closed_trades')} | {_pct(f.get('net'))} |")
        out.append("")
        out.append("Near misses from the news/filing study and the movers lab are NOT in this forward log yet.")
    out += ["", "## Older studies (before the loop)", ""]
    out += [f"- {s['date']} {s['study']}: {s.get('ideas')} ideas, {s.get('variants')} versions, {s.get('result')}"
            for s in data["historic"]]
    out += [f"- {t.get('date', '')} movers lab: {t.get('idea')} ({t.get('ideas')} ideas, {t.get('settings')} settings): {t.get('verdict')}"
            for t in data["movers"]]
    queued = [b for b in data["backlog"] if str(b.get("status", "")).startswith("queued")]
    out += ["", f"## Backlog still queued ({len(queued)})", ""]
    out += [f"- {b['id']}: {b.get('idea')}" for b in queued]
    out += ["", "## Every gated test", "",
            "| date | idea | tier | side | source | verdict | failed at | trades | net/trade |", "|---|---|---|---|---|---|---|---|---|"]
    for i in sorted(ideas, key=lambda i: (i["date"] or "", i["family"] or "")):
        out.append(f"| {i['date']} | {i['family']} | {i['tier']} | {i['side']} | {i['source']} | {i['verdict']} | "
                   f"{i['failed_at'] or ''} | {i['oos_trades']} | {_pct(i['oos_net'])} |")
    return "\n".join(out) + "\n"


def search(data: dict, words: list[str]) -> list[str]:
    words = [w.lower() for w in words]
    hits = []
    pool = [(f"[{i['source']}] {i['date']} {i['family']} {i['tier']} {i['verdict']} {i['failed_at'] or ''} "
             f"net {_pct(i['oos_net'])}: {i['idea']}") for i in data["ideas"]]
    pool += [f"[backlog] {b.get('id')} {b.get('status')}: {b.get('idea')} ({b.get('source')})" for b in data["backlog"]]
    pool += [f"[older study] {s['date']} {s['study']}: {s.get('result')}" for s in data["historic"]]
    pool += [f"[movers lab] {t.get('date', '')} {t.get('idea')}: {t.get('verdict')}" for t in data["movers"]]
    pool += [f"[{t.get('source')}] {t.get('date', '')} {t.get('study', '')}: {t.get('idea', '')} {t.get('verdict', '')}"
             for t in data.get("other_studies", [])]
    for line in pool:
        low = line.lower().replace("_", " ")
        if all(w in low for w in words):
            hits.append(line)
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--search", nargs="+")
    ap.add_argument("--repo", action="store_true", help="also write research/index/ideas_index.md in the repo")
    a = ap.parse_args()
    data = collect()
    if a.search:
        print("\n".join(search(data, a.search)) or "no match")
        return
    md = render(data)
    js = {"near_misses": near_misses(data["ideas"]), "ideas": data["ideas"]}
    try:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "ideas_index.md").write_text(md)
        (OUT / "ideas_index.json").write_text(json.dumps(js, indent=1, default=str))
        print("wrote", OUT / "ideas_index.md")
    except OSError as e:
        print("project files not writable:", e)
    if a.repo:
        (ROOT / "research" / "index" / "ideas_index.md").write_text(md)
    print(md[:3000])


if __name__ == "__main__":
    main()
