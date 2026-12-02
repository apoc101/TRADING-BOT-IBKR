import json

import pandas as pd
import pytest
import yaml

from tradebot.config import load_rulebook
from tradebot.dashboard import build as db
from tradebot.dashboard import sample
from tradebot.paper.run import ROOT


@pytest.fixture(scope="module")
def cfg():
    return yaml.safe_load(open(ROOT / "config" / "paper.yaml"))


@pytest.fixture(scope="module")
def data(tmp_path_factory, cfg):
    state = sample.make(tmp_path_factory.mktemp("log"), today="2026-12-18")
    return db.build(state, cfg, load_rulebook(), now=pd.Timestamp("2026-12-18 17:30", tz="UTC"), live=False)


def test_empty_log_builds(tmp_path, cfg):
    d = db.build(tmp_path, cfg, load_rulebook(), live=False)
    assert d["sleeves"]["reclaim70"]["balance"] == 1270
    assert d["positions"] == [] and d["trades"] == [] and d["scores"] is None
    json.dumps(d)                                   # must be plain JSON


def test_balance_is_start_plus_closed_trades(data):
    for name, s in data["sleeves"].items():
        net = sum(t["net"] for t in data["trades"] if t["sleeve"] == name)
        assert s["balance"] == pytest.approx(1270 + net, abs=0.01)
        assert data["equity"][name][-1]["balance"] == pytest.approx(s["balance"], abs=0.01)


def test_halt_counts_open_risk_like_the_trader(data, cfg):
    s = data["sleeves"]["reclaim70"]
    assert s["open_risk"] == pytest.approx((342.10 - 328.42) * 1, abs=0.01)     # entry minus stop on the open trade
    assert s["halt"]["limit"] == pytest.approx(s["day_start"] * 0.02, abs=0.01)
    assert s["halt"]["used"] == pytest.approx(s["open_risk"], abs=0.01)
    assert not s["halt"]["halted"]


def test_halted_when_losses_reach_two_percent(tmp_path, cfg):
    sample.make(tmp_path, today="2026-12-18")
    t = pd.read_csv(tmp_path / "trades.csv")
    bad = dict(t.iloc[0], date="2026-12-18", net_usd=-30.0, sleeve="reclaim70")
    pd.concat([t, pd.DataFrame([bad])]).to_csv(tmp_path / "trades.csv", index=False)
    d = db.build(tmp_path, cfg, load_rulebook(), now=pd.Timestamp("2026-12-18 17:30", tz="UTC"), live=False)
    assert d["sleeves"]["reclaim70"]["halt"]["halted"]


def test_every_strategy_trade_is_paired_with_its_random_match(data):
    assert len(data["pairs"]) == 6
    assert all(p["random"] for p in data["pairs"])


def test_reasons_are_grouped(data):
    assert db.reason_key("score 41.0 below 70") == "score below 70"
    assert db.reason_key("daily loss halt: $30.00 of $25.40 already used") == "daily loss halt"
    assert "bought" in data["today"]["reasons"]
    assert any(k.startswith("unresolved") for k in data["today"]["reasons"])


def test_tjx_is_never_listed_as_buyable(data):
    assert "TJX" in data["rules"]["excluded"]
    assert all(r["symbol"] != "TJX" for r in data["scores"]["top"])


def test_no_secrets_in_the_data(data, monkeypatch):
    text = json.dumps(data)
    for word in ("APCA", "secret", "token", "stop_order_id"):
        assert word.lower() not in text.lower()
