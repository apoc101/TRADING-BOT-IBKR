"""The research loop's nightly results, read into the daily review (James, 4 Dec 2026: the research
loop must feed back into the main loop).

The autolab loop (research/autolab) publishes to the paper log, folder autolab/, after each nightly
round: latest.json (headline, counts, last round, proposals) and forward.json (every tested idea
followed on new data only). Nothing there is a trading instruction. A proposal is shown as
"awaiting James"; promotion into paper trading happens only through a PR he approves.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

STALE_DAYS = 3          # the loop runs nightly; older than this means it has stopped


def _load(p: Path):
    try:
        return json.loads(p.read_text()) if p.exists() else None
    except (ValueError, OSError):
        return None


def review(state: Path, now: pd.Timestamp | None = None) -> dict | None:
    """Summary of the research loop for the report, headlines and dashboard; None before its first publish."""
    latest = _load(state / "autolab" / "latest.json")
    if not latest:
        return None
    now = now or pd.Timestamp.now(tz="UTC")
    try:
        updated = pd.Timestamp(latest.get("updated"))
        updated = updated.tz_localize("UTC") if updated.tzinfo is None else updated
        age_days = (now - updated).total_seconds() / 86400
    except (TypeError, ValueError):
        age_days = None
    forward = _load(state / "autolab" / "forward.json") or []
    watch = []
    for f in forward:
        if not isinstance(f, dict) or not (f.get("near_miss") or f.get("verdict") in ("PROPOSE", "WATCH")):
            continue
        watch.append({"idea": f.get("family"), "tier": f.get("tier"), "backtest_net_pct": _pct(f.get("backtest_net")),
                      "closed_trades": int(f.get("closed_trades") or 0), "net_pct": _pct(f.get("net")),
                      "signals_today": len(f.get("signals_on_latest_day") or [])})
    proposals = [{**p, "status": "awaiting James"} for p in (latest.get("proposals") or []) if isinstance(p, dict)]
    return {"updated": latest.get("updated"), "age_days": None if age_days is None else round(age_days, 1),
            "stale": age_days is not None and age_days > STALE_DAYS,
            "headline": latest.get("headline"), "counts": latest.get("counts") or {},
            "last_round": [{k: r.get(k) for k in ("family", "tier", "verdict", "oos_trades", "oos_net", "failed_at")}
                           for r in (latest.get("round") or []) if isinstance(r, dict)],
            "proposals": proposals, "forward_watch": watch}


def _pct(x):
    try:
        return None if x is None else round(100 * float(x), 2)
    except (TypeError, ValueError):
        return None


def headlines(r: dict | None) -> list[str]:
    if not r:
        return []
    out = []
    if r.get("headline"):
        out.append(r["headline"] if str(r["headline"]).startswith("RESEARCH") else f"RESEARCH: {r['headline']}")
    if r.get("stale"):
        out.append(f"RESEARCH: the research loop has not published for {r['age_days']:.0f} days; check its nightly run.")
    for p in r.get("proposals", []):
        name = p.get("family") or p.get("idea") or "an idea"
        out.append(f"RESEARCH PROPOSAL (awaiting James): {name} {p.get('tier', '')}".rstrip()
                   + (f", {100 * p['oos_net']:+.2f}%/trade on {p.get('oos_trades')} test trades" if isinstance(p.get("oos_net"), (int, float)) else ""))
    live = [w for w in r.get("forward_watch", []) if w["signals_today"]]
    if live:
        out.append("RESEARCH: near-miss ideas with a fresh signal (records only, not traded): "
                   + ", ".join(f"{w['idea']} ({w['tier']}) x{w['signals_today']}" for w in live))
    return out


def report_lines(r: dict | None) -> list[str]:
    if not r:
        return []
    c = r.get("counts") or {}
    total = sum(int(c.get(k) or 0) for k in ("historic_ideas", "external_ideas", "loop_ideas"))
    L = ["## Research loop (nightly, proposals only)", "",
         f"{r.get('headline') or ''}", "",
         f"Ideas tested project-wide: {total}. Last publish {r.get('updated')}"
         + (" (STALE)" if r.get("stale") else "") + ".", ""]
    if r.get("proposals"):
        L += ["| Proposal | Tier | Test trades | Net/trade | Status |", "|---|---|---|---|---|"]
        for p in r["proposals"]:
            net = p.get("oos_net")
            L.append(f"| {p.get('family') or p.get('idea')} | {p.get('tier', '')} | {p.get('oos_trades', '')} | "
                     f"{'' if not isinstance(net, (int, float)) else f'{100 * net:+.2f}%'} | awaiting James |")
        L.append("")
    else:
        L += ["No proposals: nothing has passed every gate.", ""]
    if r.get("forward_watch"):
        L += ["Near misses followed on new data (records only):", "",
              "| Idea | Tier | Backtest net/trade | New trades closed | New net/trade | Signals today |", "|---|---|---|---|---|---|"]
        for w in r["forward_watch"]:
            L.append(f"| {w['idea']} | {w['tier']} | {_fmt(w['backtest_net_pct'])} | {w['closed_trades']} | "
                     f"{_fmt(w['net_pct'])} | {w['signals_today']} |")
    return L


def _fmt(x) -> str:
    return "" if x is None else f"{x:+.2f}%"
