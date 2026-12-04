"""Decision stage: the shared safety checks every strategy's candidates pass through.

Each strategy lists its checks in order; the first one that fails is the reason the trade is skipped
(logged with the decision). The checks that protect the account live here once, not copied per bot:
the TJX block, the kill switch, symbols held by another bot, and the rulebook account limits.
The strategy allocator (phase 4) will sit after these checks and can only choose between candidates
that passed them.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable, Iterable

from tradebot import control
from tradebot.paper import logic

Check = Callable[[], "str | None"]


def first_failure(checks: Iterable[Check]) -> str | None:
    """Run checks in order and return the first reason to skip, or None. Later checks are not run."""
    for c in checks:
        why = c()
        if why:
            return why
    return None


def excluded(sym: str, rules: dict) -> str | None:
    return "excluded symbol (TJX)" if sym in rules["universe"]["excluded_symbols"] else None


def kill_switch(root_state: Path) -> str | None:
    return control.halted(root_state)                         # docs/overseer.md; fails safe


def positions_in(state_file: Path) -> set[str]:
    """Symbols open in another bot's state file (empty if it has none)."""
    try:
        return {p["symbol"] for p in json.loads(Path(state_file).read_text()).get("positions", [])} if Path(state_file).exists() else set()
    except (ValueError, OSError):
        return set()


def account_limits(net_by_date: dict, start_balance: float, today: str, rules: dict) -> tuple[str | None, float]:
    """Rulebook limits (5% bad week, 10% pause then half size, 15% stop): (reason or None, size multiplier)."""
    return logic.account_limits(net_by_date, start_balance, today, rules["risk"])
