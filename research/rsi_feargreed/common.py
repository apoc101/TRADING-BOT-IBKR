"""Shared loaders, indicators and the fee model for the RSI x Fear & Greed test."""
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "cache" / "rsifg"
REF = ROOT / "data" / "reference"
OUT = ROOT / "research" / "rsi_feargreed" / "out"
EARN = Path("/mnt/project-files/reference-data/earnings_dates_2015_2025.csv")
ETFS = ["SPY", "QQQ", "IWM", "TLT", "IEF", "HYG", "JNK", "LQD", "GLD", "SHY", "UPRO", "TQQQ", "SSO", "QLD"]

GBPUSD = 1.27  # fixed conversion for sizing; the bot holds USD and never converts per trade
DESIGN_END = "2021-12-31"  # design 2016-2021, untouched check 2022-Nov 2026


def load_daily() -> dict:
    return pickle.load(open(CACHE / "daily.pkl", "rb"))


def rsi(close: pd.DataFrame, n: int) -> pd.DataFrame:
    d = close.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False, min_periods=n).mean()
    return 100 - 100 / (1 + up / dn.replace(0, np.nan))


def fear_greed(index: pd.Index) -> pd.Series:
    """CNN Fear & Greed close values, aligned to trading days (no forward fill over the 2020 gap)."""
    fg = pd.read_csv(REF / "fear_greed_daily.csv", parse_dates=["Date"]).set_index("Date")["Fear Greed"]
    return fg.reindex(index)


def membership_mask(index: pd.Index, cols: pd.Index) -> pd.DataFrame:
    """True where the symbol was an S&P 500 member on that day (point in time)."""
    m = pd.read_csv(REF / "sp500_membership.csv", parse_dates=["start_date", "end_date"])
    mask = pd.DataFrame(False, index=index, columns=cols)
    for t, s, e in m[["ticker", "start_date", "end_date"]].itertuples(index=False):
        if t not in mask.columns:
            continue
        c = t
        e = e if pd.notna(e) else index[-1] + pd.Timedelta(days=1)
        mask.loc[(index >= s) & (index < e), c] = True
    return mask


def earnings_near(index: pd.Index, cols: pd.Index, before: int = 2, after: int = 5) -> pd.DataFrame:
    """True where an earnings date falls within [t-before, t+after] trading days. Known to Jul 2025 only."""
    e = pd.read_csv(EARN, parse_dates=["date"])
    near = pd.DataFrame(False, index=index, columns=cols)
    pos = index.searchsorted(e["date"])
    for t, p in zip(e["ticker"], pos):
        if t in near.columns and p < len(index):
            near.iloc[max(0, p - after): p + before + 1, near.columns.get_loc(t)] = True
    return near


def fee_frac(price: np.ndarray, gbp: float) -> np.ndarray:
    """Round-trip cost as a fraction of trade value: IBKR Tiered + exchange/clearing + slippage."""
    usd = gbp * GBPUSD
    sh = np.maximum(np.floor(usd / price), 1)
    side = np.maximum(0.35, 0.0035 * sh) + 0.003 * sh
    side = np.minimum(side, 0.01 * sh * price)
    return 2 * side / (sh * price) + 2 * 0.0005
