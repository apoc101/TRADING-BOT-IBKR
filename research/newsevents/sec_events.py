"""SEC filing events lined up on the research panel's trading days (point in time).

Inputs: branch research-data, folder sec/ (made by research/news_history/sec_backfill.py):
  sec_8k.csv.gz    one row per 8-K / 8-K/A, with EDGAR's acceptance time (UTC) and item codes
  insider.csv.gz   Form 4 open-market buys (P) and sells (S), grouped per ticker, filing date and side
  shares.csv.gz    shares outstanding as reported on filings, with the date each was filed

When could a trader have known?
  8-K:  accepted before 16:00 New York on a trading day -> that day is the "reaction day";
        later, or on a non-trading day -> the next trading day.
  Form 4: only the filing date is known (they can be filed up to 22:00), so the reaction day is
        the filing date if it is a trading day (the signal fires at that close, and the engine
        enters at the NEXT open, after any evening filing), otherwise the next trading day.
Every signal uses data up to the close of its reaction day; the engine enters at the next open.

Survivorship: SEC's ticker map only covers companies listed today; the backfill adds since-delisted
issuers using the symbol on their last Form 4. Issuers with neither are still missing.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

ITEMS_DISTRESS = {"1.03", "2.04", "2.06", "3.01", "4.02"}


def _col_index(cols: np.ndarray) -> dict:
    return {s: j for j, s in enumerate(cols)}


def _reaction_index(dates: pd.DatetimeIndex, day: pd.Series, after_close: pd.Series | None = None) -> np.ndarray:
    """Index of the first trading day >= day (or > day when after_close)."""
    d = pd.to_datetime(day).dt.normalize().to_numpy("datetime64[ns]")
    i = dates.searchsorted(d, side="left")
    if after_close is not None:
        same = (i < len(dates)) & (dates.to_numpy()[np.minimum(i, len(dates) - 1)] == d)
        i = np.where(same & after_close.to_numpy(), i + 1, i)
    return i


def load_8k(folder: Path, dates: pd.DatetimeIndex, cols: np.ndarray) -> pd.DataFrame:
    k = pd.read_csv(folder / "sec_8k.csv.gz", dtype={"items": str})
    k = k[k["form"] == "8-K"]                                      # amendments repeat old news
    ny = pd.to_datetime(k["accepted"], errors="coerce").dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    k = k[ny.notna()].copy()
    ny = ny[ny.notna()]
    k["ny_time"] = ny.dt.tz_localize(None)
    late = (ny.dt.hour * 60 + ny.dt.minute) >= 16 * 60
    k["ri"] = _reaction_index(dates, k["ny_time"], late)
    k["ni"] = k["ticker"].map(_col_index(cols))
    k = k[k["ni"].notna() & (k["ri"] < len(dates))]
    k["ni"] = k["ni"].astype(int)
    k["items"] = k["items"].fillna("")
    return k[["ri", "ni", "ticker", "ny_time", "items"]]


def load_insider(folder: Path, dates: pd.DatetimeIndex, cols: np.ndarray) -> pd.DataFrame:
    i = pd.read_csv(folder / "insider.csv.gz", dtype={"plan_10b5_1": str, "roles": str})
    i["ticker"] = i["ticker"].astype(str).str.strip('"').str.upper()
    i = i[(i["value_usd"] > 0) & (i["value_usd"] < 2e9)].copy()      # a few rows carry broken prices
    i["plan"] = i["plan_10b5_1"].fillna("").str.contains("1|true", case=False)
    i["roles"] = i["roles"].fillna("")
    i["officer"] = i["roles"].str.contains("ceo|cfo")
    i["ri"] = _reaction_index(dates, i["filing_date"])
    i["ni"] = i["ticker"].map(_col_index(cols))
    i = i[i["ni"].notna() & (i["ri"] < len(dates))]
    i["ni"] = i["ni"].astype(int)
    return i[["ri", "ni", "ticker", "filing_date", "side", "filings", "value_usd", "officer", "plan"]]


def shares_matrix(folder: Path, dates: pd.DatetimeIndex, cols: np.ndarray) -> np.ndarray:
    """Shares outstanding known on each day (latest figure filed on or before it), T x N."""
    s = pd.read_csv(folder / "shares.csv.gz")
    s = s[s["shares"] > 0]
    s["filed"] = pd.to_datetime(s["filed"])
    s = s.sort_values("filed").drop_duplicates(["ticker", "filed"], keep="last")
    have = set(s["ticker"])
    keep = [c for c in cols if c in have]
    w = s.pivot(index="filed", columns="ticker", values="shares").reindex(columns=keep)
    when = pd.DataFrame(np.where(w.notna(), w.index.to_numpy()[:, None], np.datetime64("NaT")),
                        index=w.index, columns=w.columns).astype("datetime64[ns]")
    full = w.index.union(dates)
    w, when = w.reindex(full).ffill().reindex(dates), when.reindex(full).ffill().reindex(dates)
    age = (pd.DataFrame(np.repeat(dates.to_numpy()[:, None], len(keep), 1), index=dates, columns=keep) - when).apply(lambda x: x.dt.days)
    w = w.where(age <= 400)                                     # a figure over ~13 months old is stale
    out = np.full((len(dates), len(cols)), np.nan)
    idx = _col_index(cols)
    for c in w.columns:
        out[:, idx[c]] = w[c].to_numpy()
    return out


def grid(T: int, N: int, ri: np.ndarray, ni: np.ndarray, values: np.ndarray | None = None, how: str = "any") -> np.ndarray:
    """Scatter events onto a T x N array: 'any' -> bool, 'sum' -> summed values."""
    if how == "any":
        out = np.zeros((T, N), dtype=bool)
        out[ri, ni] = True
        return out
    out = np.zeros((T, N))
    np.add.at(out, (ri, ni), values)
    return out


def trailing_sum(a: np.ndarray, n: int) -> np.ndarray:
    """Sum over the last n rows including today (no look-ahead)."""
    c = np.cumsum(a, axis=0)
    out = c.copy()
    out[n:] = c[n:] - c[:-n]
    return out
