"""Load the rulebook settings from config/rulebook.yaml."""
from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

DEFAULT_PATH = Path(__file__).resolve().parents[2] / "config" / "rulebook.yaml"


def load_rulebook(path: str | Path = DEFAULT_PATH) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        rules = yaml.safe_load(f)
    total = sum(v for k, v in rules["scoring"].items() if isinstance(v, int))
    if total != 100:
        raise ValueError(f"Scoring points must add up to 100, got {total}")
    return rules


def risk_tier(rules: dict[str, Any], account_gbp: float) -> dict[str, Any]:
    """Return the position/trade caps for an account of this size."""
    tiers = sorted(rules["risk"]["tiers"], key=lambda t: t["min_account"])
    chosen = tiers[0]
    for tier in tiers:
        if account_gbp >= tier["min_account"]:
            chosen = tier
    return chosen
