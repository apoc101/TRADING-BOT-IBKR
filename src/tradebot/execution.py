"""Fill quality and the rule-version stamp: the first pieces of the executor bot (docs/execution-quality.md).

Every order that fills is written to <state>/fills.csv with the quote as it stood when the bot decided
(bid, ask, mid) and the price Alpaca actually filled, so slippage is measured, not assumed. Costs are
signed so that a positive number is always money lost: paying above the mid on a buy, receiving below it
on a sell. Stop orders have no decision quote; their reference is the stop price.

Usage: python -m tradebot.execution --state paper-log      (prints the summary)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COLS = ["date", "time", "strategy", "sleeve", "symbol", "side", "why", "qty", "order_type", "reference", "bid", "ask", "mid",
        "spread_pct", "fill_price", "cost_vs_ref_pct", "cost_vs_touch_pct", "cost_usd", "rules_version"]
BUYS = ("buy", "cover")            # sides that pay the ask


@lru_cache(maxsize=1)
def rules_version() -> str:
    """Which code and settings made a decision: '<commit>/<hash of config/*.yaml>'."""
    sha = os.environ.get("GITHUB_SHA", "")[:7]
    if not sha:
        try:
            sha = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.SubprocessError):
            sha = ""
    h = hashlib.sha1()
    for f in sorted((ROOT / "config").glob("*.yaml")):
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return f"{sha or 'nogit'}/{h.hexdigest()[:8]}"


def measure(side: str, fill: float, q: dict | None = None, stop_price: float | None = None) -> dict:
    """Slippage of one fill. With a quote: against the mid (the full cost of crossing) and against the
    touch (ask for a buy, bid for a sell: what was lost beyond the spread). With only a stop price:
    against the stop. Positive = worse for us."""
    sign = 1 if side in BUYS else -1
    out = dict(reference=None, bid=None, ask=None, mid=None, spread_pct=None, cost_vs_ref_pct=None, cost_vs_touch_pct=None)
    if q and q.get("bp") and q.get("ap"):
        bid, ask = float(q["bp"]), float(q["ap"])
        mid = (bid + ask) / 2
        touch = ask if sign > 0 else bid
        out.update(reference="mid", bid=bid, ask=ask, mid=round(mid, 4), spread_pct=round((ask - bid) / mid * 100, 4),
                   cost_vs_ref_pct=round(sign * (fill / mid - 1) * 100, 4), cost_vs_touch_pct=round(sign * (fill / touch - 1) * 100, 4))
    elif stop_price:
        out.update(reference="stop", cost_vs_ref_pct=round(sign * (fill / float(stop_price) - 1) * 100, 4))
    return out


def record(state: Path, *, date: str, time: str, strategy: str, sleeve: str, symbol: str, side: str, why: str, qty: int,
           order_type: str, fill_price: float, q: dict | None = None, stop_price: float | None = None) -> dict:
    """Append one fill to <state>/fills.csv. Never raises: measuring must not break trading."""
    try:
        m = measure(side, float(fill_price), q, stop_price)
        cost = m["cost_vs_ref_pct"]
        row = dict(date=date, time=time, strategy=strategy, sleeve=sleeve, symbol=symbol, side=side, why=why, qty=int(qty),
                   order_type=order_type, fill_price=round(float(fill_price), 4),
                   cost_usd=None if cost is None else round(cost / 100 * float(fill_price) * int(qty), 2),
                   rules_version=rules_version(), **m)
        f = Path(state) / "fills.csv"
        new = not f.exists() or f.stat().st_size == 0
        with open(f, "a", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=COLS)
            if new:
                w.writeheader()
            w.writerow(row)
        return row
    except Exception as e:  # noqa: BLE001
        print(f"fill quality: could not record {symbol} {side}: {type(e).__name__}: {e}")
        return {}


def order_type(o: dict | None) -> str:
    return str((o or {}).get("type") or "unknown")


def summary(state: Path) -> dict | None:
    """Average cost per side and order type, for the dashboard and the daily reviewer. None before the first fill."""
    f = Path(state) / "fills.csv"
    if not f.exists() or f.stat().st_size == 0:
        return None
    import pandas as pd
    d = pd.read_csv(f)
    if d.empty:
        return None
    for c in ("cost_vs_ref_pct", "cost_vs_touch_pct", "cost_usd", "spread_pct"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    def block(x):
        q = x[x["reference"] == "mid"]
        s = x[x["reference"] == "stop"]
        r = lambda v: None if pd.isna(v) else round(float(v), 3)  # noqa: E731
        return dict(fills=int(len(x)), with_quote=int(len(q)), avg_cost_vs_mid_pct=r(q["cost_vs_ref_pct"].mean()),
                    avg_cost_beyond_touch_pct=r(q["cost_vs_touch_pct"].mean()), avg_spread_pct=r(q["spread_pct"].mean()),
                    stop_fills=int(len(s)), avg_stop_slip_pct=r(s["cost_vs_ref_pct"].mean()), total_cost_usd=r(x["cost_usd"].sum()))
    return dict(all=block(d), by_side={k: block(g) for k, g in d.groupby("side")}, by_strategy={k: block(g) for k, g in d.groupby("strategy")},
                market_orders=int((d["order_type"] == "market").sum()), last_date=str(d["date"].max()))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", required=True)
    print(json.dumps(summary(Path(ap.parse_args().state)), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
