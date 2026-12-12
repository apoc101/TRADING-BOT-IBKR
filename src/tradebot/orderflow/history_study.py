"""Pooled tape evidence from the historical-ticks backfill (research only).

Every backfilled day (``<root>/history/<date>/``: tick-by-tick trades 09:30-10:30 and quotes 09:30-10:00 New York
for that day's biggest movers) goes through the same :func:`tradebot.orderflow.features.build` as the live recorder
and the hourly intraday engine, so the signals mean the same everywhere. No Level 2 exists in IBKR's history, so the
order-book signals (depth_imb5 and friends) still need live sessions.

For each signal and horizon it reports, across name-days:
  * mean per-name-day rank correlation with the next 1/5/15 minutes, its t-stat across name-days and across dates
    (dates are the honest unit: movers on the same day share the market),
  * the average next move when the signal is in its own name-day's top versus bottom fifth.
Writes ``history/study.json`` and ``history/study.md`` (mirrored to paper-log ``server/`` by the server sync).
Proposals only; a signal needs the research loop's usual gates before it means anything.
"""
from __future__ import annotations

import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.orderflow import features as F

SIGNALS = ["trade_imb", "ofi_norm", "block_share", "speed", "max_speed", "avg_size", "l1_imb", "spread_bps"]
HORIZONS = ["fwd_1", "fwd_5", "fwd_15"]


def day_features(d: Path) -> pd.DataFrame:
    """features.parquet for a history day, rebuilt when any part file is newer (more names arrived)."""
    out = d / "features.parquet"
    parts = list(d.glob("*/part-*.parquet"))
    if not parts:
        return pd.DataFrame()
    if out.exists() and out.stat().st_mtime >= max(p.stat().st_mtime for p in parts):
        f = pd.read_parquet(out)
        if "qspread_bps" in f or not list(d.glob("quotes/part-*.parquet")):
            return f                       # older caches (before the quoted spread column) are rebuilt below
    f = F.build(d)
    if not f.empty:
        f.to_parquet(out, compression="zstd", index=False)
    return f


def _t(x: pd.Series) -> float:
    x = x.dropna()
    if len(x) < 3 or x.std(ddof=1) == 0:
        return float("nan")
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))


def study(frames: dict[str, pd.DataFrame], min_bars: int = 20) -> dict:
    rows, per = [], []
    for date, f in frames.items():
        if f.empty:
            continue
        for sym, g in f.groupby("symbol"):
            if len(g) < min_bars:
                continue
            for s in SIGNALS:
                if s not in g or g[s].notna().sum() < min_bars:
                    continue
                for h in HORIZONS:
                    if h not in g:
                        continue
                    d = g[[s, h]].dropna()
                    if len(d) < min_bars or d[s].nunique() < 5:
                        continue
                    rc = d[s].rank().corr(d[h].rank())
                    q = pd.qcut(d[s].rank(method="first"), 5, labels=False)
                    per.append({"date": date, "symbol": sym, "signal": s, "h": h, "n": len(d), "rc": rc,
                                "top": d.loc[q == 4, h].mean(), "bot": d.loc[q == 0, h].mean()})
    p = pd.DataFrame(per)
    if p.empty:
        return {"name_days": 0, "signals": []}
    for (s, h), g in p.groupby(["signal", "h"]):
        by_date = g.groupby("date")["rc"].mean()
        spread = g["top"] - g["bot"]
        rows.append({"signal": s, "horizon": h, "name_days": int(len(g)), "dates": int(g["date"].nunique()),
                     "bars": int(g["n"].sum()), "mean_rank_corr": float(g["rc"].mean()),
                     "t_name_days": _t(g["rc"]), "t_dates": _t(by_date),
                     "top_fifth_next": float(g["top"].mean()), "bottom_fifth_next": float(g["bot"].mean()),
                     "spread": float(spread.mean()), "t_spread_dates": _t((g.assign(sp=spread)).groupby("date")["sp"].mean())})
    rows.sort(key=lambda r: -abs(r["t_dates"]) if np.isfinite(r["t_dates"]) else 0)
    return {"name_days": int(p.groupby(["date", "symbol"]).ngroups), "dates": int(p["date"].nunique()),
            "first": str(p["date"].min()), "last": str(p["date"].max()), "signals": rows}


def markdown(rep: dict) -> str:
    pct = lambda x: "-" if x is None or not np.isfinite(x) else f"{x * 100:+.2f}%"   # noqa: E731
    num = lambda x: "-" if x is None or not np.isfinite(x) else f"{x:+.2f}"           # noqa: E731
    L = [f"# Tape evidence from the history backfill ({rep.get('updated', '')[:16]} UTC)", "",
         f"{rep['name_days']} mover name-days over {rep.get('dates', 0)} dates ({rep.get('first', '-')} to "
         f"{rep.get('last', '-')}), 1-minute bars, 09:30-10:30 New York. Trades and quotes only: IBKR keeps no "
         "Level 2 history. Leads, not rules: the research loop's gates still apply (|t by date| of 3+, costs).", "",
         "| signal | next | name-days | dates | mean rank corr | t (name-days) | t (dates) | top fifth next | "
         "bottom fifth | gap | t gap (dates) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rep["signals"]:
        L.append(f"| {r['signal']} | {r['horizon'].replace('fwd_', '')} min | {r['name_days']} | {r['dates']} | "
                 f"{r['mean_rank_corr']:+.3f} | {num(r['t_name_days'])} | {num(r['t_dates'])} | "
                 f"{pct(r['top_fifth_next'])} | {pct(r['bottom_fifth_next'])} | {pct(r['spread'])} | "
                 f"{num(r['t_spread_dates'])} |")
    return "\n".join(L) + "\n"


def run(root: Path | str) -> dict:
    h = Path(root) / "history"
    frames = {}
    for d in sorted(p for p in h.iterdir() if p.is_dir() and len(p.name) == 10) if h.exists() else []:
        try:
            frames[d.name] = day_features(d)
        except Exception as e:   # one bad day never stops the study
            frames[d.name] = pd.DataFrame()
            print(f"{d.name}: {type(e).__name__}: {e}")
    rep = study(frames)
    rep["updated"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if h.exists():
        (h / "study.json").write_text(json.dumps(rep, indent=1, default=float))
        (h / "study.md").write_text(markdown(rep))
    return {k: rep[k] for k in ("name_days", "updated") if k in rep} | {"signals": len(rep["signals"])}
