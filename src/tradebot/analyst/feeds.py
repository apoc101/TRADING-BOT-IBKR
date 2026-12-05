"""More inputs to the nightly review. All are suggestions only and never change a rule.

shadow_review: the shadow strategies (src/tradebot/pipeline/shadow.py, paper-log shadow/latest.json).
  These are research near misses followed forward on live data, with no orders.
daily_review: the "Review strategies against live daily data" loop (paper-log daily_review/). James asked
  on 5 Dec 2026 for its weekly report to be in the pipeline (email later). It has weekly/latest.json with
  the week's patterns and nightly/latest.json with near-miss signals.
news_tracker_review: how stocks move after each kind of news (tradebot.newslab.tracker, analysis/news_tracker.json).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

STALE_WEEKLY_DAYS = 9
STALE_NIGHTLY_DAYS = 4


def _load(p: Path):
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except (ValueError, OSError):
        return None


def _age_days(p: Path, now: pd.Timestamp) -> float | None:
    try:
        return round((now.timestamp() - p.stat().st_mtime) / 86400, 1)
    except OSError:
        return None


def _f(x, d=2) -> str:
    return "-" if not isinstance(x, (int, float)) else f"{x:+.{d}f}%"


# ---------- shadow strategies ----------
def shadow_review(state: Path) -> dict | None:
    s = _load(Path(state) / "shadow" / "latest.json")
    if not s:
        return None
    rows = [r for r in s.get("strategies") or [] if isinstance(r, dict)]
    return {"as_of": s.get("as_of"), "error": s.get("error"), "strategies": rows,
            "running": sum(r.get("status") == "running" for r in rows),
            "waiting": sum(r.get("status") == "waiting" for r in rows),
            "new_tonight": {r["strategy"]: r.get("today") for r in rows if r.get("today")}}


def shadow_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    if r.get("error"):
        out.append(f"SHADOW: tonight's shadow-strategy step failed ({r['error']}); setups were not recorded.")
    broken = [x for x in r.get("strategies", []) if x.get("status") == "error"]
    if broken:
        out.append("SHADOW: these shadow strategies failed tonight: "
                   + "; ".join(f"{x.get('strategy')} ({x.get('error')})" for x in broken))
    if r.get("new_tonight"):
        out.append("SHADOW: new setups tonight (records only, not traded): "
                   + "; ".join(f"{k} {', '.join(v[:5])}" for k, v in r["new_tonight"].items()))
    for x in r.get("strategies", []):
        if (x.get("closed") or 0) >= 30 and isinstance(x.get("net_pct"), (int, float)):
            out.append(f"SHADOW: {x['strategy']} has {x['closed']} forward trades at {x['net_pct']:+.2f}%/trade "
                       f"(backtest {_f(x.get('backtest_net_pct'))}); a promotion review is due (James decides).")
    return out


def shadow_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Shadow strategies (research near misses on live data, records only)", "",
         f"As of {r.get('as_of')}: {r['running']} running, {r['waiting']} waiting for data or code."
         + (f" This run failed: {r['error']}." if r.get("error") else ""), "",
         "| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |",
         "|---|---|---|---|---|---|---|---|---|"]
    for x in r["strategies"]:
        if x.get("status") != "running":
            continue
        L.append(f"| {x.get('strategy')} | {x.get('tier')} | {x.get('side')} | {x.get('closed', 0)} | {_f(x.get('net_pct'))} | "
                 f"{x.get('wins', 0)} | {_f(x.get('backtest_net_pct'))} | {', '.join((x.get('open') or [])[:6]) or '-'} | "
                 f"{', '.join((x.get('today') or [])[:6]) or '-'} |")
    waiting = [x for x in r["strategies"] if x.get("status") == "waiting"]
    if waiting:
        L += ["", "Waiting: " + "; ".join(f"{x.get('strategy')} ({x.get('waiting_for')})" for x in waiting) + "."]
    return L


# ---------- the daily/weekly review loop ----------
def daily_review(state: Path, now: pd.Timestamp | None = None) -> dict | None:
    base = Path(state) / "daily_review"
    wf, nf = base / "weekly" / "latest.json", base / "nightly" / "latest.json"
    weekly, nightly = _load(wf), _load(nf)
    if not weekly and not nightly:
        return None
    now = now or pd.Timestamp.now(tz="UTC")
    inbox = 0
    try:
        inbox = sum(1 for x in (base / "autolab_inbox.jsonl").read_text().splitlines() if x.strip())
    except OSError:
        pass
    wa, na = _age_days(wf, now) if weekly else None, _age_days(nf, now) if nightly else None
    return {"weekly": weekly if isinstance(weekly, dict) else None, "nightly": nightly if isinstance(nightly, dict) else None,
            "weekly_age_days": wa, "nightly_age_days": na,
            "weekly_stale": wa is not None and wa > STALE_WEEKLY_DAYS,
            "nightly_stale": na is not None and na > STALE_NIGHTLY_DAYS,
            "ideas_sent_to_research": inbox}


def _short(v, n=5) -> str:
    """A compact one-line view of whatever shape a field has (number, dict, list of dicts or strings)."""
    if isinstance(v, (int, float)):
        return f"{v:g}"
    if isinstance(v, dict):
        return ", ".join(f"{k} {_short(x, 3)}" for k, x in list(v.items())[:n])
    if isinstance(v, list):
        parts = []
        for x in v[:n]:
            if isinstance(x, dict):
                sym = x.get("sym") or x.get("symbol") or x.get("name") or x.get("tag") or ""
                val = next((x[k] for k in ("ret", "ret_pct", "move_pct", "net", "share", "n") if k in x), None)
                parts.append(f"{sym} {_short(val, 2)}".strip() if val is not None else str(sym or x))
            else:
                parts.append(str(x))
        return ", ".join(parts)
    return "" if v is None else str(v)


def daily_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    w, n = r.get("weekly"), r.get("nightly")
    if w:
        bits = [f"week {w.get('week')}"]
        if w.get("index_returns") is not None:
            bits.append(f"indexes {_short(w['index_returns'], 3)}")
        if isinstance(w.get("no_news_share"), (int, float)):
            bits.append(f"moves with no news {w['no_news_share']:.0%}" if w["no_news_share"] <= 1 else f"moves with no news {w['no_news_share']:g}%")
        out.append("WEEKLY PATTERNS: " + "; ".join(bits))
    if n and n.get("near_miss_signals"):
        out.append(f"DAILY REVIEW: {len(n['near_miss_signals'])} near-miss signal(s) on {n.get('date')}: "
                   + _short(n["near_miss_signals"], 6))
    if r.get("weekly_stale"):
        out.append(f"DAILY REVIEW: the weekly report is {r['weekly_age_days']:.0f} days old; check its run.")
    if r.get("nightly_stale"):
        out.append(f"DAILY REVIEW: the nightly review is {r['nightly_age_days']:.0f} days old; check its run.")
    return out


def daily_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## Weekly patterns (live daily review, suggestions only)", ""]
    w = r.get("weekly")
    if w:
        L.append(f"Week {w.get('week')}" + (" (STALE)" if r.get("weekly_stale") else "") + ".")
        L.append("")
        for key, label in (("index_returns", "Indexes"), ("breadth", "Breadth"), ("up_movers", "Biggest risers"),
                           ("down_movers", "Biggest fallers"), ("by_tag", "By news tag"), ("by_ext", "By extension"),
                           ("by_shape", "By chart shape"), ("crawler_share", "Share the crawler flagged"),
                           ("crawler_lead_median_min", "Crawler lead, median minutes"), ("no_news_share", "Moves with no news"),
                           ("theme_words", "Themes")):
            if w.get(key) not in (None, [], {}):
                L.append(f"- {label}: {_short(w[key], 6)}")
    else:
        L.append("No weekly report yet.")
    n = r.get("nightly")
    if n:
        L += ["", f"Nightly ({n.get('date')}): {_short(n.get('new_signals'))} new signals, {_short(n.get('closed_today'))} closed, "
                  f"{_short(n.get('open'))} open, {_short(n.get('live_closed_trades_total'))} closed in total."]
    if r.get("ideas_sent_to_research"):
        L += ["", f"Ideas sent to the research loop so far: {r['ideas_sent_to_research']}."]
    return L


# ---------- news-type tracker ----------
def news_tracker_review(state: Path) -> dict | None:
    s = _load(Path(state) / "analysis" / "news_tracker.json")
    if not s or not isinstance(s, dict):
        return None
    return {"as_of": s.get("as_of"), "events": s.get("events"), "since": s.get("since"),
            "types": (s.get("types") or [])[:20], "standouts": (s.get("standouts") or [])[:10],
            "sent_to_research": s.get("sent_to_research") or []}


def news_tracker_headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    if r.get("sent_to_research"):
        out.append("NEWS TRACKER: patterns strong over several months sent to the research loop to be tested: "
                   + ", ".join(r["sent_to_research"]))
    if not r.get("standouts"):
        return out
    top = r["standouts"][:3]
    return out + ["NEWS TRACKER (descriptive): biggest differences within a news type: "
            + "; ".join(f"{c['tag']}, {c['trait']} {c['band']}: {c['shrunk']:+.1f}% {c['measure'].replace('x_', '')} vs "
                        f"{c['tag_mean']:+.1f}% for the type ({c['events']} events)" for c in top)]


def news_tracker_report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    L = ["## News-type tracker (how stocks move after each kind of news; descriptive)", "",
         f"{r.get('events') or 0:,} stock-days with news since {r.get('since')}, excess over SPY. "
         "Full tables: analysis/news_tracker.md.", "",
         "| Tag | Events | Gap at open | First day | Next day | 5 days |", "|---|---|---|---|---|---|"]
    for t in r["types"][:12]:
        L.append(f"| {t.get('tag')} | {t.get('events')} | {_f(t.get('x_gap_mean'))} | {_f(t.get('x_day_mean'))} | "
                 f"{_f(t.get('x_d1_mean'))} | {_f(t.get('x_d5_mean'))} |")
    if r["standouts"]:
        L += ["", "Biggest differences within a type (30+ events, shrunk toward the type average):", ""]
        L += [f"- {c['tag']}, {c['trait']} {c['band']}: {c['shrunk']:+.2f}% ({c['measure']}) vs {c['tag_mean']:+.2f}% "
              f"for the type, {c['events']} events" for c in r["standouts"][:8]]
    return L
