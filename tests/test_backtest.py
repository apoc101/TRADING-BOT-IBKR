import numpy as np
import pandas as pd
import pytest

from tradebot.backtest import outcomes
from tradebot.backtest.simulate import Costs, Settings, simulate
from tradebot.config import load_rulebook
from tradebot.data import yahoo
from tradebot.scoring.engine import build_panel


def make_data(n_days=420, seed=1):
    """Synthetic prices for a few real S&P 500 tickers plus the market."""
    rng = np.random.default_rng(seed)
    days = pd.bdate_range("2018-01-01", periods=n_days)
    symbols = ["AAPL", "MSFT", "JPM", "XOM", "TJX", yahoo.MARKET]
    close = pd.DataFrame(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, (n_days, len(symbols))), axis=0)),
                         index=days, columns=symbols)
    open_ = close.shift(1).fillna(100) * (1 + rng.normal(0, 0.003, close.shape))
    high = np.maximum(open_, close) * 1.01
    low = np.minimum(open_, close) * 0.99
    volume = pd.DataFrame(5e6, index=days, columns=symbols)
    return {"Open": open_, "High": high, "Low": low, "Close": close, "Volume": volume}


@pytest.fixture(scope="module")
def rules():
    return load_rulebook()


def test_scores_stay_within_0_to_100_and_tjx_is_never_tradeable(rules):
    panel = build_panel(make_data(), rules)
    assert panel.score.min().min() >= 0 and panel.score.max().max() <= 100
    assert not panel.eligible["TJX"].any()
    assert panel.score["TJX"].isna().all()


def test_scores_do_not_use_future_prices(rules):
    data = make_data()
    full = build_panel(data, rules)
    cut = full.close.index[350]
    early = build_panel(data, rules, end=str(cut.date()))
    pd.testing.assert_frame_equal(full.score.loc[:cut], early.score)


def _one_stock_panel(rules, path):
    """A flat stock at 100 with a 2-point daily range, then the given (o, h, l, c) bars."""
    data = make_data()
    days = data["Close"].index
    start = len(days) - len(path) - 1
    for f in yahoo.FIELDS[:4]:
        data[f]["AAPL"] = 100.0
    data["High"]["AAPL"], data["Low"]["AAPL"] = 101.0, 99.0
    for k, bar in enumerate(path):
        for f, v in zip(yahoo.FIELDS[:4], bar):
            data[f].loc[days[start + 1 + k], "AAPL"] = v
    panel = build_panel(data, rules)
    return panel, outcomes.compute(panel, rules), start, list(panel.close.columns).index("AAPL")


def test_stop_target_and_time_exits(rules):
    # ATR is 2, so the stop sits 4 below the entry and the target 6 above.
    panel, out, s, i = _one_stock_panel(rules, [(100, 101, 95, 96)] + [(96, 97, 95, 96)] * 3)
    assert out.exit_price[s, i] == pytest.approx(96) and outcomes.REASONS[out.reason[s, i]] == "stop"

    panel, out, s, i = _one_stock_panel(rules, [(100, 107, 99, 106)] + [(106, 107, 105, 106)] * 3)
    assert out.exit_price[s, i] == pytest.approx(106) and outcomes.REASONS[out.reason[s, i]] == "target"

    # touching both on the same day counts as the stop
    panel, out, s, i = _one_stock_panel(rules, [(100, 107, 95, 100)] + [(100, 101, 99, 100)] * 3)
    assert outcomes.REASONS[out.reason[s, i]] == "stop"

    # up 1 ATR, then back down: out at the entry price
    panel, out, s, i = _one_stock_panel(rules, [(100, 102.5, 99.5, 102), (102, 102.5, 99, 99.5), (99, 100, 98, 99)])
    assert out.exit_price[s, i] == pytest.approx(100) and outcomes.REASONS[out.reason[s, i]] == "breakeven"

    panel, out, s, i = _one_stock_panel(rules, [(100, 101, 99, 100.5)] * 12)
    assert outcomes.REASONS[out.reason[s, i]] == "time" and out.exit_day[s, i] == s + 10

    # a gap up of more than 2% cancels the buy
    panel, out, s, i = _one_stock_panel(rules, [(103, 104, 102, 103)] * 3)
    assert not out.valid[s, i]


def test_account_never_borrows_and_respects_position_limit(rules):
    panel = build_panel(make_data(seed=3), rules)
    out = outcomes.compute(panel, rules)
    res = simulate(panel, out, rules, Settings(start_gbp=1000, start="2019-01-01"))
    assert (res.equity.dropna() > 0).all()
    if len(res.trades):
        assert "TJX" not in set(res.trades.symbol)
        opens = pd.concat([pd.Series(1, index=res.trades.entry_date), pd.Series(-1, index=res.trades.exit_date + pd.Timedelta(hours=1))])
        assert opens.sort_index().cumsum().max() <= 4


def test_commission_minimum_and_cap():
    c = Costs()
    assert c.commission(300, 3, lse=False, sell=False) == pytest.approx(0.35)
    assert c.commission(20, 1, lse=False, sell=False) == pytest.approx(0.20)   # capped at 1% of the trade
    assert c.commission(100, 5, lse=True, sell=False) == pytest.approx(1.70)
