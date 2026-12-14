"""Tracking history for the dashboard's Server page (James, 11 Dec 2026): which stocks the recorder tracked, when,
why, with which crawler news behind them, how long each held a Level 2 slot, and how the stock moved that day.

  <root>/pool/history/<date>.json     one recorded day, one row per stock (written once the day's features exist)
  <root>/pool/tracked_history.json    every day together: what the dashboard shows by week / month / all time

  <root>/dash/tape/<date>.json        per stock, minute by minute: price, volume, buying/selling pressure, the Level 2
                                      periods, news and halts. Behind the order-flow chart in the dashboard's ticker
                                      panel; pushed to the dashboard by the watcher, NOT mirrored to paper-log (size).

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


HALT_COLS = ["date", "symbol", "halted_at", "resumed_at", "halt_code", "reason", "news_halt", "source", "halt_id",
             "seen_delay_minutes", "watched"]


def day_halts(day_dir: Path | str) -> pd.DataFrame:
    """Every trading halt seen during a recorded session (04:00-20:00 New York), one row per halt: the crawler's
    market-wide halt feed (all US stocks, tracked or not) plus IBKR's own halted flag on streamed names (source
    "ibkr"). Times are UTC; resumed_at is empty while a halt is still open at the end of the file."""
    from tradebot.orderflow import features as F
    day_dir = Path(day_dir)
    ev = F.load(day_dir, "events")
    rows: dict = {}
    open_ib: dict = {}
    iso = lambda ts: pd.Timestamp(int(ts), tz="UTC").isoformat(timespec="seconds")   # noqa: E731
    if len(ev):
        ev = ev[ev["kind"].isin(["halt", "resume", "ibkr_halted", "ibkr_resumed"])].sort_values("ts")
    for ts, sym, kind, ref, det in zip(ev["ts"], ev["symbol"], ev["kind"], ev["ref"], ev["detail"]) if len(ev) else []:
        if kind in ("halt", "resume"):
            try:
                d = json.loads(det) if isinstance(det, str) else {}
            except ValueError:
                d = {}
            key = ("c", d.get("halt_id") if d.get("halt_id") is not None else f"{sym}|{ts if kind == 'halt' else ''}")
            r = rows.setdefault(key, {"date": day_dir.name, "symbol": sym, "halted_at": None, "resumed_at": None,
                                      "halt_code": ref, "reason": d.get("reason"), "news_halt": d.get("news_halt"),
                                      "source": "crawler", "halt_id": d.get("halt_id"),
                                      "seen_delay_minutes": d.get("seen_delay_minutes"), "watched": bool(d.get("watched"))})
            r["halted_at" if kind == "halt" else "resumed_at"] = iso(ts)
            r["watched"] = r["watched"] or bool(d.get("watched"))
        elif kind == "ibkr_halted":
            open_ib[sym] = rows[("i", sym, int(ts))] = {"date": day_dir.name, "symbol": sym, "halted_at": iso(ts), "resumed_at": None,
                                                         "halt_code": ref, "reason": None, "news_halt": None, "source": "ibkr",
                                                         "halt_id": None, "seen_delay_minutes": None, "watched": True}
        elif sym in open_ib:
            open_ib.pop(sym)["resumed_at"] = iso(ts)
    out = pd.DataFrame(list(rows.values()), columns=HALT_COLS)
    return out.sort_values(["halted_at", "symbol"], na_position="last").reset_index(drop=True)


def export_halts(root: Path | str, force: bool = False) -> int:
    """<root>/pool/halts/<date>.csv for every recorded day (rewritten only while the day's events still grow)."""
    root = Path(root)
    out, n = root / "pool" / "halts", 0
    for d in sorted(root.glob("20??-??-??")):
        src = next((f for f in (d / "events.parquet", d / "events") if f.exists()), None)
        dst = out / f"{d.name}.csv"
        if src is None or not (d / "summary.json").exists():
            continue                                   # only finished sessions, so a file never changes after
        if not force and dst.exists():
            continue
        h = day_halts(d)
        out.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(".tmp")
        h.to_csv(tmp, index=False)
        tmp.rename(dst)
        n += 1
    return n


TAPE_VERSION = 1
TAPE_KEEP_DAYS = 60


def _ints(col: pd.Series, scale: float = 1.0) -> list:
    """Small JSON: scaled whole numbers, None where there is no value."""
    return [None if pd.isna(x) else int(round(float(x) * scale)) for x in col]


def day_tape(day_dir: Path | str) -> dict | None:
    """One recorded day as compact per-stock minute series (minutes counted from 04:00 New York).

    t minute, p mid price, v shares, o order-flow imbalance in top-of-book sizes x10 (below 0 sellers, above 0 buyers; not bounded), i quote-size
    imbalance x100, b share of traded volume that was buying x100 (Level 2 names), d book imbalance over the top
    5 levels x100 (Level 2 names); hot [[from, to, slot]], news [[minute, label, title]], halts [minute]."""
    from tradebot.orderflow import features as F
    from tradebot.orderflow import pool
    day_dir = Path(day_dir)
    day = day_dir.name
    fp = day_dir / "features.parquet"
    if not fp.exists():
        return None
    feat = pd.read_parquet(fp)
    if feat.empty or "mid" not in feat:
        return None
    feat = feat[feat["l1_updates"].fillna(0) > 0] if "l1_updates" in feat else feat
    feat = feat.assign(bar=feat["bar"].astype("int64"))
    t0, end = _ns(day, "04:00"), _ns(day, "20:00")
    ev = F.load(day_dir, "events")
    _label, iv = pool.selection(day_dir)
    news: dict[str, list] = {}
    halts: dict[str, list] = {}
    for ts, sym, kind, det in zip(ev["ts"], ev["symbol"], ev["kind"], ev["detail"]) if len(ev) else []:
        m = int((int(ts) - t0) // MIN)
        if not sym or m < 0 or m > 960:
            continue
        if kind == "crawler_signal":
            try:
                d = json.loads(det) if isinstance(det, str) else {}
            except ValueError:
                d = {}
            lst = news.setdefault(sym, [])
            title = (d.get("title") or "")[:120]
            if len(lst) < 8 and not any(x[2] == title for x in lst):
                lst.append([m, d.get("label") or d.get("type") or "news", title])
        elif kind in ("halt", "ibkr_halted"):
            halts.setdefault(sym, []).append(m)
    syms = {}
    for sym, g in feat.groupby("symbol"):
        g = g.sort_values("bar")
        g = g[g["mid"].notna()]
        if len(g) < 2:
            continue
        r = {"t": [int(x) for x in (g["bar"] - t0) // MIN],
             "p": [round(float(x), 4 if x < 5 else 2) for x in g["mid"]]}
        for key, col, scale in (("v", "volume", 1), ("o", "ofi_norm", 10), ("i", "l1_imb", 100), ("d", "depth_imb5", 100)):
            if col in g and g[col].notna().any():
                r[key] = _ints(g[col], scale)
        if "buy_vol" in g and "sell_vol" in g and (g["buy_vol"].fillna(0) + g["sell_vol"].fillna(0)).sum() > 0:
            tot = g["buy_vol"].fillna(0) + g["sell_vol"].fillna(0)
            r["b"] = _ints((g["buy_vol"].fillna(0) / tot.where(tot > 0)), 100)
        hot = [[int(max(0, (int(x) - t0) // MIN)), int((min(int(y), end) - t0) // MIN), slot]
               for _s, x, y, slot in iv[iv["symbol"] == sym].itertuples(index=False)] if len(iv) else []
        hot = [h for h in hot if h[1] > h[0]]
        if hot:
            r["hot"] = hot
        if sym in news:
            r["news"] = news[sym]
        if sym in halts:
            r["halts"] = sorted(set(halts[sym]))[:40]
        syms[sym] = r
    return {"date": day, "v": TAPE_VERSION, "t0": "04:00", "syms": syms} if syms else None


def export_tape(root: Path | str, force: bool = False) -> int:
    root = Path(root)
    out = root / "dash" / "tape"
    vfile = out / "VERSION"
    force = force or not vfile.exists() or vfile.read_text().strip() != str(TAPE_VERSION)
    n = 0
    days = sorted(root.glob("20??-??-??"))
    for d in days:
        src, dst = d / "features.parquet", out / f"{d.name}.json"
        if not src.exists() or (not force and dst.exists() and dst.stat().st_mtime >= src.stat().st_mtime):
            continue
        tp = day_tape(d)
        if tp:
            out.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_suffix(".tmp")
            tmp.write_text(json.dumps(tp, separators=(",", ":")))
            tmp.rename(dst)
            n += 1
    if out.exists():
        for old in sorted(out.glob("20??-??-??.json"))[:-TAPE_KEEP_DAYS]:
            old.unlink()
        vfile.write_text(str(TAPE_VERSION))
    return n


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
