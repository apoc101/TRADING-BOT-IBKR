"""Data-quality and cost files made from the recordings, for the research loop (mirrored to paper-log by the sync).

  <root>/pool/gaps/<date>.json         holes in a live recorder day, from the number of names with Level 1 rows in
                                       each minute of the 04:00-20:00 New York session: "no_data" (nothing arrived)
                                       and "thin" (regular hours with under half the day's usual number of names).
                                       Research must not treat a hole as a quiet market.
  <root>/pool/spreads/<date>.parquet   quoted spread per symbol and part of the day (pre, open5 = 09:30-09:35, open,
                                       mid, close, post), from the live Level 1 quotes (source "l1") and from the
                                       nightly 1-minute bid/ask bars (source "eod"), for slippage calibration.
  <root>/pool/spread_bands.json        the same spreads pooled over all days by price band x daily dollar-volume
                                       band x part: what a test should charge for crossing the spread.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

NY = "America/New_York"
MIN = 60_000_000_000
PARTS = [("pre", "04:00", "09:30"), ("open5", "09:30", "09:35"), ("open", "09:30", "10:30"), ("mid", "10:30", "15:00"),
         ("close", "15:00", "16:00"), ("post", "16:00", "20:00")]
RTH = ("open", "mid", "close")
PRICE_BANDS = [(1, 2), (2, 5), (5, 10), (10, 20), (20, 50), (50, None)]
DV_BANDS = [(0, 1e6), (1e6, 3e6), (3e6, 5e6), (5e6, 20e6), (20e6, 100e6), (100e6, None)]   # research tiers: 3m, 20m
DV_NAMES = ["under 1m", "1-3m", "3-5m", "5-20m", "20-100m", "100m+"]
SPREAD_COLS = ["date", "symbol", "part", "source", "price", "dollar_vol", "day_dollar_vol", "n_min",
               "spread_bps_median", "spread_bps_p25", "spread_bps_p75", "spread_bps_p90"]


def _ns(day: str, hhmm: str) -> int:
    return int(pd.Timestamp(f"{day} {hhmm}", tz=NY).tz_convert("UTC").value)


# --- gaps ----------------------------------------------------------------------------------------------------

def gaps(feat: pd.DataFrame, day: str, upto_ns: int | None = None, thin_share: float = 0.5) -> dict:
    """Holes in one live day. ``feat`` is the day's 1-minute features (needs bar, symbol, l1_updates)."""
    start, end = _ns(day, "04:00"), _ns(day, "20:00")
    if upto_ns is not None:
        end = min(end, (int(upto_ns) // MIN) * MIN)
    minutes = np.arange(start, end, MIN, dtype="int64")
    names = pd.Series(0, index=minutes)
    rows = pd.Series(0.0, index=minutes)
    if len(feat) and "l1_updates" in feat:
        f = feat[feat["l1_updates"].fillna(0) > 0]
        g = f.groupby(f["bar"].astype("int64"))
        names = g["symbol"].nunique().reindex(minutes, fill_value=0)
        rows = g["l1_updates"].sum().reindex(minutes, fill_value=0)
    rth = (minutes >= _ns(day, "09:30")) & (minutes < _ns(day, "16:00"))
    usual = float(np.median(names.values[rth & (names.values > 0)])) if (rth & (names.values > 0)).any() else 0.0
    kind = np.where(names.values == 0, "no_data", np.where(rth & (names.values < thin_share * usual), "thin", ""))
    out, i = [], 0
    while i < len(minutes):
        if not kind[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(minutes) and kind[j + 1] == kind[i]:
            j += 1
        t = lambda n: pd.Timestamp(int(n), tz="UTC").tz_convert(NY).strftime("%H:%M")   # noqa: E731
        out.append({"from": t(minutes[i]), "to": t(minutes[j] + MIN), "minutes": int(j - i + 1), "kind": str(kind[i]),
                    "names_median": float(np.median(names.values[i:j + 1]))})
        i = j + 1
    n_rth = int(rth.sum())
    good_rth = int((rth & (kind == "")).sum())
    return {"date": day, "clock": "New York", "minutes": int(len(minutes)), "minutes_with_data": int((names > 0).sum()),
            "names_usual_rth": usual, "rows_per_min_rth": float(np.median(rows.values[rth])) if n_rth else 0.0,
            "rth_coverage_pct": round(100.0 * good_rth / n_rth, 1) if n_rth else None,
            "gap_minutes": int((kind != "").sum()), "gaps": out}


# --- spreads -------------------------------------------------------------------------------------------------

def _by_part(x: pd.DataFrame, day: str, source: str) -> pd.DataFrame:
    """x: symbol, bar (ns), mid, spread_bps, dv (dollar volume of the minute)."""
    x = x[(x["spread_bps"] > 0) & (x["spread_bps"] < 5000) & (x["mid"] > 0)]
    if x.empty:
        return pd.DataFrame(columns=SPREAD_COLS)
    bar = x["bar"].astype("int64")
    day_dv = x[(bar >= _ns(day, "09:30")) & (bar < _ns(day, "16:00"))].groupby("symbol")["dv"].sum()
    frames = []
    for part, a, b in PARTS:
        p = x[(bar >= _ns(day, a)) & (bar < _ns(day, b))]
        if p.empty:
            continue
        g = p.groupby("symbol")
        q = g["spread_bps"].quantile([0.25, 0.5, 0.75, 0.9]).unstack()
        r = pd.DataFrame({"price": g["mid"].median(), "dollar_vol": g["dv"].sum(), "n_min": g.size(),
                          "spread_bps_median": q[0.5], "spread_bps_p25": q[0.25], "spread_bps_p75": q[0.75],
                          "spread_bps_p90": q[0.9]}).reset_index()
        r["part"] = part
        frames.append(r)
    out = pd.concat(frames, ignore_index=True)
    out["date"], out["source"] = day, source
    out["day_dollar_vol"] = out["symbol"].map(day_dv).fillna(0.0)
    for c in ("price", "dollar_vol", "day_dollar_vol", "spread_bps_median", "spread_bps_p25", "spread_bps_p75",
              "spread_bps_p90"):
        out[c] = out[c].astype("float32")
    return out[SPREAD_COLS]


def spreads_live(feat: pd.DataFrame, day: str) -> pd.DataFrame:
    if feat.empty or "spread_bps" not in feat or "mid" not in feat:
        return pd.DataFrame(columns=SPREAD_COLS)
    x = feat[["symbol", "bar", "mid", "spread_bps"]].copy()
    x["dv"] = (feat["volume"].fillna(0) if "volume" in feat else 0.0) * feat["mid"]
    return _by_part(x, day, "l1")


def spreads_eod(bars: pd.DataFrame, day: str) -> pd.DataFrame:
    """bars: the nightly 1-minute bars (ts, symbol, bid, ask = time-averaged bid/ask of the minute, volume, vwap)."""
    if bars.empty or not {"bid", "ask"} <= set(bars.columns):
        return pd.DataFrame(columns=SPREAD_COLS)
    b = bars[(bars["bid"] > 0) & (bars["ask"] > 0)]
    mid = (b["bid"] + b["ask"]) / 2
    vol = b["volume"].fillna(0) if "volume" in b else 0.0
    px = b["vwap"].where(b["vwap"] > 0, mid) if "vwap" in b else mid
    x = pd.DataFrame({"symbol": b["symbol"], "bar": b["ts"].astype("int64"), "mid": mid,
                      "spread_bps": (b["ask"] - b["bid"]) / mid * 1e4, "dv": vol * px.fillna(mid)})
    return _by_part(x, day, "eod")


def _band(v: float, bands, names=None) -> str | None:
    for i, (lo, hi) in enumerate(bands):
        if v >= lo and (hi is None or v < hi):
            return names[i] if names else (f"{lo:g}+" if hi is None else f"{lo:g}-{hi:g}")
    return None


def spread_bands(files: list[Path]) -> dict:
    """Pool every day's spread rows into price band x daily dollar-volume band x part cells (one vote per
    symbol-day; live quotes win where a symbol-day has both sources)."""
    if not files:
        return {"days": 0, "cells": []}
    x = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    if x.empty:
        return {"days": 0, "cells": []}
    x = x.sort_values("source", ascending=False).drop_duplicates(["date", "symbol", "part"], keep="first")   # l1 > eod
    rth = x[x["part"].isin(RTH)].groupby(["date", "symbol"])["price"].median().rename("day_price").reset_index()
    x = x.merge(rth, on=["date", "symbol"], how="left")
    x["day_price"] = x["day_price"].fillna(x["price"])
    x["price_band"] = [_band(float(v), PRICE_BANDS) for v in x["day_price"]]
    x["dv_band"] = [_band(float(v), DV_BANDS, DV_NAMES) for v in x["day_dollar_vol"]]
    x = x.dropna(subset=["price_band", "dv_band"])
    cells = []
    for (part, pb, db), g in x.groupby(["part", "price_band", "dv_band"]):
        m = g["spread_bps_median"].astype(float)
        cells.append({"part": part, "price_band": pb, "dollar_vol_band": db, "name_days": int(len(g)),
                      "days": int(g["date"].nunique()),
                      "spread_bps_median": round(float(m.median()), 1), "spread_bps_p25": round(float(m.quantile(.25)), 1),
                      "spread_bps_p75": round(float(m.quantile(.75)), 1), "spread_bps_p90": round(float(m.quantile(.9)), 1),
                      "half_spread_bps_median": round(float(m.median()) / 2, 1),
                      "bad_minute_spread_bps": round(float(g["spread_bps_p90"].astype(float).median()), 1)})
    return {"days": int(x["date"].nunique()), "name_days": int(len(x.drop_duplicates(["date", "symbol"]))),
            "sources": {k: int(v) for k, v in x.drop_duplicates(["date", "symbol"])["source"].value_counts().items()},
            "note": "spread_bps_* are quantiles over symbol-days of each name's median quoted spread in that part of "
                    "the day; half_spread is the cost of one crossing; bad_minute is the typical name's 90th-centile "
                    "minute. dollar_vol_band is regular-hours dollar volume of the day; cells with few name_days "
                    "are noise.",
            "price_bands": [_band(lo, PRICE_BANDS) for lo, _ in PRICE_BANDS], "dollar_vol_bands": DV_NAMES,
            "parts": [p for p, *_ in PARTS], "cells": cells}


# --- export --------------------------------------------------------------------------------------------------

def _fresh(dst: Path, srcs: list[Path], force: bool) -> bool:
    srcs = [s for s in srcs if s.exists()]
    return bool(srcs) and (force or not dst.exists() or dst.stat().st_mtime < max(s.stat().st_mtime for s in srcs))


def export(root: Path | str, force: bool = False, now_ns: int | None = None) -> dict:
    root = Path(root)
    pool = root / "pool"
    n = {"gaps": 0, "spreads": 0}
    days = {d.name for d in root.glob("20??-??-??")} | {d.name for d in (root / "eod").glob("20??-??-??")}
    for day in sorted(days):
        feat_p, eod_p = root / day / "features.parquet", root / "eod" / day / "bars.parquet"
        feat = None
        g_dst = pool / "gaps" / f"{day}.json"
        if _fresh(g_dst, [feat_p], force):
            feat = pd.read_parquet(feat_p)
            live = now_ns if now_ns is not None and _ns(day, "04:00") <= now_ns < _ns(day, "20:00") else None
            g_dst.parent.mkdir(parents=True, exist_ok=True)
            g_dst.write_text(json.dumps(gaps(feat, day, live), indent=1))
            n["gaps"] += 1
        s_dst = pool / "spreads" / f"{day}.parquet"
        if _fresh(s_dst, [feat_p, eod_p], force):
            parts = []
            if feat_p.exists():
                parts.append(spreads_live(feat if feat is not None else pd.read_parquet(feat_p), day))
            if eod_p.exists():
                parts.append(spreads_eod(pd.read_parquet(eod_p), day))
            out = pd.concat([p for p in parts if len(p)], ignore_index=True) if any(len(p) for p in parts) else None
            if out is not None:
                s_dst.parent.mkdir(parents=True, exist_ok=True)
                tmp = s_dst.with_suffix(".tmp")
                out.to_parquet(tmp, compression="zstd", index=False)
                tmp.rename(s_dst)
                n["spreads"] += 1
    if n["spreads"] or (force and (pool / "spreads").exists()):
        (pool / "spread_bands.json").write_text(json.dumps(
            spread_bands(sorted((pool / "spreads").glob("*.parquet"))), indent=1))
    return n
