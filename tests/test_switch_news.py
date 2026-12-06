"""Crawler news matched to the switcher strategy it feeds (display only, never a signal)."""
import json

import pandas as pd

from tradebot.pipeline import switch_news

NOW = pd.Timestamp("2026-12-06 17:00", tz="UTC")


def _sig(i, sym, label, at="2026-12-04T15:00:00Z", **kw):
    return {"id": i, "ticker": sym, "label": label, "type": "press", "first_seen_at": at, "title": f"{sym} {label}", "url": None, **kw}


def _store(tmp_path, sigs):
    d = tmp_path / "days" / "2026-12-04"
    d.mkdir(parents=True)
    (d / "signals.jsonl").write_text("\n".join(json.dumps(s) for s in sigs))
    return tmp_path


def test_feeds_match_reverse_splits_and_insider_buys_and_skip_what_says_nothing(tmp_path):
    root = _store(tmp_path, [
        _sig(1, "APRE", "reverse split", warnings=["reverse split"], market_cap=4.6e6),
        _sig(2, "APRE", "news", warnings=["reverse split"]),                              # same stock again: one row
        _sig(3, "FIVN", "insider buy", insider={"planned_10b5_1": False, "value": 288750}),
        _sig(4, "PLAN", "insider buy", insider={"planned_10b5_1": True, "value": 500000}),  # pre-arranged plan
        _sig(5, "RND", "insider buy", data={"roundup": True}),                             # roundup story
        _sig(6, "TJX", "insider buy"),
        _sig(7, "DIL", "offering", warnings=["offering"]),                                 # not held: left out
        _sig(8, "HELD", "offering", warnings=["offering"]),
        _sig(9, "OLD", "reverse split", at="2026-11-20T15:00:00Z"),
        _sig(10, "SELL", "insider sell"),
        _sig(11, "RSP", "insider sell", warnings=["reverse split"], insider={"planned_10b5_1": True})])   # the plan only mutes the buy
    parts = [{"strategy": "reverse_split_short", "tier": "main", "on": True}, {"strategy": "reverse_split_short", "tier": "small", "on": False},
             {"strategy": "insider_buyback_book_long", "tier": "main", "on": False}]
    got = switch_news.feeds(root, NOW, parts, excluded=["TJX"], held={"HELD"})
    assert {(x["s"], x["kind"], x["part"], x["on"]) for x in got} == {
        ("APRE", "Reverse split announced", "reverse_split_short", True),
        ("FIVN", "Insider bought $10,000+", "insider_buyback_book_long", False),
        ("HELD", "Share sale", None, None), ("RSP", "Reverse split announced", "reverse_split_short", True)}
    assert [x["on"] for x in got][:2] == [True, True]                      # switched-on strategies come first
    assert next(x for x in got if x["s"] == "FIVN")["value"] == 288750


def test_tag_adds_the_week_of_news_to_rows(tmp_path):
    root = _store(tmp_path, [_sig(1, "DIL", "offering", warnings=["offering"]), _sig(2, "DIL", "news")])
    rows = [{"symbol": "DIL"}, {"symbol": "QUIET"}]
    switch_news.tag(rows, root, NOW)
    assert rows[0]["n"] == 2 and rows[0]["nw"] == "offering" and "n" not in rows[1]
    assert rows[0]["nl"] == "offering, news"                               # labels cover the week, not only 24 hours
    assert switch_news.feeds(tmp_path / "nothing", NOW, None) == []
