"""Download 15-minute bars only for the days the candidate could trade, so the run fits in about an hour.

Why: Alpaca returns about 1,000 bars a request and includes pre- and after-market bars (~64 a day), so the
full 769-symbol, 10-year 15-minute history is ~140,000 requests (6+ hours at 200 a minute).

A day is fetched for a stock when (all known the evening before, except the range test):
  - eligible under the rulebook and score at the previous close >= --min-score (70 by default), and
  - that day's high-to-low range is 2.5% or more. This is a safe pre-filter, not look-ahead in the
    test itself: a 15-minute close 2.5% below the session VWAP is impossible otherwise, because the
    VWAP is never above the day's high and a close is never below the day's low.
  - --sample-below FRACTION also fetches that share of the other qualifying days (scores under the
    threshold), chosen at random with a fixed seed, so score bands can still be compared.
SPY is fetched in full (it drives the market filter).

Writes data/cache/alpaca/15Min/<SYMBOL>.parquet (same layout as 1_download.py; existing files are kept,
new days are merged in). Needs data/cache/alpaca/daily.pkl from 1_download.py.

Usage: python research/alpaca/1b_download_signal_days.py [--min-score 70] [--sample-below 0.0]
"""
from __future__ import annotations

import argparse
import pickle
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from tradebot.config import load_rulebook  # noqa: E402
from tradebot.scoring.engine import build_panel  # noqa: E402

import importlib  # noqa: E402
dl = importlib.import_module("1_download")

OUT = ROOT / "data" / "cache" / "alpaca" / "15Min"
_lock = threading.Lock()


def target_days(min_score: float, sample_below: float, start: str) -> dict[str, list[pd.Timestamp]]:
    daily = pickle.load(open(OUT.parent / "daily.pkl", "rb"))
    p = build_panel(daily, load_rulebook())
    sc = p.score.shift(1).loc[start:]
    el = p.eligible.shift(1, fill_value=False).reindex(sc.index).fillna(False).astype(bool)
    rng = ((daily["High"] - daily["Low"]) / daily["High"] >= 0.025).reindex(index=sc.index, columns=sc.columns)
    base = el & rng.fillna(False).astype(bool) & sc.notna()
    want = base & (sc >= min_score)
    if sample_below > 0:
        r = pd.DataFrame(np.random.default_rng(7).random(sc.shape), index=sc.index, columns=sc.columns)
        want |= base & (sc < min_score) & (r < sample_below)
    return {s: list(want.index[want[s]]) for s in want.columns if want[s].any()}


def windows(days: list[pd.Timestamp], span_days: int = 12) -> list[tuple[pd.Timestamp, pd.Timestamp]]:
    """Group dates into requests covering at most span_days calendar days (about 1,000 bars)."""
    out, a, b = [], None, None
    for d in days:
        if a is None:
            a = b = d
        elif (d - a).days < span_days:
            b = d
        else:
            out.append((a, b))
            a = b = d
    if a is not None:
        out.append((a, b))
    return out


def fetch_symbol(sym: str, days: list[pd.Timestamp]) -> int:
    f = OUT / f"{sym}.parquet"
    have = pd.read_parquet(f) if f.exists() else None
    have_days = set(have["t"].dt.tz_localize(None).dt.normalize()) if have is not None and len(have) else set()
    days = [d for d in days if d not in have_days]
    if not days:
        return 0
    keep = set(days)
    parts = []
    for a, b in windows(days):
        df = dl.bars([dl.to_alpaca(sym)], "15Min", str(a.date()), str((b + pd.Timedelta(days=1)).date()))
        if len(df):
            df["t"] = df["t"].dt.tz_convert("America/New_York")
            tod = df["t"].dt.hour * 60 + df["t"].dt.minute
            df = df[(tod >= 570) & (tod < 960) & df["t"].dt.tz_localize(None).dt.normalize().isin(keep)]
            parts.append(df.drop(columns="symbol"))
    new = pd.concat(parts) if parts else pd.DataFrame()
    if have is not None and len(have):
        new = pd.concat([have, new]) if len(new) else have
    if len(new):
        new = new.astype({k: "float32" for k in ["o", "h", "l", "c", "vw"]} | {"v": "float64"})
        new = new.drop_duplicates("t").sort_values("t").reset_index(drop=True)
    new.to_parquet(f)
    return len(windows(days))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-score", type=float, default=70)
    ap.add_argument("--sample-below", type=float, default=0.0)
    ap.add_argument("--start", default="2016-01-01")
    ap.add_argument("--end", default="2026-11-20")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if not (OUT / "SPY.parquet").exists():
        dl.main.__globals__["sys"].argv = ["x", "--symbols", "SPY", "--skip-daily", "--start", a.start, "--end", a.end]
        dl.main()
    todo = target_days(a.min_score, a.sample_below, a.start)
    n_req = sum(len(windows(v)) for v in todo.values())
    print(f"{len(todo)} symbols, {sum(map(len, todo.values()))} stock-days, about {n_req} requests", flush=True)
    t0, done = time.time(), [0, 0]

    def job(item):
        r = fetch_symbol(*item)
        with _lock:
            done[0] += 1
            done[1] += r
            if done[0] % 50 == 0:
                el = time.time() - t0
                print(f"{done[0]}/{len(todo)} symbols, {done[1]} requests, {el / 60:.1f} min", flush=True)

    with ThreadPoolExecutor(3) as ex:          # the shared limiter in 1_download.get keeps it under 200 a minute
        list(ex.map(job, sorted(todo.items())))
    print("finished", flush=True)


if __name__ == "__main__":
    main()
