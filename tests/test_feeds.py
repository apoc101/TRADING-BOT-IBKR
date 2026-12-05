"""The reviewer reads the shadow strategies and the weekly patterns loop; suggestions only."""
import json

from tradebot.analyst import feeds


def test_nothing_published_yet(tmp_path):
    assert feeds.shadow_review(tmp_path) is None and feeds.daily_review(tmp_path) is None
    assert feeds.shadow_headlines(None) == [] and feeds.daily_report_lines(None) == []


def test_shadow_feed(tmp_path):
    (tmp_path / "shadow").mkdir()
    (tmp_path / "shadow" / "latest.json").write_text(json.dumps({"as_of": "2026-12-07", "error": None, "strategies": [
        {"strategy": "gap_hold_long", "tier": "main", "side": "buy", "status": "running", "closed": 31, "net_pct": 2.4,
         "wins": 19, "backtest_net_pct": 3.13, "open": ["AAA"], "today": ["BBB"]},
        {"strategy": "news_insider_buy_long", "status": "waiting", "waiting_for": "a live SEC filings feed", "today": []}]}))
    r = feeds.shadow_review(tmp_path)
    assert r["running"] == 1 and r["waiting"] == 1 and r["new_tonight"] == {"gap_hold_long": ["BBB"]}
    h = " ".join(feeds.shadow_headlines(r))
    assert "BBB" in h and "promotion review is due (James decides)" in h
    text = "\n".join(feeds.shadow_report_lines(r))
    assert "gap_hold_long" in text and "Waiting: news_insider_buy_long" in text


def test_daily_review_feed(tmp_path):
    w, n = tmp_path / "daily_review" / "weekly", tmp_path / "daily_review" / "nightly"
    w.mkdir(parents=True); n.mkdir(parents=True)
    (w / "latest.json").write_text(json.dumps({"week": "2026-12-04", "index_returns": {"SPY": 1.2, "QQQ": 0.8},
                                               "up_movers": [{"sym": "ABC", "ret": 40.0}], "no_news_share": 0.35,
                                               "theme_words": ["ai", "fda"]}))
    (n / "latest.json").write_text(json.dumps({"date": "2026-12-07", "new_signals": 3, "closed_today": 1, "open": 5,
                                               "near_miss_signals": [{"family": "gap_hold_long", "sym": "XYZ"}],
                                               "live_closed_trades_total": 12}))
    (tmp_path / "daily_review" / "autolab_inbox.jsonl").write_text('{"idea": 1}\n{"idea": 2}\n')
    r = feeds.daily_review(tmp_path)
    assert r["ideas_sent_to_research"] == 2 and not r["weekly_stale"]
    h = " ".join(feeds.daily_headlines(r))
    assert "WEEKLY PATTERNS: week 2026-12-04" in h and "35%" in h and "XYZ" in h
    text = "\n".join(feeds.daily_report_lines(r))
    assert "ABC 40" in text and "Weekly patterns" in text


def test_odd_shapes_never_break(tmp_path):
    w = tmp_path / "daily_review" / "weekly"
    w.mkdir(parents=True)
    (w / "latest.json").write_text(json.dumps({"week": None, "by_tag": [1, "x", {"q": 1}], "breadth": "n/a"}))
    assert feeds.daily_report_lines(feeds.daily_review(tmp_path))


def test_news_tracker_feed(tmp_path):
    (tmp_path / "analysis").mkdir()
    (tmp_path / "analysis" / "news_tracker.json").write_text(json.dumps({"as_of": "2026-12-07", "events": 1000, "since": "2026-04-29",
        "types": [{"tag": "offering", "events": 300, "x_gap_mean": -1.0, "x_day_mean": -1.3, "x_d1_mean": -0.5, "x_d5_mean": -1.7}],
        "standouts": [{"tag": "offering", "trait": "size", "band": "under $300m", "measure": "x_d5", "events": 821,
                       "shrunk": -5.41, "tag_mean": -1.59}]}))
    r = feeds.news_tracker_review(tmp_path)
    assert "under $300m" in feeds.news_tracker_headlines(r)[0]
    assert "offering" in "\n".join(feeds.news_tracker_report_lines(r))
