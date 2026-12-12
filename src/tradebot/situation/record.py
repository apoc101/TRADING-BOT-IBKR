"""The conditions record: one row per stock and moment, with the same columns in a backtest and in a live pass.

Live:      <state>/situations/<date>.jsonl, one line each time a stock's situation CHANGES during the day
           (so the file is the day's history, not only its last state), plus situations/latest.json.
Backtest:  tag_trades() adds the same columns to a trades frame. Both go through build(), so a result
           "by situation" in research means the same thing as the label the bots write live.

Records only: nothing here places, sizes or blocks a trade.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from tradebot.situation import labels

COLUMNS = ["v", "date", "time", "sym", "source", "strategy", "event", "catalyst", "direction", "key", "move", "gap_pct",
           "move_pct", "rvol", "tape", "patterns", "halted", "tier", "stock_vol", "cell", *labels.MARKET_LAYERS]
TIERS = ((1e9, "main"), (3e8, "small"), (0, "micro"))       # the research loop's market-cap tiers
SIGNATURE = ("event", "catalyst", "direction", "move", "tape", "cell", "source", "strategy")


def tier(market_cap) -> str:
    cap = labels._num(market_cap)
    if cap is None or cap <= 0:
        return ""
    return next(name for floor, name in TIERS if cap >= floor)


def _pct(x) -> float | None:
    v = labels._num(x)
    return None if v is None else round(100 * v, 2)


def build(sym: str, *, date: str, time: str = "", source: str = "", strategy: str = "", gap=None, move=None, rvol=None,
          catalyst=None, direction: str = "", halted: bool = False, patterns=None, bands: dict | None = None,
          stock_vol: str = "", market_cap=None, cap_tier: str = "") -> dict:
    """One conditions record. `gap` and `move` are fractions vs the prior close; `bands` are the scenario bands."""
    if isinstance(patterns, str):
        patterns = [p for p in patterns.split(";") if p]
    patterns = sorted(set(patterns or []))
    catalyst = catalyst or "no news"
    ev = labels.event(gap=gap, move=move, catalyst=catalyst, halted=bool(halted))
    best = move if labels._num(move) is not None else gap
    rv = labels._num(rvol)
    return {"v": labels.VERSION, "date": date, "time": time, "sym": sym, "source": source, "strategy": strategy,
            "event": ev, "catalyst": catalyst, "direction": direction or "", "key": labels.key(ev, catalyst),
            "move": labels.move_band(best), "gap_pct": _pct(gap), "move_pct": _pct(move),
            "rvol": None if rv is None else round(rv, 2), "tape": labels.tape(patterns), "patterns": patterns,
            "halted": bool(halted), "tier": cap_tier or tier(market_cap), "stock_vol": stock_vol or "",
            "cell": labels.cell(bands), **labels.market(bands)}


def read(state: Path, date: str) -> list[dict]:
    f = Path(state) / "situations" / f"{date}.jsonl"
    if not f.exists():
        return []
    out = []
    for line in f.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def latest(rows: list[dict]) -> dict[str, dict]:
    """The newest row per stock."""
    out: dict[str, dict] = {}
    for r in rows:
        out[r["sym"]] = r
    return out


def _sig(r: dict) -> tuple:
    return tuple(r.get(k) for k in SIGNATURE)


def write(state: Path, date: str, rows: list[dict]) -> int:
    """Append the rows whose situation differs from the stock's last stored one. Returns how many were added."""
    d = Path(state) / "situations"
    d.mkdir(parents=True, exist_ok=True)
    last = latest(read(state, date))
    new = [r for r in rows if r["sym"] not in last or _sig(last[r["sym"]]) != _sig(r)]
    if new:
        with open(d / f"{date}.jsonl", "a") as fh:
            for r in new:
                fh.write(json.dumps(r, default=str) + "\n")
    return len(new)


def summary(state: Path, date: str, now: str = "", bands: dict | None = None) -> dict:
    """situations/latest.json: today's stocks by event, for the dashboard and the reviewer."""
    rows = list(latest(read(state, date)).values())
    by: dict[str, list[str]] = {}
    for r in rows:
        by.setdefault(r["event"], []).append(r["sym"])
    out = {"date": date, "updated": now, "version": labels.VERSION, "market": labels.market(bands),
           "cell": labels.cell(bands), "stocks": len(rows),
           "by_event": {e: sorted(by[e]) for e in labels.EVENTS if e in by},
           "rows": sorted(rows, key=lambda r: (labels.EVENTS.index(r["event"]) if r["event"] in labels.EVENTS else 99, r["sym"])),
           "note": "Records only. Labels are fixed in tradebot/situation/labels.py; no rule reads them yet."}
    d = Path(state) / "situations"
    d.mkdir(parents=True, exist_ok=True)
    (d / "latest.json").write_text(json.dumps(out, indent=1, default=str))
    return out


def tag_trades(trades: pd.DataFrame, news: pd.DataFrame | None = None) -> pd.DataFrame:
    """Backtest side: add event, catalyst, key, move, tape and cell to a trades frame.

    `trades` needs `sym` and `entry_date`, and uses these when present: `gap` and `move` (fractions vs the prior
    close on the entry day), `halted`, `patterns`, and the scenario columns from research/autolab scenarios.tag()
    (vix, spy_trend, spy_vol, movers, follow, stock_vol). `news` is optional: one row per (date, sym) with a
    `catalyst` column (tradebot.newslab tags) and optionally `direction`.
    """
    t = trades.copy()
    t["_d"] = pd.to_datetime(t["entry_date"]).dt.strftime("%Y-%m-%d")
    cat: dict = {}
    if news is not None and len(news):
        n = news.copy()
        n["_d"] = pd.to_datetime(n["date"]).dt.strftime("%Y-%m-%d")
        cat = {(d, s): (c, dr) for d, s, c, dr in zip(n["_d"], n["sym"], n["catalyst"],
                                                      n["direction"] if "direction" in n else [""] * len(n))}
    rows = []
    for r in t.to_dict("records"):
        c, dr = cat.get((r["_d"], r["sym"]), (None, ""))
        rec = build(r["sym"], date=r["_d"], source="backtest", strategy=str(r.get("strategy") or ""),
                    gap=r.get("gap"), move=r.get("move"), rvol=r.get("rvol"), catalyst=c, direction=dr,
                    halted=bool(r.get("halted") or False), patterns=r.get("patterns") if isinstance(r.get("patterns"), (str, list)) else None,
                    bands={k: r.get(k) for k in labels.MARKET_LAYERS}, stock_vol=str(r.get("stock_vol") or ""),
                    cap_tier=str(r.get("tier") or ""))
        rows.append({k: rec[k] for k in ("event", "catalyst", "direction", "key", "move", "tape", "cell")})
    add = pd.DataFrame(rows, index=t.index)
    return pd.concat([trades.drop(columns=[c for c in add.columns if c in trades], errors="ignore"), add], axis=1)


def by_situation(tagged: pd.DataFrame, col: str = "event", net: str = "net", min_trades: int = 30) -> pd.DataFrame:
    """Net per trade by situation (reporting only; under `min_trades` is marked thin, as the scenario bands are)."""
    g = tagged.groupby(col)[net]
    out = pd.DataFrame({"n": g.size(), "net": g.mean(), "win": g.apply(lambda x: float((x > 0).mean()))})
    out["thin"] = out["n"] < min_trades
    return out.sort_values("n", ascending=False)
