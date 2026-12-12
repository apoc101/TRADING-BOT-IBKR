import json

import pandas as pd
import pytest
import yaml

from tradebot import control
from tradebot.config import load_rulebook
from tradebot.overseer import alerts
from tradebot.overseer import checks as C
from tradebot.overseer.run import ROOT, one_check
from tradebot.squeeze.run import Squeeze
from test_squeeze import FakeAlpaca, scan_row

NOW = pd.Timestamp("2026-12-07 10:16", tz="America/New_York")


def cfgs():
    load = lambda p: yaml.safe_load(open(ROOT / "config" / p))  # noqa: E731
    return load("overseer.yaml"), load("paper.yaml"), load("squeeze.yaml"), load_rulebook()


class Broker:
    def __init__(self, positions=(), orders=None, is_open=True):
        self.pos, self.orders, self.is_open = list(positions), orders or {}, is_open

    def clock(self):
        return {"is_open": self.is_open}

    def positions(self):
        return self.pos

    def order(self, oid):
        return {"status": self.orders[oid]}

    def calendar(self, start, end):
        return [{"date": start, "open": "09:30", "close": "16:00"}]


def write_state(tmp, reclaim=(), squeeze=()):
    (tmp / "state.json").write_text(json.dumps({"positions": list(reclaim)}))
    (tmp / "squeeze").mkdir(exist_ok=True)
    (tmp / "squeeze" / "state.json").write_text(json.dumps({"positions": list(squeeze)}))
    d = tmp / "days" / NOW.date().isoformat()
    d.mkdir(parents=True, exist_ok=True)
    (d / "scores.csv").write_text("symbol\n")


def check(tmp, broker, now=NOW, **kw):
    sent = []
    out = one_check(tmp, broker, *cfgs(), now=now.tz_convert("UTC"), log=lambda *_: None,
                    raise_alerts=lambda open_, f, h, when, log=None: sent.append(f) or open_, **kw)
    return out, sent


def test_kill_switch_file_round_trip_and_fails_safe(tmp_path):
    assert control.halted(tmp_path) is None
    control.set_halt(tmp_path, "overseer", "records differ")
    control.set_halt(tmp_path, "James", "second reason")                 # the first reason is kept
    assert control.halted(tmp_path) == "trading halted by overseer: records differ"
    control.resume(tmp_path, "James")
    assert control.halted(tmp_path) is None
    (tmp_path / "control" / "halt.json").write_text("{not json")          # a broken switch blocks trading
    assert "unreadable" in control.halted(tmp_path)


def test_all_clear_when_broker_matches_records(tmp_path):
    write_state(tmp_path, reclaim=[dict(sleeve="reclaim70", symbol="AAA", qty=5, stop_order_id="s1")],
                squeeze=[dict(sleeve="squeeze", symbol="SQZ", qty=8, stop_order_id="s2")])
    b = Broker([dict(symbol="AAA", qty="5", side="long"), dict(symbol="SQZ", qty="-8", side="short")], {"s1": "new", "s2": "accepted"})
    out, _ = check(tmp_path, b)
    assert out["status"] == "ok" and out["findings"] == [] and not out["halt"]["halted"]
    assert out["records"] == {"AAA": 5, "SQZ": -8} == out["broker"]


def test_mismatch_halts_only_when_seen_twice(tmp_path):
    write_state(tmp_path, reclaim=[dict(sleeve="reclaim70", symbol="AAA", qty=5, stop_order_id="s1")])
    b = Broker([], {"s1": "filled"})                                      # stop filled between the pass and the check
    out, _ = check(tmp_path, b)
    assert out["status"] == "warn" and control.halted(tmp_path) is None
    out, sent = check(tmp_path, b, now=NOW + pd.Timedelta(minutes=15))
    assert out["status"] == "alert" and "AAA: records say +5 shares, broker holds +0" in out["findings"][0]["message"]
    assert control.halted(tmp_path).startswith("trading halted by overseer")
    assert sent[-1][0]["halt"] is True
    # the overseer never switches trading back on, even once the records agree again
    write_state(tmp_path)
    out, _ = check(tmp_path, b, now=NOW + pd.Timedelta(minutes=30))
    assert out["status"] == "ok" and out["halt"]["halted"]


def test_unknown_broker_position_and_never_trade_symbol(tmp_path):
    write_state(tmp_path)
    out, _ = check(tmp_path, Broker([dict(symbol="TJX", qty="3", side="long")]))
    keys = {f["key"]: f for f in out["findings"]}
    assert keys["excluded"]["halt"] and "TJX" in keys["excluded"]["message"]
    assert control.halted(tmp_path)


def test_missing_stop_is_confirmed_then_halts(tmp_path):
    write_state(tmp_path, reclaim=[dict(sleeve="reclaim70", symbol="AAA", qty=5, stop_order_id="s1")])
    b = Broker([dict(symbol="AAA", qty="5", side="long")], {"s1": "canceled"})
    out, _ = check(tmp_path, b)
    assert out["findings"][0]["level"] == "warn" and not out["halt"]["halted"]
    out, _ = check(tmp_path, b, now=NOW + pd.Timedelta(minutes=15))
    assert out["findings"][0]["key"] == "stop:AAA" and out["halt"]["halted"]


def test_loss_levels():
    assert C.check_loss({"a": -20.0}, {"a": 1270.0}, 2.0, 4.0) == []
    w = C.check_loss({"a": -30.0}, {"a": 1270.0}, 2.0, 4.0)[0]
    assert w.level == "warn" and not w.halt
    h = C.check_loss({"a": -60.0}, {"a": 1270.0}, 2.0, 4.0)[0]
    assert h.level == "alert" and h.halt


def test_loss_read_from_trades_file(tmp_path):
    write_state(tmp_path)
    today = NOW.date().isoformat()
    pd.DataFrame([dict(sleeve="reclaim70", symbol="AAA", date="2026-12-04", net_usd=30.0),
                  dict(sleeve="reclaim70", symbol="BBB", date=today, net_usd=-60.0)]).to_csv(tmp_path / "trades.csv", index=False)
    out, _ = check(tmp_path, Broker())
    f = out["findings"][0]
    assert f["key"] == "loss:reclaim70" and f["halt"] and "4.6%" in f["message"]          # 60 of 1,300


def test_missed_passes_and_day_coverage(tmp_path):
    write_state(tmp_path)
    check(tmp_path, Broker())
    out, _ = check(tmp_path, Broker(), now=NOW + pd.Timedelta(minutes=61))
    assert [f["key"] for f in out["findings"]] == ["heartbeat"] and not out["halt"]["halted"]
    assert C.check_coverage(26, 26, 80) == [] and C.check_coverage(12, 26, 80)[0].level == "alert"
    # end of day: 1 pass logged of 26 slots
    (tmp_path / "days" / NOW.date().isoformat() / "events.jsonl").write_text(json.dumps({"kind": "pass"}) + "\n")
    out, _ = check(tmp_path, Broker(is_open=False), now=NOW.normalize() + pd.Timedelta(hours=16, minutes=20), end_of_day=True)
    assert "Only 1 of 26 passes" in out["findings"][0]["message"]
    # a late spare run before the next day's open (10 Dec 2026, 03:54 New York) judges no day's coverage
    early = NOW.normalize() + pd.Timedelta(days=3, hours=3, minutes=54)
    out, _ = check(tmp_path, Broker(is_open=False), now=early, end_of_day=True)
    assert not any(f["key"] == "coverage" for f in out["findings"])


def test_errors_are_counted_once_and_escalate(tmp_path):
    write_state(tmp_path)
    ev = tmp_path / "days" / NOW.date().isoformat() / "events.jsonl"
    ev.write_text(json.dumps({"kind": "error", "note": "KeyError: vwap"}) + "\n")
    out, _ = check(tmp_path, Broker())
    assert out["findings"][0]["level"] == "warn" and "KeyError: vwap" in out["findings"][0]["message"]
    out, _ = check(tmp_path, Broker(), now=NOW + pd.Timedelta(minutes=15))
    assert out["status"] == "ok"                                           # the same error is not reported twice
    assert C.check_errors(["x"], 2, 3)[0].level == "alert"
    assert C.check_step("paper trader", "failure")[0].level == "alert" and C.check_step("paper trader", "success") == []


def test_closed_market_does_nothing(tmp_path):
    write_state(tmp_path)
    assert check(tmp_path, Broker(is_open=False))[0] is None
    assert check(tmp_path, Broker(is_open=True), end_of_day=True)[0] is None


def test_overseer_failure_is_reported(tmp_path):
    write_state(tmp_path)

    class Broken(Broker):
        def positions(self):
            raise RuntimeError("alpaca down")

    out, _ = check(tmp_path, Broken())
    assert out["status"] == "alert" and "alpaca down" in out["findings"][0]["message"] and not out["halt"]["halted"]


def test_halt_blocks_new_squeeze_shorts_but_not_exits(tmp_path):
    cfg, pcfg, rules = cfgs()[2], cfgs()[1], cfgs()[3]
    alp = FakeAlpaca({"SQZ": 30.0, "RND": 20.0})
    now = pd.Timestamp("2026-12-07 09:46", tz="America/New_York")
    alp.now = now
    control.set_halt(tmp_path, "James", "testing the switch")
    sq = Squeeze(tmp_path, alp, cfg, pcfg, rules, now=now)
    pd.DataFrame([scan_row("SQZ")]).to_csv(sq.day_dir / "scan.csv", index=False)
    sq.run()
    assert sq.st["positions"] == []
    ev = [json.loads(x) for x in (sq.day_dir / "events.jsonl").read_text().splitlines()]
    assert any("trading halted by James" in str(e.get("why")) for e in ev)


def test_paper_trader_gate_respects_the_switch(tmp_path):
    from tradebot.paper.run import Trader
    _, pcfg, _, rules = cfgs()
    tr = Trader(tmp_path, None, pcfg, rules, now=NOW.tz_convert("UTC"))
    assert tr.gate("reclaim70", "AAA", 70, 90, True) is None
    control.set_halt(tmp_path, "overseer", "records differ")
    assert tr.gate("reclaim70", "AAA", 70, 90, True) == "trading halted by overseer: records differ"
    assert tr.gate("reclaim70", "TJX", 70, 90, True) == "excluded symbol (TJX)"


class FakeGitHub:
    def __init__(self):
        self.calls = []

    def post(self, url, json=None, timeout=None):
        self.calls.append(("POST", url, json))
        return type("R", (), {"status_code": 201, "json": lambda s: {"number": 7}, "text": ""})()

    def patch(self, url, json=None, timeout=None):
        self.calls.append(("PATCH", url, json))
        return type("R", (), {"status_code": 200})()


def test_alerts_open_one_issue_per_key_and_close_when_clear():
    gh = FakeGitHub()
    f = [dict(key="reconcile", level="alert", message="Broker and records disagree", halt=True), dict(key="crawler", level="warn", message="stale", halt=False)]
    open_ = alerts.sync({}, f, {"halted": True}, "7 Dec 10:16", log=lambda *_: None, repo="o/r", session=gh)
    assert open_ == {"reconcile": 7} and len(gh.calls) == 1 and "switched off" in gh.calls[0][2]["body"]
    assert alerts.sync(open_, f, {"halted": True}, "later", log=lambda *_: None, repo="o/r", session=gh) == {"reconcile": 7} and len(gh.calls) == 1
    assert alerts.sync(open_, [], {"halted": True}, "later", log=lambda *_: None, repo="o/r", session=gh) == {}
    assert gh.calls[-1] == ("PATCH", "https://api.github.com/repos/o/r/issues/7", {"state": "closed"})


def test_fill_quality_costs_are_signed_and_stop_fills_use_the_stop(tmp_path):
    from tradebot import execution as X
    q = {"bp": 99.9, "ap": 100.1}
    b = X.measure("buy", 100.2, q)                                         # paid 0.2 over the mid, 0.1 past the ask
    assert b["cost_vs_ref_pct"] == pytest.approx(0.2) and b["cost_vs_touch_pct"] == pytest.approx(0.0999, abs=1e-3)
    s = X.measure("sell", 99.8, q)                                         # received 0.2 under the mid: also a cost
    assert s["cost_vs_ref_pct"] == pytest.approx(0.2) and s["spread_pct"] == pytest.approx(0.2)
    assert X.measure("short", 100.0, q)["cost_vs_ref_pct"] == 0 and X.measure("cover", 99.9, q)["cost_vs_ref_pct"] < 0
    st = X.measure("sell", 95.0, stop_price=96.0)
    assert st["reference"] == "stop" and st["cost_vs_ref_pct"] == pytest.approx(1.0417, abs=1e-3)
    assert X.measure("buy", 100.0)["reference"] is None
    X.record(tmp_path, date="2026-12-07", time="10:16:00", strategy="reclaim", sleeve="reclaim70", symbol="AAA", side="buy", why="entry (ask)",
             qty=5, order_type="limit", fill_price=100.2, q=q)
    X.record(tmp_path, date="2026-12-07", time="15:45:00", strategy="reclaim", sleeve="reclaim70", symbol="AAA", side="sell", why="stop",
             qty=5, order_type="stop", fill_price=95.0, stop_price=96.0)
    sm = X.summary(tmp_path)
    assert sm["all"]["fills"] == 2 and sm["all"]["with_quote"] == 1 and sm["all"]["stop_fills"] == 1
    assert sm["by_side"]["buy"]["avg_cost_vs_mid_pct"] == pytest.approx(0.2) and sm["all"]["total_cost_usd"] == pytest.approx(1.0 + 4.95, abs=0.02)
    assert "/" in X.rules_version() and pd.read_csv(tmp_path / "fills.csv")["rules_version"].iloc[0] == X.rules_version()


def test_squeeze_fills_are_logged_with_their_quote(tmp_path):
    cfg, pcfg, rules = cfgs()[2], cfgs()[1], cfgs()[3]
    alp = FakeAlpaca({"SQZ": 30.0, "RND": 20.0})
    now = pd.Timestamp("2026-12-07 09:46", tz="America/New_York")
    alp.now = now
    sq = Squeeze(tmp_path, alp, cfg, pcfg, rules, now=now)
    pd.DataFrame([scan_row("SQZ")]).to_csv(sq.day_dir / "scan.csv", index=False)
    sq.run()
    f = pd.read_csv(tmp_path / "fills.csv").set_index("symbol")
    assert f.loc["SQZ", "side"] == "short" and f.loc["SQZ", "reference"] == "mid" and f.loc["SQZ", "cost_vs_ref_pct"] > 0
    ev = [json.loads(x) for x in (sq.day_dir / "events.jsonl").read_text().splitlines()]
    assert all("rules_version" in e for e in ev if e["kind"] in ("pass", "entry"))


def test_paper_trader_buy_and_sale_are_logged_with_their_quotes(tmp_path):
    from tradebot.paper.run import Trader
    _, pcfg, _, rules = cfgs()
    alp = FakeAlpaca({"AAA": 50.0})
    alp.now = NOW
    tr = Trader(tmp_path, alp, pcfg, rules, now=NOW.tz_convert("UTC"))
    quotes, trades = alp.latest(["AAA"])
    quotes["AAA"]["as"] = 1000
    assert tr.buy("reclaim70", "AAA", quotes, trades, 80.0)
    tr.sell_now(tr.st["positions"][0], "15:45 exit")
    f = pd.read_csv(tmp_path / "fills.csv")
    assert list(f["side"]) == ["buy", "sell"] and list(f["reference"]) == ["mid", "mid"]
    assert f["cost_vs_ref_pct"].iloc[0] == pytest.approx(0.12, abs=0.01)      # ask is 0.02% over the mid, plus the 0.1% limit buffer
    assert (f["rules_version"] == f["rules_version"].iloc[0]).all() and len(tr.trades) == 1
