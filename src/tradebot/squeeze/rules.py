"""Pure logic for the short-after-squeeze rule, the same as the research backtest (research/squeeze/).

Works on one stock's daily bars (split-adjusted, oldest first, last row = the latest completed day).
"""
from __future__ import annotations

import numpy as np


def events(c: np.ndarray, v: np.ndarray, f: dict) -> list[tuple[int, float, float]]:
    """(day index, base, run) for each event: the first close at 1+event_run times the lowest close of the
    previous `lookback_days`, with enough dollar volume, at most one per `event_gap_days`."""
    L, out, last = f["lookback_days"], [], -10**9
    for t in range(L, len(c)):
        base = float(np.min(c[t - L:t]))
        if base <= 0:
            continue
        run = c[t] / base - 1
        if run >= f["event_run"] and c[t] * v[t] >= f["min_dollar_volume"] and t - last > f["event_gap_days"]:
            out.append((t, base, float(run)))
            last = t
    return out


def stall_state(h: np.ndarray, c: np.ndarray, t: int, base: float, run: float, need: int, s: dict) -> dict:
    """Where the stock stands after event day t, using bars up to the last row.

    status: 'signal' (short at the next open; entry = len(c)), 'entered' (the signal came earlier, at index
    'entry'), 'running' / 'stalling' (waiting), 'gave back' or 'expired' (no trade).
    """
    n, L = len(c), 10
    for k in range(t + 1, min(n, t + s["max_wait_days"]) + 1):
        seg = h[t - L:k]
        p = t - L + int(np.argmax(seg))
        peak = float(seg.max())
        if c[k - 1] < base * (1 + s["keep_half_of_gain"] * run):
            return dict(status="gave back", peak=peak, peak_i=p, days_since_peak=k - 1 - p)
        if k - 1 - p >= need:
            return dict(status="signal" if k == n else "entered", entry=k, peak=peak, peak_i=p, days_since_peak=k - 1 - p)
    seg = h[t - L:n]
    p = t - L + int(np.argmax(seg))
    if n - t >= s["max_wait_days"]:
        return dict(status="expired", peak=float(seg.max()), peak_i=p, days_since_peak=n - 1 - p)
    return dict(status="running" if p == n - 1 else "stalling", peak=float(seg.max()), peak_i=p, days_since_peak=n - 1 - p)


def stop_price(entry: float, peak: float, tr: dict) -> float:
    stop = max(peak * (1 + tr["stop_above_peak_pct"] / 100), entry * (1 + tr["min_stop_pct"] / 100))
    return round(min(stop, entry * (1 + tr["stop_cap_pct"] / 100)), 2)


def borrow_cost(value: float, calendar_days: int, rate_pct_year: float) -> float:
    return value * rate_pct_year / 100 * max(1, calendar_days) / 360
