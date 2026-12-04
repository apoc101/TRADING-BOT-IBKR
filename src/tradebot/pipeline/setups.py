"""Setup stage: every strategy writes its candidate trades to one shared file, in one format.

<state>/days/<date>/setups.jsonl, one line per new candidate per pass:
  time, strategy, sleeve, symbol, side ("buy" or "short"), score, eligible, stop_pct, hold,
  ladder and tested_net_pct (from config/strategies.yaml), evidence (the strategy's own fields).

The decision stage reads candidates in this format, so a new strategy plugs in by writing setups,
and the strategy allocator (phase 4) can compare candidates from several strategies on one footing.
Writing a setup never places an order.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from tradebot.pipeline import registry


def make(strategy: str, symbol: str, side: str, *, score=None, eligible: bool = True, stop_pct=None,
         evidence: dict | None = None) -> dict:
    reg = registry.get(strategy)
    return dict(strategy=strategy, sleeve=reg.get("sleeve", strategy), symbol=symbol, side=side,
                score=score, eligible=bool(eligible), stop_pct=stop_pct, hold=reg.get("hold"),
                ladder=reg.get("ladder"), tested_net_pct=(reg.get("tested") or {}).get("net_pct_per_trade"),
                evidence=evidence or {})


def record(day_dir: Path, setups: list[dict], now: pd.Timestamp | None = None) -> None:
    if not setups:
        return
    t = (now or pd.Timestamp.now(tz="America/New_York")).strftime("%H:%M:%S")
    with open(Path(day_dir) / "setups.jsonl", "a") as fh:
        for s in setups:
            fh.write(json.dumps({"time": t, **s}, default=str) + "\n")


def read(day_dir: Path) -> list[dict]:
    f = Path(day_dir) / "setups.jsonl"
    if not f.exists():
        return []
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
