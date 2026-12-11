"""Thin Alpaca REST client: market data (free plan) and the paper trading account.

Keys come from the environment variables APCA_API_KEY_ID and APCA_API_SECRET_KEY.
Free data plan: IEX quotes and bars in real time; consolidated (SIP) bars except the
latest 15 minutes.
"""
from __future__ import annotations

import os
import time

import pandas as pd
import requests

DATA = "https://data.alpaca.markets/v2"
TRADE = os.environ.get("APCA_TRADE_URL", "https://paper-api.alpaca.markets/v2")


class AlpacaError(RuntimeError):
    pass


class Alpaca:
    def __init__(self) -> None:
        self.s = requests.Session()
        self.s.headers.update({
            "APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"],
        })

    # --- plumbing -----------------------------------------------------------------
    def _req(self, method: str, url: str, **kw) -> dict | list | None:
        for attempt in range(5):
            try:
                r = self.s.request(method, url, timeout=30, **kw)
            except requests.RequestException:
                time.sleep(2 ** attempt)
                continue
            if r.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** attempt)
                continue
            if r.status_code == 204 or not r.content:
                return None
            if r.status_code >= 400:
                raise AlpacaError(f"{method} {url.split('/v2')[-1]} -> {r.status_code}: {r.text[:300]}")
            return r.json()
        raise AlpacaError(f"{method} {url} kept failing")

    # --- account and orders -------------------------------------------------------
    def clock(self) -> dict:
        return self._req("GET", f"{TRADE}/clock")

    def account(self) -> dict:
        return self._req("GET", f"{TRADE}/account")

    def positions(self) -> list[dict]:
        return self._req("GET", f"{TRADE}/positions")

    def assets(self, status: str = "active") -> list[dict]:
        return self._req("GET", f"{TRADE}/assets", params={"status": status, "asset_class": "us_equity"})

    def asset(self, symbol: str) -> dict:
        return self._req("GET", f"{TRADE}/assets/{symbol}")

    def calendar(self, start: str, end: str) -> list[dict]:
        return self._req("GET", f"{TRADE}/calendar", params={"start": start, "end": end})

    def order(self, order_id: str) -> dict:
        return self._req("GET", f"{TRADE}/orders/{order_id}")

    def submit(self, **o) -> dict:
        return self._req("POST", f"{TRADE}/orders", json=o)

    def replace(self, order_id: str, **changes) -> dict:
        return self._req("PATCH", f"{TRADE}/orders/{order_id}", json=changes)

    def cancel(self, order_id: str) -> None:
        try:
            self._req("DELETE", f"{TRADE}/orders/{order_id}")
        except AlpacaError as e:          # already filled or cancelled
            if "422" not in str(e) and "404" not in str(e):
                raise

    def wait_final(self, order_id: str, seconds: float) -> dict:
        """Poll an order until it is filled, cancelled or rejected, or the time runs out."""
        end = time.time() + seconds
        o = self.order(order_id)
        while o["status"] not in ("filled", "canceled", "rejected", "expired") and time.time() < end:
            time.sleep(1.5)
            o = self.order(order_id)
        return o

    # --- market data --------------------------------------------------------------
    def latest(self, symbols: list[str]) -> tuple[dict, dict]:
        """Latest IEX quotes and trades for the symbols."""
        quotes, trades = {}, {}
        for i in range(0, len(symbols), 200):
            part = ",".join(symbols[i:i + 200])
            quotes.update(self._req("GET", f"{DATA}/stocks/quotes/latest", params={"symbols": part, "feed": "iex"})["quotes"])
            trades.update(self._req("GET", f"{DATA}/stocks/trades/latest", params={"symbols": part, "feed": "iex"})["trades"])
        return quotes, trades

    def bars_page(self, params: dict) -> dict:
        """One page of the bars endpoint, for callers that page and chunk themselves."""
        return self._req("GET", f"{DATA}/stocks/bars", params=params) or {}

    def bars(self, symbols: list[str], timeframe: str, start: pd.Timestamp, end: pd.Timestamp | None = None,
             feed: str = "sip", adjustment: str = "raw") -> pd.DataFrame:
        """Bars as rows: symbol, t (UTC), o, h, l, c, v, vw."""
        rows = []
        for i in range(0, len(symbols), 100):
            params = {"symbols": ",".join(symbols[i:i + 100]), "timeframe": timeframe, "start": start.isoformat(),
                      "limit": 10000, "feed": feed, "adjustment": adjustment, "sort": "asc"}
            if end is not None:
                params["end"] = end.isoformat()
            while True:
                js = self._req("GET", f"{DATA}/stocks/bars", params=params)
                for sym, bs in (js.get("bars") or {}).items():
                    for b in bs:
                        rows.append((sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw")))
                if not js.get("next_page_token"):
                    break
                params["page_token"] = js["next_page_token"]
        df = pd.DataFrame(rows, columns=["symbol", "t", "o", "h", "l", "c", "v", "vw"])
        df["t"] = pd.to_datetime(df["t"], utc=True)
        return df


class ShadowAlpaca(Alpaca):
    """Reads like Alpaca, but never sends an order, a change or a cancel: for the server's shadow runs
    (docs/server-jobs.md), which run the real pass on a throwaway copy of the log beside the real one.

    Every request that is not a GET is answered here, with an order that ended unfilled ("canceled", nothing
    filled), so the pass carries on as if the broker had refused. Looking up one of those orders is answered here too.
    """
    def __init__(self) -> None:
        super().__init__()
        self.blocked: list[dict] = []

    def _fake(self, **o) -> dict:
        oid = f"shadow-{len(self.blocked) + 1}"
        f = dict(id=oid, status="canceled", filled_qty="0", filled_avg_price=None, filled_at=None,
                 symbol=o.get("symbol"), side=o.get("side"), type=o.get("type"), qty=o.get("qty"),
                 limit_price=o.get("limit_price"), stop_price=o.get("stop_price"), client_order_id=o.get("client_order_id"))
        self.blocked.append(f)
        return f

    def _req(self, method: str, url: str, **kw) -> dict | list | None:
        if method.upper() != "GET":
            body = kw.get("json") or {}
            return None if method.upper() == "DELETE" else self._fake(**body)
        if "/orders/shadow-" in url:
            oid = url.rsplit("/", 1)[-1]
            return next((dict(o) for o in self.blocked if o["id"] == oid), self._fake())
        return super()._req(method, url, **kw)
