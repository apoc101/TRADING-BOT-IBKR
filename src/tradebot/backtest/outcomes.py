"""What happens to a trade opened the morning after each (day, stock) signal.

Exits depend only on prices, not on the account, so they are worked out once
for every possible entry. The account simulation and the random-entry runs
then all share exactly the same exits.

Daily-bar assumptions (all on the cautious side):
- entry at the next open; skipped if that open is more than 2% above the close
- if a day's range touches both stop and target, the stop is assumed hit first
- a gap through the stop fills at the open, not at the stop price
- the move-to-breakeven only takes effect from the following day
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from tradebot.scoring.engine import Panel

REASONS = ["stop", "breakeven", "target", "time", "end_of_data"]


@dataclass
class Outcomes:
    valid: np.ndarray        # [T, N] an entry is possible the morning after day t
    entry: np.ndarray        # entry price (next open)
    exit_price: np.ndarray   # exit price before trading costs
    exit_day: np.ndarray     # index of the exit day
    reason: np.ndarray       # index into REASONS
    limit_exit: np.ndarray   # exit was a resting limit order at the target (no slippage)

    @property
    def gross_return(self) -> np.ndarray:
        return np.where(self.valid, self.exit_price / self.entry - 1, np.nan)


def _ahead(a: np.ndarray, k: int) -> np.ndarray:
    out = np.full_like(a, np.nan, dtype=float)
    if k < len(a):
        out[: len(a) - k] = a[k:]
    return out


def compute(panel: Panel, rules: dict) -> Outcomes:
    ex, gap = rules["exits"], rules["entries"]["swing"]["skip_if_gap_up_pct"] / 100
    O, H, L, C = (x.to_numpy(float) for x in (panel.open, panel.high, panel.low, panel.close))
    atr = panel.atr.to_numpy(float)
    T = len(O)

    entry = _ahead(O, 1)
    valid = np.isfinite(entry) & np.isfinite(atr) & np.isfinite(C) & (entry <= C * (1 + gap))
    if ex.get("stop_pct"):     # fixed percentage stop instead of a multiple of the daily range
        stop = entry * (1 - ex["stop_pct"] / 100)
    else:
        stop = entry - ex["stop_atr"] * atr
    if ex.get("target_pct"):   # fixed percentage take-profit instead of a multiple of the daily range
        target = entry * (1 + ex["target_pct"] / 100)
    else:
        target = entry + ex["target_atr"] * atr
    trigger = entry + (ex["breakeven_after_atr"] or np.inf) * atr

    alive = valid.copy()
    exit_price = np.full(O.shape, np.nan)
    exit_day = np.full(O.shape, -1, dtype=np.int32)
    reason = np.full(O.shape, -1, dtype=np.int8)
    limit_exit = np.zeros(O.shape, dtype=bool)
    at_breakeven = np.zeros(O.shape, dtype=bool)
    last_close = entry.copy()
    days = np.arange(T)[:, None]

    def close_out(mask, price, why, limit=False):
        mask = mask & alive
        exit_price[mask] = price[mask]
        exit_day[mask] = np.broadcast_to(day_idx, O.shape)[mask]
        reason[mask] = why
        limit_exit[mask] = limit
        alive[mask] = False

    hold = ex["time_limit_days"]
    for k in range(hold):
        day_idx = np.minimum(days + 1 + k, T - 1)
        o, h, l, c = (_ahead(x, 1 + k) for x in (O, H, L, C))
        traded = np.isfinite(o)
        stop_why = np.where(at_breakeven, 1, 0)
        if k > 0:
            m = traded & (o <= stop) & alive
            exit_price[m], reason[m] = o[m], stop_why[m]
            exit_day[m] = np.broadcast_to(day_idx, O.shape)[m]
            alive[m] = False
        m = traded & (l <= stop) & alive
        exit_price[m], reason[m] = stop[m], stop_why[m]
        exit_day[m] = np.broadcast_to(day_idx, O.shape)[m]
        alive[m] = False
        if k > 0:
            close_out(traded & (o >= target), o, 2, limit=True)
        close_out(traded & (h >= target), target, 2, limit=True)
        moved = traded & alive & (h >= trigger)
        stop[moved] = np.maximum(stop[moved], entry[moved])
        at_breakeven |= moved
        last_close = np.where(traded & np.isfinite(c), c, last_close)
        beyond = (days + 1 + k) >= T - 1
        if k == hold - 1:
            close_out(np.ones_like(alive), last_close, 3)
        else:
            close_out(beyond, last_close, 4)

    return Outcomes(valid, entry, exit_price, exit_day, reason, limit_exit)
