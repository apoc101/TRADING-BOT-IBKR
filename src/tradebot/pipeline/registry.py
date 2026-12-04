"""Strategy registry: config/strategies.yaml (ladder step, tested results, risk budget per strategy)."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
LADDER = ("research", "shadow", "paper", "small_live", "live")


@lru_cache(maxsize=1)
def load(path: str | None = None) -> dict:
    p = Path(path) if path else ROOT / "config" / "strategies.yaml"
    reg = yaml.safe_load(p.read_text())["strategies"]
    for name, s in reg.items():
        if s.get("ladder") not in LADDER:
            raise ValueError(f"strategy {name}: ladder must be one of {LADDER}")
    return reg


def get(name: str) -> dict:
    return load().get(name, {})


def may_trade(name: str) -> bool:
    """Shadow and research strategies are recorded but never sent to the broker."""
    return get(name).get("ladder") in ("paper", "small_live", "live")
