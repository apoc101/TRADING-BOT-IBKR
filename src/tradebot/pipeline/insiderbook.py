"""The insiders-and-buybacks book for the strategy switcher, computed from the crawler's live insider feed.

The research loop's `insider_buyback_book_long` is one long-only book of three parts. Two of them run on
insider open-market buys (SEC Form 4, code P) at $1bn+ companies, and those are what the crawler already sends
the bot (stored under paper-log/crawler/days/<date>/signals.jsonl, `insider` block). This module turns those
stored filings into the same signals the research code makes from its SEC history:

  * news_insider_buy_long: a buy filed today, and $100k+ of insider buys filed in the last 10 sessions.
    Hold 20 sessions, no stop.
  * news_insider_buy_dip_long: the same, after the stock fell 30%+ over 20 sessions. Hold 10, 15% stop.

Both use the settings their own walk-forward chose for 2024 and 2025 (the research news ledger, 4 Dec 2026), which
is what the book uses in the holdout. A filing counts on the first session on or after its New York filing date,
as in research/newsevents/sec_events.load_insider; the bot's step runs after the close, so a filing made late in
the evening counts one session later than research would count it.

The third part (share count down 3%+ in a year, $3-20m/day stocks) needs share counts the live feed doesn't carry;
it is listed as waiting. Records only: nothing here places an order.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.crawler import news as cn

NY = "America/New_York"
FEED_DAYS = 21                    # enough calendar days for a 10-session look-back
LOOKBACK = 10
MIN_VALUE = 1e5
MIN_CAP = 1e9
DIP_DAYS, DIP_DROP = 20, 0.30
PARTS = {
    "news_insider_buy_long": {"hold": 20},
    "news_insider_buy_dip_long": {"hold": 10, "stop": 0.15},
}
WAITING = "buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run"


def buys(root: Path, now: pd.Timestamp, days: int = FEED_DAYS) -> pd.DataFrame:
    """Insider open-market buys in the stored crawler feed, one row per filing (owner + filing time):
    symbol, ny_date, value, cap (crawler market value, may be blank), planned (10b5-1 plan)."""
    rows = []
    for s in cn.read_signals(Path(root), now, days):
        ins = s.get("insider") or {}
        if str(ins.get("transaction_code") or "").upper() != "P":
            continue
        sym = str(s.get("ticker") or "").strip().upper()
        when = pd.to_datetime(ins.get("filed_at") or s.get("published_at") or s.get("first_seen_at"), utc=True, errors="coerce")
        try:
            value = float(ins.get("value_usd") or ins.get("value") or 0)
        except (TypeError, ValueError):
            value = 0.0
        if not sym or pd.isna(when) or not 0 < value < 2e9:     # research drops the same broken prices
            continue
        cap, sh = s.get("market_cap"), s.get("shares_outstanding")
        rows.append({"symbol": sym, "ny_date": when.tz_convert(NY).normalize().tz_localize(None), "value": value,
                     "cap": float(cap) if isinstance(cap, (int, float)) else np.nan,
                     "shares": float(sh) if isinstance(sh, (int, float)) and sh > 0 else np.nan,
                     "planned": bool(ins.get("planned_10b5_1")), "owner": str(ins.get("owner") or ""),
                     "filed_at": when})
    df = pd.DataFrame(rows, columns=["symbol", "ny_date", "value", "cap", "shares", "planned", "owner", "filed_at"])
    return df.drop_duplicates(["symbol", "owner", "filed_at"]).reset_index(drop=True)


def sec_shares(path=None):
    """SEC shares outstanding (research-data sec/shares.csv.gz, the research code's source for market value):
    f(symbol, day) -> latest figure filed on or before `day` and at most 400 days old (as research ages it), or NaN.
    Path from $SEC_SHARES or /tmp/shares.csv.gz (the post-day workflow puts it there); None if neither exists."""
    import os
    path = Path(path or os.environ.get("SEC_SHARES") or "/tmp/shares.csv.gz")
    if not path.exists():
        return None
    s = pd.read_csv(path, usecols=["ticker", "filed", "shares"]).dropna()
    s = s[s["shares"] > 0].sort_values("filed")
    by = {str(k).upper(): (pd.to_datetime(g["filed"]).to_numpy("datetime64[D]"), g["shares"].to_numpy(float))
          for k, g in s.groupby("ticker")}

    def f(sym, day):
        if sym not in by:
            return np.nan
        filed, sh = by[sym]
        d = np.datetime64(str(day)[:10], "D")
        i = int(np.searchsorted(filed, d, side="right")) - 1
        return sh[i] if i >= 0 and (d - filed[i]).astype(int) <= 400 else np.nan
    return f


def market_value(sym: str, g: pd.DataFrame, close: float, day: str, shares=None) -> tuple[float, str | None]:
    """A stock's market value and where it came from: SEC shares x today's close (as research measures it), else
    the crawler's market value, else the crawler's share count x today's close."""
    if shares is not None and np.isfinite(close):
        sh = shares(sym, day)
        if np.isfinite(sh) and sh > 0:
            return float(sh) * close, "sec shares"
    cap = g["cap"].dropna()
    if len(cap):
        return float(cap.iloc[-1]), "crawler"
    sh = g["shares"].dropna()
    if len(sh) and np.isfinite(close):
        return float(sh.iloc[-1]) * close, "crawler shares"
    return np.nan, None


def signals(mkt, today_idx: int, b: pd.DataFrame, shares=None) -> tuple[list[dict], list[dict]]:
    """Today's signals from the filings `b`: (signals, near). A signal is {symbol, n, part, settings, value10_usd,
    cap_usd, cap_source, ret20_pct}. `near` lists stocks with a qualifying buy that failed only the size or tier
    checks, with why. `shares` is sec_shares() or None."""
    if b is None or b.empty:
        return [], []
    dates = mkt.dates
    b = b.assign(t=dates.searchsorted(b["ny_date"].to_numpy("datetime64[ns]"), side="left"))
    lo = today_idx - LOOKBACK + 1
    recent = b[(b["t"] >= lo) & (b["t"] <= today_idx)]
    col = {str(c): i for i, c in enumerate(mkt.cols)}
    out, near = [], []
    for sym, g in recent.groupby("symbol"):
        if not (g["t"] == today_idx).any():
            continue
        v10 = float(g["value"].sum())
        if v10 < MIN_VALUE:
            continue
        n = col.get(sym)
        close = float(mkt.c[today_idx, n]) if n is not None else np.nan
        cap, src = market_value(sym, g.sort_values("filed_at"), close, str(dates[today_idx].date()), shares)
        row = {"symbol": sym, "value10_usd": round(v10), "cap_usd": None if np.isnan(cap) else round(cap), "cap_source": src}
        if n is None:
            near.append({**row, "why": "not in the bot's price panel (under $1m a day traded)"})
            continue
        if not bool(mkt.main[today_idx, n]):
            near.append({**row, "why": "outside the main size tier"})
            continue
        if np.isnan(cap):
            near.append({**row, "why": "market value unknown (no SEC share count or crawler figure)"})
            continue
        if cap < MIN_CAP:
            near.append({**row, "why": "market value under $1bn"})
            continue
        c0 = mkt.c[today_idx - DIP_DAYS, n] if today_idx >= DIP_DAYS else np.nan
        ret20 = float(mkt.c[today_idx, n] / c0 - 1) if np.isfinite(c0) and c0 > 0 else np.nan
        # one trade a stock: the plain buy (hold 20) unless the dip version applies
        part = "news_insider_buy_dip_long" if np.isfinite(ret20) and ret20 <= -DIP_DROP else "news_insider_buy_long"
        out.append({**row, "n": int(n), "part": part, "settings": {**PARTS[part], "part": part},
                    "ret20_pct": None if not np.isfinite(ret20) else round(100 * ret20, 1)})
    return out, near
