"""Compact daily feature files for researchers who can't reach R2 (the cloud research loop reads paper-log).

  <root>/pool/live/<date>.parquet      live recorder days: only the names with tick-by-tick trades that day (the hot
                                       names), all feature columns (Level 2 included), 1-minute bars
  <root>/pool/backfill/<date>.parquet  history backfill days: trade/quote features for that day's movers, 09:30-10:30

One immutable file per day (rewritten only if the source grew), so git history in paper-log stays small; the server
sync mirrors them to paper-log ``server/orderflow_pool/``. A day is typically well under 1 MB.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

KEEP = ["bar", "symbol", "mid", "ret", "fwd_1", "fwd_5", "fwd_15", "spread_bps", "l1_imb", "volume", "l1_updates",
        "n_trades", "trade_vol", "buy_vol", "sell_vol", "trade_imb", "vwap", "avg_size", "block_share", "speed",
        "max_speed", "ofi", "ofi_norm", "quote_updates", "bid_depth5", "ask_depth5", "depth_imb5", "depth_imb10",
        "book_levels"]


def _write(src: Path, dst: Path, hot_only: bool) -> bool:
    if not src.exists() or (dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime):
        return False
    f = pd.read_parquet(src)
    if f.empty:
        return False
    if hot_only and "n_trades" in f:
        hot = f.loc[f["n_trades"].fillna(0) > 0, "symbol"].unique()
        f = f[f["symbol"].isin(hot)]
    f = f[[c for c in KEEP if c in f.columns]]
    f.insert(0, "date", src.parent.name)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(".tmp")
    f.to_parquet(tmp, compression="zstd", index=False)
    tmp.rename(dst)
    return True


def export(root: Path | str) -> dict:
    root = Path(root)
    n = {"live": 0, "backfill": 0}
    for d in sorted(root.glob("20??-??-??")):
        n["live"] += _write(d / "features.parquet", root / "pool" / "live" / f"{d.name}.parquet", True)
    for d in sorted((root / "history").glob("20??-??-??")) if (root / "history").exists() else []:
        n["backfill"] += _write(d / "features.parquet", root / "pool" / "backfill" / f"{d.name}.parquet", False)
    return n
