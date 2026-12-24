"""The liquid universe for the recorder's "liquid in-play" slots (James, 19 Dec 2026).

Research on the first recorded sessions found that 80% of recorded stock-days had spreads of 0.3% or more, where a
round trip costs more than any minute-scale tape edge. So a fixed share of the Level 1 list now goes to liquid names
that are in play. This module keeps the list of liquid names: US common stocks with a last close of ``min_price``
($20) or more and an average of ``min_adv_usd_m`` ($100m) or more traded a day over the last 20 sessions.

  config/orderflow_liquid.csv           the seed in the repository (symbol, close, adv_usd_m, as_of)
  <orderflow root>/liquid_universe.csv  the server's own refresh, used when present and newer

``refresh`` rebuilds it from Alpaca's free daily bars (APCA_API_KEY_ID / APCA_API_SECRET_KEY); the nightly backup
calls it when the server's copy is more than 6 days old. Reads only, never an order.
"""
from __future__ import annotations

import csv
import os
import re
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SEED = Path(__file__).resolve().parents[3] / "config" / "orderflow_liquid.csv"
FUND = re.compile(r"\b(ETF|ETN|FUND|TRUST|INDEX|PROSHARES|ISHARES|SPDR|VANGUARD|INVESCO|DIREXION|"
                  r"SHARES|PORTFOLIO|2X|3X|BULL|BEAR|DAILY|WARRANT|UNIT|RIGHTS?|PREFERRED|DEPOSITARY SHARES? EACH)\b")
EXCHANGES = {"NYSE", "NASDAQ", "AMEX", "ARCA", "BATS"}


def qualifies(close: float, adv_usd: float, min_price: float = 20.0, min_adv_usd_m: float = 100.0) -> bool:
    return close >= min_price and adv_usd >= min_adv_usd_m * 1e6


def load(root: Path | str | None = None, seed: Path | str | None = None) -> dict[str, dict]:
    """symbol -> {close, adv_usd_m, as_of}. The server's refreshed copy wins over the repository seed."""
    files = [Path(root) / "liquid_universe.csv"] if root else []
    files.append(Path(seed) if seed else SEED)
    for f in files:
        try:
            with open(f, newline="") as fh:
                out = {r["symbol"]: {"close": float(r["close"]), "adv_usd_m": float(r["adv_usd_m"]), "as_of": r.get("as_of")}
                       for r in csv.DictReader(fh) if r.get("symbol")}
            if out:
                return out
        except (OSError, ValueError, KeyError):
            continue
    return {}


def common_stocks(assets: list[dict]) -> list[str]:
    out = []
    for a in assets or []:
        s = a.get("symbol") or ""
        if (a.get("class") != "us_equity" or a.get("status") != "active" or not a.get("tradable")
                or a.get("exchange") not in EXCHANGES or not s.isalpha() or len(s) > 5):
            continue
        if FUND.search((a.get("name") or "").upper()):
            continue
        out.append(s)
    return sorted(set(out))


def from_bars(bars: dict[str, list[dict]], sessions: int = 20, min_price: float = 20.0,
              min_adv_usd_m: float = 100.0) -> list[dict]:
    """Rows for the names that qualify, from Alpaca daily bars {symbol: [{t, c, v, vw}, ...]} (oldest first)."""
    rows = []
    for s, bs in bars.items():
        bs = [b for b in bs if b.get("c") and b.get("v") is not None][-sessions:]
        if len(bs) < max(5, sessions // 2):
            continue                      # too new to judge
        adv = sum(float(b["v"]) * float(b.get("vw") or b["c"]) for b in bs) / len(bs)
        close = float(bs[-1]["c"])
        if qualifies(close, adv, min_price, min_adv_usd_m):
            rows.append({"symbol": s, "close": round(close, 2), "adv_usd_m": round(adv / 1e6, 1), "as_of": str(bs[-1]["t"])[:10]})
    return sorted(rows, key=lambda r: -r["adv_usd_m"])


def fetch(key: str, secret: str, today: date | None = None, get=None, pause: float = 0.35) -> dict[str, list[dict]]:
    """Daily bars for every US common stock for the last ~45 calendar days (a handful of requests)."""
    import requests
    get = get or requests.get
    h = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": secret}
    today = today or datetime.now(timezone.utc).date()
    r = get("https://paper-api.alpaca.markets/v2/assets", params={"status": "active", "asset_class": "us_equity"},
            headers=h, timeout=60)
    r.raise_for_status()
    syms = common_stocks(r.json())
    bars: dict[str, list[dict]] = {}
    start, end = (today - timedelta(days=45)).isoformat(), (today - timedelta(days=1)).isoformat()
    for i in range(0, len(syms), 1500):
        token = None
        while True:
            p = {"symbols": ",".join(syms[i:i + 1500]), "timeframe": "1Day", "start": start, "end": end, "limit": 10000,
                 "adjustment": "raw", "feed": "iex" if os.environ.get("ALPACA_DAILY_FEED") == "iex" else "sip"}
            if token:
                p["page_token"] = token
            r = get("https://data.alpaca.markets/v2/stocks/bars", params=p, headers=h, timeout=60)
            r.raise_for_status()
            j = r.json()
            for s, bs in (j.get("bars") or {}).items():
                bars.setdefault(s, []).extend(bs)
            token = j.get("next_page_token")
            if not token:
                break
            time.sleep(pause)
    return bars


def write(rows: list[dict], dst: Path | str) -> None:
    dst = Path(dst)
    tmp = dst.with_suffix(".tmp")
    with open(tmp, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["symbol", "close", "adv_usd_m", "as_of"])
        w.writeheader()
        w.writerows(rows)
    tmp.rename(dst)


def refresh(root: Path | str, max_age_days: int = 6, today: date | None = None, **kw) -> dict:
    """Rebuild <root>/liquid_universe.csv when it is missing or old. Never raises: the old list stays on any trouble."""
    dst = Path(root) / "liquid_universe.csv"
    try:
        if dst.exists() and time.time() - dst.stat().st_mtime < max_age_days * 86400:
            return {"refreshed": False}
        key, secret = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
        if not (key and secret):
            return {"refreshed": False, "why": "no Alpaca keys"}
        rows = from_bars(fetch(key, secret, today), **kw)
        if len(rows) < 100:                # a thin answer (holiday, outage) must not shrink the list
            return {"refreshed": False, "why": f"only {len(rows)} names"}
        write(rows, dst)
        return {"refreshed": True, "names": len(rows)}
    except Exception as e:  # noqa: BLE001
        return {"refreshed": False, "why": f"{type(e).__name__}: {e}"[:160]}


if __name__ == "__main__":
    import sys
    rows = from_bars(fetch(os.environ["APCA_API_KEY_ID"], os.environ["APCA_API_SECRET_KEY"]))
    write(rows, sys.argv[1] if len(sys.argv) > 1 else SEED)
    print(len(rows), "liquid names; top:", [r["symbol"] for r in rows[:12]])
