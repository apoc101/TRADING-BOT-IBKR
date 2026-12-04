import json

import pandas as pd
import pytest

from tradebot.newslab import dataset as D
from tradebot.newslab import run as R

CAL = [dict(date=d, open="09:30", close="16:00") for d in ("2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10", "2026-12-11", "2026-12-14", "2026-12-15")]


def ny(s):
    return pd.Timestamp(s, tz="America/New_York").tz_convert("UTC")


def bars15(sym, day, opens):
    t0 = ny(f"{day} 09:30")
    return [dict(symbol=sym, t=t0 + pd.Timedelta(minutes=15 * i), o=o, h=o * 1.01, l=o * 0.99, c=o, v=1000, vw=o) for i, o in enumerate(opens)]


def daily(sym, closes, first="2026-11-02"):
    days = pd.bdate_range(first, periods=len(closes))
    return [dict(symbol=sym, t=pd.Timestamp(d.date().isoformat() + " 05:00", tz="UTC"), o=c, h=c, l=c, c=c, v=1e6, vw=c) for d, c in zip(days, closes)]


def write_signals(tmp, rows):
    d = tmp / "crawler" / "days" / "2026-12-07"
    d.mkdir(parents=True)
    (d / "signals.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def sig(i, sym, seen, **kw):
    return {**dict(id=i, ticker=sym, first_seen_at=seen, label="earnings", trust="high", warnings=[], large_cap=True, data={}), **kw}


def test_entry_is_the_first_bar_after_the_news_was_seen():
    ses = D.sessions(CAL)
    assert D.entry_slot(ny("2026-12-07 10:07"), ses) == (0, ny("2026-12-07 10:15"))
    assert D.entry_slot(ny("2026-12-07 10:15"), ses) == (0, ny("2026-12-07 10:30"))      # seen as the bar opens: too late for it
    assert D.entry_slot(ny("2026-12-07 07:00"), ses) == (0, ny("2026-12-07 09:30"))      # before the open
    assert D.entry_slot(ny("2026-12-07 15:40"), ses) == (1, ny("2026-12-08 09:30"))      # too near the close: next session
    assert D.entry_slot(ny("2026-12-05 12:00"), ses) == (0, ny("2026-12-07 09:30"))      # weekend
    assert D.entry_slot(ny("2026-12-15 15:45"), ses) is None                             # no later session known yet


def test_outcomes_are_measured_from_the_entry_and_against_spy(tmp_path):
    write_signals(tmp_path, [sig(1, "AAA", "2026-12-07T15:07:00Z", next_earnings={"date": "2026-12-10"}),          # 10:07 New York
                             sig(1, "AAA", "2026-12-07T15:07:00Z"),                                                  # same id again: counted once
                             sig(2, "BBB", "2026-12-07T15:07:00Z", data={"roundup": True}),
                             sig(3, "NOBARS", "2026-12-07T15:07:00Z")])
    s = D.read_signals(tmp_path)
    assert list(s["id"]) == [1, 2, 3] and s.loc[1, "weak"] == "roundup" and s.loc[0, "label"] == "earnings"
    aaa = [100.0] * 3 + [110.0] + [112.0] * 3 + [115.5] * 19      # bar 3 (10:15) opens 110; closes 115.5
    spy = [500.0] * 3 + [500.0] + [505.0] * 22
    b = pd.DataFrame(bars15("AAA", "2026-12-07", aaa) + bars15("SPY", "2026-12-07", spy) + bars15("BBB", "2026-12-07", [4.0] * 26))
    dl = pd.DataFrame(daily("AAA", [100.0] * 25 + [115.5, 121.0, 99.0, 99.0, 99.0, 132.0]) + daily("SPY", [490.0] * 20 + [495.0] * 5 + [505.0, 500.0, 500.0, 500.0, 500.0, 510.0])
                      + daily("BBB", [4.0] * 31))
    out = D.outcomes(s, b, dl, D.sessions(CAL), lambda px: 0.003).set_index("id")
    a = out.loc[1]
    assert a["entry_time"] == "10:15" and a["entry_price"] == 110.0 and a["cost_pct"] == 0.3 and a["seen_in_hours"]
    assert a["r_1h"] == pytest.approx(112 / 110 - 1, abs=1e-5) and a["r_close"] == pytest.approx(0.05)
    assert a["x_close"] == pytest.approx(0.05 - 0.01, abs=1e-5)                          # SPY 500 -> 505 over the same window
    assert a["r_d1"] == pytest.approx(0.10) and a["x_d1"] == pytest.approx(0.10 - 0.0, abs=1e-5)
    assert a["r_d5"] == pytest.approx(0.20) and a["x_d5"] == pytest.approx(0.20 - 0.02, abs=1e-5)
    assert a["days_to_earnings"] == 3 and a["dollar_vol_m"] == 100.0
    assert a["spy_day_pct"] == pytest.approx((500 / 495 - 1) * 100, abs=1e-3) and a["spy_5d_pct"] == pytest.approx((495 / 490 - 1) * 100, abs=1e-3)
    assert pd.isna(out.loc[3, "entry_price"])                                            # no prices: kept, unmeasured
    out = out.reset_index()
    out["tradable"] = D.tradable(out)
    assert list(out["tradable"]) == [True, False, False]
    lab = D.by_label(out)
    assert len(lab) == 1 and lab[0]["events"] == 1 and not lab[0]["enough"]              # the roundup row is left out
    assert lab[0]["x_d1"]["shrunk_pct"] == pytest.approx(10 * 1 / 31, abs=1e-3)          # one event is pulled hard toward zero


class FakeAlp:
    def __init__(self, b, dl):
        self.b, self.dl, self.calls = b, dl, 0

    def calendar(self, a, b):
        return CAL

    def bars(self, syms, tf, start, end=None, feed="sip"):
        self.calls += 1
        d = self.b if tf == "15Min" else self.dl
        return d[d["symbol"].isin(syms)].copy()


def test_nightly_update_keeps_finished_rows_and_summary_says_too_few(tmp_path):
    write_signals(tmp_path, [sig(1, "AAA", "2026-12-07T15:07:00Z")])
    b = pd.DataFrame(bars15("AAA", "2026-12-07", [100.0] * 26) + bars15("SPY", "2026-12-07", [500.0] * 26))
    dl = pd.DataFrame(daily("AAA", [100.0] * 31) + daily("SPY", [500.0] * 31))
    alp = FakeAlp(b, dl)
    cfg = dict(trade_size_usd=500, spread_pct=0.1)
    paper = __import__("yaml").safe_load(open(R.ROOT / "config" / "paper.yaml"))
    d = R.update(tmp_path, alp, cfg, paper, now=ny("2026-12-16 17:00"), log=lambda *_: None)
    assert len(d) == 1 and d["r_d5"].notna().all() and alp.calls == 2
    d2 = R.update(tmp_path, alp, cfg, paper, now=ny("2026-12-17 17:00"), log=lambda *_: None)
    assert alp.calls == 2 and len(d2) == 1                                               # finished rows are not fetched again
    s = R.summarise(d2, {})
    text = "\n".join(R.report_lines(s))
    assert s["measured"] == 1 and "needs 30 events" in text and "| earnings | 1 |" in text
    assert "No crawler signals measured yet" in "\n".join(R.report_lines(R.summarise(pd.DataFrame(), {})))
