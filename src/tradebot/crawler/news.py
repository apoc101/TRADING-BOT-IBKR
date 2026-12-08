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
    seen, uniq = set(), []                 # history filled in later lands out of order, and may repeat an id
    for s in sorted(out, key=lambda x: (x.get("id") or 0)):
        if s.get("id") not in seen:
            seen.add(s.get("id"))
            uniq.append(s)
    return uniq


GAPS_FILE = Path(__file__).resolve().parents[3] / "config" / "news_gaps.json"
LIVE_PREFIX = "news-"       # the wire sources: the cleanest measure of how fast the crawler sees a release


def gaps() -> list[dict]:
    """Windows in which stored news is incomplete (config/news_gaps.json): [{start, end, status, why}], times UTC.
    A window marked "pending backfill" still counts; one marked "backfilled" has been refilled and is left out."""
    try:
        return [w for w in json.loads(GAPS_FILE.read_text()).get("windows") or []
                if w.get("start") and w.get("end") and w.get("status") != "backfilled"]
    except (OSError, ValueError):
        return []


def in_gap(ts, windows: list[dict] | None = None) -> bool:
    """True when `ts` falls in a window where stored news is incomplete. Use it to drop or flag a period in a
    backtest or review: no signal there means "not collected", not "no news"."""
    try:
        t = pd.Timestamp(ts)
        t = t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    except (ValueError, TypeError):
        return False
    return any(pd.Timestamp(w["start"]) <= t <= pd.Timestamp(w["end"]) for w in (gaps() if windows is None else windows))


def delay_summary(root: Path, now: pd.Timestamp, days: int = 12) -> list[dict]:
    """Per New York day, how long after publication the crawler first saw wire releases (`seen_delay_minutes`):
    count, median, 90th percentile and the share seen within 5 minutes. Records only; it shows whether a change on
    the crawler's side (such as the faster polling from 7 Dec 2026 23:00 UTC) reached the bot."""
    rows = []
    for s in read_signals(root, now, days):
        d = s.get("seen_delay_minutes")
        if not str(s.get("source") or "").startswith(LIVE_PREFIX) or not isinstance(d, (int, float)) or d < 0 or d > 1440:
            continue                                            # older than a day is history being filled in, not a delay
        try:
            rows.append((pd.Timestamp(s["first_seen_at"]).tz_convert(NY).date().isoformat(), float(d)))
        except (KeyError, ValueError, TypeError):
            continue
    if not rows:
        return []
    df = pd.DataFrame(rows, columns=["day", "delay"])
    win = gaps()
    out = []
    for day, g in df.groupby("day"):
        t0 = pd.Timestamp(day, tz=NY)
        out.append({"day": day, "wire_releases": int(len(g)), "median_min": round(float(g["delay"].median()), 1),
                    "p90_min": round(float(g["delay"].quantile(0.9)), 1),
                    "within_5_min_pct": round(100 * float((g["delay"] <= 5).mean()), 1),
                    "incomplete": any(pd.Timestamp(w["start"]) < t0 + pd.Timedelta(days=1) and pd.Timestamp(w["end"]) >= t0 for w in win)})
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


def earnings(root: Path, now: pd.Timestamp) -> dict:
    """Upcoming earnings dates the crawler holds: {dates_ok, by_symbol: {SYM: {date, time_of_day, days_away}}}.

    dates_ok is true only when the crawler says its earnings calendar is loading (health.earnings_dates_ok
    and the list's own `complete`). When false, a stock with no date here may still have earnings coming.
    """
    try:
        j = json.loads((root / "latest.json").read_text())
    except (ValueError, OSError):
        return dict(dates_ok=False, by_symbol={})
    e, today = j.get("earnings") or {}, now.tz_convert(NY).date()
    by = {}
    for it in e.get("items") or []:
        try:
            away = (pd.Timestamp(it["date"]).date() - today).days
        except (KeyError, ValueError, TypeError):
            continue
        if away >= 0 and (it["ticker"] not in by or away < by[it["ticker"]]["days_away"]):
            by[it["ticker"]] = dict(date=it["date"], time_of_day=it.get("time_of_day") or "unknown", days_away=away)
    ok = bool(e.get("complete")) and bool((j.get("health") or {}).get("earnings_dates_ok"))
    return dict(dates_ok=ok, by_symbol=by)


def weak(s: dict) -> str | None:
    """Why a signal says little about this stock, or None. BOT_API.md says to weigh these near zero or lower."""
    d = s.get("data") if isinstance(s.get("data"), dict) else {}
    if d.get("roundup"):
        return "roundup"            # a "stocks moving" story that tags more than five tickers
    if d.get("matched_by") == "name":
        return "name match"         # the company is only named in someone else's press release
    return None


def tags(root: Path, now: pd.Timestamp, symbols=None) -> dict[str, dict]:
    """Per symbol: signals in the last 24 hours and 7 days, labels, warnings and the newest headline.

    Roundup stories and name-only matches are counted apart (weak_24h) and never set the labels or the
    headline. A trading halt in the last 24 hours is flagged (halted_24h; news_halt for news or
    regulatory halts). `confirmed` is true when a press release was backed by an SEC filing.
    """
    want = None if symbols is None else set(symbols)
    day_ago = now - pd.Timedelta(hours=24)
    out: dict[str, dict] = {}
    for s in read_signals(root, now, 7):
        sym = s.get("ticker")
        if not sym or (want is not None and sym not in want):
            continue
        t = out.setdefault(sym, dict(n_24h=0, n_7d=0, weak_24h=0, labels=[], warnings=[], halted_24h=False, news_halt=False,
                                     confirmed=False, latest=None, latest_at=None, latest_url=None))
        recent = pd.Timestamp(s["first_seen_at"]) >= day_ago
        if weak(s):
            t["weak_24h"] += int(recent)
            continue
        t["n_7d"] += 1
        if recent and s.get("type") == "trading-halt":
            t["halted_24h"] = True
            t["news_halt"] = t["news_halt"] or bool((s.get("data") or {}).get("news_halt"))
        if recent and s.get("confirmed"):
            t["confirmed"] = True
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
