"""Tracking history for the dashboard's Server page (James, 11 Dec 2026): which stocks the recorder tracked, when,
why, with which crawler news behind them, how long each held a Level 2 slot, and how the stock moved that day.

  <root>/pool/history/<date>.json     one recorded day, one row per stock (written once the day's features exist)
  <root>/pool/tracked_history.json    every day together: what the dashboard shows by week / month / all time

Made with the pool export, mirrored to paper-log ``server/orderflow_pool/`` and pushed to the dashboard by the
watcher. Records only.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

NY = "America/New_York"
MIN = 60_000_000_000
VERSION = 1


def _ns(day: str, hhmm: str) -> int:
    return int(pd.Timestamp(f"{day} {hhmm}", tz=NY).tz_convert("UTC").value)


def _hm(ns: int) -> str:
    return pd.Timestamp(int(ns), tz="UTC").tz_convert(NY).strftime("%H:%M")


def day_history(day_dir: Path | str) -> dict | None:
    from tradebot.orderflow import features as F
    from tradebot.orderflow import pool
    day_dir = Path(day_dir)
    day = day_dir.name
    fp = day_dir / "features.parquet"
    if not fp.exists():
        return None
    feat = pd.read_parquet(fp)
    if feat.empty:
        return None
    feat = feat[feat["l1_updates"].fillna(0) > 0] if "l1_updates" in feat else feat
    feat = feat.assign(bar=feat["bar"].astype("int64"))
    ev = F.load(day_dir, "events")
    label, iv = pool.selection(day_dir)
    why = dict(zip(*[pool.watch_reasons(day_dir)[c] for c in ("symbol", "reasons")])) if len(ev) else {}
    news: dict[str, list] = {}
    halts: dict[str, int] = {}
    for ts, sym, kind, ref, det in zip(ev["ts"], ev["symbol"], ev["kind"], ev["ref"], ev["detail"]) if len(ev) else []:
        if kind == "crawler_signal" and sym:
            try:
                d = json.loads(det) if isinstance(det, str) else {}
            except ValueError:
                d = {}
            lst = news.setdefault(sym, [])
            if len(lst) < 6 and not any(x["id"] == ref for x in lst):
                lst.append({"id": ref, "label": d.get("label") or d.get("type"), "title": (d.get("title") or "")[:160],
                            "at": d.get("published_at") or pd.Timestamp(int(ts), tz="UTC").isoformat()})
        elif kind in ("halt", "ibkr_halted") and sym:
            halts[sym] = halts.get(sym, 0) + 1
    a, b = _ns(day, "09:30"), _ns(day, "16:00")
    end = _ns(day, "20:00")
    rows = []
    for sym, g in feat.groupby("symbol"):
        g = g.sort_values("bar")
        r = {"s": sym, "min": int(len(g)), "from": _hm(g["bar"].iloc[0]), "to": _hm(g["bar"].iloc[-1] + MIN),
             "why": [x for x in str(why.get(sym) or "").split("; ") if x]}
        rth = g[(g["bar"] >= a) & (g["bar"] < b)]
        m = rth["mid"].dropna() if "mid" in rth else pd.Series(dtype=float)
        if len(m) >= 2 and m.iloc[0] > 0:
            r["move"] = round(float(100 * (m.iloc[-1] / m.iloc[0] - 1)), 1)
            r["range"] = round(float(100 * (m.max() / m.min() - 1)), 1) if m.min() > 0 else None
            r["px"] = round(float(m.iloc[-1]), 2)
        if "volume" in g and "mid" in g:
            r["dv"] = round(float((rth["volume"].fillna(0) * rth["mid"]).sum()) / 1e6, 1)
        hot = {}
        for _s, x, y, slot in iv[iv["symbol"] == sym].itertuples(index=False) if len(iv) else []:
            mins = max(0, (min(int(y), end) - int(x)) // MIN)
            if mins:
                hot[slot] = hot.get(slot, 0) + int(mins)
        if hot:
            r["hot"] = hot
        if sym in news:
            r["news"] = news[sym]
        if sym in halts:
            r["halts"] = halts[sym]
        rows.append(r)
    out = {"date": day, "sel": label, "names": len(rows), "hot_names": sum(1 for r in rows if r.get("hot")), "rows": rows}
    gp = day_dir.parent / "pool" / "gaps" / f"{day}.json"
    if gp.exists():
        try:
            out["coverage"] = json.loads(gp.read_text()).get("rth_coverage_pct")
        except ValueError:
            pass
    return out


def export(root: Path | str, force: bool = False) -> int:
    root = Path(root)
    hist = root / "pool" / "history"
    vfile = hist / "VERSION"
    force = force or not vfile.exists() or vfile.read_text().strip() != str(VERSION)
    n = 0
    for d in sorted(root.glob("20??-??-??")):
        src, dst = d / "features.parquet", hist / f"{d.name}.json"
        if not src.exists() or (not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime):
            continue
        h = day_history(d)
        if h:
            hist.mkdir(parents=True, exist_ok=True)
            dst.write_text(json.dumps(h, separators=(",", ":")))
            n += 1
    combined = root / "pool" / "tracked_history.json"
    if n or (hist.exists() and not combined.exists()):
        days = [json.loads(p.read_text()) for p in sorted(hist.glob("20??-??-??.json"))]
        tmp = combined.with_suffix(".tmp")
        tmp.write_text(json.dumps({"updated": pd.Timestamp.now(tz="UTC").isoformat(timespec="seconds"), "days": days},
                                  separators=(",", ":")))
        tmp.rename(combined)
    if hist.exists():
        vfile.write_text(str(VERSION))
    return n
