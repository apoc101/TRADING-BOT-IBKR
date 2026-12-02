import numpy as np
import pytest
import yaml

from tradebot.paper import logic
from tradebot.paper.run import ROOT


@pytest.fixture(scope="module")
def cfg():
    return yaml.safe_load(open(ROOT / "config" / "paper.yaml"))


def test_reclaim_needs_drop_then_close_back_above_vwap():
    bars = np.arange(10)
    vwap = np.full(10, 100.0)
    closes = np.array([100, 99, 98, 97.4, 98, 99, 100.1, 101, 101, 101])  # drop 2.6% at bar 3, back at bar 6
    assert logic.reclaim_bar(closes, vwap, bars, 2.5, 3, 21) == 6


def test_reclaim_ignores_drops_before_first_signal_bar():
    bars = np.arange(8)
    vwap = np.full(8, 100.0)
    closes = np.array([100, 97, 100.5, 100, 100, 100, 100, 100])       # drop at bar 1 is too early
    assert logic.reclaim_bar(closes, vwap, bars, 2.5, 3, 21) is None


def test_reclaim_not_after_last_signal_bar():
    bars = np.arange(24)
    vwap = np.full(24, 100.0)
    closes = np.full(24, 99.0)
    closes[10], closes[22] = 97.0, 100.5                                # back above VWAP only at bar 22
    assert logic.reclaim_bar(closes, vwap, bars, 2.5, 3, 21) is None


def test_ratchet_steps_up_and_never_down():
    lvl = logic.ratchet_level(0.010, 0.015, 0.005, None)
    assert lvl is None
    lvl = logic.ratchet_level(0.0215, 0.015, 0.005, None)
    assert lvl == pytest.approx(0.020)
    assert logic.ratchet_level(0.016, 0.015, 0.005, lvl) == pytest.approx(0.020)


def test_stale_or_missing_quote_is_unresolved_never_guessed(cfg):
    q = {"ap": 10.0, "bp": 9.99, "as": 500, "t": "x"}
    assert not logic.buy_price(None, None, None, None, cfg).ok
    stale = logic.buy_price(q, None, 600, None, cfg)
    assert not stale.ok and stale.method == "stale quote"


def test_buy_at_ask_and_wide_quote_falls_back_to_fresh_trade(cfg):
    q = {"ap": 10.0, "bp": 9.99, "as": 500}
    p = logic.buy_price(q, None, 5, None, cfg)
    assert p.ok and p.method == "ask" and p.limit == pytest.approx(10.01)
    wide = {"ap": 11.0, "bp": 9.0, "as": 500}
    p = logic.buy_price(wide, {"p": 10.0}, 5, 5, cfg)
    assert p.ok and p.method == "last trade" and p.limit == pytest.approx(10.02)
    assert not logic.buy_price(wide, {"p": 10.0}, 5, 600, cfg).ok


def test_size_cap_and_price_limits(cfg):
    assert logic.shares_for(50.0, 1000, cfg) == (10, None)
    assert logic.shares_for(50.0, 40, cfg) == (4, None)                  # 10% of 40 shown shares
    n, why = logic.shares_for(50.0, 5, cfg)
    assert n == 0 and "size cap" in why
    assert logic.shares_for(600.0, 100, cfg)[0] == 1                      # one share allowed up to the max
    assert logic.shares_for(900.0, 100, cfg)[0] == 0


def test_daily_loss_halt_counts_open_risk(cfg):
    # 2% of 1,270 = 25.40
    assert logic.halt_check(1270, 0, 0, 20, cfg) is None
    assert "would take" in logic.halt_check(1270, 0, 20, 20, cfg)
    assert "already used" in logic.halt_check(1270, -26, 0, 1, cfg)
    assert logic.halt_check(1270, +50, 0, 20, cfg) is None               # a profit does not add room


def test_fee_minimum(cfg):
    # IBKR Tiered: 0.35 minimum commission plus small per-share exchange and clearing fees
    assert logic.fee(5, 95, cfg) == pytest.approx(0.35 + 5 * 0.0032)
    assert logic.fee(1000, 50, cfg) == pytest.approx(3.5 + 1000 * 0.0032)
    assert logic.fee(5, 95, cfg, "sell") > logic.fee(5, 95, cfg)          # sells add regulatory fees
    assert logic.fee(5, 95, cfg, "sell") < 0.40


def test_tjx_is_never_bought():
    from tradebot.config import load_rulebook
    assert "TJX" in load_rulebook()["universe"]["excluded_symbols"]


def test_account_limits():
    from tradebot.config import load_rulebook
    risk = load_rulebook()["risk"]
    assert logic.account_limits({}, 1000, "2026-12-02", risk) == (None, 1.0)
    why, m = logic.account_limits({"2026-11-20": -160}, 1000, "2026-12-02", risk)
    assert why.startswith("stopped")
    why, _ = logic.account_limits({"2026-12-01": -110}, 1000, "2026-12-02", risk)      # 11% fall yesterday
    assert why.startswith("paused") or why.startswith("bad week")
    why, _ = logic.account_limits({"2026-11-10": -110}, 1000, "2026-11-13", risk)      # Monday fall, Thursday
    assert why.startswith("bad week")
    why, _ = logic.account_limits({"2026-11-10": -110}, 1000, "2026-11-16", risk)      # next Monday: still paused
    assert why.startswith("paused")
    assert logic.account_limits({"2026-11-10": -110}, 1000, "2026-11-18", risk) == (None, 0.5)   # half size
    assert logic.account_limits({"2026-11-10": -110}, 1000, "2026-12-14", risk) == (None, 1.0)
    assert logic.account_limits({"2026-12-01": -60}, 1000, "2026-12-02", risk)[0].startswith("bad week")
    assert logic.shares_for(50.0, 1000, {"orders": {"trade_size_usd": 500, "max_trade_usd": 635, "displayed_size_cap": 0.1}}, 0.5)[0] == 5


def test_live_scan_adds_today_from_intraday_bars():
    import pandas as pd
    from tradebot.paper import scores
    days = pd.bdate_range("2026-11-02", periods=5)
    hist = {f: pd.DataFrame({"AAA": [10.0] * 5, "BBB": [20.0] * 5}, index=days) for f in ["Open", "High", "Low", "Close"]}
    hist["Volume"] = pd.DataFrame({"AAA": [2600.0] * 5, "BBB": [100.0] * 5}, index=days)
    bars = {"AAA": pd.DataFrame({"o": [10, 11, 12.0], "h": [11, 12.5, 12.2], "l": [9.5, 11, 11.8], "c": [11, 12, 12.1],
                                 "v": [100, 100, 5], "src": ["sip", "sip", "iex"]})}
    today = pd.Timestamp("2026-11-09")
    out = scores.with_today(hist, today, bars)
    assert out["Open"].loc[today, "AAA"] == 10 and out["High"].loc[today, "AAA"] == 12.5
    assert out["Low"].loc[today, "AAA"] == 9.5 and out["Close"].loc[today, "AAA"] == 12.1
    assert out["Volume"].loc[today, "AAA"] == pytest.approx(200 / (2 / 26))     # 2 of 26 bars so far, scaled to a day
    assert out["Close"].loc[today, "BBB"] == 20.0                                # no bars today: yesterday's close
    assert len(hist["Close"]) == 5                                               # history left untouched
