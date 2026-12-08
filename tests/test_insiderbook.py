"""The insiders-and-buybacks book from the crawler's stored Form 4 feed (pipeline/insiderbook.py)."""
from __future__ import annotations

import json

import pandas as pd

from tradebot.pipeline import insiderbook as ib
from tradebot.pipeline import shadow, switcher
from test_shadow import _panel
from test_switcher import _row, _switch


def _sig(sym, filed, value, code="P", cap=None, owner="A", sid=1, shares=None):
    return {"id": sid, "ticker": sym, "label": "insider buy", "source": "sec-edgar", "first_seen_at": filed,
            "published_at": filed, "market_cap": cap, "shares_outstanding": shares,
            "insider": {"transaction_code": code, "value_usd": value, "owner": owner, "filed_at": filed, "planned_10b5_1": False}}


def _store(root, day, rows):
    d = root / "crawler" / "days" / day
    d.mkdir(parents=True, exist_ok=True)
    (d / "signals.jsonl").write_text("\n".join(json.dumps(r) for r in rows))


def test_buys_keeps_open_market_purchases_once_each(tmp_path):
    _store(tmp_path, "2026-10-01", [_sig("AAA", "2026-10-01T20:00:00Z", 60000, sid=1),
                                    _sig("AAA", "2026-10-01T20:00:00Z", 60000, sid=2),          # the same filing twice
                                    _sig("AAA", "2026-10-01T21:00:00Z", 9e6, code="S", sid=3),   # a sale
                                    _sig("BBB", "2026-10-02T01:30:00Z", 5e5, owner="B", sid=4)])  # 21:30 NY on 1 Oct
    b = ib.buys(tmp_path / "crawler", pd.Timestamp("2026-10-02 12:00", tz="UTC"))
    assert sorted(b["symbol"]) == ["AAA", "BBB"]
    assert str(b.loc[b["symbol"] == "BBB", "ny_date"].iloc[0].date()) == "2026-10-01"           # New York filing date


def test_signals_need_100k_in_10_sessions_a_1bn_company_and_pick_the_dip_version(tmp_path):
    p, _ = _panel(40, None)
    mkt = shadow.market(p, set())
    d, t = mkt.dates, mkt.T - 1
    rows = [_sig("S01", str(d[t - 3].date()) + "T15:00:00Z", 60000, cap=5e9, sid=1),           # two buys add up
            _sig("S01", str(d[t].date()) + "T15:00:00Z", 50000, cap=5e9, sid=2),
            _sig("S02", str(d[t].date()) + "T15:00:00Z", 50000, cap=5e9, sid=3),               # too small
            _sig("S03", str(d[t].date()) + "T15:00:00Z", 2e5, cap=5e8, sid=4),                 # under $1bn
            _sig("S04", str(d[t].date()) + "T15:00:00Z", 2e5, sid=5),                          # value unknown
            _sig("S05", str(d[t - 1].date()) + "T15:00:00Z", 2e5, cap=5e9, sid=6),             # not filed today
            _sig("S06", str(d[t].date()) + "T15:00:00Z", 2e5, shares=1e8, sid=7)]              # 1e8 x $50 = $5bn
    mkt.c[t, list(mkt.cols).index("S06")] = 30.0                                              # down 40% in 20 sessions
    _store(tmp_path, str(d[t].date()), rows)
    b = ib.buys(tmp_path / "crawler", pd.Timestamp(d[t]).tz_localize("UTC") + pd.Timedelta(hours=22), days=30)
    sigs, near = ib.signals(mkt, t, b)
    got = {x["symbol"]: x for x in sigs}
    assert set(got) == {"S01", "S06"}
    assert got["S01"]["part"] == "news_insider_buy_long" and got["S01"]["settings"]["hold"] == 20
    assert got["S06"]["part"] == "news_insider_buy_dip_long" and got["S06"]["settings"]["stop"] == 0.15
    assert got["S06"]["cap_source"] == "crawler shares" and got["S06"]["cap_usd"] == 3e9
    assert {x["symbol"]: x["why"][:12] for x in near} == {"S03": "market value", "S04": "market value"}


def test_sec_shares_win_over_the_crawler_figure_and_age_out(tmp_path):
    f = tmp_path / "shares.csv.gz"
    pd.DataFrame({"ticker": ["AAA", "AAA", "OLD"], "filed": ["2026-05-01", "2026-09-01", "2024-01-01"],
                  "shares": [1e7, 4e7, 1e9]}).to_csv(f, index=False)
    sh = ib.sec_shares(f)
    assert sh("AAA", "2026-10-01") == 4e7 and sh("AAA", "2026-06-01") == 1e7
    assert pd.isna(sh("OLD", "2026-10-01")) and pd.isna(sh("ZZZ", "2026-10-01"))
    g = pd.DataFrame({"cap": [9e9], "shares": [float("nan")]})
    assert ib.market_value("AAA", g, 50.0, "2026-10-01", sh) == (2e9, "sec shares")
    assert ib.market_value("ZZZ", g, 50.0, "2026-10-01", sh) == (9e9, "crawler")
    assert ib.sec_shares(tmp_path / "missing.csv.gz") is None


def test_switcher_candidates_run_the_insider_book_and_respect_the_hold(tmp_path, monkeypatch):
    monkeypatch.setenv("SEC_SHARES", str(tmp_path / "none.csv.gz"))
    p, _ = _panel(40, None)
    d = p["close"].index
    mkt = shadow.market(switcher.with_future(p, list(pd.bdate_range(d[-1] + pd.Timedelta(days=1), periods=30))), set())
    t = len(d) - 1
    _store(tmp_path, str(d[t].date()), [_sig("S01", str(d[t].date()) + "T15:00:00Z", 2e5, cap=5e9)])
    b = ib.buys(tmp_path / "crawler", pd.Timestamp(d[t]).tz_localize("UTC") + pd.Timedelta(hours=22))
    sw = _switch(str(d[t].date()), [_row("insider_buyback_book_long", "main", "long", True, 0.0087, {"hold": 20})])
    c, parts, chain = switcher.candidates(mkt, t, sw, None, {}, insider=b)
    assert [(x["symbol"], x["settings"]["hold"]) for x in c] == [("S01", 20)]
    assert parts[0]["wired"] == "bot" and "buyback part" in parts[0]["why"]
    busy = {"insider_buyback_book_long|main": {"S01": str(d[t - 5].date())}}               # bought 5 sessions ago
    c2, _, _ = switcher.candidates(mkt, t, sw, None, busy, insider=b)
    assert c2 == []
