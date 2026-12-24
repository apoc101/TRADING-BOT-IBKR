"""Shared short-side data for every bot and research thread: borrow fees, short interest, daily short volume.

Stored once on the branch research-data under finra/ and topped up nightly by the post-day workflow
(research/news_history/finra_backfill.py --update), so nothing is downloaded twice:
  shvol_<year>.csv.gz          FINRA Reg SHO daily short volume (off-exchange venues): date, symbol, short_volume, total_volume
  short_interest.csv.gz        FINRA short interest, twice a month: settlement_date, symbol, short_interest,
                               avg_daily_volume, days_to_cover
  iborrowdesk.csv.gz           IBKR borrow history per symbol (one-off backfill): symbol, date, fee, rebate, available
  ibkr_borrow_<YYYY-MM>.csv.gz IBKR's own borrow file, one row per symbol per night: date, sym, feerate, rebaterate, available
  ibkr_fee_history.csv.gz      IBKR's historical FEE_RATE daily bars for ~1,260 short candidates, Dec 2021 on (pulled from
                               TWS 8 Dec 2026, research/movers/ibkr_borrow_pull.py): date, symbol, fee, fee_high, fee_low
                               (% a year; no shares-available column). The nightly IBKR files take over from 7 Dec 2026.

    from tradebot.data import shortdata
    fees = shortdata.borrow()            # date, symbol, fee (% a year), available (shares) [+ fee_open, available_open]
    si = shortdata.short_interest()      # with the date it became public (settlement + 8 business days)
    sv = shortdata.short_volume(2024)    # from 2024 on

Reads a local checkout if SHORTDATA_DIR points at one (e.g. a research-data worktree's finra/), otherwise pulls the
files from the research-data branch (bot repo, or the data repo named in config/data_repo.txt) with git once and caches them in ~/.cache/shortdata.
Short interest is published about 8 business days after its settlement date: use `public_date`, never
settlement_date, as the first day a strategy may know it.
"""
from __future__ import annotations

import io
import os
import subprocess
from pathlib import Path

import pandas as pd

CACHE = Path(os.environ.get("SHORTDATA_CACHE", Path.home() / ".cache" / "shortdata"))
REPO = Path(__file__).resolve().parents[3]
PUBLISH_LAG_BDAYS = 8


_REF: dict[str, str] = {}


def _ref(refresh: bool = False) -> str:
    """Commit of the research-data branch, in the bot repo or the data repo (config/data_repo.txt)."""
    if refresh or "ref" not in _REF:
        from tradebot.data import datarepo
        _REF["ref"] = datarepo.fetch("research-data") or "origin/research-data"
    return _REF["ref"]


def _files() -> list[str]:
    local = os.environ.get("SHORTDATA_DIR")
    if local:
        return sorted(p.name for p in Path(local).glob("*.csv.gz"))
    out = subprocess.run(["git", "-C", str(REPO), "ls-tree", "--name-only", _ref(True), "finra/"],
                         capture_output=True, text=True, timeout=60).stdout
    return sorted(Path(x).name for x in out.split())


def _read(name: str, refresh: bool = False) -> pd.DataFrame | None:
    local = os.environ.get("SHORTDATA_DIR")
    if local:
        p = Path(local) / name
        return pd.read_csv(p) if p.exists() else None
    CACHE.mkdir(parents=True, exist_ok=True)
    p = CACHE / name
    if refresh or not p.exists():
        r = subprocess.run(["git", "-C", str(REPO), "show", f"{_ref()}:finra/{name}"],
                           capture_output=True, timeout=600)
        if r.returncode != 0:
            return None
        p.write_bytes(r.stdout)
    return pd.read_csv(io.BytesIO(p.read_bytes()), compression="gzip")


def short_volume(from_year: int = 2017, refresh: bool = False) -> pd.DataFrame:
    names = [n for n in _files() if n.startswith("shvol_") and int(n[6:10]) >= from_year]
    parts = [_read(n, refresh=refresh or n.startswith(f"shvol_{pd.Timestamp.today().year}")) for n in names]
    df = pd.concat([x for x in parts if x is not None], ignore_index=True)
    df["date"] = pd.to_datetime(df.date.astype(str), format="%Y%m%d")
    df["short_ratio"] = df.short_volume / df.total_volume.where(df.total_volume > 0)
    return df


def short_interest(refresh: bool = True) -> pd.DataFrame:
    df = _read("short_interest.csv.gz", refresh=refresh)
    if df is None:
        return pd.DataFrame(columns=["settlement_date", "public_date", "symbol", "short_interest", "avg_daily_volume",
                                     "days_to_cover"])
    df["settlement_date"] = pd.to_datetime(df.settlement_date)
    df["public_date"] = df.settlement_date + pd.offsets.BDay(PUBLISH_LAG_BDAYS)
    for c in ("short_interest", "avg_daily_volume", "days_to_cover"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def borrow(refresh: bool = True) -> pd.DataFrame:
    """IBKR borrow fee (% a year) and shares available: iborrowdesk history plus the nightly IBKR files."""
    parts, opens = [], []
    hist = _read("iborrowdesk.csv.gz", refresh=False)
    if hist is not None:
        parts.append(hist[["date", "symbol", "fee", "available"]])
    fh = _read("ibkr_fee_history.csv.gz", refresh=False)
    if fh is not None:   # real IBKR fee history (no availability); nightly files below win on the same day
        parts.append(fh.assign(available=float("nan"))[["date", "symbol", "fee", "available"]])
    for n in _files():
        if n.startswith("ibkr_borrow_"):
            x = _read(n, refresh=refresh)
            if x is None:
                continue
            if "date" not in x.columns:   # a single-day file from the first backfill
                x["date"] = n[len("ibkr_borrow_"):len("ibkr_borrow_") + 10]
            x = x.rename(columns={"sym": "symbol", "feerate": "fee"})
            if "snap" in x.columns:   # keep the night ("close") row as the day's value; open snapshot -> extra columns
                op = x[x.snap == "open"][["date", "symbol", "fee", "available"]].rename(
                    columns={"fee": "fee_open", "available": "available_open"})
                opens.append(op)
                x = x[x.snap.fillna("close") != "open"]
            parts.append(x[["date", "symbol", "fee", "available"]])
    if not parts:
        return pd.DataFrame(columns=["date", "symbol", "fee", "available"])
    df = pd.concat(parts, ignore_index=True)
    df["date"] = pd.to_datetime(df.date.astype(str).str[:10])
    df["fee"] = pd.to_numeric(df.fee, errors="coerce")
    df["available"] = pd.to_numeric(df.available.astype(str).str.replace(">", "", regex=False), errors="coerce")
    df = df.drop_duplicates(["date", "symbol"], keep="last")
    if opens:   # shares available / fee at the ~09:35 New York snapshot, where taken (from 11 Dec 2026)
        op = pd.concat(opens, ignore_index=True)
        op["date"] = pd.to_datetime(op.date.astype(str).str[:10])
        for c in ("fee_open", "available_open"):
            op[c] = pd.to_numeric(op[c].astype(str).str.replace(">", "", regex=False), errors="coerce")
        df = df.merge(op.drop_duplicates(["date", "symbol"], keep="last"), on=["date", "symbol"], how="outer")
        miss = df.fee.isna() & df.available.isna()   # open taken, night file not in yet: use the open values
        df.loc[miss, "fee"] = df.loc[miss, "fee_open"]
        df.loc[miss, "available"] = df.loc[miss, "available_open"]
    return df.sort_values(["symbol", "date"]).reset_index(drop=True)
