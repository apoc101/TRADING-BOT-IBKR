"""What the crawler has stored about each stock, read back from the log folder.

`tags()` is what the paper trader and the dashboard use: for each symbol, how many crawler signals it
had in the last day and week, their labels and any dilution warnings. These are notes on a decision,
not rules: nothing here decides a trade.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

NY = "America/New_York"
FRESH_MINUTES = 40          # a snapshot older than this (two missed passes) counts as stale


def read_signals(root: Path, now: pd.Timestamp, days: int = 7) -> list[dict]:
    """Stored signals first seen in the last `days` days, oldest first."""
    out, d0 = [], (now.tz_convert(NY) - pd.Timedelta(days=days)).date().isoformat()
    base = root / "days"
    if not base.exists():
        return out
    cutoff = now - pd.Timedelta(days=days)
    for d in sorted(p for p in base.iterdir() if p.is_dir() and p.name >= d0):
        f = d / "signals.jsonl"
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            try:
                s = json.loads(line)
                if pd.Timestamp(s["first_seen_at"]) >= cutoff:
                    out.append(s)
            except (ValueError, KeyError, TypeError):
                continue
    return out


def feed_state(root: Path, now: pd.Timestamp) -> dict:
    """Is the stored snapshot usable right now? {ok, why, age_minutes}."""
    f = root / "latest.json"
    if not f.exists():
        return dict(ok=False, why="no crawler data yet", age_minutes=None)
    try:
        j = json.loads(f.read_text())
        age = (now - pd.Timestamp(j["fetched_at"])).total_seconds() / 60
    except (ValueError, KeyError, TypeError, OSError):
        return dict(ok=False, why="crawler snapshot unreadable", age_minutes=None)
    if age > FRESH_MINUTES:
        return dict(ok=False, why=f"crawler data is {age:.0f} minutes old", age_minutes=round(age))
    h = j.get("health") or {}
    if not h.get("ok"):
        return dict(ok=False, why="; ".join(map(str, h.get("reasons") or ["crawler reports not ok"]))[:200], age_minutes=round(age))
    return dict(ok=True, why=None, age_minutes=round(age))


def tags(root: Path, now: pd.Timestamp, symbols=None) -> dict[str, dict]:
    """Per symbol: signals in the last 24 hours and 7 days, labels, warnings and the newest headline."""
    want = None if symbols is None else set(symbols)
    day_ago = now - pd.Timedelta(hours=24)
    out: dict[str, dict] = {}
    for s in read_signals(root, now, 7):
        sym = s.get("ticker")
        if not sym or (want is not None and sym not in want):
            continue
        t = out.setdefault(sym, dict(n_24h=0, n_7d=0, labels=[], warnings=[], latest=None, latest_at=None, latest_url=None))
        t["n_7d"] += 1
        recent = pd.Timestamp(s["first_seen_at"]) >= day_ago
        if recent:
            t["n_24h"] += 1
            if s.get("label") and s["label"] not in t["labels"]:
                t["labels"].append(s["label"])
        for w in s.get("warnings") or []:
            if w not in t["warnings"]:
                t["warnings"].append(w)
        t.update(latest=(s.get("title") or s.get("label") or s.get("type") or "")[:140], latest_at=s["first_seen_at"],
                 latest_url=s.get("url"))
    return out
