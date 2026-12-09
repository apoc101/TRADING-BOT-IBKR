import json

import pandas as pd

from tradebot.crawler import news
from tradebot.crawler.client import Crawler, CrawlerError, missing
from tradebot.crawler.run import one_pass

NOW = pd.Timestamp("2026-12-03 16:00", tz="UTC")


def sig(i, ticker, mins_ago, label="fda", warnings=()):
    at = (NOW - pd.Timedelta(minutes=mins_ago)).isoformat()
    return dict(id=i, ticker=ticker, type="press-release", label=label, title=f"{ticker} headline {i}", url="https://example.com/x",
                source="wire", trust="high", first_seen_at=at, age_minutes=mins_ago, context_7d=dict(signals=1, first_in_7d=True),
                shares_outstanding=5e6, float_bucket="under 10M", warnings=list(warnings), data={}, market_cap=None,
                large_cap=None, last_close=None, avg_volume=None, next_earnings=None, insider=None, weight=None, confirmed=False)


class Resp:
    def __init__(self, body, status=200):
        self.body, self.status_code = body, status

    def json(self):
        return self.body


class FakeHttp:
    """Answers like the crawler: signals in pages of two, keyed by `after`."""
    def __init__(self, signals, ok=True, fail=(), earnings_ok=True):
        self.signals, self.ok, self.fail, self.calls, self.earnings_ok = signals, ok, set(fail), [], earnings_ok

    def get(self, url, params=None, headers=None, timeout=None):
        path = url.split(".dev")[-1]
        self.calls.append((path, dict(params or {})))
        assert headers["Authorization"] == "Bearer tok"
        if path in self.fail:
            return Resp({}, 500)
        if path == "/api/bot/health":
            return Resp(dict(ok=self.ok, reasons=[] if self.ok else ["sec-feed is stale"], collectors=[dict(name="sec-feed", status="ok", age_minutes=2)],
                             supporting=[dict(name="earnings-calendar", status="ok" if self.earnings_ok else "stale", last_error=None)],
                             earnings_dates_ok=self.earnings_ok))
        if path == "/api/bot/signals":
            after = int(params.get("after", 0))
            rest = [s for s in self.signals if s["id"] > after]
            page = rest[:2]
            return Resp(dict(signals=page, next_after=page[-1]["id"] if page else after, more=len(rest) > 2))
        if path == "/api/bot/watchlist":
            return Resp(dict(date="2026-12-03", count=2, items=[
                dict(ticker="TJX", score=9, shares=1e6, bucket="under 10M", catalysts=[], move=30, flags=[]),
                dict(ticker="ABCD", score=7, shares=4e6, bucket="under 10M", catalysts=[dict(label="fda", title="t", url=None, strength=3)], move=None, flags=["offering (30d)"])]))
        if path == "/api/bot/market":
            return Resp(dict(regime="mixed", indexes=[dict(symbol="IWM", change_1d=0.01)], movers_today=dict(up_10=4, up_25=1, up_50=0, up_100=0, low_float=2)))
        if path == "/api/bot/themes":
            return Resp(dict(hot=["ai"], themes=[dict(theme="ai", movers=3, avg_percent_change=22, low_float=1, tickers=[dict(ticker="ABCD")])]))
        if path == "/api/bot/outcomes":
            return Resp(dict(days=30, by_label=[], daily_by_label=[dict(label="earnings", size="large", signals=4, avg_ret_day=0.01),
                                                                      dict(label="fda", size="small", signals=2, avg_ret_day=0.2)]))
        if path == "/api/bot/earnings":
            want = params["symbols"].split(",")
            items = [dict(ticker=t, date=d, time_of_day="amc", source="x") for t, d in (("AAPL", "2026-12-08"), ("TJX", "2026-12-04")) if t in want]
            return Resp(dict(complete=self.earnings_ok, items=items, count=len(items)))
        if path == "/api/bot/borrow":
            if getattr(self, "borrow_status", 200) != 200:
                return Resp({}, self.borrow_status)
            rows = getattr(self, "borrow_rows", {"LEND": (12.5, 40000), "DEAR": (737.0, 3000), "BRK.B": (0.25, 10000000)})
            items = [dict(symbol=t, listed=t in rows, fee_pct_year=rows[t][0] if t in rows else None, rebate_pct_year=None,
                          available_shares=rows[t][1] if t in rows else None, available_over_cap=False) for t in params["symbols"].split(",")]
            return Resp(dict(as_of="2026-12-07T13:20:00Z", age_minutes=getattr(self, "borrow_age", 41), ibkr_file_time="2026.12.07 08:15:02",
                             count=len(items), items=items))
        if path == "/api/bot/borrow/changes":
            return Resp(dict(since="2026-12-02T16:00:00Z", count=1, items=[
                dict(id=9, symbol="DEAR", kind="fee-over-50", at="2026-12-03T15:00:00Z", title="t", old_fee=40, new_fee=80,
                     old_available=100, new_available=100)]))
        if path == "/api/bot/corporate-actions":
            return Resp(dict(days_ahead=30, days_back=14, count=1, items=[
                dict(ticker="ABCD", action="reverse_split", effective_date="2026-12-10", ratio="1-for-20", factor=20,
                     announced_at="2026-12-01T12:00:00Z", title="t", source="wire", source_url=None)]))
        return Resp({}, 404)


def crawler(http):
    return Crawler(token="tok", session=http)


def test_pass_stores_signals_once_and_keeps_the_bookmark(tmp_path):
    http = FakeHttp([sig(1, "AAPL", 300), sig(2, "ABCD", 200, warnings=["offering"]), sig(3, "AAPL", 20, label="8-K 1.01")])
    snap = one_pass(tmp_path, crawler(http), NOW, excluded=["TJX"])
    assert snap["new_signals"] == 3 and snap["health"]["ok"] and not snap["errors"] and not snap["shape_problems"]
    assert json.loads((tmp_path / "crawler" / "state.json").read_text())["next_after"] == 3
    assert snap["outcomes"]["by_label"] == [] and snap["outcomes_at"]      # fetched on the very first pass
    # a second pass asks from the bookmark and stores nothing twice
    http.signals.append(sig(4, "MSFT", 1))
    snap = one_pass(tmp_path, crawler(http), NOW + pd.Timedelta(minutes=15), excluded=["TJX"])
    assert snap["new_signals"] == 1
    assert ("/api/bot/signals", {"after": 3, "limit": 200}) in http.calls
    assert len(news.read_signals(tmp_path / "crawler", NOW + pd.Timedelta(minutes=15))) == 4
    # TJX never appears as a candidate
    assert [i["ticker"] for i in snap["watchlist"]["items"]] == ["ABCD"]


def test_tags_count_recent_news_and_warnings(tmp_path):
    http = FakeHttp([sig(1, "AAPL", 60 * 30), sig(2, "AAPL", 20, label="8-K 1.01"), sig(3, "ABCD", 10, warnings=["offering"])])
    one_pass(tmp_path, crawler(http), NOW)
    t = news.tags(tmp_path / "crawler", NOW, {"AAPL", "ABCD"})
    assert t["AAPL"]["n_24h"] == 1 and t["AAPL"]["n_7d"] == 2 and t["AAPL"]["labels"] == ["8-K 1.01"]
    assert t["ABCD"]["warnings"] == ["offering"]
    assert news.tags(tmp_path / "crawler", NOW, {"MSFT"}) == {}
    assert news.feed_state(tmp_path / "crawler", NOW)["ok"]
    assert not news.feed_state(tmp_path / "crawler", NOW + pd.Timedelta(hours=2))["ok"]      # stale snapshot


def test_bad_health_failed_calls_and_missing_token_never_raise(tmp_path):
    snap = one_pass(tmp_path, crawler(FakeHttp([], ok=False, fail={"/api/bot/market"})), NOW)
    assert not snap["health"]["ok"] and any("market" in e for e in snap["errors"])
    assert not news.feed_state(tmp_path / "crawler", NOW)["ok"]
    assert crawler(FakeHttp([], fail={"/api/bot/health"})).health()["ok"] is False
    snap = one_pass(tmp_path / "none", Crawler(token=""), NOW)
    assert snap["configured"] is False and not snap["health"]["ok"]
    assert news.feed_state(tmp_path / "missing", NOW) == dict(ok=False, why="no crawler data yet", age_minutes=None)


def test_shape_check_reports_missing_promised_fields(tmp_path):
    bad = sig(1, "AAPL", 5)
    del bad["context_7d"]
    snap = one_pass(tmp_path, crawler(FakeHttp([bad])), NOW)
    assert snap["shape_problems"] == ["signal.context_7d"]
    assert missing("health", {"ok": True}) == ["health.reasons", "health.collectors", "health.supporting", "health.earnings_dates_ok"]


def test_errors_never_carry_the_token():
    class Boom:
        def get(self, *a, **k):
            import requests
            raise requests.ConnectionError("https://x/?t=tok Bearer tok")
    try:
        Crawler(token="tok", session=Boom()).get("/api/bot/market")
    except CrawlerError as e:
        assert "tok" not in str(e)


def test_dashboard_news_block(tmp_path):
    from tradebot.dashboard.build import news_block
    one_pass(tmp_path, crawler(FakeHttp([sig(1, "AAPL", 20), sig(2, "TJX", 10), sig(3, "ABCD", 5, warnings=["offering"])])), NOW, excluded=["TJX"])
    b = news_block(tmp_path, NOW, {"AAPL", "TJX"}, ["TJX"])
    assert [o["label"] for o in b["outcomes"]["daily_large"]] == ["earnings"] and b["health"]["supporting"][0]["status"] == "ok"
    assert b["feed"]["ok"] and b["market"]["regime"] == "mixed" and b["themes"]["hot"] == ["ai"]
    assert [x["s"] for x in b["signals"]] == ["ABCD", "AAPL"] and b["signals"][1]["ours"]
    assert [x["s"] for x in b["ours"]] == ["AAPL"]
    assert news_block(tmp_path / "none", NOW, set()) is None


def test_history_from_before_the_first_read_is_filled_in_once(tmp_path):
    http = FakeHttp([sig(i, "AAPL", 3000 - i * 100) for i in range(1, 8)])
    (tmp_path / "crawler").mkdir()
    (tmp_path / "crawler" / "state.json").write_text(json.dumps(dict(next_after=5)))     # the bot's first read began after id 5
    snap = one_pass(tmp_path, crawler(http), NOW)
    assert snap["new_signals"] == 2 and snap["backfilled"] == 5 and snap["backfill"] == "done"
    got = news.read_signals(tmp_path / "crawler", NOW, 7)
    assert [s["id"] for s in got] == [1, 2, 3, 4, 5, 6, 7]                                # in order, nothing twice
    http.calls.clear()
    assert one_pass(tmp_path, crawler(http), NOW + pd.Timedelta(minutes=15))["backfilled"] == 0
    assert not any("since" in p for _, p in http.calls)                                    # never asked for again


def test_earnings_dates_and_whether_they_can_be_trusted(tmp_path):
    one_pass(tmp_path, crawler(FakeHttp([sig(1, "AAPL", 5)])), NOW, excluded=["TJX"], universe=["AAPL", "MSFT", "TJX"])
    e = news.earnings(tmp_path / "crawler", NOW)
    assert e["dates_ok"] and e["by_symbol"] == {"AAPL": dict(date="2026-12-08", time_of_day="amc", days_away=5)}     # TJX never asked for
    one_pass(tmp_path / "b", crawler(FakeHttp([sig(1, "AAPL", 5)], earnings_ok=False)), NOW, universe=["AAPL"])
    assert news.earnings(tmp_path / "b" / "crawler", NOW)["dates_ok"] is False              # a missing date proves nothing
    assert news.earnings(tmp_path / "none", NOW) == dict(dates_ok=False, by_symbol={})


def test_roundups_and_name_matches_are_counted_apart_and_halts_are_flagged(tmp_path):
    a, b, c, d = sig(1, "AAPL", 50, label="earnings"), sig(2, "AAPL", 40, label="other news"), sig(3, "AAPL", 30), sig(4, "AAPL", 20, label="halt")
    b.update(type="news", data=dict(roundup=True))            # "stocks moving" list
    c["data"] = dict(matched_by="name")                       # only named in another company's release
    d.update(type="trading-halt", data=dict(news_halt=True, reason="News pending"))
    a["confirmed"] = True
    one_pass(tmp_path, crawler(FakeHttp([a, b, c, d])), NOW)
    t = news.tags(tmp_path / "crawler", NOW)["AAPL"]
    assert (t["n_24h"], t["n_7d"], t["weak_24h"]) == (2, 2, 2) and t["labels"] == ["earnings", "halt"]
    assert t["halted_24h"] and t["news_halt"] and t["confirmed"] and t["latest"] == "AAPL headline 4"
    assert [news.weak(x) for x in (a, b, c)] == [None, "roundup", "name match"]


def test_pass_stores_corporate_actions_and_borrow_changes_once(tmp_path, monkeypatch):
    monkeypatch.delenv("CRAWLER_CORPORATE_ACTIONS", raising=False)            # on by default again from 8 Dec 2026
    http = FakeHttp([])
    snap = one_pass(tmp_path, crawler(http), NOW)
    assert not snap["errors"] and snap["corporate_actions"]["items"][0]["action"] == "reverse_split"
    assert snap["borrow_changes"]["items"][0]["kind"] == "fee-over-50"
    one_pass(tmp_path, crawler(http), NOW + pd.Timedelta(hours=2))            # the same change comes back: stored once
    lines = (tmp_path / "crawler" / "borrow_changes.jsonl").read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["symbol"] == "DEAR"
    assert sum(1 for p, _ in http.calls if p == "/api/bot/corporate-actions") == 1      # a few times a day, not every pass
    one_pass(tmp_path, crawler(http), NOW + pd.Timedelta(hours=9))
    assert sum(1 for p, _ in http.calls if p == "/api/bot/corporate-actions") == 2


def test_corporate_actions_can_be_switched_off(tmp_path, monkeypatch):
    monkeypatch.setenv("CRAWLER_CORPORATE_ACTIONS", "0")
    http = FakeHttp([])
    snap = one_pass(tmp_path, crawler(http), NOW)
    assert not snap["errors"] and not any(p == "/api/bot/corporate-actions" for p, _ in http.calls)


def test_incomplete_news_window_and_delay_summary(tmp_path, monkeypatch):
    gf = tmp_path / "news_gaps.json"
    win = {"start": "2026-12-07T20:20:00Z", "end": "2026-12-07T22:59:00Z", "status": "pending backfill"}
    gf.write_text(json.dumps({"windows": [win]}))
    monkeypatch.setattr(news, "GAPS_FILE", gf)
    assert news.in_gap("2026-12-07T21:00:00Z") and news.in_gap("2026-12-07 16:30", [{"start": "2026-12-07T16:00:00Z", "end": "2026-12-07T17:00:00Z"}])
    assert news.gaps()[0]["status"] == "pending backfill"                       # still a gap until the refill is checked
    assert not news.in_gap("2026-12-07T20:00:00Z") and not news.in_gap("2026-12-07T23:05:00Z") and not news.in_gap(None)
    d = tmp_path / "crawler" / "days" / "2026-12-07"
    d.mkdir(parents=True)
    rows = [dict(id=i, source="news-prnewswire", first_seen_at="2026-12-07T15:00:00Z", seen_delay_minutes=m) for i, m in enumerate((2, 4, 12), 1)]
    rows += [dict(id=9, source="sec-edgar", first_seen_at="2026-12-07T15:00:00Z", seen_delay_minutes=900),        # not a wire
             dict(id=10, source="news-benzinga", first_seen_at="2026-12-07T15:00:00Z", seen_delay_minutes=5000),   # filled-in history
             dict(id=11, source="news-benzinga", first_seen_at="2026-12-07T15:00:00Z", seen_delay_minutes=None)]
    (d / "signals.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    got = news.delay_summary(tmp_path / "crawler", pd.Timestamp("2026-12-08T01:00:00Z"))
    assert got == [{"day": "2026-12-07", "wire_releases": 3, "median_min": 4.0, "p90_min": 10.4, "within_5_min_pct": 66.7, "incomplete": True}]
    gf.write_text(json.dumps({"windows": [{**win, "status": "backfilled"}]}))      # refilled and checked: no longer a gap
    assert news.gaps() == [] and not news.in_gap("2026-12-07T21:00:00Z")


def test_borrow_lookup_keeps_to_the_contract():
    b = crawler(FakeHttp([])).borrow(["LEND", "NOPE"])
    assert b["age_minutes"] == 41 and [x["listed"] for x in b["items"]] == [True, False]
    http = FakeHttp([])
    http.borrow_status = 503                                                   # the crawler's copy is over six hours old
    try:
        crawler(http).borrow(["LEND"])
        raise AssertionError("a stale copy must not be served")
    except CrawlerError as e:
        assert "503" in str(e)
