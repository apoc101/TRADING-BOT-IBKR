"""The IBKR paper live view (tradebot.broker.watch): snapshot shape, what counts as a change, safety."""
import json
from datetime import datetime, timezone
from types import SimpleNamespace as NS

import pytest

from tradebot.broker import watch
from tradebot.broker.ibkr import IBKRRefused

NOW = datetime(2026, 12, 9, 15, 5, tzinfo=timezone.utc)          # 10:05 New York


class FakeIB:
    def __init__(self, accounts=("DU1234535",)):
        self.accounts, self.connected, self.calls = list(accounts), False, []
        self.pos = [NS(contract=NS(symbol="F", currency="USD"), position=10.0, averageCost=11.8, marketPrice=11.9,
                       marketValue=119.0, unrealizedPNL=1.0),
                    NS(contract=NS(symbol="X", currency="USD"), position=0.0, averageCost=0, marketPrice=0, marketValue=0, unrealizedPNL=0)]
        self.trades = [NS(contract=NS(symbol="F"), order=NS(permId=99, orderId=8, clientId=31, action="SELL", totalQuantity=10.0,
                                                             orderType="STP", lmtPrice=1.7976931348623157e308, auxPrice=11.2, tif="DAY", orderRef="stop"),
                          orderStatus=NS(status="PreSubmitted", filled=0.0))]
        self.fl = [NS(contract=NS(symbol="F"), execution=NS(time=NOW, side="BOT", shares=10.0, price=11.8, clientId=31, permId=98,
                                                            orderId=7, execId="e1"), commissionReport=NS(commissionAndFees=0.35))]

    def connect(self, host, port, clientId, readonly, timeout):
        assert readonly is True
        self.connected = True
        self.calls.append(("connect", port, clientId))

    def disconnect(self): self.connected = False
    def isConnected(self): return self.connected
    def managedAccounts(self): return self.accounts
    def reqAllOpenOrders(self): self.calls.append("allorders")
    def reqExecutions(self): self.calls.append("executions")
    def accountValues(self, account):
        return [NS(tag="NetLiquidation", value="999999.81", currency="GBP"), NS(tag="TotalCashValue", value="999880", currency="GBP"),
                NS(tag="UnrealizedPnL", value="1.0", currency="BASE"), NS(tag="RealizedPnL", value="-0.01", currency="BASE"),
                NS(tag="BuyingPower", value="999880", currency="GBP")]
    def portfolio(self, account): return self.pos
    def openTrades(self): return self.trades
    def fills(self): return self.fl


@pytest.fixture
def state(tmp_path):
    st = tmp_path / "paper-log" / "ibkr"
    d = st / "days" / "2026-12-09"
    d.mkdir(parents=True)
    (st / "state.json").write_text(json.dumps({"positions": [{"sleeve": "reclaim70", "symbol": "F", "qty": 10, "entry": 11.8, "stop_price": 11.2}]}))
    evs = [{"time": "10:01:05", "kind": "signal", "symbol": "F", "why": None, "rules_version": "abc"},
           {"time": "10:01:09", "kind": "entry", "sleeve": "reclaim70", "symbol": "F", "qty": 10},
           {"time": "10:01:20", "kind": "scan_row", "symbol": "AAPL"},
           {"time": "10:01:30", "kind": "pass", "bar": 1, "open": 1, "rules_version": "abc"}]
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in evs) + "\nnot json\n")
    (tmp_path / "last_pass.txt").write_text("2026-12-09T15:01:31Z\n")
    return st


def test_connect_is_read_only_and_paper_only():
    ib = FakeIB()
    assert watch.connect(ib, "127.0.0.1", 4002, 51) == "DU1234535"
    assert ("connect", 4002, 51) in ib.calls and "allorders" in ib.calls and "executions" in ib.calls
    with pytest.raises(IBKRRefused):
        watch.connect(FakeIB(), "127.0.0.1", 4001, 51)               # live Gateway port
    live = FakeIB(accounts=("U1234567",))
    with pytest.raises(IBKRRefused):
        watch.connect(live, "127.0.0.1", 4002, 51)
    assert not live.connected


def test_snapshot_shape(state):
    ib = FakeIB()
    ib.connected = True
    s = watch.snapshot(ib, "DU1234535", state, NOW)
    assert s["account"]["net_liquidation"] == 999999.81 and s["account"]["currency"] == "GBP"
    assert s["account"]["realized_pnl"] == -0.01
    assert [p["symbol"] for p in s["positions"]] == ["F"]                         # flat X left out
    o = s["orders"][0]
    assert o["status"] == "accepted" and o["limit"] is None and o["stop"] == 11.2 and o["side"] == "sell"
    assert s["fills"][0]["side"] == "buy" and s["fills"][0]["commission"] == 0.35
    b = s["bot"]
    assert b["events_total"] == 3 and b["events"][0]["kind"] == "pass"               # newest first, scan rows dropped
    assert "rules_version" not in b["events"][0]
    assert b["positions"][0]["stop_price"] == 11.2 and b["last_pass"]["bar"] == 1
    assert b["last_pass_at"] == "2026-12-09T15:01:31Z"
    assert s["us_hours"] is True
    json.dumps(s)                                                                    # pushable


def test_price_moves_alone_are_not_a_change(state):
    ib = FakeIB()
    ib.connected = True
    k1 = watch.material(watch.snapshot(ib, "DU1", state, NOW))
    ib.pos[0].marketPrice, ib.pos[0].unrealizedPNL = 12.5, 7.0
    assert watch.material(watch.snapshot(ib, "DU1", state, NOW)) == k1
    ib.trades[0].orderStatus.status = "Filled"
    ib.trades[0].orderStatus.filled = 10.0
    assert watch.material(watch.snapshot(ib, "DU1", state, NOW)) != k1


def test_new_decision_is_a_change(state):
    ib = FakeIB()
    ib.connected = True
    k1 = watch.material(watch.snapshot(ib, "DU1", state, NOW))
    f = state / "days" / "2026-12-09" / "events.jsonl"
    f.write_text(f.read_text() + json.dumps({"time": "10:16:30", "kind": "pass", "bar": 2, "open": 1}) + "\n")
    assert watch.material(watch.snapshot(ib, "DU1", state, NOW)) != k1


def test_us_hours():
    assert watch.us_hours(datetime(2026, 12, 9, 14, 0, tzinfo=timezone.utc))        # 09:00 NY
    assert not watch.us_hours(datetime(2026, 12, 9, 22, 0, tzinfo=timezone.utc))    # 17:00 NY
    assert not watch.us_hours(datetime(2026, 12, 12, 15, 0, tzinfo=timezone.utc))   # Saturday


def test_main_needs_url_and_token(monkeypatch):
    pytest.importorskip("ib_async")
    monkeypatch.delenv("IBKR_PUSH_TOKEN", raising=False)
    monkeypatch.setenv("DASHBOARD_URL", "https://example.workers.dev")
    assert watch.main() == 2


def test_recorder_part_rides_along(state, tmp_path):
    import json as _j
    root = tmp_path / "orderflow"
    root.mkdir()
    assert watch.recorder_part(root, NOW) is None
    st = {"time": NOW.isoformat(), "state": "recording", "connected": True, "streaming": 85, "hot": ["MYND"],
          "last_tick_age_s": 1, "competing_session": False, "rows": {"l1": 10}, "errors": ["a", "b", "c", "d"],
          "no_data": ["X"]}
    (root / "status.json").write_text(_j.dumps(st))
    r = watch.recorder_part(root, NOW)
    assert r["streaming"] == 85 and r["errors"] == ["b", "c", "d"] and r["no_data"] == 1 and r["status_age_s"] == 0
    ib = FakeIB() if "FakeIB" in globals() else None
    if ib is not None:
        k1 = watch.material(watch.snapshot(ib, "DU1", state, NOW, root))
        st["competing_session"] = True
        (root / "status.json").write_text(_j.dumps(st))
        assert watch.material(watch.snapshot(ib, "DU1", state, NOW, root)) != k1


def test_server_part_for_the_server_page(tmp_path):
    import json
    from datetime import datetime, timezone
    from tradebot.broker import watch as W
    root = tmp_path / "orderflow"
    (root / "pool" / "gaps").mkdir(parents=True)
    (tmp_path / "deploy_state").mkdir()
    (root / "status.json").write_text(json.dumps({"watching": {"ABC": ["news x"]}, "hot_slots": {"ABC": "catalyst"},
                                                  "line_cap": 68, "errors": ["secret"], "quiet": {"missing": 0}}))
    (tmp_path / "deploy_state" / "history.log").write_text("\n".join(f"2026-12-11T10:{i:02d}:00Z deployed x{i}" for i in range(30)))
    (root / "pool" / "gaps" / "2026-12-10.json").write_text(json.dumps(
        {"date": "2026-12-10", "rth_coverage_pct": 59.2, "gap_minutes": 500, "names_usual_rth": 80,
         "gaps": [{"from": "04:00", "to": "09:30", "minutes": 330, "kind": "no_data"},
                  {"from": "09:30", "to": "12:06", "minutes": 156, "kind": "no_data"}]}))
    s = W.server_part(root, datetime.now(timezone.utc))
    assert s["recorder"]["watching"] == {"ABC": ["news x"]} and s["recorder"]["line_cap"] == 68 and "errors" not in s["recorder"]
    assert len(s["deploys"]) == 15 and s["deploys"][-1].endswith("x29")
    assert s["gap_days"][0]["rth_coverage_pct"] == 59.2 and [g["from"] for g in s["gap_days"][0]["gaps"]] == ["09:30"]
    assert len(json.dumps(s)) < 20000


def test_history_payload_for_the_server_page(tmp_path):
    import json
    from tradebot.broker import watch as W
    root, log = tmp_path / "orderflow", tmp_path / "paper-log"
    files = W.history_files(root, log)
    assert W.history_payload(files) == {"history": None, "findings": None} and not any(m for _f, m in W.history_stamp(files))
    (root / "pool").mkdir(parents=True)
    (root / "pool" / "tracked_history.json").write_text(json.dumps({"days": [{"date": "2026-12-11", "rows": []}]}))
    s1 = W.history_stamp(files)
    assert any(m for _f, m in s1)
    (log / "autolab").mkdir(parents=True)
    (log / "autolab" / "tape_learnings.json").write_text(json.dumps({"findings": [{"id": "T001"}]}))
    p = W.history_payload(files)
    assert p["history"]["days"][0]["date"] == "2026-12-11" and p["findings"]["findings"][0]["id"] == "T001"
    assert W.history_stamp(files) != s1


def test_chart_days_are_pushed_once(tmp_path):
    import json
    from tradebot.broker import watch as W
    root = tmp_path / "orderflow"
    assert W.tape_pending(root, {}) == [] and W.tape_sent(root) == {}
    (root / "dash" / "tape").mkdir(parents=True)
    for d in ("2026-12-10", "2026-12-11"):
        (root / "dash" / "tape" / f"{d}.json").write_text(json.dumps({"date": d, "syms": {}}))
    got, sent = [], {}
    assert W.push_tapes("u", "t", root, sent, send=lambda u, t, f: got.append(f.name)) == 2
    assert got == ["2026-12-10.json", "2026-12-11.json"] and W.tape_sent(root) == sent
    assert W.push_tapes("u", "t", root, W.tape_sent(root), send=lambda u, t, f: got.append(f.name)) == 0
    import os
    f = root / "dash" / "tape" / "2026-12-11.json"
    os.utime(f, ns=(1, f.stat().st_mtime_ns + 10**9))
    assert [x.name for x in W.tape_pending(root, sent)] == ["2026-12-11.json"]
