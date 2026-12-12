"""Build reports/tape_learnings.json for the dashboard Server page ("what the bot learned", recorder thread 11 Dec).

Inputs: tape/findings.json (plain-English titles, status and effect, kept by the morning book read) and the book
read summaries reports/tape/book_read_<date>.json (which recorded sessions and tickers fed each finding).
publish.py copies the output to paper-log autolab/tape_learnings.json.
"""
from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parent / "reports"


def build() -> dict:
    src = json.loads((HERE / "findings.json").read_text())
    reads = sorted((REPORTS / "tape").glob("book_read_*.json"))
    sessions, l2_syms, l1_namedays, l2_namedays = [], set(), 0, 0
    if reads:
        last = json.loads(reads[-1].read_text())
        sessions = [str(d) for d in last.get("dates", [])]
        for names in (last.get("symbols") or {}).values():
            l2_syms.update(names)
        l2_namedays = int(last.get("namedays") or 0)
        l1_namedays = int((last.get("level1") or {}).get("namedays") or 0)
    added = {}
    bl = HERE.parent / "ledger" / "idea_backlog.jsonl"
    if bl.exists():
        for line in bl.read_text().splitlines():
            r = json.loads(line)
            if r.get("id", "").startswith("T"):
                added[r["id"]] = r.get("added")
    out = []
    for f in src["findings"]:
        scope = f.get("scope", "l1")
        row = {"id": f["id"], "date": added.get(f["id"]) or (sessions[-1] if sessions else None),
               "title": f["title"], "status": f["status"], "effect": f.get("effect", ""),
               "n": l2_namedays if scope == "l2" else l1_namedays if scope == "l1" else None,
               "sessions": sessions if f.get("source") == "live" else [],
               "symbols": sorted(l2_syms) if scope == "l2" else [],
               "source": f.get("source", "live")}
        if sessions and f.get("source") == "live":
            row["date"] = sessions[-1]          # last tested on the newest read
        if f.get("note"):
            row["note"] = f["note"]
        out.append(row)
    return {"updated": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "findings": out}


def write() -> Path:
    p = REPORTS / "tape_learnings.json"
    p.write_text(json.dumps(build(), indent=1))
    return p


if __name__ == "__main__":
    print(write())
