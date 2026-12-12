"""IBKR order adapter (paper only) with the same order methods and order shapes as the Alpaca client.

The bots call ``submit / order / cancel / replace / wait_final / positions / account`` on their broker object
and read Alpaca-shaped order dicts (``id, status, filled_qty, filled_avg_price, filled_at, type``). This class
answers those calls from TWS or IB Gateway, so the bots don't change. Market data (quotes, bars, assets,
calendar, clock) still comes from Alpaca: see :class:`Hybrid`, which routes orders to IBKR and the rest to
Alpaca.

Safety rules, enforced here and not configurable from the bots:

* Paper only. Live ports (7496 TWS, 4001 Gateway) are refused, and every account TWS reports must be a paper
  account (ids start with ``DU``) or the adapter disconnects and raises.
* Read-only unless ``IBKR_ALLOW_ORDERS=1`` is set. Read-only also matches TWS's own "Read-Only API" box.
* Never TJX. No short sales: the IBKR account is a Cash account, so a sell larger than the shares held is
  refused here (the squeeze shorts stay on Alpaca paper).
* An order worth more than ``IBKR_MAX_ORDER_USD`` (default 2,000 USD) is refused, as a fat-finger guard.
* No invented fills: prices and fill times are IBKR's own.

Connection settings come from the environment: ``IBKR_HOST`` (127.0.0.1), ``IBKR_PORT`` (7497 TWS paper; 4002
Gateway paper), ``IBKR_CLIENT_ID`` (31). Client id 11 is the research borrow download and 21 the connection test.
"""
from __future__ import annotations

import os
import time
from datetime import datetime, timezone

LIVE_PORTS = {7496, 4001}
EXCLUDED = {"TJX"}
FINAL = ("filled", "canceled", "rejected", "expired")

# IBKR order status -> Alpaca order status
_STATUS = {
    "PendingSubmit": "pending_new", "ApiPending": "pending_new", "PreSubmitted": "accepted",
    "Submitted": "new", "PendingCancel": "pending_cancel", "ApiCancelled": "canceled",
    "Cancelled": "canceled", "Filled": "filled", "Inactive": "rejected",
}
# IBKR order type -> Alpaca order type (fills.csv groups costs by this)
_TYPE = {"LMT": "limit", "MKT": "market", "STP": "stop", "STP LMT": "stop_limit"}


class IBKRError(RuntimeError):
    pass


class IBKRRefused(IBKRError):
    """An order or connection the safety rules don't allow. Never retried."""


def _env_int(name: str, default: int) -> int:
    v = os.environ.get(name)
    return int(v) if v not in (None, "") else default


def alpaca_status(ib_status: str, filled: float, qty: float) -> str:
    s = _STATUS.get(ib_status, "new")
    if s not in FINAL and 0 < filled < qty:
        return "partially_filled"
    return s


class IBKR:
    """Order side of the bots, on an IBKR paper account."""

    def __init__(self, ib=None, host: str | None = None, port: int | None = None, client_id: int | None = None,
                 allow_orders: bool | None = None, max_order_usd: float | None = None, connect: bool = True):
        self.host = host or os.environ.get("IBKR_HOST", "127.0.0.1")
        self.port = port or _env_int("IBKR_PORT", 7497)
        self.client_id = client_id or _env_int("IBKR_CLIENT_ID", 31)
        self.allow_orders = (os.environ.get("IBKR_ALLOW_ORDERS") == "1") if allow_orders is None else allow_orders
        self.max_order_usd = max_order_usd if max_order_usd is not None else float(os.environ.get("IBKR_MAX_ORDER_USD", 2000))
        if self.port in LIVE_PORTS:
            raise IBKRRefused(f"port {self.port} is a LIVE port; this adapter is paper only")
        if ib is None:
            from ib_async import IB  # optional dependency: pip install .[ibkr]
            ib = IB()
        self.ib = ib
        self.account_id: str | None = None
        if connect:
            self.connect()

    # --- connection ---------------------------------------------------------------
    def connect(self) -> None:
        if not self.ib.isConnected():
            self.ib.connect(self.host, self.port, clientId=self.client_id, readonly=not self.allow_orders, timeout=20)
        accts = list(self.ib.managedAccounts() or [])
        if not accts or any(not a.startswith("DU") for a in accts):
            self.ib.disconnect()
            raise IBKRRefused("TWS is logged into a non-paper account; disconnected. Log in with Paper Trading.")
        self.account_id = accts[0]

    def close(self) -> None:
        if self.ib.isConnected():
            self.ib.disconnect()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    # --- account ------------------------------------------------------------------
    def account(self) -> dict:
        vals = {}
        for v in self.ib.accountSummary(self.account_id):
            if v.tag in ("NetLiquidation", "TotalCashValue", "SettledCash", "AvailableFunds", "BuyingPower", "AccountType"):
                vals[v.tag] = (v.value, v.currency)
        num = lambda k: float(vals[k][0]) if k in vals and vals[k][0] not in ("", None) else None  # noqa: E731
        return {"account_number": self.account_id, "currency": (vals.get("NetLiquidation") or (None, None))[1],
                "equity": num("NetLiquidation"), "cash": num("TotalCashValue"), "settled_cash": num("SettledCash"),
                "buying_power": num("BuyingPower"), "available_funds": num("AvailableFunds"),
                "account_type": (vals.get("AccountType") or (None,))[0], "broker": "ibkr", "paper": True}

    def positions(self) -> list[dict]:
        """Alpaca-shaped positions: symbol, qty (signed, as text), side, avg_entry_price."""
        out = []
        for p in self.ib.positions(self.account_id):
            c = p.contract
            if getattr(c, "secType", "STK") != "STK" or not p.position:
                continue
            q = float(p.position)
            out.append({"symbol": c.symbol, "qty": str(int(q) if q.is_integer() else q), "side": "long" if q > 0 else "short",
                        "avg_entry_price": float(p.avgCost)})
        return out

    def held(self, symbol: str) -> float:
        return sum(float(p["qty"]) for p in self.positions() if p["symbol"] == symbol)

    # --- orders -------------------------------------------------------------------
    def _contract(self, symbol: str):
        from ib_async import Stock
        c = Stock(symbol, "SMART", "USD")
        if not self.ib.qualifyContracts(c):
            raise IBKRError(f"IBKR doesn't know {symbol}")
        return c

    def _build(self, type: str, side: str, qty: float, limit_price=None, stop_price=None, time_in_force="day"):
        from ib_async import LimitOrder, MarketOrder, StopOrder
        action = side.upper()
        if type == "limit":
            o = LimitOrder(action, qty, float(limit_price))
        elif type == "market":
            o = MarketOrder(action, qty)
        elif type == "stop":
            o = StopOrder(action, qty, float(stop_price))
        else:
            raise IBKRRefused(f"order type {type!r} not supported")
        o.tif = {"day": "DAY", "gtc": "GTC"}.get(time_in_force, "DAY")
        o.outsideRth = False
        return o

    def check(self, symbol: str, qty: float, side: str, price: float | None) -> None:
        """Raise IBKRRefused if the safety rules don't allow this order."""
        if not self.allow_orders:
            raise IBKRRefused("orders are off (read-only); set IBKR_ALLOW_ORDERS=1 for paper orders")
        if symbol.upper() in EXCLUDED:
            raise IBKRRefused(f"{symbol} is excluded")
        if qty <= 0:
            raise IBKRRefused("quantity must be positive")
        if side not in ("buy", "sell"):
            raise IBKRRefused(f"side {side!r}")
        if side == "sell" and qty > self.held(symbol) + 1e-9:
            end = time.time() + 5                   # a buy that just filled can take a moment to show as a position
            while qty > self.held(symbol) + 1e-9 and time.time() < end:
                self.ib.sleep(0.5)
        if side == "sell" and qty > self.held(symbol) + 1e-9:
            raise IBKRRefused(f"sell {qty:g} {symbol} but hold {self.held(symbol):g}: no short sales in a Cash account")
        if price is not None and qty * price > self.max_order_usd:
            raise IBKRRefused(f"order worth ${qty * price:,.0f} is over the ${self.max_order_usd:,.0f} cap")

    def submit(self, symbol: str, qty, side: str, type: str, time_in_force: str = "day", limit_price=None,
               stop_price=None, client_order_id: str | None = None, **_ignored) -> dict:
        qty = float(qty)
        ref_price = float(limit_price or stop_price) if (limit_price or stop_price) else self._last_price(symbol)
        self.check(symbol, qty, side, ref_price)
        c = self._contract(symbol)
        o = self._build(type, side, qty, limit_price, stop_price, time_in_force)
        o.account = self.account_id
        if client_order_id:
            o.orderRef = client_order_id[:40]
        t = self.ib.placeOrder(c, o)
        end = time.time() + 10                      # permId is the id that survives reconnects
        while not t.order.permId and time.time() < end and not t.isDone():
            self.ib.sleep(0.2)
        return self._shape(t)

    def _last_price(self, symbol: str) -> float | None:
        """Rough price for the order-value cap on market orders (delayed data is fine)."""
        try:
            self.ib.reqMarketDataType(3)
            tk = self.ib.reqMktData(self._contract(symbol), "", snapshot=True)
            self.ib.sleep(2)
            px = tk.marketPrice()
            return float(px) if px == px and px > 0 else None
        except Exception:  # noqa: BLE001
            return None

    def _find(self, order_id: str):
        oid = int(order_id)
        # The id is the permId when TWS assigned one in time, else this client's orderId (paper TWS can be slow to
        # hand out permIds). permIds are ~1e9 and orderIds start near 1, so the two can't be confused.
        for t in self.ib.trades():
            if oid in (t.order.permId, t.order.orderId) and (t.order.clientId in (0, self.client_id) or t.order.permId == oid):
                return t
        for t in self.ib.reqCompletedOrders(apiOnly=True):
            if oid in (t.order.permId, t.order.orderId) and (t.order.clientId in (0, self.client_id) or t.order.permId == oid):
                return t
        return None

    def order(self, order_id: str) -> dict:
        t = self._find(order_id)
        if t is None:
            raise IBKRError(f"order {order_id} not found")
        return self._shape(t)

    def cancel(self, order_id: str) -> None:
        t = self._find(order_id)
        if t is None or t.isDone():                 # already filled or cancelled, like Alpaca's 422/404
            return
        self.ib.cancelOrder(t.order)
        end = time.time() + 5
        while not t.isDone() and time.time() < end:
            self.ib.sleep(0.2)

    def replace(self, order_id: str, **changes) -> dict:
        """Change a working order in place (IBKR keeps the id). Used to move a stop up."""
        if not self.allow_orders:
            raise IBKRRefused("orders are off (read-only)")
        t = self._find(order_id)
        if t is None or t.isDone():
            raise IBKRError(f"order {order_id} is not working")
        if "stop_price" in changes:
            t.order.auxPrice = float(changes["stop_price"])
        if "limit_price" in changes:
            t.order.lmtPrice = float(changes["limit_price"])
        if "qty" in changes:
            t.order.totalQuantity = float(changes["qty"])
        t = self.ib.placeOrder(t.contract, t.order)
        self.ib.sleep(0.5)
        return self._shape(t)

    def wait_final(self, order_id: str, seconds: float) -> dict:
        end = time.time() + seconds
        o = self.order(order_id)
        while o["status"] not in FINAL and time.time() < end:
            self.ib.sleep(0.5)
            o = self.order(order_id)
        return o

    def _shape(self, t) -> dict:
        """An ib_async Trade as an Alpaca order dict."""
        o, s = t.order, t.orderStatus
        fills = list(getattr(t, "fills", []) or [])
        filled = float(s.filled or 0) or sum(float(f.execution.shares) for f in fills)
        avg = float(s.avgFillPrice or 0)
        if not avg and fills and filled:
            avg = sum(float(f.execution.shares) * float(f.execution.price) for f in fills) / filled
        at = max((f.time for f in fills if getattr(f, "time", None)), default=None)
        qty = float(o.totalQuantity)
        status = alpaca_status(s.status, filled, qty)
        return {"id": str(o.permId or o.orderId), "client_order_id": o.orderRef or None, "symbol": t.contract.symbol,
                "side": o.action.lower(), "type": _TYPE.get(o.orderType, o.orderType.lower()), "qty": str(qty),
                "filled_qty": str(filled), "filled_avg_price": (str(avg) if filled else None),
                "filled_at": (at.astimezone(timezone.utc).isoformat() if at else
                              (datetime.now(timezone.utc).isoformat() if status == "filled" else None)),
                "limit_price": (str(o.lmtPrice) if o.orderType == "LMT" else None),
                "stop_price": (str(o.auxPrice) if o.orderType in ("STP", "STP LMT") else None),
                "status": status, "ib_status": s.status, "broker": "ibkr"}


class Hybrid:
    """Orders and positions from IBKR, everything else (quotes, bars, assets, calendar, clock) from Alpaca."""

    ORDER_METHODS = {"submit", "order", "cancel", "replace", "wait_final", "positions", "account"}

    def __init__(self, data, orders: IBKR):
        self.data, self.orders = data, orders

    def __getattr__(self, name):
        if name in Hybrid.ORDER_METHODS:
            return getattr(self.orders, name)
        return getattr(self.data, name)
