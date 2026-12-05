"""Point-in-time shares outstanding from SEC filings (pipeline thread's dataset, branch research-data sec/shares.csv.gz).

shares[t, n] = shares outstanding from the latest filing FILED on or before day t (no look-ahead).
Float and retail float are not in free SEC data; shares outstanding is the closest stand-in.
"""
from __future__ import annotations

import io
import subprocess

import numpy as np
import pandas as pd

from controls import HERE
from data import CACHE

REPO = HERE.parents[1]


def load(mkt) -> np.ndarray:
    path = CACHE / "sec_shares.npy"
    if path.exists():
        a = np.load(path)
        if a.shape == (mkt.T, mkt.N):
            return a
    subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "research-data"], capture_output=True, timeout=300)
    raw = subprocess.run(["git", "-C", str(REPO), "show", "origin/research-data:sec/shares.csv.gz"],
                         capture_output=True, timeout=300, check=True).stdout
    df = pd.read_csv(io.BytesIO(raw), compression="gzip", parse_dates=["filed"])
    df = df[df["shares"] > 0].sort_values("filed")
    col = {s: i for i, s in enumerate(mkt.cols)}
    out = np.full((mkt.T, mkt.N), np.nan, dtype="float64")
    for tk, g in df.groupby("ticker"):
        j = col.get(tk)
        if j is None:
            continue
        rows = mkt.dates.searchsorted(g["filed"].values)          # first trading day on/after filing
        s = pd.Series(g["shares"].values, index=rows).groupby(level=0).last()
        s = s[s.index < mkt.T]
        series = pd.Series(np.nan, index=range(mkt.T))
        series.loc[s.index] = s.values
        out[:, j] = series.ffill().values
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(path, out)
    return out
