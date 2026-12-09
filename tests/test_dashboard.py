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


def test_live_scan_is_read_when_present(data):
    sc = data["scan"]
    assert sc["stocks"] == len(sc["rows"]) > 0
    assert sc["as_of"].startswith("2026-12-18T12:31")
    assert all(r["st"] in ("w", "d", "r") for r in sc["rows"])
    assert all(r["s"] != "TJX" for r in sc["rows"])
    assert sc["rows"] == sorted(sc["rows"], key=lambda r: -r["l"])           # highest live score first


def test_no_scan_file_falls_back_to_evening_scores(tmp_path, cfg):
    state = sample.make(tmp_path, today="2026-12-18")
    (state / "days" / "2026-12-18" / "scan.csv").unlink()
    d = db.build(state, cfg, load_rulebook(), now=pd.Timestamp("2026-12-18 17:30", tz="UTC"), live=False)
    assert d["scan"] is None and d["scores"]["top"]


def test_broken_scan_file_does_not_break_the_build(tmp_path, cfg):
    state = sample.make(tmp_path, today="2026-12-18")
    (state / "days" / "2026-12-18" / "scan.csv").write_text("nonsense\n1\n")
    d = db.build(state, cfg, load_rulebook(), now=pd.Timestamp("2026-12-18 17:30", tz="UTC"), live=False)
    assert "error" in d["scan"] and d["scores"]["top"]


def test_scoring_page_data_and_last_changed(tmp_path, cfg):
    state = sample.make(tmp_path, today="2026-12-18")
    now = pd.Timestamp("2026-12-18 17:30", tz="UTC")
    d1 = db.build(state, cfg, load_rulebook(), now=now, live=False)
    assert len(d1["scoring"]["checks"]) == 7 and d1["scoring"]["changed_at"] is None
    (state / "dashboard").mkdir(exist_ok=True)
    (state / "dashboard" / "data.json").write_text(json.dumps(d1))
    d2 = db.build(state, cfg, load_rulebook(), now=now, live=False)          # nothing changed
    assert d2["scoring"]["changed_at"] is None and d2["scoring"]["first_seen_at"] == d1["scoring"]["first_seen_at"]
    rules = load_rulebook()
    rules["scoring"]["setup"] = 25                                           # a weight changes
    d3 = db.build(state, cfg, rules, now=now, live=False)
    assert d3["scoring"]["changed_at"] is not None


def test_go_live_gate_is_carried_and_optional(tmp_path, cfg):
    state = sample.make(tmp_path, today="2026-12-18")
    now = pd.Timestamp("2026-12-18 17:30", tz="UTC")
    g = db.build(state, cfg, load_rulebook(), now=now, live=False)["analysis"]["go_live"]
    assert (g["target_min_pct"], g["target_max_pct"], g["min_weeks"]) == (2, 5, 8) and len(g["by_week"]) == 3
    (state / "analysis" / "latest.json").unlink()
    assert db.build(state, cfg, load_rulebook(), now=now, live=False)["analysis"] is None


def test_switcher_account_is_marked_live_and_the_day_is_recorded(tmp_path, monkeypatch):
    """James, 9 Dec 2026: the Overview shows the positions the account took and their live result, and keeps it."""
    r = {"account": {"value_gbp": 2010.0, "since_start_gbp": 10.0}, "account10": {"value_gbp": 2010.0, "since_start_gbp": 10.0},
         "book": [{"symbol": "RC", "side": "short", "part": "reverse_split_short", "entry_date": "2026-12-09", "entry": None,
                   "account": True, "stake_gbp": 100.0, "account10": True, "stake10_gbp": 100.0},
                  {"symbol": "OLD", "side": "buy", "part": "gap_hold_long", "entry_date": "2026-12-01", "entry": 10.0, "open_pct": 10.0,
                   "last": 11.0, "account": True, "stake_gbp": 100.0, "account10": False},
                  {"symbol": "REF", "side": "buy", "part": "gap_hold_long", "entry_date": "2026-12-01", "entry": 5.0, "account": False}]}
    monkeypatch.setattr(db, "read_feed", lambda state, name: json.loads(json.dumps(r)))
    monkeypatch.setattr(db, "latest_prices", lambda syms: {"RC": 4.5, "OLD": 12.1, "REF": 6.0})
    monkeypatch.setattr(db, "today_opens", lambda syms, day: {"RC": 5.0} if day == "2026-12-09" else {})
    now = pd.Timestamp("2026-12-09 15:30", tz="UTC")                      # 10:30 New York
    q = db.switcher_block(tmp_path, True, now)
    b = {x["symbol"]: x for x in q["book"]}
    assert b["RC"]["entry"] == 5.0 and b["RC"]["entry_live"] and b["RC"]["now_pct"] == 10.0 and b["RC"]["pnl_gbp"] == 10.0
    assert b["OLD"]["pnl_gbp"] == 21.0 and "pnl_gbp" not in b["REF"]
    # value at the close held OLD at +10%: add its move since (+11 pts on £100) and RC's +10% today
    assert q["account_live"]["value_gbp"] == 2031.0 and q["account_live"]["today_gbp"] == 21.0
    assert q["account10_live"]["value_gbp"] == 2020.0                      # the 10-slot account holds RC only
    log = pd.read_csv(tmp_path / "shadow" / "switch_live.csv")
    assert list(log["symbol"]) == ["RC", "OLD"] and log["account_gbp"].iloc[0] == 2031.0
    db.switcher_block(tmp_path, True, pd.Timestamp("2026-12-09 22:00", tz="UTC"))      # after the close: nothing more kept
    assert len(pd.read_csv(tmp_path / "shadow" / "switch_live.csv")) == 2
