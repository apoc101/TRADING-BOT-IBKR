"""The kill switch: one small file every bot reads before it opens a new trade.

<state>/control/halt.json holds {"halted": true, "by": ..., "reason": ..., "at": ...}. While it says
halted, no bot opens a new trade; open trades are still managed (stops, timed exits). The overseer may
set it; only James clears it (dashboard button or the "Bot control" workflow). See docs/overseer.md.

Usage: python -m tradebot.control --state paper-log --action halt|resume [--by dashboard] [--reason "..."]
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


def _file(state: Path) -> Path:
    return Path(state) / "control" / "halt.json"


def status(state: Path) -> dict:
    """The switch as stored; {"halted": False} when it has never been used. An unreadable file counts as
    halted: a broken switch must fail safe."""
    f = _file(state)
    if not f.exists():
        return {"halted": False}
    try:
        d = json.loads(f.read_text())
        return d if isinstance(d, dict) and "halted" in d else {"halted": True, "by": "control", "reason": "halt file unreadable"}
    except (ValueError, OSError):
        return {"halted": True, "by": "control", "reason": "halt file unreadable"}


def halted(state: Path) -> str | None:
    """Why new trades are blocked, or None."""
    s = status(state)
    if not s.get("halted"):
        return None
    return f"trading halted by {s.get('by') or 'unknown'}: {s.get('reason') or 'no reason given'}"


def set_halt(state: Path, by: str, reason: str, now: datetime | None = None) -> dict:
    """Switch trading off. An existing halt is kept (first reason wins) so the cause is not overwritten."""
    cur = status(state)
    if cur.get("halted") and _file(state).exists() and cur.get("reason") != "halt file unreadable":
        return cur
    d = {"halted": True, "by": by, "reason": reason, "at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds")}
    _write(state, d)
    return d


def resume(state: Path, by: str, reason: str = "", now: datetime | None = None) -> dict:
    prev = status(state)
    d = {"halted": False, "by": by, "reason": reason, "at": (now or datetime.now(timezone.utc)).isoformat(timespec="seconds"),
         "previous": {k: prev.get(k) for k in ("by", "reason", "at")} if prev.get("halted") else None}
    _write(state, d)
    return d


def _write(state: Path, d: dict) -> None:
    f = _file(state)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=1))
    with open(f.parent / "history.jsonl", "a") as fh:
        fh.write(json.dumps(d) + "\n")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    ap.add_argument("--action", required=True, choices=["halt", "resume", "status"])
    ap.add_argument("--by", default="James")
    ap.add_argument("--reason", default="")
    a = ap.parse_args()
    if a.action == "halt":
        d = set_halt(Path(a.state), a.by, a.reason or "switched off by hand")
    elif a.action == "resume":
        d = resume(Path(a.state), a.by, a.reason)
    else:
        d = status(Path(a.state))
    print(json.dumps(d))
    return 0


if __name__ == "__main__":
    sys.exit(main())
