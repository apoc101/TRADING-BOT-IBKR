"""Start-of-round check: which lines of the four idea inboxes are not in the backlog yet.

    python research/autolab/inbox_check.py            # prints new lines, exit code 0
    python research/autolab/inbox_check.py --json     # the same as JSON

Inboxes (ROUTINE.md): the weekly review and the GitHub sweep write project files; the news-type tracker and the
hourly pattern engine write the paper-log branch, read here through datasrc so the check follows
config/data_repo.txt. A line counts as merged when its id appears anywhere in ledger/idea_backlog.jsonl, or is one
of the ALIASES (inbox ids that were merged under a backlog id before ids were kept in the backlog text).
Nothing is written: merging a new line into the backlog stays a deliberate step of the round.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import datasrc  # noqa: E402

BACKLOG = HERE / "ledger" / "idea_backlog.jsonl"
FILES = {"weekly review": Path("/mnt/project-files/daily-review/autolab_inbox.jsonl"),
         "github sweep": Path("/mnt/project-files/github-sweep/autolab_inbox.jsonl")}
BRANCH = {"news tracker": "news_tracker/autolab_inbox.jsonl",
          "hourly patterns": "intraday_patterns/autolab_inbox.jsonl"}
ALIASES = {"W2026-12-04-1": "B161",
           "N-offering-own_history-big_movers_before_(5%plus)-x_d5": "B035"}


def _lines(text: str) -> list[dict]:
    out = []
    for ln in text.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            out.append(json.loads(ln))
        except ValueError:
            out.append({"id": None, "unreadable": ln[:200]})
    return out


def read_inboxes() -> dict:
    """source name -> list of inbox lines (None when the source could not be read)."""
    out = {}
    for name, p in FILES.items():
        try:
            out[name] = _lines(p.read_text())
        except OSError:
            out[name] = None
    for name, path in BRANCH.items():
        raw = datasrc.api_raw("paper-log", path)
        out[name] = None if raw is None else _lines(raw.decode(errors="replace"))
    return out


def new_lines(inboxes: dict, backlog_text: str, aliases: dict = ALIASES) -> dict:
    """source name -> inbox lines whose id is neither in the backlog text nor a known alias."""
    out = {}
    for name, rows in inboxes.items():
        if rows is None:
            continue
        out[name] = [r for r in rows if not r.get("id") or (r["id"] not in backlog_text and r["id"] not in aliases)]
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    inboxes = read_inboxes()
    new = new_lines(inboxes, BACKLOG.read_text() if BACKLOG.exists() else "")
    if a.json:
        print(json.dumps({"unreadable_sources": [k for k, v in inboxes.items() if v is None], "new": new}, indent=1))
        return 0
    for name, rows in inboxes.items():
        if rows is None:
            print(f"{name:16s} COULD NOT BE READ")
            continue
        print(f"{name:16s} {len(rows):3d} lines, {len(new[name])} new")
        for r in new[name]:
            print("   NEW", json.dumps(r)[:600])
    return 0


if __name__ == "__main__":
    sys.exit(main())
