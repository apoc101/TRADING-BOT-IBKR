"""Daily bar panel for the research loop (Alpaca SIP, free plan).

Downloads split/dividend-adjusted AND raw daily bars for every US common-stock
ticker Alpaca lists (active + inactive, so delisted names are kept, which
limits survivorship bias). Raw closes give the real share price for IBKR
Tiered per-share fees and let us detect splits (adjusted/raw ratio jumps).

Cache: $AUTOLAB_CACHE (default ~/.cache/autolab). One run takes ~40 min
from an empty cache (full re-download: adjusted history shifts after every split).
"""
from __future__ import annotations

import json
import os
import pickle
import re
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

START = "2016-01-01"
CACHE = Path(os.environ.get("AUTOLAB_CACHE", Path.home() / ".cache" / "autolab"))
EXCLUDE = {"TJX"}  # James works at TJX: never trade it, never test it.
# Spin-off / reused-ticker artefacts in Alpaca adjusted bars (see price-data notes).
BAD_DAYS = {("UA", "2016-04-08"), ("WRK", "2016-05-16"), ("EVHC", "2016-12-02"),
            ("TGNA", "2017-06-01"), ("EQT", "2018-11-13"), ("ARNC", "2020-04-01"),
            ("RTX", "2020-04-03")}


def _headers():
    return {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}


def symbols() -> list[str]:
    path = CACHE / "assets.json"
    if not path.exists() or time.time() - path.stat().st_mtime > 7 * 86400:
        assets = []
        for st in ("active", "inactive"):
            r = requests.get("https://paper-api.alpaca.markets/v2/assets",
                             params={"status": st, "asset_class": "us_equity"},
                             headers=_headers(), timeout=60)
            r.raise_for_status()
            assets += r.json()
        CACHE.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(assets))
    assets = json.loads(path.read_text())
    return sorted({a["symbol"] for a in assets
                   if re.fullmatch(r"[A-Z]{1,5}", a["symbol"])
                   and a["exchange"] in ("NYSE", "NASDAQ", "AMEX", "ARCA", "BATS")
                   and a["symbol"] not in EXCLUDE})


_FUND = re.compile(r"\b(ETF|ETFs|ETN|ETNs|Fund|ProShares|Direxion|iShares|SPDR|Invesco|VanEck|WisdomTree|"
                   r"2X|3X|Daily|Bull|Bear|Acquisition Corp\w*|Warrants?|Units?|Rights?|Preferred|Notes)\b", re.I)


def funds() -> set[str]:
    """Tickers that are funds, leveraged products, SPAC shells or non-common shares (by name).

    Stock-event ideas exclude them: a 3x fund "crashing 25%" is not company news.
    """
    assets = json.loads((CACHE / "assets.json").read_text())
    return {a["symbol"] for a in assets if _FUND.search(a.get("name") or "")}


def _fetch(chunk, adjustment, start, end):
    got = {s: [] for s in chunk}
    tok = None
    while True:
        p = {"symbols": ",".join(chunk), "timeframe": "1Day", "start": start, "end": end,
             "adjustment": adjustment, "feed": "sip", "limit": 10000}
        if tok:
            p["page_token"] = tok
        d = {}
        for _ in range(8):
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars",
                                 params=p, headers=_headers(), timeout=60)
                if r.status_code == 429:
                    time.sleep(5)
                    continue
                d = r.json()
                break
            except Exception:
                time.sleep(3)
        for s, bars in (d.get("bars") or {}).items():
            got[s] += [(b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = d.get("next_page_token")
        if not tok:
            break
    # compact arrays straight away: python tuples for 13k tickers need >20 GB
    out = {}
    for s, v in got.items():
        if v:
            out[s] = (np.array([b[0] for b in v], dtype="datetime64[D]"),
                      np.array([b[1:] for b in v], dtype="float32"))
    return out


def download(adjustment: str, end: str | None = None, workers: int = 6) -> dict:
    """Full re-download (adjusted history changes after every split, so no append)."""
    end = end or pd.Timestamp.now('UTC').strftime("%Y-%m-%dT00:00:00Z")
    syms = symbols()
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    out = {}
    with ThreadPoolExecutor(workers) as ex:
        for j, g in enumerate(ex.map(lambda c: _fetch(c, adjustment, START, end), chunks)):
            out.update(g)
            if j % 20 == 0:
                print(f"  {adjustment}: {j}/{len(chunks)} chunks", flush=True)
    return out


def _wide(bars: dict, field: int) -> pd.DataFrame:
    days = np.unique(np.concatenate([d for d, _ in bars.values()]))
    syms = sorted(bars)
    out = np.full((len(days), len(syms)), np.nan, dtype="float32")
    for j, s in enumerate(syms):
        d, a = bars[s]
        out[np.searchsorted(days, d), j] = a[:, field - 1]
    return pd.DataFrame(out, index=pd.to_datetime(days), columns=syms)


def build_panel(max_age_days: float = 1.0) -> dict:
    """Return dict of wide DataFrames: open, high, low, close, volume (adjusted), rclose (raw)."""
    path = CACHE / "panel.pkl"
    if path.exists() and time.time() - path.stat().st_mtime < max_age_days * 86400:
        return pickle.loads(path.read_bytes())
    CACHE.mkdir(parents=True, exist_ok=True)
    adj = download("all")
    raw = download("raw")
    panel = {k: _wide(adj, i) for k, i in
             (("open", 1), ("high", 2), ("low", 3), ("close", 4), ("volume", 5))}
    panel["rclose"] = _wide(raw, 4).reindex_like(panel["close"])
    for s, d in BAD_DAYS:
        if s in panel["close"].columns and pd.Timestamp(d) in panel["close"].index:
            for k in panel:
                panel[k].loc[pd.Timestamp(d), s] = np.nan
    # Drop tickers that never trade >= $1m/day (no use to any rule, saves memory).
    dv = (panel["close"] * panel["volume"]).rolling(20, min_periods=5).median()
    keep = dv.max() >= 1e6
    panel = {k: v.loc[:, keep].astype("float32") for k, v in panel.items()}
    path.write_bytes(pickle.dumps(panel))
    return panel


if __name__ == "__main__":
    p = build_panel(max_age_days=0)
    print({k: v.shape for k, v in p.items()})
