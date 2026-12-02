"""Free daily price history from Yahoo Finance, cached on disk.

Prices are adjusted for splits and dividends. The cache lives in data/cache/
(not committed), one pickle of {field: DataFrame[date x symbol]}.
"""
from __future__ import annotations

import pickle
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
CACHE = ROOT / "data" / "cache"
REFERENCE = ROOT / "data" / "reference"
FIELDS = ["Open", "High", "Low", "Close", "Volume"]

# London-listed trackers (USD lines where they exist). Rulebook: 2x/3x and inverse.
# Yahoo also has the GBP lines (3LUS, LQQ3) and QQQS/XSPS; one line per product is used.
LEVERAGED = ["3USL.L", "QQQ3.L"]   # WisdomTree S&P 500 3x and Nasdaq 100 3x
INVERSE = ["3USS.L"]              # WisdomTree S&P 500 3x short, used by the hedge rule
MARKET = "SPY"


def yahoo_symbol(symbol: str) -> str:
    return symbol.replace(".", "-") if not symbol.endswith(".L") else symbol


def membership() -> pd.DataFrame:
    """S&P 500 membership spells: ticker, start_date, end_date (NaT = still in)."""
    m = pd.read_csv(REFERENCE / "sp500_membership.csv", parse_dates=["start_date", "end_date"])
    m["ticker"] = m["ticker"].map(yahoo_symbol)
    return m


def sectors() -> pd.DataFrame:
    c = pd.read_csv(REFERENCE / "sp500_constituents.csv")
    c["Symbol"] = c["Symbol"].map(yahoo_symbol)
    return c.set_index("Symbol")[["GICS Sector", "GICS Sub-Industry"]]


def universe_symbols(start: str) -> list[str]:
    m = membership()
    live = m[m["end_date"].isna() | (m["end_date"] >= pd.Timestamp(start))]
    current = list(sectors().index)
    return sorted(set(live["ticker"]) | set(current))


def download(symbols: list[str], start: str, end: str | None = None, batch: int = 60) -> dict[str, pd.DataFrame]:
    import yfinance as yf

    frames: dict[str, list[pd.DataFrame]] = {f: [] for f in FIELDS}
    for i in range(0, len(symbols), batch):
        chunk = symbols[i : i + batch]
        for attempt in range(4):
            try:
                df = yf.download(chunk, start=start, end=end, auto_adjust=True,
                                 progress=False, threads=True, group_by="column")
                break
            except Exception:  # noqa: BLE001 - Yahoo throttles; back off and retry
                time.sleep(5 * (attempt + 1))
        else:
            continue
        for f in FIELDS:
            part = df[f]
            if isinstance(part, pd.Series):
                part = part.to_frame(chunk[0])
            frames[f].append(part.dropna(axis=1, how="all"))
        time.sleep(1)
    out = {f: pd.concat(frames[f], axis=1).sort_index() for f in FIELDS}
    for f in FIELDS:
        out[f].index = pd.to_datetime(out[f].index).tz_localize(None)
    return out


def load(start: str = "2014-01-01", end: str | None = None, name: str = "daily", refresh: bool = False) -> dict[str, pd.DataFrame]:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{name}.pkl"
    if path.exists() and not refresh:
        with open(path, "rb") as fh:
            return pickle.load(fh)
    symbols = universe_symbols(start) + LEVERAGED + INVERSE + [MARKET]
    data = download(symbols, start, end)
    with open(path, "wb") as fh:
        pickle.dump(data, fh)
    return data


if __name__ == "__main__":
    d = load(refresh=True)
    print(d["Close"].shape, d["Close"].index[0], d["Close"].index[-1])
