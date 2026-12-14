"""The situation label set: one vocabulary for research, backtests and the live bots.

Three loops used to label the same stock three ways: the research loop's scenario bands (market and group
backdrop), the hourly pattern engine's tags (what the chart is doing) and the news tagger (why it is moving).
This module joins them into one description without redefining any of them:

  event     what kind of day the stock is having (the list below; the first that matches wins)
  catalyst  why, from the shared news tagger (tradebot.newslab.tags; "no news" when nothing explains it)
  move      how far, in the hourly engine's bands ("up 10-15%")
  tape      what the chart says, from the hourly engine's pattern tags: bull, bear, mixed or ""
  market    the research loop's scenario bands, passed through unchanged (vix, spy_trend, spy_vol, movers, follow)

The thresholds are FIXED HERE IN ADVANCE and are never tuned on results. A rule that says "only trade in
situation X" is a new idea: it is stated before testing, counts in the luck bar and must pass the gates.
Change a threshold or an event and VERSION goes up, so old and new records are never mixed silently.

Nothing in this file reads a file or the network: every input is a plain number or string, so a backtest row
and a live pass get the same answer from the same facts.
"""
from __future__ import annotations

import math

from tradebot.intraday import patterns
from tradebot.newslab import tags as news_tags

VERSION = 1
GAP = 0.05               # open (or pre-market price) vs the prior close: a gap worth naming
MOVE = 0.05              # move since the prior close, when there is no gap
MOVE_EDGES = (0.05, 0.10, 0.15)

# First match wins. The first four are named after their cause because research found each behaves in its
# own way whatever the size of the move (offerings and reverse splits fade, halts reopen wildly, results gap).
EVENTS = [
    "halt_reopen",        # trading was halted in the last 24 hours
    "offering",           # share sale, placement or other dilution news
    "reverse_split",
    "earnings",           # results out (a notice of a results date does not count)
    "news_gap_up", "news_gap_down",            # 5%+ gap with a real catalyst
    "no_news_gap_up", "no_news_gap_down",      # 5%+ gap, nothing to explain it
    "news_mover_up", "news_mover_down",        # 5%+ move during the day with a catalyst
    "no_news_mover_up", "no_news_mover_down",  # 5%+ move during the day, nothing to explain it
    "news_no_move",       # a catalyst but the price has not reacted
    "quiet",
]
CAUSE_EVENTS = {"offering": "offering", "reverse split": "reverse_split", "earnings": "earnings"}
NO_CATALYST = {news_tags.NONE, news_tags.PRICE_ONLY, "", None}
MARKET_LAYERS = ("vix", "spy_trend", "spy_vol", "movers", "follow")      # research/autolab/scenarios.py LAYERS
STOCK_LAYER = "stock_vol"

BULL, BEAR = patterns.BULL, patterns.BEAR      # the hourly engine's own lists, not a copy


def _num(x) -> float | None:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def move_band(r) -> str:
    """The hourly engine's band name for a move (tradebot.intraday.engine.band_name), "" when unknown."""
    r = _num(r)
    if r is None:
        return ""
    names = ["0-5%", "5-10%", "10-15%", "15%+"]
    return ("up " if r >= 0 else "down ") + names[sum(abs(r) >= e for e in MOVE_EDGES)]


def has_catalyst(catalyst) -> bool:
    return catalyst not in NO_CATALYST


def event(*, gap=None, move=None, catalyst=None, halted: bool = False) -> str:
    """The event label. `gap` and `move` are fractions vs the prior close (0.07 = 7%); `catalyst` is a news tag."""
    if halted:
        return "halt_reopen"
    if catalyst in CAUSE_EVENTS:
        return CAUSE_EVENTS[catalyst]
    news = "news" if has_catalyst(catalyst) else "no_news"
    g, m = _num(gap), _num(move)
    if g is not None and abs(g) >= GAP:
        return f"{news}_gap_{'up' if g > 0 else 'down'}"
    if m is not None and abs(m) >= MOVE:
        return f"{news}_mover_{'up' if m > 0 else 'down'}"
    return "news_no_move" if news == "news" else "quiet"


def tape(patterns) -> str:
    """bull, bear, mixed or "" from the hourly engine's pattern tags (a list, or its "a;b;c" text form)."""
    if isinstance(patterns, str):
        patterns = [p for p in patterns.split(";") if p]
    ps = set(patterns or [])
    up, down = bool(ps & BULL), bool(ps & BEAR)
    return "mixed" if up and down else "bull" if up else "bear" if down else ""


def market(bands: dict | None) -> dict:
    """The scenario bands as given, limited to the known layers ("" where a layer is missing)."""
    bands = bands or {}
    return {k: str(bands.get(k) or "") for k in MARKET_LAYERS}


def cell(bands: dict | None) -> str:
    """The strategy switcher's condition cell ("20-30|down|normal": vix, spy_trend, movers)."""
    m = market(bands)
    return "|".join(m[k] for k in ("vix", "spy_trend", "movers")) if all(m[k] for k in ("vix", "spy_trend", "movers")) else ""


def key(ev: str, catalyst=None) -> str:
    """One string to group by: the event, plus the catalyst when the event name does not already say it."""
    if ev in CAUSE_EVENTS.values() or ev == "halt_reopen" or not has_catalyst(catalyst) or not ev.startswith("news"):
        return ev
    return f"{ev}:{catalyst}"
