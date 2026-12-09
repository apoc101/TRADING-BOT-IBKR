"""Hourly order-flow ("tape") features for the intraday pattern engine, built on the server from the recorder.

The order-flow recorder (docs/orderflow.md) streams Level 1 for ~85 names and tick-by-tick trades, quotes and the
Level 2 book for the hottest few, in real time, on the always-on server. The hourly pattern engine runs on GitHub
Actions and cannot read the server's files, so the server's 10-minute sync (deploy/server/sync.sh) calls
`export()`, which turns every FINISHED hourly window into one row per streamed stock and writes it to the trading
log checkout, folder `server/intraday_tape/<date>/<HHMM>.csv` (HHMM = window end, New York), which the sync pushes.

Windows are the engine's own (clock.windows: 09:30-10:30 ... 15:30-16:00 New York, exchange clock). A window is
exported once it ended at least `settle` seconds ago, so the recorder has flushed its last minute (it writes every
60 s). Only bars that START before the window's end are used: nothing after the window leaks in. The minute
features come from tradebot.orderflow.features.build (owned by the recorder thread); this module only aggregates
them. Needs pyarrow (the server's [orderflow] extra), not needed by the GitHub runner, which only reads the CSVs.

Research only. Never trades.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import clock

NY = clock.NY
NS = 1_000_000_000
COLS = ["symbol", "window", "minutes", "tape_minutes", "depth_minutes", "of_ret", "mid_start", "mid_end",
        "spread_bps", "spread_bps_last15", "l1_imb", "l1_imb_last15", "volume", "n_trades", "buy_share", "trade_imb",
        "trade_imb_last15", "block_share", "avg_size", "max_speed", "ofi_norm", "ofi_norm_last15", "depth_imb5",
        "depth_imb5_last", "book_levels"]


def _mean(s: pd.Series):
    s = s.dropna()
    return float(s.mean()) if len(s) else np.nan


def aggregate(feat: pd.DataFrame, w: clock.Window) -> pd.DataFrame:
    """One row per symbol for one window, from minute features (orderflow.features.build output)."""
    if feat.empty:
        return pd.DataFrame(columns=COLS)
    s, e = int(w.start.value), int(w.end.value)
    f = feat[(feat["bar"] >= s) & (feat["bar"] < e)]
    if f.empty:
        return pd.DataFrame(columns=COLS)
    last15 = e - 15 * 60 * NS
    before = feat[(feat["bar"] < s) & feat["mid"].notna()].sort_values("bar").groupby("symbol")["mid"].last() \
        if "mid" in feat else pd.Series(dtype=float)
    rows = []
    for sym, d in f.groupby("symbol", sort=True):
        d = d.sort_values("bar")
        late = d[d["bar"] >= last15]
        mid = d["mid"].dropna() if "mid" in d else pd.Series(dtype=float)
        start = before.get(sym, mid.iloc[0] if len(mid) else np.nan)       # the mid as the window opened
        r = {"symbol": sym, "window": w.key, "minutes": int(len(d)),
             "mid_start": float(start), "mid_end": float(mid.iloc[-1]) if len(mid) else np.nan}
        r["of_ret"] = r["mid_end"] / r["mid_start"] - 1 if r["mid_start"] and r["mid_start"] > 0 else np.nan
        for c, src in (("spread_bps", "spread_bps"), ("l1_imb", "l1_imb"), ("trade_imb", "trade_imb"),
                       ("ofi_norm", "ofi_norm"), ("depth_imb5", "depth_imb5")):
            if src in d:
                r[c] = _mean(d[src])
                r[c + "_last15"] = _mean(late[src]) if c != "depth_imb5" else np.nan
        r.pop("depth_imb5_last15", None)
        r["volume"] = float(d["volume"].sum()) if "volume" in d else np.nan
        if "n_trades" in d and d["n_trades"].notna().any():
            buy, sell, vol = d["buy_vol"].sum(), d["sell_vol"].sum(), d["trade_vol"].sum()
            r.update(tape_minutes=int(d["n_trades"].notna().sum()), n_trades=float(d["n_trades"].sum()),
                     buy_share=buy / (buy + sell) if buy + sell > 0 else np.nan,
                     trade_imb=(buy - sell) / (buy + sell) if buy + sell > 0 else np.nan,
                     block_share=float((d["block_share"] * d["trade_vol"]).sum() / vol) if vol > 0 else np.nan,
                     avg_size=vol / d["n_trades"].sum() if d["n_trades"].sum() > 0 else np.nan,
                     max_speed=float(d["max_speed"].max()))
            lb, ls = late["buy_vol"].sum(), late["sell_vol"].sum()
            r["trade_imb_last15"] = (lb - ls) / (lb + ls) if lb + ls > 0 else np.nan
        else:
            r.update(tape_minutes=0, trade_imb=np.nan, trade_imb_last15=np.nan)
        if "ofi_norm" in d:
            r["ofi_norm"] = float(d["ofi_norm"].sum()) if d["ofi_norm"].notna().any() else np.nan
            r["ofi_norm_last15"] = float(late["ofi_norm"].sum()) if late["ofi_norm"].notna().any() else np.nan
        if "book_levels" in d and d["book_levels"].notna().any():
            r["depth_minutes"] = int(d["book_levels"].notna().sum())
            r["depth_imb5_last"] = float(d["depth_imb5"].dropna().iloc[-1]) if d["depth_imb5"].notna().any() else np.nan
            r["book_levels"] = _mean(d["book_levels"])
        else:
            r["depth_minutes"] = 0
        rows.append(r)
    out = pd.DataFrame(rows)
    for c in COLS:
        if c not in out:
            out[c] = np.nan
    return out[COLS]


def export(root: Path | str, out: Path | str, now: pd.Timestamp | None = None, day: str | None = None,
           settle_seconds: int = 120, build=None) -> dict:
    """Write `<out>/<day>/<HHMM>.csv` for every finished window of the day not yet written. Cheap when nothing is due."""
    now = (now or pd.Timestamp.now(tz="UTC")).tz_convert("UTC")
    day = day or now.tz_convert(NY).strftime("%Y-%m-%d")
    sess = clock.rule_session(day)
    if sess is None:
        return {"day": day, "market": "closed"}
    root, out = Path(root), Path(out) / day
    due = [w for w in clock.windows(*sess) if w.end + pd.Timedelta(seconds=settle_seconds) <= now
           and not (out / f"{w.key}.csv").exists()]
    if not due or not (root / day).exists():
        return {"day": day, "written": [], "due": [w.key for w in due]}
    if build is None:
        from tradebot.orderflow.features import build
    feat = build(root / day)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for w in due:
        a = aggregate(feat, w)
        a.round(6).to_csv(out / f"{w.key}.csv", index=False)       # written even when empty, so it is not retried
        written.append({"window": w.key, "symbols": int(len(a)), "with_tape": int((a["tape_minutes"] > 0).sum()) if len(a) else 0,
                        "with_depth": int((a["depth_minutes"] > 0).sum()) if len(a) else 0})
    (out / "index.json").write_text(json.dumps({"updated": now.isoformat(), "windows": sorted(
        p.stem for p in out.glob("*.csv"))}, indent=1))
    return {"day": day, "written": written}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Hourly order-flow features for the intraday pattern engine (server side)")
    ap.add_argument("--root", default="/srv/tradebot/orderflow", help="the recorder's data folder")
    ap.add_argument("--out", default="/srv/tradebot/paper-log/server/intraday_tape", help="where the CSVs go (pushed by the sync)")
    ap.add_argument("--day", help="New York date; default today")
    a = ap.parse_args(argv)
    try:
        print("intraday tape:", export(a.root, a.out, day=a.day))
    except Exception as e:                       # never break the server's status sync
        print("intraday tape: failed:", repr(e)[:300])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
