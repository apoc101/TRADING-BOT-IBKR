"""Movers lab: driver labels and news classification behave as documented."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "research"))
sys.path.insert(0, str(Path(__file__).parents[1] / "research" / "movers"))

import news  # noqa: E402
import study  # noqa: E402


def row(**kw):
    base = dict(k8_same=0, k8_lag=0, news_same=0, news_lag=0, peer_ret=0.0, peer_corr=0.0, spy_ret=0.0,
                rs_recent=False, days_listed=500, brk252=False, ret20=0.0)
    base.update(kw)
    return base


def test_label_priority_and_lagged_catalyst():
    e = pd.DataFrame([row(k8_same=1, peer_ret=0.05, peer_corr=0.5),     # filing beats sympathy
                      row(news_lag=1),                                     # EVRL case: release a session early
                      row(peer_ret=0.05, peer_corr=0.5),
                      row(rs_recent=True, ret20=0.8),
                      row(ret20=0.6),
                      row()])
    out = study.label(e)
    assert list(out.driver) == ["filing_same", "filing_lag", "sympathy", "reverse_split", "momentum_run", "other"]
    assert list(out.catalyst) == ["same", "lagged", "none", "none", "none", "none"]


def test_recap_headlines_are_not_catalysts():
    assert news.RECAP.search("Why Everli Shares Are Trading Higher")
    assert news.RECAP.search("12 Health Care Stocks Moving In Friday's Pre-Market Session")
    assert not news.RECAP.search("Everli and Visa announce exclusive partnership to power every order")


def test_tiers():
    e = pd.DataFrame({"raw_close": [20, 20, 2], "dollar_vol": [50e6, 5e6, 50e6]})
    assert list(study.tier(e)) == ["main", "small", "micro"]


def test_close_utc_handles_daylight_saving():
    assert news.close_utc("2026-07-01").hour == 20
    assert news.close_utc("2026-12-03").hour == 21
