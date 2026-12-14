"""Sector for stocks outside the S&P 500, from SEC industry codes (SIC). Approximate: for exposure caps only.

data/reference/sic_codes.csv (ticker, sic) is a compact copy of the research loop's research-data sec/sic.csv.gz.
Refresh it with:  python -m tradebot.risk.sic --from <research-data>/sec/sic.csv.gz

sector() maps a code to the nearest of the 11 sector names the S&P 500 file uses, so one cap covers both sources.
SIC is older and coarser than those sectors, so the mapping is a best fit, not a classification to trade on.
"""
from __future__ import annotations

import argparse
from functools import lru_cache
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
FILE = ROOT / "data" / "reference" / "sic_codes.csv"

# first match wins: (low, high, sector), codes inclusive
RULES = [
    (2833, 2836, "Health Care"), (3826, 3826, "Health Care"), (3841, 3851, "Health Care"), (8000, 8099, "Health Care"),
    (8731, 8734, "Health Care"), (5122, 5122, "Health Care"), (5912, 5912, "Health Care"),
    (3570, 3579, "Information Technology"), (3660, 3679, "Information Technology"), (3812, 3825, "Information Technology"),
    (3827, 3829, "Information Technology"), (7370, 7379, "Information Technology"), (5045, 5045, "Information Technology"),
    (4800, 4899, "Communication Services"), (2710, 2741, "Communication Services"), (7810, 7841, "Communication Services"),
    (4900, 4999, "Utilities"),
    (1300, 1399, "Energy"), (2900, 2999, "Energy"), (1200, 1299, "Energy"), (4610, 4619, "Energy"), (5170, 5172, "Energy"),
    (6500, 6599, "Real Estate"), (6798, 6798, "Real Estate"),
    (6000, 6799, "Financials"),
    (1000, 1099, "Materials"), (1400, 1499, "Materials"), (2400, 2499, "Materials"), (2600, 2699, "Materials"),
    (2800, 2899, "Materials"), (3200, 3399, "Materials"),
    (100, 999, "Consumer Staples"), (2000, 2199, "Consumer Staples"), (5140, 5159, "Consumer Staples"),
    (5400, 5499, "Consumer Staples"), (2840, 2844, "Consumer Staples"),
    (2200, 2399, "Consumer Discretionary"), (2500, 2599, "Consumer Discretionary"), (3000, 3199, "Consumer Discretionary"),
    (3630, 3659, "Consumer Discretionary"), (3710, 3716, "Consumer Discretionary"), (3750, 3751, "Consumer Discretionary"),
    (3900, 3999, "Consumer Discretionary"), (5200, 5999, "Consumer Discretionary"), (7000, 7299, "Consumer Discretionary"),
    (7500, 7549, "Consumer Discretionary"), (7900, 7999, "Consumer Discretionary"), (8200, 8299, "Consumer Discretionary"),
    (1500, 1799, "Industrials"), (3400, 3799, "Industrials"), (4000, 4799, "Industrials"), (5000, 5199, "Industrials"),
    (7300, 7399, "Industrials"), (7600, 7699, "Industrials"), (8700, 8799, "Industrials"), (2750, 2799, "Industrials"),
    (3800, 3899, "Industrials"),
]


def sector(sic) -> str:
    """The nearest sector name for an SIC code, "" when unknown."""
    try:
        c = int(float(sic))
    except (TypeError, ValueError):
        return ""
    if 2840 <= c <= 2844:                       # soap and cosmetics sit inside the chemicals range
        return "Consumer Staples"
    return next((name for lo, hi, name in RULES if lo <= c <= hi), "")


@lru_cache(maxsize=1)
def by_ticker() -> dict:
    """ticker -> sector for every listed company in the reference file ({} if it is missing)."""
    try:
        d = pd.read_csv(FILE, dtype=str)
    except (OSError, ValueError):
        return {}
    return {t: s for t, s in zip(d["ticker"], d["sic"].map(sector)) if s}


def refresh(src: Path) -> int:
    d = pd.read_csv(src, dtype=str)
    rows = {}
    for r in d.itertuples():
        names = [x for x in str(r.tickers if isinstance(r.tickers, str) else "").split("|") if x] or ([r.ticker] if isinstance(r.ticker, str) else [])
        if not isinstance(r.exchanges, str) or "OTC" in r.exchanges.upper() and len(r.exchanges) <= 4:
            continue                             # not listed on an exchange the bots trade
        for t in names:
            rows.setdefault(t.replace(".", "-"), r.sic)
    out = pd.DataFrame(sorted(rows.items()), columns=["ticker", "sic"])
    out.to_csv(FILE, index=False)
    return len(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--from", dest="src", required=True)
    print(f"wrote {refresh(Path(ap.parse_args().src))} tickers to {FILE}")
