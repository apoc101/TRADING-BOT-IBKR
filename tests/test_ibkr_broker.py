"""IBKR adapter: safety rules and Alpaca-shaped orders, against a fake ib_async IB (no TWS needed)."""
from __future__ import annotations

from datetime import datetime, timezone
from types import SimpleNamespace as NS

import pytest

ib_async = pytest.importorskip("ib_async")

from tradebot.broker import ibkr as B  # noqa: E402


class FakeTrade:
    def __init__(self, contract, order):
        self.contract, self.order = contract, order
        self.orderStatus = NS(status="Submitted", filled=0.0, avgFillPrice=0.0)
        self.fills = []

    def isDone(self):
        return self.orderStatus.status in ("Filled", "Cancelled", "ApiCancelled", "Inactive")

    def fill(self, price):
        q = float(self.order.totalQuantity)
        self.orderStatus = NS(status="Filled", filled=q, avgFillPrice=price)
        self.fills = [NS(execution=NS(shares=q, price=price), time=datetime(2026, 12, 8, 15, 0, tzinfo=timezone.utc))]


class FakeIB:
    def __init__(self, accounts=("DU1234535",), positions=()):
        self.accounts, self._positions = list(accounts), list(positions)
        self.connected, self.placed, self.next_perm = False, [], 1000
        self.readonly = None

    def isConnected(self):
        return self.connected

    def connect(self, host, port, clientId, readonly, timeout):
        self.connected, self.readonly = True, readonly

    def disconnect(self):
        self.connected = False

    def managedAccounts(self):
        return self.accounts

    def accountSummary(self, acct):
        return [NS(tag="NetLiquidation", value="1000000", currency="GBP"), NS(tag="TotalCashValue", value="999000", currency="GBP")]

    def positions(self, acct):
        return self._positions

    def qualifyContracts(self, c):
        return [c]

    def placeOrder(self, c, o):
        for t in self.placed:
            if t.order is o:
                return t
        self.next_perm += 1
        o.permId, o.orderId, o.clientId = self.next_perm, self.next_perm - 900, 31
        t = FakeTrade(c, o)
        self.placed.append(t)
        return t

    def cancelOrder(self, o):
        for t in self.placed:
            if t.order is o:
                t.orderStatus.status = "Cancelled"

    def trades(self):
        return self.placed

    def reqCompletedOrders(self, apiOnly):
        return []

    def sleep(self, s):
        pass


def pos(sym, q):
    return NS(contract=NS(symbol=sym, secType="STK"), position=q, avgCost=10.0)


def make(**kw):
    ib = kw.pop("ib", None) or FakeIB()
    return B.IBKR(ib=ib, port=7497, client_id=31, allow_orders=kw.pop("allow_orders", True), max_order_usd=kw.pop("cap", 2000)), ib


def test_live_ports_refused():
    for p in (7496, 4001):
        with pytest.raises(B.IBKRRefused):
            B.IBKR(ib=FakeIB(), port=p)


def test_non_paper_account_disconnects():
    ib = FakeIB(accounts=("U9999999",))
    with pytest.raises(B.IBKRRefused):
        B.IBKR(ib=ib, port=7497)
    assert not ib.connected


def test_read_only_by_default(monkeypatch):
    monkeypatch.delenv("IBKR_ALLOW_ORDERS", raising=False)
    ib = FakeIB()
    b = B.IBKR(ib=ib, port=7497)
    assert ib.readonly is True
    with pytest.raises(B.IBKRRefused, match="read-only"):
        b.submit(symbol="F", qty=1, side="buy", type="limit", limit_price=10)
    assert ib.placed == []


def test_refusals():
    b, ib = make(cap=500, ib=FakeIB(positions=[pos("F", 5)]))
    with pytest.raises(B.IBKRRefused, match="excluded"):
        b.submit(symbol="TJX", qty=1, side="buy", type="limit", limit_price=100)
    with pytest.raises(B.IBKRRefused, match="no short sales"):
        b.submit(symbol="F", qty=6, side="sell", type="limit", limit_price=10)
    with pytest.raises(B.IBKRRefused, match="no short sales"):
        b.submit(symbol="AMD", qty=1, side="sell", type="stop", stop_price=100)
    with pytest.raises(B.IBKRRefused, match="cap"):
        b.submit(symbol="AMD", qty=10, side="buy", type="limit", limit_price=100)
    assert ib.placed == []
    b.submit(symbol="F", qty=5, side="sell", type="stop", stop_price=9)   # selling what is held is fine
    assert len(ib.placed) == 1


def test_order_shapes_match_alpaca():
    b, ib = make()
    o = b.submit(symbol="F", qty="10", side="buy", type="limit", limit_price="12.5", client_order_id="reclaim70-F-buy-1208")
    assert o["status"] == "new" and o["type"] == "limit" and o["filled_avg_price"] is None
    assert o["client_order_id"] == "reclaim70-F-buy-1208"
    t = ib.placed[0]
    assert t.order.tif == "DAY" and t.order.outsideRth is False and t.order.account == "DU1234535"
    t.fill(12.49)
    f = b.wait_final(o["id"], 1)
    assert f["status"] == "filled" and float(f["filled_qty"]) == 10 and float(f["filled_avg_price"]) == 12.49
    assert f["filled_at"].startswith("2026-12-08T15:00")
    b.cancel(o["id"])                                     # cancelling a filled order is a no-op, like Alpaca's 422
    assert b.order(o["id"])["status"] == "filled"


def test_stop_replace_keeps_id_and_cancel():
    b, ib = make(ib=FakeIB(positions=[pos("F", 10)]))
    s = b.submit(symbol="F", qty=10, side="sell", type="stop", stop_price=11.0, time_in_force="gtc")
    assert ib.placed[0].order.tif == "GTC"
    r = b.replace(s["id"], stop_price="11.5")
    assert r["id"] == s["id"] and r["stop_price"] == "11.5"
    b.cancel(s["id"])
    assert b.order(s["id"])["status"] == "canceled"


def test_partial_status_and_positions():
    assert B.alpaca_status("Submitted", 3, 10) == "partially_filled"
    assert B.alpaca_status("Inactive", 0, 10) == "rejected"
    b, _ = make(ib=FakeIB(positions=[pos("F", 7), pos("AMD", 0)]))
    assert b.positions() == [{"symbol": "F", "qty": "7", "side": "long", "avg_entry_price": 10.0}]


def test_hybrid_routes_orders_to_ibkr_and_data_to_alpaca():
    b, _ = make()
    data = NS(latest=lambda syms: ("alpaca", syms), submit=lambda **k: "alpaca submit")
    h = B.Hybrid(data, b)
    assert h.latest(["F"]) == ("alpaca", ["F"])
    assert h.submit(symbol="F", qty=1, side="buy", type="limit", limit_price=10)["broker"] == "ibkr"


def test_order_found_by_order_id_after_perm_id_arrives():
    b, ib = make()
    o = b.submit(symbol="F", qty=1, side="buy", type="limit", limit_price=5)
    t = ib.placed[0]
    by_order_id = str(t.order.orderId)
    assert b.order(by_order_id)["status"] == "new"           # the id a slow paper TWS hands back
    t.order.clientId = 99                                    # another client's order with the same orderId is not ours
    with pytest.raises(B.IBKRError):
        b.order(by_order_id)
    assert b.order(o["id"])["status"] == "new"               # permId still finds it
