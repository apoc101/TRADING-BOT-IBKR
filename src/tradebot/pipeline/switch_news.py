"""News for the strategy switcher: which stored crawler signals feed which switcher strategy.

James, 6 Dec 2026: the switcher leads, and the crawler should feed it. The crawler already sends what the
event strategies need (reverse-split announcements, insider buys, dilution flags), so this only READS the feed the
bot stores under paper-log/crawler/. Records and display only: nothing here makes a signal or a pick, and the
mapping below is a watch list, not a tested rule.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from tradebot.crawler import news as cn

DAYS = 7
# crawler label or warning -> the switcher strategy it feeds, and what the reader should expect next
FEEDS = (
    dict(match=("reverse split",), part="reverse_split_short", side="short", kind="Reverse split announced",
         next="The short signal comes on the day the split takes effect, if the stock is $3+ and trades $1m+ a day."),
    dict(match=("insider buy",), part="insider_buyback_book_long", side="buy", kind="Insider bought $10,000+",
         next="Feeds the insiders-and-buybacks book: a signal when $100k+ of buys in 10 sessions at a $1bn+ company."),
    dict(match=("offering", "unregistered share sale"), part=None, side=None, kind="Share sale",
         next="New shares being sold. Supports a short already lined up, and is a caution on a long."),
)


def _hits(s: dict) -> set:
    return {str(s.get("label") or "")} | {str(w) for w in (s.get("warnings") or [])}


def feeds(root: Path, now: pd.Timestamp, parts: list[dict] | None, excluded=(), held=(), limit: int = 40) -> list[dict]:
    """Crawler signals from the last week that feed a switcher strategy, one row per stock and kind: strategies that are
    switched on first, then newest first.

    `parts` is the switcher's strategy table: a row says whether its strategy is switched on in any size tier.
    Share-sale news is listed only for stocks the switcher already has lined up or holds (`held`)."""
    on = {}
    for p in parts or []:
        on[p.get("strategy")] = on.get(p.get("strategy"), False) or bool(p.get("on"))
    out, seen, skip, held = [], set(), set(excluded), set(held)
    for s in reversed(cn.read_signals(Path(root), now, DAYS)):
        sym = s.get("ticker")
        if not sym or sym in skip or cn.weak(s):
            continue
        hits = _hits(s)
        plan = bool((s.get("insider") or {}).get("planned_10b5_1"))
        for f in FEEDS:
            if not hits & set(f["match"]) or (sym, f["kind"]) in seen:
                continue
            if plan and "insider buy" in f["match"]:            # a pre-arranged plan says nothing about conviction
                continue
            if f["part"] is None and sym not in held:
                continue
            seen.add((sym, f["kind"]))
            out.append(dict(s=sym, kind=f["kind"], part=f["part"], side=f["side"], next=f["next"],
                            on=None if f["part"] is None else on.get(f["part"], False),
                            at=s.get("first_seen_at"), title=str(s.get("title") or "")[:160], url=s.get("url"),
                            cap=s.get("market_cap"), value=(s.get("insider") or {}).get("value")))
    out.sort(key=lambda x: (x["on"] is not True, x["part"] is None))    # a strategy that is switched on comes first
    return out[:limit]


def tag(rows: list[dict], root: Path, now: pd.Timestamp) -> None:
    """Add the crawler's week of news to rows that carry a `symbol`: n (count), nl (labels), nw (dilution warnings).
    All three cover the same 7 days (the shared tagger's labels cover 24 hours only, which is empty on a Monday)."""
    syms = {r.get("symbol") for r in rows if r.get("symbol")}
    if not syms:
        return
    acc: dict[str, dict] = {}
    for s in cn.read_signals(Path(root), now, DAYS):
        sym = s.get("ticker")
        if sym not in syms or cn.weak(s):
            continue
        t = acc.setdefault(sym, {"n": 0, "nl": [], "nw": []})
        t["n"] += 1
        if s.get("label") and s["label"] not in t["nl"]:
            t["nl"].append(str(s["label"]))
        t["nw"] += [str(w) for w in (s.get("warnings") or []) if str(w) not in t["nw"]]
    for r in rows:
        t = acc.get(r.get("symbol"))
        if t:
            r["n"] = t["n"]
            if t["nl"]:
                r["nl"] = ", ".join(t["nl"][:6])
            if t["nw"]:
                r["nw"] = ", ".join(t["nw"])
