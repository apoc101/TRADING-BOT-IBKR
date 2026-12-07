"""A small read-only client for the news crawler's bot feed.

The contract is worker/BOT_API.md in apoc101/Stock-Crawler (read it there: it changes as the crawler
grows, and fields are only ever added). This client keeps to what that file promises and nothing else.

The token comes from the environment variable CRAWLER_BOT_TOKEN and is never written anywhere.
"""
from __future__ import annotations

import os

import requests

BASE = "https://stock-crawler.apocf1modding.workers.dev"

# The fields BOT_API.md promises, per endpoint. Used by the shape check, so a difference between the
# document and the live feed is reported instead of quietly breaking something later.
EXPECTED = {
    "health": ["ok", "reasons", "collectors", "supporting", "earnings_dates_ok"],
    "signals": ["signals", "next_after", "more"],
    "signal": ["id", "ticker", "type", "label", "title", "url", "source", "trust", "first_seen_at", "age_minutes",
               "context_7d", "shares_outstanding", "float_bucket", "warnings", "data", "market_cap", "large_cap",
               "last_close", "avg_volume", "next_earnings", "weight", "confirmed"],
    "watchlist": ["date", "count", "items"],
    "watch_item": ["ticker", "score", "shares", "bucket", "catalysts", "move", "flags"],
    "market": ["regime", "indexes", "movers_today"],
    "themes": ["hot", "themes"],
    "outcomes": ["by_label", "daily_by_label"],
    "earnings": ["complete", "items"],
    "ticker": ["tradability", "spike_history", "warnings_30d"],
    "borrow": ["as_of", "age_minutes", "items"],
    "borrow_item": ["symbol", "listed", "fee_pct_year", "available_shares"],
    "borrow_changes": ["since", "items"],
    "corporate_actions": ["items"],
}


class CrawlerError(RuntimeError):
    pass


def missing(kind: str, body) -> list[str]:
    """Promised fields that are absent from a response, as 'kind.field'."""
    if not isinstance(body, dict):
        return [f"{kind}: not a JSON object"]
    return [f"{kind}.{k}" for k in EXPECTED[kind] if k not in body]


class Crawler:
    def __init__(self, token: str | None = None, base: str | None = None, timeout: float = 15, session=None):
        self.token = token if token is not None else os.environ.get("CRAWLER_BOT_TOKEN", "")
        self.base = (base or os.environ.get("CRAWLER_BASE_URL") or BASE).rstrip("/")
        self.timeout = timeout
        self.http = session or requests.Session()

    @property
    def configured(self) -> bool:
        return bool(self.token)

    def get(self, path: str, **params) -> dict:
        try:
            r = self.http.get(self.base + path, params={k: v for k, v in params.items() if v is not None},
                              headers={"Authorization": f"Bearer {self.token}"}, timeout=self.timeout)
        except requests.RequestException as e:
            raise CrawlerError(f"{path}: {type(e).__name__}") from e      # no URL or header in the message
        if r.status_code != 200:
            raise CrawlerError(f"{path}: HTTP {r.status_code}")
        try:
            return r.json()
        except ValueError as e:
            raise CrawlerError(f"{path}: answer was not JSON") from e

    def health(self) -> dict:
        """The heartbeat. Never raises: a failed or odd answer counts as not ok, as BOT_API.md says."""
        try:
            h = self.get("/api/bot/health")
        except CrawlerError as e:
            return {"ok": False, "reasons": [f"health call failed ({e})"], "collectors": []}
        if not isinstance(h, dict) or not isinstance(h.get("ok"), bool):
            return {"ok": False, "reasons": ["health answer had no ok field"], "collectors": []}
        return h

    def signals(self, after: int | None, max_pages: int = 10, limit: int = 200, since: str | None = None,
                stop_at: int | None = None) -> tuple[list[dict], int | None, bool]:
        """New signals since `after`, oldest first. Returns (signals, next_after, more_left).

        With after=None the crawler starts one hour back, or at `since` (an ISO time, up to 30 days back).
        `stop_at` ends the walk at that id (signals from it on are left out): used to fill in history
        behind signals already stored. A failure part-way keeps the pages already read and their
        next_after, so nothing is lost or sent twice.
        """
        out: list[dict] = []
        more = True
        for _ in range(max_pages):
            try:
                page = self.get("/api/bot/signals", after=after, limit=limit, since=since if after is None else None)
            except CrawlerError:
                if out:
                    return out, after, True
                raise
            if missing("signals", page):
                raise CrawlerError("/api/bot/signals: " + ", ".join(missing("signals", page)))
            got = [s for s in page["signals"] if isinstance(s, dict)]
            after, more = page["next_after"], bool(page["more"])
            if stop_at is not None:
                out += [s for s in got if s.get("id", 0) < stop_at]
                if (after or 0) >= stop_at - 1:
                    return out, after, False
            else:
                out += got
            if not more:
                break
        return out, after, more

    def watchlist(self, date: str | None = None) -> dict:
        return self.get("/api/bot/watchlist", date=date)

    def market(self) -> dict:
        return self.get("/api/bot/market")

    def themes(self, date: str | None = None) -> dict:
        return self.get("/api/bot/themes", date=date)

    def outcomes(self, days: int = 30) -> dict:
        return self.get("/api/bot/outcomes", days=days)

    def earnings(self, symbols: list[str], days: int = 14, chunk: int = 300) -> dict:
        """Upcoming earnings dates for these stocks. `complete` is false if any part says so."""
        out = dict(complete=True, items=[], days=days)
        for i in range(0, len(symbols), chunk):
            page = self.get("/api/bot/earnings", days=days, symbols=",".join(symbols[i:i + chunk]))
            if missing("earnings", page):
                raise CrawlerError("/api/bot/earnings: " + ", ".join(missing("earnings", page)))
            out["complete"] = out["complete"] and bool(page["complete"])
            out["items"] += [x for x in page["items"] if isinstance(x, dict)]
            out["calendar_last_ok_at"] = page.get("calendar_last_ok_at")
        return out

    def ticker(self, symbol: str) -> dict:
        return self.get(f"/api/bot/ticker/{symbol.upper()}")

    def borrow(self, symbols: list[str], chunk: int = 200) -> dict:
        """IBKR's public lending list for these stocks, as the crawler last copied it (about hourly).
        Raises CrawlerError when the copy is over six hours old (HTTP 503) or the answer is not as documented."""
        out: dict = {"items": []}
        for i in range(0, len(symbols), chunk):
            page = self.get("/api/bot/borrow", symbols=",".join(symbols[i:i + chunk]))
            if missing("borrow", page) or not isinstance(page["items"], list):
                raise CrawlerError("/api/bot/borrow: " + (", ".join(missing("borrow", page)) or "items is not a list"))
            out.update({k: page.get(k) for k in ("as_of", "age_minutes", "ibkr_file_time")})
            out["items"] += [x for x in page["items"] if isinstance(x, dict)]
        return out

    def borrow_changes(self, since: str | None = None) -> dict:
        return self.get("/api/bot/borrow/changes", since=since)

    def corporate_actions(self, days: int = 30, back: int = 14) -> dict:
        return self.get("/api/bot/corporate-actions", days=days, back=back)
