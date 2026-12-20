"""Reference data for research families (research data upgrade, James 12 Dec 2026). All point-in-time: a value is only
used from the session AFTER it became public, so no family can see it early.

Sources (branch research-data, filled by the hand-run "Research backfill (SEC history)" workflow, parts facts,sic,sp500):
- sec/facts/<concept>.csv.gz   first-filed XBRL values (see research/news_history/fundamentals_backfill.py)
- sec/sic.csv.gz               SIC sector codes
- index/sp500_members.csv      S&P 500 membership spells
Plus, computed here: SSR (short-sale restriction, SEC Rule 201) flags from daily bars, an approximate Russell rank
from SEC shares x price, and a nightly snapshot of the broker's listed universe (reports/universe/<date>.csv.gz).

Use:
    import refdata as rd
    rev = rd.fact(mkt, "Revenues", period="q")     # [T, N] latest quarterly revenue known by each close
    sp = rd.sp500(mkt)                               # [T, N] bool, member on that day
    sec2 = rd.sector(mkt, digits=2)                  # [N] int, 0 = unknown
    ssr = rd.ssr(mkt)                                # [T, N] bool, SSR in force for the whole session t
"""
from __future__ import annotations

import gzip
import io
import json
import os
import subprocess
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
try:
    from data import CACHE
except Exception:                                   # pragma: no cover
    CACHE = Path.home() / ".cache" / "autolab"
_MEMO: dict = {}

# concept groups: a family can ask for "revenue" and get the first tag a company uses
ALIASES = {
    "revenue": ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"],
    "long_debt": ["LongTermDebt", "LongTermDebtNoncurrent"],
    "deferred_revenue": ["ContractWithCustomerLiabilityCurrent", "DeferredRevenueCurrent",
                         "ContractWithCustomerLiability", "DeferredRevenue"],
    "cost_of_sales": ["CostOfRevenue", "CostOfGoodsAndServicesSold"],
}


def _rd_file(path: str) -> bytes:
    """A file from origin/research-data, cached on disk (refetched when older than a day)."""
    dest = CACHE / "research-data" / path
    if dest.exists() and (pd.Timestamp.now().timestamp() - dest.stat().st_mtime) < 86400:
        return dest.read_bytes()
    subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "research-data"], capture_output=True, timeout=300)
    r = subprocess.run(["git", "-C", str(REPO), "show", f"origin/research-data:{path}"], capture_output=True, timeout=300)
    if r.returncode != 0:
        if dest.exists():
            return dest.read_bytes()
        raise FileNotFoundError(f"research-data:{path} not found (run the backfill workflow with parts facts,sic,sp500)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(r.stdout)
    return r.stdout


def _memo(mkt, key, fn):
    k = (id(mkt), mkt.T, mkt.N, key)
    if k not in _MEMO:
        _MEMO[k] = fn()
    return _MEMO[k]


def _known_from(mkt, filed: pd.Series) -> np.ndarray:
    """Session index from which a filing is usable: the session after its filing date (filing times are not in the
    facts file, so a same-day after-close filing can't leak)."""
    dd = mkt.dates.values.astype("datetime64[D]")
    return np.searchsorted(dd, pd.to_datetime(filed).values.astype("datetime64[D]"), side="right")


def facts_table(concept: str) -> pd.DataFrame:
    raw = _rd_file(f"sec/facts/{concept}.csv.gz")
    return pd.read_csv(io.BytesIO(raw), compression="gzip", dtype={"ticker": str})


def fact(mkt, concept: str, period: str = "any") -> np.ndarray:
    """[T, N] float: the latest value of `concept` (or an ALIASES group) filed before each session, forward-filled.
    period: "q" quarterly flows (75-105 days), "a" annual flows, "any" (use for balances and cover-page items)."""
    def build():
        names = ALIASES.get(concept, [concept])
        frames = []
        for pri, c in enumerate(names):
            try:
                df = facts_table(c)
            except FileNotFoundError:
                continue
            df["pri"] = pri
            frames.append(df)
        if not frames:
            raise FileNotFoundError(f"no facts file for {concept}")
        df = pd.concat(frames)
        if period != "any":
            span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
            df = df[(span <= 105) if period == "q" else (span >= 340)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)].copy()
        df["t"] = _known_from(mkt, df["filed"])
        df = df[df["t"] < mkt.T]
        # one value per stock per session: the latest period end, then the preferred tag
        df = df.sort_values(["ticker", "t", "end", "pri"], ascending=[True, True, True, False])
        df = df.drop_duplicates(["ticker", "t"], keep="last")
        out = np.full((mkt.T, mkt.N), np.nan)
        out[df["t"].to_numpy(), df["ticker"].map(col).to_numpy()] = df["val"].to_numpy("float64")
        return pd.DataFrame(out).ffill().to_numpy("float64")
    return _memo(mkt, ("fact", concept, period), build)


def sic_table() -> pd.DataFrame:
    return pd.read_csv(io.BytesIO(_rd_file("sec/sic.csv.gz")), compression="gzip", dtype=str)


def sector(mkt, digits: int = 2) -> np.ndarray:
    """[N] int SIC code cut to `digits` (2 = major group, e.g. 28 chemicals/pharma, 73 business services); 0 unknown.
    Today's code (SIC codes rarely change)."""
    def build():
        df = sic_table()
        m = {}
        for _, r in df.iterrows():
            code = int(r["sic"]) if str(r["sic"]).isdigit() else 0
            for t in {r.get("ticker") or ""} | set(str(r.get("tickers") or "").split("|")):
                if t and t not in m:
                    m[t] = code
        div = 10 ** (4 - digits)
        return np.array([m.get(c, 0) // div for c in mkt.cols], dtype=int)
    return _memo(mkt, ("sector", digits), build)


def sp500(mkt) -> np.ndarray:
    """[T, N] bool: S&P 500 member that session (spells from Wikipedia's change table; before its first recorded change
    a ticker in an open-start spell counts as a member). Ticker reuse is not handled: check odd hits."""
    def build():
        df = pd.read_csv(io.BytesIO(_rd_file("index/sp500_members.csv")), dtype=str).fillna("")
        col = {c: i for i, c in enumerate(mkt.cols)}
        dd = mkt.dates.values.astype("datetime64[D]")
        out = np.zeros((mkt.T, mkt.N), bool)
        for _, r in df.iterrows():
            n = col.get(r["ticker"])
            if n is None:
                continue
            a = np.searchsorted(dd, np.datetime64(r["start"])) if r["start"] else 0
            b = np.searchsorted(dd, np.datetime64(r["end"])) if r["end"] else mkt.T
            out[a:b, n] = True
        return out
    return _memo(mkt, "sp500", build)


def russell_rank(mkt) -> np.ndarray:
    """[T, N] float: approximate Russell 3000E rank by market cap (1 = biggest), rebuilt each year like FTSE Russell:
    ranked on the last session of April (SEC shares x raw close), in force from the session after the fourth Friday
    of June until the next one. Approximation: no float adjustment, no banding, US-listed common stocks in the panel
    only. Ranks 1-1000 ~ Russell 1000, 1001-3000 ~ Russell 2000."""
    def build():
        import sec_shares
        sh = sec_shares.load(mkt)
        cap = sh * mkt.rc
        dates = pd.DatetimeIndex(mkt.dates)
        out = np.full((mkt.T, mkt.N), np.nan)
        for y in sorted(set(dates.year)):
            apr = np.flatnonzero((dates.year == y) & (dates.month == 4))
            if not len(apr):
                continue
            june = pd.date_range(f"{y}-06-01", f"{y}-06-30", freq="W-FRI")
            if len(june) < 4:
                continue
            start = int(np.searchsorted(dates, june[3], side="right"))
            nxt = pd.date_range(f"{y + 1}-06-01", f"{y + 1}-06-30", freq="W-FRI")
            end = int(np.searchsorted(dates, nxt[3], side="right")) if len(nxt) >= 4 else mkt.T
            c = cap[apr[-1]]
            ok = np.isfinite(c) & (c > 0)
            rank = np.full(mkt.N, np.nan)
            order = np.argsort(-np.where(ok, c, -np.inf))
            rank[order[:ok.sum()]] = np.arange(1, ok.sum() + 1)
            out[start:end] = rank
        return out
    return _memo(mkt, "russell_rank", build)


def threshold_table() -> pd.DataFrame:
    """Exchange Regulation SHO threshold lists (research-data fails/threshold.csv.gz): date, symbol, market."""
    return pd.read_csv(io.BytesIO(_rd_file("fails/threshold.csv.gz")), compression="gzip", dtype=str)


def threshold_list(mkt) -> np.ndarray:
    """[T, N] bool: on an exchange threshold list published on the evening of session t (10,000+ shares and 0.5% of the
    share count undelivered for 5 settlement days in a row). Known only AFTER the close of t: trade it from t+1."""
    def build():
        df = threshold_table()
        col = {c: i for i, c in enumerate(mkt.cols)}
        dd = mkt.dates.values.astype("datetime64[D]")
        d = pd.to_datetime(df["date"]).values.astype("datetime64[D]")
        t = np.searchsorted(dd, d)
        n = df["symbol"].map(col)
        ok = n.notna().values & (t < mkt.T)
        ok[ok] &= dd[t[ok]] == d[ok]
        out = np.zeros((mkt.T, mkt.N), bool)
        out[t[ok], n[ok].astype(int).values] = True
        return out
    return _memo(mkt, "threshold_list", build)


def ftd_table() -> pd.DataFrame:
    """SEC fails-to-deliver rows of 10,000+ shares (research-data fails/ftd_<year>.csv.gz): settle_date, symbol, fails,
    price, known (a cautious first usable date; the SEC posts each half month two to five weeks late)."""
    subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "research-data"], capture_output=True, timeout=300)
    ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "--name-only", "origin/research-data", "fails/"],
                        capture_output=True, text=True, timeout=300).stdout.split()
    files = sorted(f for f in ls if f.startswith("fails/ftd_"))
    if not files:
        raise FileNotFoundError("research-data:fails/ftd_<year>.csv.gz not found (run the backfill workflow with parts ftd,threshold)")
    return pd.concat([pd.read_csv(io.BytesIO(_rd_file(f)), compression="gzip") for f in files], ignore_index=True)


def ftd_peak(mkt) -> np.ndarray:
    """[T, N] float: the largest fails-to-deliver balance (shares) in the newest half-month file that was public by
    the close of session t. 0 when the stock had no 10,000+ share row in that file; NaN before the first file."""
    def build():
        df = ftd_table()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["symbol"].isin(col)]
        g = df.groupby(["known", "symbol"])["fails"].max().reset_index()
        dd = mkt.dates.values.astype("datetime64[D]")
        knowns = np.array(sorted(g["known"].unique()))
        starts = np.searchsorted(dd, knowns.astype("datetime64[D]"))          # first session on or after `known`
        out = np.full((mkt.T, mkt.N), np.nan)
        for k, a, b in zip(knowns, starts, list(starts[1:]) + [mkt.T]):
            if a >= mkt.T or b <= a:
                continue
            row = np.zeros(mkt.N)
            sub = g[g["known"] == k]
            row[sub["symbol"].map(col).values] = sub["fails"].values
            out[a:b] = row
        return out
    return _memo(mkt, "ftd_peak", build)


def ssr(mkt) -> np.ndarray:
    """[T, N] bool: the SEC Rule 201 short-sale restriction is in force for ALL of session t, because the stock traded
    10%+ below the prior close on session t-1 (it then lasts the rest of t-1 and all of t). Shorts entered at t's open
    can only be sold above the best bid: fills at the open are doubtful. A trigger during session t itself (unknown at
    the open) is in ssr_intraday()."""
    def build():
        pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
        with np.errstate(invalid="ignore"):
            hit = np.nan_to_num(mkt.l / pc - 1) <= -0.10
        out = np.zeros_like(hit)
        out[1:] = hit[:-1]
        return out
    return _memo(mkt, "ssr", build)


def ssr_intraday(mkt) -> np.ndarray:
    """[T, N] bool: SSR triggered during session t (low 10%+ under the prior close)."""
    def build():
        pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
        with np.errstate(invalid="ignore"):
            return np.nan_to_num(mkt.l / pc - 1) <= -0.10
    return _memo(mkt, "ssr_intraday", build)


def snapshot_universe(day: str | None = None) -> Path | None:
    """Save today's broker universe (Alpaca assets, every status) to reports/universe/<date>.csv.gz, once a day, so
    names that later delist never drop out of the panel again. push_data.py carries it to branch autolab-data."""
    import requests
    day = day or date.today().isoformat()
    dest = HERE / "reports" / "universe" / f"{day}.csv.gz"
    if dest.exists():
        return dest
    key, sec = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not key or not sec:
        return None
    r = requests.get("https://paper-api.alpaca.markets/v2/assets", params={"asset_class": "us_equity"},
                     headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}, timeout=120)
    r.raise_for_status()
    cols = ["symbol", "name", "exchange", "status", "tradable", "shortable", "easy_to_borrow", "marginable", "fractionable"]
    df = pd.DataFrame(r.json()).reindex(columns=cols)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(dest, "wt") as fh:
        df.sort_values("symbol").to_csv(fh, index=False)
    return dest


def universe_history() -> pd.DataFrame:
    """Every saved snapshot: symbol, first_seen, last_seen, last status (from reports/universe/ on this checkout)."""
    rows = []
    for p in sorted((HERE / "reports" / "universe").glob("*.csv.gz")):
        df = pd.read_csv(p, usecols=["symbol", "status"])
        df["day"] = p.name[:10]
        rows.append(df)
    if not rows:
        return pd.DataFrame(columns=["symbol", "first_seen", "last_seen", "status"])
    a = pd.concat(rows)
    g = a.groupby("symbol")
    return pd.DataFrame({"first_seen": g["day"].min(), "last_seen": g["day"].max(),
                         "status": g["status"].last()}).reset_index()


if __name__ == "__main__":                            # python research/autolab/refdata.py snapshot
    import sys
    if sys.argv[1:] == ["snapshot"]:
        print(snapshot_universe())
