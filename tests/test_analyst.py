import json

import numpy as np
import pandas as pd
import pytest
import yaml

from tradebot.analyst import learn, shadow
from tradebot.analyst import run as arun
from tradebot.paper.run import ROOT


@pytest.fixture(scope="module")
def cfg():
    return yaml.safe_load(open(ROOT / "config" / "analyst.yaml"))


@pytest.fixture(scope="module")
def paper():
    return yaml.safe_load(open(ROOT / "config" / "paper.yaml"))


def day_bars(closes, vol=1000.0):
    c = np.asarray(closes, float)
    o = np.concatenate([[c[0]], c[:-1]])
    return pd.DataFrame(dict(bar=np.arange(len(c)), o=o, h=np.maximum(o, c), l=np.minimum(o, c), c=c, v=vol, vw=(o + c) / 2))


def flat(n=26, p=100.0):
    return day_bars(np.full(n, p))


def test_analyst_rule_matches_the_live_rule(cfg, paper):
    s, cur = paper["strategy"], cfg["current"]
    assert cur["min_score"] == paper["sleeves"]["reclaim70"]["min_score"]
    assert cur["first_buy_bar"] == s["first_signal_bar"] + 1 and cur["last_buy_bar"] == s["last_signal_bar"] + 1
    assert (shadow.DROP, shadow.FIRST_SIG, shadow.LAST_SIG, shadow.LAST_BAR) == (
        s["drop_below_vwap_pct"], s["first_signal_bar"], s["last_signal_bar"], s["exit_bar"])
    assert cur in learn.candidates(cfg["grid"])


def test_exits():
    o = np.array([0, 0.004, 0.01, 0.002]); h = np.array([0.005, 0.016, 0.012, 0.004]); l = np.array([-0.002, 0.003, 0.0, 0.0])
    assert shadow.exit_path(o, h, l, 1.5, 4.0) == pytest.approx(0.015)          # target hit in the second bar
    assert shadow.exit_path(o, h, l, None, None) == pytest.approx(0.002)        # held to 15:45
    assert shadow.exit_path(np.array([0, -0.05, 0]), np.array([0, -0.04, 0]), np.array([-0.01, -0.06, 0]), 1.5, 4.0) == pytest.approx(-0.05)  # gap through the stop
    # ratchet: touches +1.5%, closes at +2.1% (level +2.0%), then falls back through it
    o = np.array([0, 0.021, 0.018, 0.0]); h = np.array([0.022, 0.024, 0.019, 0.0]); l = np.array([0, 0.017, 0.01, 0.0])
    assert shadow.ratchet_path(o, h, l) == pytest.approx(0.02)


def test_cost_uses_tiered_fees(cfg, paper):
    # 5 shares at 100 USD: 0.35 minimum each way plus small per-share fees, plus 0.10% spread: about 0.25%
    assert 0.0022 < shadow.cost_pct(100, cfg, paper) < 0.0028


def test_day_events_records_untraded_signal_with_features(cfg, paper):
    closes = np.full(26, 100.0)
    closes[4:7] = 96.5                      # deep below VWAP from bar 4
    closes[7:] = 100.5                      # reclaim at bar 7, bought at bar 8's open
    bars = {"AAA": day_bars(closes), "BBB": flat(), "SPY": flat(p=500.0), "TJX": day_bars(closes), "CCC": day_bars(closes)[:20]}
    sc = pd.DataFrame(dict(score=[45.0, 80.0, 90.0, 60.0], eligible=[True, True, True, True], close=[100.0, 100.0, 100.0, 100.0],
                           dollar_vol=[2.6e6] * 4, liq_q=[1.0] * 4), index=["AAA", "BBB", "TJX", "CCC"])
    live = {"AAA": dict(score=47.0, decision="skip", why="score 47.0 below 70")}
    ev = shadow.day_events("2026-12-02", bars, sc, cfg, paper, ["TJX"], live, None, spy_prev=495.0)
    r = ev[ev["rule"] == "reclaim"]
    assert list(r["symbol"]) == ["AAA"]                       # never TJX; CCC's day is incomplete
    row = r.iloc[0]
    assert (row.signal_bar, row.buy_bar, row.score, row.live_score, row.live_decision) == (7, 8, 45.0, 47.0, "skip")
    assert row.drop_depth_pct < -2.5 and row.random_symbol == "BBB" and row.spy_day_pct == pytest.approx(1.01, abs=0.01)
    assert row.r_ratchet == pytest.approx(0.0) and row.random_r_ratchet == pytest.approx(0.0)
    assert "dip" in set(ev["rule"])


def synthetic(edge_70=0.0, n_year=400, seed=1):
    rng = np.random.default_rng(seed)
    rows = []
    for y in range(2016, 2027):
        for k in range(n_year):
            score = rng.integers(0, 100)
            base = rng.normal(0.003, 0.02) + (edge_70 if score >= 85 else 0)
            rows.append(dict(date=f"{y}-{1 + k % 12:02d}-{1 + k % 27:02d}", symbol="X", score=float(score), buy_bar=int(rng.integers(4, 23)),
                             r_target=base, r_ratchet=base, r_close=base, r_5_25=base, year=y))
    return pd.DataFrame(rows)


def test_no_proposal_on_noise(cfg):
    out = learn.run(synthetic(0.0), pd.DataFrame(), cfg, 0.0025)
    assert out["challenger"]["proposal"] is False
    assert any(not c["passed"] for c in out["challenger"]["checks"])


def test_proposal_when_edge_is_real_and_stable(cfg):
    out = learn.run(synthetic(0.02), pd.DataFrame(), cfg, 0.0025)
    ch = out["challenger"]
    assert ch["proposal"] is True and ch["challenger"]["min_score"] == 85
    assert out["walk_forward"]["selector_beats_current"]


def test_small_samples_are_not_judged(cfg):
    h = synthetic(0.0, n_year=40)
    out = learn.run(h, pd.DataFrame(), cfg, 0.0025)
    assert out["drift"]["status"] == "too few" and out["model"]["status"] == "too few"
    f = learn.feature_links(h.head(30).assign(net=1.0), "net", ["score"], 100, 200, "x")
    assert f[0]["status"] == "too few"


def test_scorecard_and_report(tmp_path, cfg, paper):
    trades = pd.DataFrame([
        dict(sleeve="reclaim70", symbol="AAA", date="2026-12-02", entry_price=100.0, qty=5, net_usd=4.0, fees_usd=0.75, gross_usd=4.75, matched_to=None),
        dict(sleeve="random", symbol="BBB", date="2026-12-02", entry_price=50.0, qty=10, net_usd=-2.0, fees_usd=0.8, gross_usd=-1.2, matched_to="AAA")])
    events = [dict(kind="pass", bar=b) for b in range(25)] + [
        dict(kind="signal", decision="skip", why="score 45.0 below 70", symbol="CCC"),
        dict(kind="signal", decision="skip", why="score 61.0 below 70", symbol="DDD"),
        dict(kind="entry", slippage_vs_limit_pct=-0.05), dict(kind="unfilled", status="canceled")]
    s = arun.scorecard("2026-12-02", trades, events, paper)
    assert s["sleeves"]["reclaim70"]["all_time"]["balance"] == 1274.0
    assert s["vs_random"]["pairs"] == 1 and s["vs_random"]["avg_edge_pct"] == pytest.approx(1.2)
    assert s["plumbing"]["missed_bars"] == [] and s["plumbing"]["skip_reasons"] == {"score N below N": 2}
    g = arun.go_live_gate("2026-12-02", "2026-12-02", trades, cfg, paper, 0.02)
    assert g["weeks"] == 1 and g["avg_weekly_net_pct"] == pytest.approx(0.315, abs=0.001) and not g["passed"]
    assert g["status"].startswith("too early") and g["needed_usd_a_week"] == pytest.approx(25.48)
    a = dict(date="2026-12-02", written_uk="x", scorecard=s, go_live=g, ledger=arun.ledger_summary(pd.DataFrame(), "2026-12-02", 70),
             learning=learn.run(synthetic(0.02), pd.DataFrame(), cfg, 0.0025), notes=[], min_features_n=100)
    a["headlines"] = arun.headlines(a)
    (tmp_path / "analysis").mkdir()
    props = arun.update_proposals(tmp_path, a)
    assert props[0]["status"] == "awaiting James" and len(arun.update_proposals(tmp_path, a)) == 1     # raised once, not nightly
    text = arun.report(a)
    assert "PROPOSAL awaiting James" in text and "Nothing has been changed" in " ".join(a["headlines"])
    json.dumps(a, default=str)


def test_go_live_gate_counts_empty_weeks_and_needs_enough_weeks(cfg, paper):
    row = dict(sleeve="reclaim70", symbol="AAA", entry_price=100.0, qty=5, fees_usd=0.75, gross_usd=0, matched_to=None)
    trades = pd.DataFrame([row | dict(date="2026-12-02", net_usd=127.0), row | dict(date="2026-12-16", net_usd=-13.97)])
    g = arun.go_live_gate("2026-12-02", "2027-01-22", trades, cfg, paper)
    assert g["weeks"] == 8 and [w["net_pct"] for w in g["by_week"][:3]] == [10.0, 0.0, -1.0]      # second week has no trades
    assert g["avg_weekly_net_pct"] == pytest.approx(9.0 / 8) and g["status"] == "below the target" and not g["passed"]
    big = pd.DataFrame([row | dict(date=str(d.date()), net_usd=40.0) for d in pd.date_range("2026-12-02", "2027-01-22", freq="7D")])
    g = arun.go_live_gate("2026-12-02", "2027-01-22", big, cfg, paper)
    assert g["passed"] and g["status"] == "inside the target band"
    assert arun.history_weekly_pct(synthetic(0.0), cfg, paper, 0.0025) is not None
