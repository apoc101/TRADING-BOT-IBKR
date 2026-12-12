"""Stocks delisted since 2022 that the price panel misses (audit 11 Dec 2026, item 1; James approved).

Why: data.symbols() builds the universe from Alpaca's asset list, which keeps only NYSE/NASDAQ/AMEX/ARCA/BATS
listings. A stock that was delisted to OTC, or dropped from Alpaca's list, has no column, so the panel held only
~40 delistings from 2023 on against ~200 a year before. Tests on 2023-26 therefore saw survivors only.

Source of the ticker list: the FINRA daily short-volume files on branch research-data (finra/shvol_<year>.csv.gz).
They cover exchange-listed (NMS) stocks only, so every symbol in them was listed while it appears there.

Steps
1. `python research/autolab/delisted.py list`  (any time; reads GitHub only, no Alpaca)
   - symbols that stopped printing 10+ days before the newest FINRA date, ticker [A-Z]{1,5}, 20+ days of prints,
     not already a panel column;
   - reused tickers: a gap of 60+ sessions inside a symbol's FINRA history means two issuers shared it -> dropped;
   - operating companies only: the ticker must appear in our SEC 8-K/insider/old-ticker observations within its
     FINRA life (gives the CIK); names from the SEC forms file; funds, SPAC shells, units, warrants, rights and
     preferreds dropped by data._FUND; TJX never;
   writes research/autolab/delisted_symbols.csv (symbol, first, last, days, cik, name).
2. `python research/autolab/delisted.py add`  (ONLY outside US market hours: shares the paper bots' Alpaca key)
   fetches full adjusted + raw daily bars for those symbols from data.START, keeps those that reach the usual
   $1m 20-day median dollar volume, adds them as columns and saves the panel (cache + shared copy).
data.symbols() also reads delisted_symbols.csv, so the monthly full download keeps them.
"""
from __future__ import annotations

import io
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "delisted_symbols.csv"
FINRA_CACHE = Path.home() / ".cache" / "autolab" / "finra"
YEARS = range(2018, pd.Timestamp.now().year + 1)   # 2018+ so earlier issuers of a reused ticker show as gaps


def _gh_raw(path: str) -> bytes:
    return subprocess.run(["gh", "api", f"repos/apoc101/trading-bot-ibkr/contents/{path}?ref=research-data",
                           "-H", "Accept: application/vnd.github.raw"], check=True, capture_output=True).stdout


def finra() -> pd.DataFrame:
    FINRA_CACHE.mkdir(parents=True, exist_ok=True)
    frames = []
    for y in YEARS:
        p = FINRA_CACHE / f"shvol_{y}.csv.gz"
        if not p.exists() or y == pd.Timestamp.now().year:
            p.write_bytes(_gh_raw(f"finra/shvol_{y}.csv.gz"))
        f = pd.read_csv(p, dtype={"symbol": str}, usecols=["date", "symbol", "total_volume"])
        frames.append(f)
    f = pd.concat(frames, ignore_index=True)
    f["date"] = pd.to_datetime(f["date"].astype(str))
    return f


def _sec_obs() -> pd.DataFrame:
    """(ticker, cik, date) observations: what ticker a CIK used when."""
    c = Path.home() / ".cache" / "autolab" / "sec"
    obs = []
    k = pd.read_csv(c / "sec_8k.csv.gz", usecols=["cik", "ticker", "filing_date"])
    obs.append(k.rename(columns={"filing_date": "date"}))
    i = pd.read_csv(c / "insider.csv.gz", usecols=["cik", "ticker", "filing_date"])
    obs.append(i.rename(columns={"filing_date": "date"}))
    o = pd.read_csv(c / "tickers_old.csv.gz")
    obs.append(o.rename(columns={"last_seen": "date"}))
    obs = pd.concat(obs, ignore_index=True).dropna()
    obs["ticker"] = obs["ticker"].astype(str).str.strip('"').str.upper()
    obs["date"] = pd.to_datetime(obs["date"], errors="coerce")
    return obs.dropna()


def _names() -> dict:
    c = Path.home() / ".cache" / "autolab" / "sec_forms"
    names = {}
    for p in sorted(c.glob("forms-20*.csv.gz")):
        f = pd.read_csv(p, usecols=["cik", "company"]).dropna()
        names.update(dict(zip(f["cik"].astype(int), f["company"].astype(str))))   # newest name wins
    t = pd.read_csv(Path.home() / ".cache" / "autolab" / "sec" / "tickers.csv.gz")
    for cik, n in zip(t["cik"], t["name"]):
        names.setdefault(int(cik), str(n))
    return names


def build_list(panel_cols: set) -> pd.DataFrame:
    from data import EXCLUDE, _FUND
    f = finra()
    f = f[f["symbol"].str.fullmatch(r"[A-Z]{1,5}", na=False)]
    sessions = np.sort(f["date"].unique())
    pos = {d: i for i, d in enumerate(sessions)}
    f["s"] = f["date"].map(pos)
    end = sessions[-1]
    def seg_start(s):
        """First session of the symbol's LAST run without a 60+ session gap (thin stocks skip a few days in the
        FINRA files; a 60+ session gap = the ticker passed to a new issuer)."""
        x = np.sort(s.to_numpy())
        cut = np.flatnonzero(np.diff(x) >= 60)
        return int(x[cut[-1] + 1]) if len(cut) else int(x[0])
    g = f.groupby("symbol").agg(first_any=("date", "min"), last=("date", "max"), s0=("s", seg_start))
    g["first"] = sessions[g["s0"].to_numpy()]
    g["days"] = f.merge(g[["s0"]], left_on="symbol", right_index=True).query("s >= s0").groupby("symbol").size()
    g = g[(g["last"] < end - pd.Timedelta(days=10)) & (g["last"] >= pd.Timestamp("2022-01-01")) & (g["days"] >= 20)
          & ~g.index.isin(panel_cols) & ~g.index.isin(EXCLUDE)]
    log = {"stopped_2022_on": len(g)}
    reused = g["first"] > g["first_any"]
    log["reused_trimmed_to_last_issuer"] = int(reused.sum())
    # valid_from: bars before it belong to an earlier issuer (blanked); None = whole history is this issuer
    # (FINRA starts 2018, so a pre-2018 issuer cannot be seen)
    g["valid_from"] = [f.date() if r else None for f, r in zip(g["first"], reused)]
    g = g.drop(columns=["first_any", "s0"])
    obs = _sec_obs()
    obs = obs[obs["ticker"].isin(g.index)]
    m = obs.merge(g[["first", "last"]], left_on="ticker", right_index=True)
    m = m[(m["date"] >= m["first"] - pd.Timedelta(days=400)) & (m["date"] <= m["last"] + pd.Timedelta(days=200))]
    cik = m.groupby("ticker")["cik"].agg(lambda s: int(s.mode().iloc[0]))
    g = g.join(cik.rename("cik"), how="inner")
    log["with_sec_filer"] = len(g)
    names = _names()
    g["name"] = [names.get(int(c), "") for c in g["cik"]]
    fund = g["name"].apply(lambda n: bool(_FUND.search(n)))
    log["fund_or_shell_dropped"] = int(fund.sum())
    g = g[~fund]
    log["kept"] = len(g)
    print("delisted list:", log)
    g = g.reset_index().rename(columns={"index": "symbol"})
    g["first"] = g["first"].dt.date
    g["last"] = g["last"].dt.date
    return g.sort_values("symbol")


def add_to_panel():
    import pickle
    from data import CACHE, START, FIELDS, _fetch_many, save_shared, _prune_shared, us_market_open_now, _bars_end
    if us_market_open_now():
        sys.exit("US market hours: not fetching (paper bots share the Alpaca key)")
    path = CACHE / "panel.pkl"
    panel = pickle.loads(path.read_bytes())
    lst = pd.read_csv(OUT)
    vf = {r.symbol: pd.Timestamp(r.valid_from) for r in lst.itertuples() if isinstance(r.valid_from, str)}
    # earlier issuers of a reused ticker: blank columns already in the panel before valid_from
    for s, t in vf.items():
        if s in panel["close"].columns:
            for k in FIELDS:
                panel[k].loc[panel[k].index < t - pd.Timedelta(days=5), s] = np.nan
    syms = [s for s in lst["symbol"] if s not in panel["close"].columns]
    print(f"fetching {len(syms)} delisted symbols (adjusted + raw)", flush=True)
    end = _bars_end()
    adj = _fetch_many(syms, "all", START, end)
    raw = _fetch_many(syms, "raw", START, end)
    idx = panel["close"].index
    row = {np.datetime64(d.date()): i for i, d in enumerate(idx)}
    add = {}
    for s, (d, a) in adj.items():
        r = np.array([row.get(x, -1) for x in d]); ok = r >= 0
        col = {k: np.full(len(idx), np.nan, dtype="float32") for k in FIELDS}
        for j, k in enumerate(("open", "high", "low", "close", "volume")):
            col[k][r[ok]] = a[ok, j]
        if s in raw:
            d2, a2 = raw[s]
            r2 = np.array([row.get(x, -1) for x in d2]); ok2 = r2 >= 0
            col["rclose"][r2[ok2]] = a2[ok2, 3]
        if s in vf:
            pre = idx < vf[s] - pd.Timedelta(days=5)
            for k in FIELDS:
                col[k][pre] = np.nan
        dv = pd.Series(col["close"] * col["volume"]).rolling(20, min_periods=5).median().max()
        if dv >= 1e6:
            add[s] = col
    print(f"Alpaca served {len(adj)} of {len(syms)}; {len(add)} pass the $1m/day filter", flush=True)
    if not add:
        if vf:
            path.write_bytes(pickle.dumps(panel)); save_shared(panel); _prune_shared(str(idx[-1].date()))
        return
    names = sorted(add)
    for k in FIELDS:
        extra = pd.DataFrame(np.column_stack([add[s][k] for s in names]), index=idx, columns=names)
        panel[k] = pd.concat([panel[k], extra], axis=1).sort_index(axis=1).astype("float32")
    path.write_bytes(pickle.dumps(panel))
    save_shared(panel)
    _prune_shared(str(idx[-1].date()))
    lastv = panel["close"][names].apply(lambda s: s.last_valid_index())
    print("added by last trading year:", pd.Series([d.year for d in lastv.dropna()]).value_counts().sort_index().to_dict())
    (HERE / "reports" / "delisted_added.txt").write_text("\n".join(names) + "\n")


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd == "list":
        from data import symbols
        build_list(set(symbols(listed_only=True))).to_csv(OUT, index=False)   # Alpaca's listed universe, not the panel
        print("written", OUT)
    elif cmd == "add":
        add_to_panel()
