"""Which hourly windows of a US session are finished AND visible on the 15-minute-delayed feed.

Everything is anchored on the exchange's own clock (New York), so UK/US clock changes need no special case:
the first run is 75 minutes after the open (first hour + the 15-minute delay), which is 15:45 in the UK for
most of the year and 14:45 UK in the few weeks when the US and UK clocks are out of step.
A window is "available" only once its last bar is older than the feed delay. Nothing here looks at a bar
that is still forming.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import pandas as pd

NY = "America/New_York"


@dataclass(frozen=True)
class Window:
    idx: int                    # 0 = first hour
    start: pd.Timestamp         # UTC, exchange time of the first bar's start
    end: pd.Timestamp           # UTC, end of the last bar
    available_at: pd.Timestamp  # UTC, when the delayed feed first shows the whole window

    @property
    def key(self) -> str:       # "1030" = the window that ends 10:30 New York
        return self.end.tz_convert(NY).strftime("%H%M")

    @property
    def label(self) -> str:
        return f"{self.start.tz_convert(NY):%H:%M}-{self.end.tz_convert(NY):%H:%M} New York"

    @property
    def minutes(self) -> int:
        return int((self.end - self.start).total_seconds() // 60)


def _easter(y: int) -> date:
    a, b, c = y % 19, y // 100, y % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return date(y, month, day + 1)


def _nth(y: int, month: int, weekday: int, n: int) -> date:
    """n-th weekday of a month (n=-1: the last one). Monday = 0."""
    if n > 0:
        d = date(y, month, 1)
        return d + timedelta(days=(weekday - d.weekday()) % 7 + 7 * (n - 1))
    d = date(y + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def _observed(d: date) -> date | None:
    if d.weekday() == 5:        # Saturday: the Friday before (not for New Year's Day, which NYSE does not move back)
        return None if (d.month, d.day) == (1, 1) else d - timedelta(days=1)
    return d + timedelta(days=1) if d.weekday() == 6 else d


def us_holidays(y: int) -> set[date]:
    """NYSE full-day holidays by rule. Used only when Alpaca's calendar cannot be read."""
    days = [_observed(date(y, 1, 1)), _nth(y, 1, 0, 3), _nth(y, 2, 0, 3), _easter(y) - timedelta(days=2),
            _nth(y, 5, 0, -1), _observed(date(y, 6, 19)), _observed(date(y, 7, 4)), _nth(y, 9, 0, 1),
            _nth(y, 11, 3, 4), _observed(date(y, 12, 25))]
    return {d for d in days if d}


def us_early_closes(y: int) -> set[date]:
    """13:00 closes: the day after Thanksgiving, Christmas Eve and 3 July when they are weekdays."""
    out = {_nth(y, 11, 3, 4) + timedelta(days=1)}
    for d in (date(y, 12, 24), date(y, 7, 3)):
        if d.weekday() < 5 and d not in us_holidays(y):
            out.add(d)
    return out


def rule_session(day: str) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """Open and close (UTC) from the holiday rules, or None when the market is shut."""
    d = date.fromisoformat(day)
    if d.weekday() >= 5 or d in us_holidays(d.year):
        return None
    close = "13:00" if d in us_early_closes(d.year) else "16:00"
    return (pd.Timestamp(f"{day} 09:30", tz=NY).tz_convert("UTC"), pd.Timestamp(f"{day} {close}", tz=NY).tz_convert("UTC"))


def session(alp, day: str) -> tuple[pd.Timestamp, pd.Timestamp] | None:
    """Open and close (UTC) for a New York date: Alpaca's calendar first (it knows one-off closures and
    half days), the holiday rules if that fails."""
    try:
        cal = [c for c in alp.calendar(day, day) if c.get("date") == day]
        if not cal:
            return None
        o, c = cal[0]["open"], cal[0]["close"]
        return (pd.Timestamp(f"{day} {o}", tz=NY).tz_convert("UTC"), pd.Timestamp(f"{day} {c}", tz=NY).tz_convert("UTC"))
    except Exception:
        return rule_session(day)


def windows(open_: pd.Timestamp, close: pd.Timestamp, minutes: int = 60, delay_minutes: int = 15,
            margin_seconds: int = 30) -> list[Window]:
    """Hourly windows from the open; the last one is shorter when the session does not divide evenly."""
    out, start, i = [], open_, 0
    while start < close:
        end = min(start + pd.Timedelta(minutes=minutes), close)
        out.append(Window(i, start, end, end + pd.Timedelta(minutes=delay_minutes, seconds=margin_seconds)))
        start, i = end, i + 1
    return out


def visible_until(now: pd.Timestamp, delay_minutes: int = 15, margin_seconds: int = 30, step: int = 5) -> pd.Timestamp:
    """End of the newest finished 5-minute bar the delayed feed can show at `now`."""
    return (now - pd.Timedelta(minutes=delay_minutes, seconds=margin_seconds)).floor(f"{step}min")
