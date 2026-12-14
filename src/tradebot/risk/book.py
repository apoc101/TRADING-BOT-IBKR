"""Book-level risk: what the whole book is exposed to, not one trade at a time. Records only.

The rulebook's per-trade and account limits (tradebot.pipeline.decide) say nothing about five positions that
are really one bet. This module measures a book against the caps in config/book_risk.yaml:

  exposures()   gross, long, short, and stake by stock, sector, strategy, situation and size tier
  clusters()    groups of stocks whose daily returns move together (longs and shorts in a group offset)
  breaches()    which caps the book is over
  check()       which caps a candidate trade would newly break (what the allocator will ask before a trade)
  replay()      book-level test: run a list of historical trades through the caps and compare with no caps

A position is a dict: symbol, side ("buy" or "short"), pct (stake as % of the account), and optionally
strategy, sector, event, tier. Nothing here blocks a trade; `enforce` in the config is read by nobody yet.
"""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
GROUPS = (("name", "symbol"), ("sector", "sector"), ("strategy", "strategy"))


@lru_cache(maxsize=1)
def config(path: str | None = None) -> dict:
    return yaml.safe_load((Path(path) if path else ROOT / "config" / "book_risk.yaml").read_text())


@lru_cache(maxsize=1)
def sectors() -> dict:
    """GICS sector for S&P 500 names ({} if the reference file is missing). Other stocks have no sector yet."""
    try:
        c = pd.read_csv(ROOT / "data" / "reference" / "sp500_constituents.csv")
        return dict(zip(c["Symbol"].str.replace(".", "-", regex=False), c["GICS Sector"]))
    except (OSError, KeyError, ValueError):
        return {}


def _sign(p: dict) -> int:
    return -1 if p.get("side") in ("short", "sell") else 1


def exposures(positions: list[dict]) -> dict:
    """Stakes as % of the account: totals, and by group (only groups with a known label)."""
    longs = sum(p["pct"] for p in positions if _sign(p) > 0)
    shorts = sum(p["pct"] for p in positions if _sign(p) < 0)
    out = {"positions": len(positions), "gross": round(longs + shorts, 2), "long": round(longs, 2),
           "short": round(shorts, 2), "net": round(longs - shorts, 2)}
    for cap, field in GROUPS:
        g: dict[str, float] = {}
        for p in positions:
            if p.get(field):
                g[p[field]] = g.get(p[field], 0.0) + p["pct"]
        out[cap] = {k: round(v, 2) for k, v in sorted(g.items(), key=lambda kv: -kv[1])}
    g = {}
    for p in positions:                                   # one situation, one direction = one crowded bet
        if p.get("event") and p["event"] != "quiet":
            k = f"{p['event']} ({'short' if _sign(p) < 0 else 'long'})"
            g[k] = g.get(k, 0.0) + p["pct"]
    out["situation"] = {k: round(v, 2) for k, v in sorted(g.items(), key=lambda kv: -kv[1])}
    out["micro"] = round(sum(p["pct"] for p in positions if p.get("tier") == "micro"), 2)
    return out


def clusters(returns: pd.DataFrame | None, threshold: float, min_days: int = 30) -> list[list[str]]:
    """Groups of two or more symbols joined by a daily-return correlation above `threshold` (joined-up chains count)."""
    if returns is None or returns.shape[1] < 2:
        return []
    c = returns.corr(min_periods=min_days)
    syms = list(c.columns)
    parent = {s: s for s in syms}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for i, a in enumerate(syms):
        for b in syms[i + 1:]:
            v = c.at[a, b]
            if np.isfinite(v) and v >= threshold:
                parent[find(a)] = find(b)
    groups: dict[str, list[str]] = {}
    for s in syms:
        groups.setdefault(find(s), []).append(s)
    return sorted((sorted(g) for g in groups.values() if len(g) > 1), key=lambda g: (-len(g), g))


def cluster_exposure(positions: list[dict], groups: list[list[str]]) -> dict:
    """Net stake per group (a long and a short that move together offset each other)."""
    out = {}
    for g in groups:
        held = [p for p in positions if p["symbol"] in g]
        if len(held) > 1:
            out["+".join(sorted(p["symbol"] for p in held))] = round(abs(sum(_sign(p) * p["pct"] for p in held)), 2)
    return out


def breaches(positions: list[dict], caps: dict | None = None, groups: list[list[str]] | None = None) -> list[dict]:
    caps = caps or config()["caps"]
    e = exposures(positions)
    out = []

    def over(cap, group, pct):
        lim = caps.get(cap)
        if lim is not None and pct > lim + 1e-9:
            out.append({"cap": cap, "group": group, "pct": round(pct, 2), "limit": lim})

    for cap in ("gross", "long", "short", "micro"):
        over(cap, "", e[cap])
    for cap in ("name", "sector", "strategy", "situation"):
        for k, v in e[cap].items():
            over(cap, k, v)
    for k, v in cluster_exposure(positions, groups or []).items():
        over("cluster", k, v)
    return out


def check(positions: list[dict], candidate: dict, caps: dict | None = None, groups: list[list[str]] | None = None) -> list[dict]:
    """The caps that adding `candidate` would break or push further over (empty = the book has room)."""
    before = {(b["cap"], b["group"]): b["pct"] for b in breaches(positions, caps, groups)}
    return [b for b in breaches(positions + [candidate], caps, groups)
            if b["pct"] > before.get((b["cap"], b["group"]), -1.0) + 1e-9]


def _fall(values: list[float]) -> float:
    peak, worst = -np.inf, 0.0
    for v in values:
        peak = max(peak, v)
        worst = max(worst, 1 - v / peak)
    return worst


def replay(trades: pd.DataFrame, caps: dict | None, stake_pct: float = 5.0, max_open: int | None = None,
           start: float = 1.0) -> dict:
    """Book-level test. Walk `trades` (entry_date, exit_date, sym, dir or side, strategy, net_pct; optional event,
    tier, sector) in entry order, stake `stake_pct` of the account on each, and skip a trade the caps refuse.
    Profit lands on the exit day. caps=None takes every trade (up to `max_open`). Reporting only."""
    t = trades.copy()
    t["entry_date"] = pd.to_datetime(t["entry_date"])
    t["exit_date"] = pd.to_datetime(t["exit_date"])
    t = t.sort_values(["entry_date", "exit_date"]).reset_index(drop=True)
    side = t["side"] if "side" in t else t["dir"].map(lambda d: "short" if str(d).startswith("s") else "buy")
    value, book, curve, taken, skipped, peak_gross, peak_open = start, [], [], 0, {}, 0.0, 0
    for i, r in t.iterrows():
        for p in [p for p in book if p["exit"] <= r["entry_date"]]:
            value += p["stake"] * p["net"]
            book.remove(p)
        curve.append(value)
        cand = {"symbol": r["sym"], "side": side[i], "pct": stake_pct, "strategy": r.get("strategy"),
                "event": r.get("event"), "tier": r.get("tier"), "sector": r.get("sector")}
        why = None
        if max_open is not None and len(book) >= max_open:
            why = "max_open"
        elif any(p["symbol"] == r["sym"] for p in book):
            why = "already held"
        elif caps is not None:
            hit = check([p["pos"] for p in book], cand, caps)
            why = hit[0]["cap"] if hit else None
        if why:
            skipped[why] = skipped.get(why, 0) + 1
            continue
        book.append({"symbol": r["sym"], "exit": r["exit_date"], "stake": value * stake_pct / 100,
                     "net": float(r["net_pct"]) / 100, "pos": cand})
        taken += 1
        peak_open = max(peak_open, len(book))
        peak_gross = max(peak_gross, stake_pct * len(book))
    for p in sorted(book, key=lambda p: p["exit"]):
        value += p["stake"] * p["net"]
        curve.append(value)
    return {"trades": int(len(t)), "taken": taken, "skipped": skipped, "final": round(value / start, 4),
            "worst_fall_pct": round(100 * _fall(curve), 1) if curve else 0.0, "peak_open": peak_open,
            "peak_gross_pct": round(peak_gross, 1)}
