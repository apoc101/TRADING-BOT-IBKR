"""Daily bar panel for the research loop (Alpaca SIP, free plan).

Downloads split/dividend-adjusted AND raw daily bars for every US common-stock
ticker Alpaca lists (active + inactive, so delisted names are kept, which
limits survivorship bias). Raw closes give the real share price for IBKR
Tiered per-share fees and let us detect splits (adjusted/raw ratio jumps).

Cache: $AUTOLAB_CACHE (default ~/.cache/autolab), with a shared copy in project files
`autolab/cache/` that other threads can read. Download outside US market hours: the
paper bots share the same 200-requests-a-minute Alpaca key. A full download takes ~40 min
and happens once a month; in between, update_panel() appends new days in 2-3 minutes and
re-downloads only the stocks whose adjusted history changed (split or dividend).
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


def symbols(listed_only: bool = False) -> list[str]:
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
    listed = {a["symbol"] for a in assets
              if re.fullmatch(r"[A-Z]{1,5}", a["symbol"])
              and a["exchange"] in ("NYSE", "NASDAQ", "AMEX", "ARCA", "BATS")
              and a["symbol"] not in EXCLUDE}
    if listed_only:
        return sorted(listed)
    # Stocks delisted since 2022 that Alpaca's list drops (audit 11 Dec; built by delisted.py from FINRA files)
    dl = Path(__file__).with_name("delisted_symbols.csv")
    if dl.exists():
        listed |= set(pd.read_csv(dl)["symbol"].astype(str)) - EXCLUDE
    return sorted(listed)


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
        d = None
        for attempt in range(12):
            try:
                r = requests.get("https://data.alpaca.markets/v2/stocks/bars",
                                 params=p, headers=_headers(), timeout=60)
                if r.status_code == 429:
                    time.sleep(5)
                    continue
                r.raise_for_status()
                d = r.json()
                break
            except Exception:
                time.sleep(3 * (attempt + 1))
        if d is None:          # never drop a chunk silently: a gap here would look like delistings
            raise RuntimeError(f"Alpaca daily bars failed after retries for {chunk[0]}..{chunk[-1]} ({adjustment})")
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


SHARED = Path(os.environ.get("AUTOLAB_SHARED", "/mnt/project-files/autolab/cache/"))
FIELDS = ("open", "high", "low", "close", "volume", "rclose")


def save_shared(panel: dict):
    """Copy for other threads and later runs: one compressed file per field (the mount caps file size)."""
    try:
        SHARED.mkdir(parents=True, exist_ok=True)
        c = panel["close"]
        tag = str(c.index[-1].date())
        for k in FIELDS:
            np.savez_compressed(SHARED / f"panel-{tag}-{k}.npz", a=panel[k].to_numpy())
        np.savez_compressed(SHARED / f"panel-{tag}-index.npz", dates=c.index.values.astype("datetime64[D]"),
                            symbols=np.array(c.columns, dtype=str))   # written last: marks the set complete
        if (CACHE / "assets.json").exists():
            (SHARED / "assets.json").write_bytes((CACHE / "assets.json").read_bytes())
    except OSError as e:
        print("shared panel copy skipped:", e)


def load_shared(max_age_days: float):
    """Newest complete shared panel, if recent enough."""
    try:
        idx = sorted(SHARED.glob("panel-*-index.npz"))
        if not idx or time.time() - idx[-1].stat().st_mtime > max_age_days * 86400:
            return None
        tag = idx[-1].name[len("panel-"):-len("-index.npz")]
        i = np.load(idx[-1])
        dates, syms = pd.to_datetime(i["dates"]), list(i["symbols"])
        panel = {k: pd.DataFrame(np.load(SHARED / f"panel-{tag}-{k}.npz")["a"], index=dates, columns=syms) for k in FIELDS}
        if not (CACHE / "assets.json").exists() and (SHARED / "assets.json").exists():
            CACHE.mkdir(parents=True, exist_ok=True)
            (CACHE / "assets.json").write_bytes((SHARED / "assets.json").read_bytes())
        return panel
    except (OSError, KeyError, ValueError) as e:
        print("shared panel not usable:", e)
        return None


def _finish(panel: dict) -> dict:
    """Blank known bad days, drop tickers that never trade $1m a day, store as float32."""
    for s, d in BAD_DAYS:
        if s in panel["close"].columns and pd.Timestamp(d) in panel["close"].index:
            for k in panel:
                panel[k].loc[pd.Timestamp(d), s] = np.nan
    # Drop tickers whose 20-day median dollar volume never reaches $1m (no use to any rule here, saves
    # memory). This removes ~600 listed micro-caps/new listings (e.g. EVRL): micro-float research needs its own data.
    dv = (panel["close"] * panel["volume"]).rolling(20, min_periods=5).median()
    keep = dv.max() >= 1e6
    return {k: v.loc[:, keep].astype("float32") for k, v in panel.items()}


def _full_download() -> dict:
    adj = download("all")
    raw = download("raw")
    panel = {k: _wide(adj, i) for k, i in
             (("open", 1), ("high", 2), ("low", 3), ("close", 4), ("volume", 5))}
    panel["rclose"] = _wide(raw, 4).reindex_like(panel["close"])
    return _finish(panel)


def _bars_end() -> str:
    """Latest moment the free SIP feed will serve: today's bar only once the US session has closed."""
    ny = pd.Timestamp.now("America/New_York")
    if ny.weekday() < 5 and (ny.hour, ny.minute) >= (16, 20):
        return (pd.Timestamp.now("UTC") - pd.Timedelta(minutes=16)).strftime("%Y-%m-%dT%H:%M:%SZ")
    return pd.Timestamp.now("UTC").strftime("%Y-%m-%dT00:00:00Z")


def us_market_open_now() -> bool:
    ny = pd.Timestamp.now("America/New_York")
    return ny.weekday() < 5 and (9, 0) <= (ny.hour, ny.minute) < (16, 20)


def _fetch_many(syms, adjustment, start, end, workers=4) -> dict:
    out = {}
    chunks = [syms[i:i + 100] for i in range(0, len(syms), 100)]
    with ThreadPoolExecutor(workers) as ex:
        for g in ex.map(lambda c: _fetch(c, adjustment, start, end), chunks):
            out.update(g)
    return out


def update_panel(panel: dict, end: str | None = None, verbose: bool = True) -> tuple[dict, dict]:
    """Append the days since the panel's last day instead of re-downloading ten years (James, 5 Dec 2026).

    1. Fetch only the last few days (adjusted and raw) for every ticker: ~270 requests, 2-3 minutes.
    2. A split or dividend rewrites a stock's whole adjusted history. Those stocks are found by comparing the
       freshly fetched adjusted closes with the stored ones on the overlapping days; only they are re-downloaded
       in full.
    3. Tickers not in the panel (new listings, or ones that used to trade under $1m a day) are fetched in full
       once they trade $1m in a day, and kept if they pass the usual $1m filter.
    Returns (panel, stats).
    """
    end = end or _bars_end()
    last = panel["close"].index[-1]
    start = (last - pd.Timedelta(days=7)).strftime("%Y-%m-%dT00:00:00Z")
    syms = symbols()
    adj = _fetch_many(syms, "all", start, end)
    raw = _fetch_many(syms, "raw", start, end)
    days = np.unique(np.concatenate([d for d, _ in adj.values()])) if adj else np.array([], dtype="datetime64[D]")
    new_days = pd.to_datetime(days[days > np.datetime64(last.date())])
    stats = {"from": str(last.date()), "new_days": [str(d.date()) for d in new_days], "refetched": 0, "added": 0}
    if len(new_days) == 0:
        return panel, stats
    cols = list(panel["close"].columns)
    pos = {s: j for j, s in enumerate(cols)}
    old_idx = panel["close"].index
    idx = old_idx.append(new_days)
    T0, T1 = len(old_idx), len(idx)
    arr = {}
    for k in FIELDS:
        a = np.full((T1, len(cols)), np.nan, dtype="float32")
        a[:T0] = panel[k].to_numpy()
        arr[k] = a
    row = {np.datetime64(d.date()): i for i, d in enumerate(idx)}
    changed, cands = [], []
    for s, (d, a) in adj.items():
        j = pos.get(s)
        if j is None:
            if np.nanmax(a[:, 3] * a[:, 4]) >= 1e6:
                cands.append(s)
            continue
        r = np.array([row.get(x, -1) for x in d])
        old = (r >= 0) & (r < T0)
        if old.any():
            was = arr["close"][r[old], j]
            both = np.isfinite(was) & (was > 0)
            if both.any() and np.nanmax(np.abs(a[old, 3][both] / was[both] - 1)) > 3e-4:
                changed.append(s)
                continue
        new = r >= T0
        for f, k in enumerate(("open", "high", "low", "close", "volume")):
            arr[k][r[new], j] = a[new, f]
    for s, (d, a) in raw.items():
        j = pos.get(s)
        if j is not None:
            r = np.array([row.get(x, -1) for x in d])
            new = r >= T0
            arr["rclose"][r[new], j] = a[new, 3]
    todo = changed + cands
    extra = {}
    if todo:
        full_a = _fetch_many(todo, "all", START, end)
        full_r = _fetch_many(todo, "raw", START, end)
        for s in todo:
            if s not in full_a:
                continue
            d, a = full_a[s]
            r = np.array([row.get(x, -1) for x in d]); ok = r >= 0
            col = {k: np.full(T1, np.nan, dtype="float32") for k in FIELDS}
            for f, k in enumerate(("open", "high", "low", "close", "volume")):
                col[k][r[ok]] = a[ok, f]
            if s in full_r:
                d2, a2 = full_r[s]
                r2 = np.array([row.get(x, -1) for x in d2]); ok2 = r2 >= 0
                col["rclose"][r2[ok2]] = a2[ok2, 3]
            if s in pos:
                for k in FIELDS:
                    arr[k][:, pos[s]] = col[k]
                stats["refetched"] += 1
            else:
                dv = pd.Series(col["close"] * col["volume"]).rolling(20, min_periods=5).median().max()
                if dv >= 1e6:
                    extra[s] = col
    out = {k: pd.DataFrame(arr[k], index=idx, columns=cols) for k in FIELDS}
    if extra:
        names = sorted(extra)
        for k in FIELDS:
            add = pd.DataFrame(np.column_stack([extra[s][k] for s in names]), index=idx, columns=names)
            out[k] = pd.concat([out[k], add], axis=1).sort_index(axis=1)
        stats["added"] = len(names)
    for s, d in BAD_DAYS:
        if s in out["close"].columns and pd.Timestamp(d) in idx:
            for k in out:
                out[k].loc[pd.Timestamp(d), s] = np.nan
    out = {k: v.astype("float32") for k, v in out.items()}
    if verbose:
        print(f"panel update: +{len(new_days)} day(s) to {idx[-1].date()}, {stats['refetched']} stocks re-downloaded "
              f"after a split/dividend, {stats['added']} tickers added", flush=True)
    return out, stats


def _meta(write: dict | None = None) -> dict:
    p = CACHE / "panel_meta.json"
    m = {}
    for src in (p, SHARED / "panel_meta.json"):
        try:
            m = json.loads(src.read_text()); break
        except (OSError, ValueError):
            continue
    if write is not None:
        m.update(write)
        for dst in (p, SHARED / "panel_meta.json"):
            try:
                dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(json.dumps(m))
            except OSError:
                pass
    return m


def _prune_shared(keep_tag: str):
    """Keep only the newest panel set in project files (each set is ~300 MB)."""
    try:
        for f in SHARED.glob("panel-*-*.npz"):
            if not f.name.startswith(f"panel-{keep_tag}-"):
                f.unlink()
        for f in SHARED.glob("assets-*.json"):
            f.unlink()
    except OSError as e:
        print("prune skipped:", e)


FULL_EVERY_DAYS = 30      # safety net: a clean full download once a month
CHECK_EVERY_HOURS = 3     # don't ask Alpaca for new days more often than this


def build_panel(max_age_days: float = 1.0) -> dict:
    """Return dict of wide DataFrames: open, high, low, close, volume (adjusted), rclose (raw).

    Loads the cached panel and appends any new days (update_panel). A full download happens only when there is
    no panel at all or the last full download is over FULL_EVERY_DAYS old. Nothing is fetched while the US
    market is open (the paper bots share the Alpaca key). `max_age_days=0` forces a full download.
    """
    path = CACHE / "panel.pkl"
    panel = None
    if max_age_days > 0:
        if path.exists():
            panel = pickle.loads(path.read_bytes())
        shared = load_shared(1e9)
        if shared is not None and (panel is None or shared["close"].index[-1] > panel["close"].index[-1]):
            panel = shared                           # another session already refreshed it
    now = time.time()
    meta = _meta()
    CACHE.mkdir(parents=True, exist_ok=True)
    if us_market_open_now() and panel is not None:
        return panel
    if panel is None or now - meta.get("full_at", 0) > FULL_EVERY_DAYS * 86400:
        if panel is not None and "full_at" not in meta:
            _meta({"full_at": path.stat().st_mtime if path.exists() else now})    # first run with this code
        else:
            panel = _full_download()
            path.write_bytes(pickle.dumps(panel))
            save_shared(panel); _prune_shared(str(panel["close"].index[-1].date()))
            _meta({"full_at": now, "checked_at": now})
            return panel
    if now - meta.get("checked_at", 0) < CHECK_EVERY_HOURS * 3600:
        return panel
    before = panel["close"].index[-1]
    panel, stats = update_panel(panel)
    _meta({"checked_at": now, "last_update": stats})
    if panel["close"].index[-1] > before:
        path.write_bytes(pickle.dumps(panel))
        save_shared(panel); _prune_shared(str(panel["close"].index[-1].date()))
    elif not path.exists():
        path.write_bytes(pickle.dumps(panel))
    return panel


if __name__ == "__main__":
    p = build_panel(max_age_days=0)
    print({k: v.shape for k, v in p.items()})
