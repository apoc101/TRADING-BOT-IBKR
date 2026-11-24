"""Download years of US stock bars from Alpaca's free market data plan.

Free plan: consolidated (SIP) history back to 2016; only the latest 15 minutes are blocked;
200 requests a minute. Keys are added to each request by the cloud environment's network
secrets (headers APCA-API-KEY-ID / APCA-API-SECRET-KEY), or read from the environment
variables of the same names with underscores if set. Nothing is stored in the repo.

Universe: every stock in the S&P 500 at any time since 2016 (point-in-time list, so stocks
that later left or were delisted are included where Alpaca has them), the AI infrastructure
list used in earlier tests, and SPY.

Writes (not committed):
  data/cache/alpaca/daily.pkl                  {field: DataFrame[date x symbol]}, Yahoo layout
  data/cache/alpaca/<tf>/<SYMBOL>.parquet      regular-hours bars, New York time
Re-running skips symbols already saved.

Usage: python research/alpaca/1_download.py [--tf 15Min] [--start 2016-01-01] [--end 2026-11-20] [--symbols AAPL,MSFT]
"""
from __future__ import annotations

import argparse
import os
import pickle
import sys
import threading
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from tradebot.data import yahoo  # noqa: E402

OUT = ROOT / "data" / "cache" / "alpaca"
URL = "https://data.alpaca.markets/v2/stocks/bars"
AI = """NVDA AMD AVGO MU MRVL TSM ARM ASML AMAT LRCX KLAC QCOM INTC ON MPWR TER ALAB CRDO
SMCI DELL HPE ANET CSCO CIEN COHR LITE CLS PSTG NTAP STX WDC SNDK
VRT ETN GEV CEG VST TLN NRG BE OKLO PWR EME
CRWV NBIS IREN CIFR APLD CORZ WULF ORCL EQIX DLR""".split()

session = requests.Session()
if os.environ.get("APCA_API_KEY_ID"):
    session.headers["APCA-API-KEY-ID"] = os.environ["APCA_API_KEY_ID"]
    session.headers["APCA-API-SECRET-KEY"] = os.environ.get("APCA_API_SECRET_KEY", "")
_last = [0.0]
_rate = threading.Lock()


def get(params: dict) -> dict:
    for attempt in range(8):
        with _rate:                                  # stay under 200 requests a minute (thread safe)
            wait = 0.31 - (time.time() - _last[0])
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.time()
        try:
            r = session.get(URL, params=params, timeout=60)
        except requests.RequestException:
            time.sleep(2 ** attempt)
            continue
        if r.status_code == 200:
            return r.json()
        if r.status_code in (429, 500, 502, 503, 504):
            time.sleep(min(60, 2 ** attempt))
            continue
        raise SystemExit(f"Alpaca refused the request ({r.status_code}): {r.text[:300]}")
    raise SystemExit("Alpaca kept failing after 8 tries")


def bars(symbols: list[str], tf: str, start: str, end: str) -> pd.DataFrame:
    """All bars for up to ~50 symbols, following page tokens."""
    params = dict(symbols=",".join(symbols), timeframe=tf, start=start, end=end, limit=10000,
                  adjustment="all", feed="sip", sort="asc")
    rows = []
    while True:
        js = get(params)
        for sym, bs in (js.get("bars") or {}).items():
            for b in bs:
                rows.append((sym, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw")))
        tok = js.get("next_page_token")
        if not tok:
            break
        params["page_token"] = tok
    df = pd.DataFrame(rows, columns=["symbol", "t", "o", "h", "l", "c", "v", "vw"])
    df["t"] = pd.to_datetime(df["t"], utc=True)
    return df


def to_alpaca(s: str) -> str:
    return s.replace("-", ".")


def universe(start: str) -> list[str]:
    syms = set(yahoo.universe_symbols(start)) | set(AI) | {"SPY", "QQQ"}
    return sorted(s for s in syms if not s.endswith(".L"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tf", default="15Min")
    ap.add_argument("--start", default="2016-01-01")
    ap.add_argument("--end", default="2026-11-20")
    ap.add_argument("--symbols", default="")
    ap.add_argument("--skip-daily", action="store_true")
    a = ap.parse_args()
    syms = a.symbols.split(",") if a.symbols else universe(a.start)
    print(f"{len(syms)} symbols, {a.tf}, {a.start} to {a.end}", flush=True)
    OUT.mkdir(parents=True, exist_ok=True)

    # daily bars (from a year earlier, so 200-day averages are ready at the start)
    if not a.skip_daily:
        d0 = str(pd.Timestamp(a.start) - pd.DateOffset(years=1))[:10]
        parts = [bars([to_alpaca(s) for s in syms[i:i + 100]], "1Day", d0, a.end) for i in range(0, len(syms), 100)]
        df = pd.concat(parts)
        df["symbol"] = df["symbol"].str.replace(".", "-", regex=False)
        df["date"] = df["t"].dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
        daily = {f: df.pivot_table(index="date", columns="symbol", values=k) for f, k in
                 zip(yahoo.FIELDS, ["o", "h", "l", "c", "v"])}
        pickle.dump(daily, open(OUT / "daily.pkl", "wb"))
        print("daily:", daily["Close"].shape, "missing:", sorted(set(syms) - set(daily["Close"].columns))[:40], flush=True)

    # intraday bars, a few symbols per request, saved per symbol
    tdir = OUT / a.tf
    tdir.mkdir(exist_ok=True)
    todo = [s for s in syms if not (tdir / f"{s}.parquet").exists()]
    t0 = time.time()
    for i in range(0, len(todo), 5):
        chunk = todo[i:i + 5]
        df = bars([to_alpaca(s) for s in chunk], a.tf, a.start, a.end)
        if len(df):
            df["t"] = df["t"].dt.tz_convert("America/New_York")
            tod = df["t"].dt.hour * 60 + df["t"].dt.minute
            df = df[(tod >= 570) & (tod < 960)]                     # 09:30 to 16:00 bars only
            df["symbol"] = df["symbol"].str.replace(".", "-", regex=False)
        for s in chunk:
            part = df[df["symbol"] == s].drop(columns="symbol") if len(df) else df
            part = part.astype({k: "float32" for k in ["o", "h", "l", "c", "vw"]} | {"v": "float64"}) if len(part) else part
            part.reset_index(drop=True).to_parquet(tdir / f"{s}.parquet")
        done = i + len(chunk)
        if done % 50 < 5:
            el = time.time() - t0
            print(f"{done}/{len(todo)} symbols, {el / 60:.1f} min, about {el / done * (len(todo) - done) / 60:.0f} min left", flush=True)
    print("finished", flush=True)


if __name__ == "__main__":
    main()
