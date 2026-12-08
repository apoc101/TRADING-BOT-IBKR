"""Check the IBKR paper connection, step by step. Run on the machine where TWS or IB Gateway is logged in.

    python -m tradebot.broker.check                 # read-only: account, positions, open orders
    python -m tradebot.broker.check --order-test    # places 1 share far below the market, then cancels it
    python -m tradebot.broker.check --fill-test     # buys 1 share at market and sells it straight back (US hours only)

The order tests need Read-Only API unticked in TWS (paper login) and set IBKR_ALLOW_ORDERS=1 themselves.
Live accounts and live ports are refused by the adapter.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from .ibkr import IBKR, IBKRRefused

NY = ZoneInfo("America/New_York")


def masked(acct: str | None) -> str:
    return f"{acct[:2]}{'*' * max(0, len(acct) - 4)}{acct[-2:]}" if acct else "?"


def us_hours(now: datetime | None = None) -> bool:
    t = (now or datetime.now(NY)).astimezone(NY)
    return t.weekday() < 5 and (9, 35) <= (t.hour, t.minute) <= (15, 50)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--order-test", action="store_true")
    ap.add_argument("--fill-test", action="store_true")
    ap.add_argument("--symbol", default="F", help="a cheap, liquid stock for the tests")
    a = ap.parse_args(argv)
    orders = a.order_test or a.fill_test
    if orders:
        os.environ["IBKR_ALLOW_ORDERS"] = "1"
    try:
        b = IBKR(allow_orders=orders, max_order_usd=200)
    except IBKRRefused as e:
        print("REFUSED:", e)
        return 2
    with b:
        print("connected", f"{b.host}:{b.port}", "client", b.client_id, "account", masked(b.account_id), "(paper)")
        acct = b.account()
        acct["account_number"] = masked(acct["account_number"])
        print("account:", json.dumps(acct))
        print("positions:", json.dumps(b.positions()))
        print("open orders:", [(t.contract.symbol, t.order.action, t.order.totalQuantity, t.orderStatus.status) for t in b.ib.openTrades()])
        if a.order_test:
            px = b._last_price(a.symbol)
            if not px:
                print("no price for", a.symbol)
                return 1
            lim = round(px * 0.5, 2)
            o = b.submit(symbol=a.symbol, qty=1, side="buy", type="limit", limit_price=lim, time_in_force="day",
                         client_order_id="check-order-test")
            print(f"placed: buy 1 {a.symbol} limit {lim} (market ~{px:.2f}) ->", o["status"], "id", o["id"])
            b.ib.sleep(2)
            b.cancel(o["id"])
            o = b.order(o["id"])
            print("after cancel:", o["status"], "filled", o["filled_qty"])
            if o["status"] != "canceled":
                print("WARNING: order not cancelled; cancel it in TWS")
                return 1
        if a.fill_test:
            if not us_hours():
                print("fill test only runs in US market hours (09:35-15:50 New York)")
                return 1
            o = b.wait_final(b.submit(symbol=a.symbol, qty=1, side="buy", type="market", client_order_id="check-fill-buy")["id"], 30)
            print("buy:", o["status"], o["filled_qty"], "@", o["filled_avg_price"], o["filled_at"])
            if o["status"] == "filled":
                b.ib.sleep(1)
                s = b.wait_final(b.submit(symbol=a.symbol, qty=1, side="sell", type="market", client_order_id="check-fill-sell")["id"], 30)
                print("sell:", s["status"], s["filled_qty"], "@", s["filled_avg_price"], s["filled_at"])
                if s["status"] != "filled":
                    print("WARNING: sell not filled; close the 1 share in TWS")
                    return 1
            else:
                print("buy not filled; cancelling")
                b.cancel(o["id"])
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
