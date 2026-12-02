"""Download daily history for the volatility-adjusted time-series momentum (TSMOM) tests.

ETFs (US-listed, as the paper trader trades on Alpaca) from 2005, plus every stock that was in the
S&P 500 at any point since 2005 (point-in-time list; Yahoo lacks many delisted names, so the stock
test carries some survivorship bias). Saved to data/cache/tsmom_{etf,stocks}.pkl.
"""
import pickle
import sys
import time
from pathlib import Path

import pandas as pd
import yfinance as yf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from tradebot.data.yahoo import CACHE, universe_symbols  # noqa: E402

START = "2005-01-01"
ETFS = [
    # equity indexes and regions
    "SPY", "QQQ", "IWM", "DIA", "MDY", "EFA", "EEM", "EWJ", "EWU", "EWG", "FXI",
    # US sectors
    "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU",
    # bonds, credit, real estate
    "TLT", "IEF", "SHY", "LQD", "HYG", "TIP", "VNQ",
    # commodities and currency
    "GLD", "SLV", "DBC", "USO", "UUP",
    # leveraged and inverse (rulebook allows 3x and inverse)
    "TQQQ", "SQQQ", "UPRO", "SPXU", "SSO", "QLD", "SH", "PSQ", "TMF",
]


def fetch(symbols, batch=40):
    out = {f: [] for f in ["Open", "High", "Low", "Close", "Volume"]}
    for i in range(0, len(symbols), batch):
        chunk = symbols[i:i + batch]
        for attempt in range(5):
            try:
                df = yf.download(chunk, start=START, auto_adjust=True, progress=False,
                                 threads=False, group_by="column")
                if len(df):
                    break
            except Exception:  # noqa: BLE001 - Yahoo throttles; back off
                pass
            time.sleep(10 * (attempt + 1))
        for f in out:
            part = df[f]
            if isinstance(part, pd.Series):
                part = part.to_frame(chunk[0])
            out[f].append(part.dropna(axis=1, how="all"))
        print(f"{i + len(chunk)}/{len(symbols)}", flush=True)
        time.sleep(2)
    res = {f: pd.concat(v, axis=1).sort_index() for f, v in out.items()}
    for f in res:
        res[f].index = pd.to_datetime(res[f].index).tz_localize(None)
        res[f] = res[f].loc[:, ~res[f].columns.duplicated()]
    return res


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    which = sys.argv[1:] or ["etf", "stocks"]
    if "etf" in which:
        d = fetch(ETFS)
        pickle.dump(d, open(CACHE / "tsmom_etf.pkl", "wb"))
        print("etf", d["Close"].shape)
    if "stocks" in which:
        syms = [s for s in universe_symbols(START) if s != "TJX"]
        d = fetch(syms)
        pickle.dump(d, open(CACHE / "tsmom_stocks.pkl", "wb"))
        print("stocks", d["Close"].shape)
