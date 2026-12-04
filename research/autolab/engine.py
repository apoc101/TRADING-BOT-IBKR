"""Shared daily-bar trade simulator for the research loop.

One engine for every idea so results are comparable:
  - a signal on day t is known at the close of t; entry is the OPEN of t+1
  - stops/targets are checked on daily lows/highs with gap handling
    (a gap through the stop fills at the open, not at the stop)
  - if stop and target are both touched in one day, the stop is assumed first
  - IBKR Tiered fees on the real (unadjusted) share price, plus spread/slippage
  - shorts pay borrow
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd

TRADE_USD = 500.0          # James's trade size (£300-£500)
HOLDOUT_START = pd.Timestamp("2025-12-01")   # locked final year, see controls.py
DATA_START = pd.Timestamp("2017-01-01")      # 2016 is warm-up for indicators


@dataclass(frozen=True)
class Rule:
    side: int = 1            # +1 long, -1 short
    hold: int = 5            # trading days; exit at the close of the last day
    stop: float | None = None    # e.g. 0.10 = 10% adverse move from entry
    target: float | None = None  # e.g. 0.20 = 20% favourable move
    slip: float = 0.0005     # spread + slippage per side (0.05%), liquid names
    borrow: float = 0.03     # yearly borrow rate for shorts

    def d(self):
        return asdict(self)


class Market:
    """Numpy view of the panel plus the tradeable-universe masks."""

    def __init__(self, panel: dict, funds: set | None = None):
        self.dates = panel["close"].index
        self.cols = np.array(panel["close"].columns)
        self.o, self.h, self.l, self.c, self.v, self.rc = (
            np.array(panel[k].to_numpy(), dtype="float64") for k in
            ("open", "high", "low", "close", "volume", "rclose"))
        self.df = panel
        dv = (panel["close"] * panel["volume"]).rolling(20, min_periods=15).median()
        self.dollar_vol = dv
        px_ok = panel["rclose"] >= 5.0
        # Main tier: stand-in for ">$1bn, >$10m/day": $20m+/day median traded.
        # Backtest-only small tier ($300m-$1bn stand-in): $3m-$20m/day.
        # Alpaca has no market-cap or profit history, so cap/profit filters are
        # NOT applied here; a proposal must be re-checked against real caps.
        self.main = (px_ok & (dv >= 20e6)).to_numpy()
        self.small = (px_ok & (dv >= 3e6) & (dv < 20e6)).to_numpy()
        if funds:
            stock = ~np.isin(self.cols, list(funds))
            self.main = self.main & stock; self.small = self.small & stock
            self.stock = stock
        else:
            self.stock = np.ones(len(self.cols), dtype=bool)
        self.T, self.N = self.c.shape

    def frame(self, arr) -> pd.DataFrame:
        return pd.DataFrame(arr, index=self.dates, columns=self.cols)

    def idx(self, ts) -> int:
        return int(self.dates.searchsorted(pd.Timestamp(ts)))


def fees_pct(raw_price: np.ndarray, usd: float = TRADE_USD) -> np.ndarray:
    """IBKR Tiered round-trip cost as a fraction of trade value (commission only)."""
    shares = np.maximum(np.floor(usd / raw_price), 1.0)
    value = shares * raw_price
    comm = np.minimum(np.maximum(0.0035 * shares, 0.35), 0.01 * value)
    per_side = comm + 0.0032 * shares      # + exchange and clearing fees
    return 2.0 * per_side / value + 0.00003  # + regulatory on the sell side


def simulate(mkt: Market, ti: np.ndarray, ni: np.ndarray, rule: Rule) -> pd.DataFrame:
    """Simulate trades for signals at (day index ti, column index ni).

    Returns one row per trade: entry date, symbol, gross and net return, days held.
    Signals whose entry day has no bar are dropped.
    """
    ti = np.asarray(ti); ni = np.asarray(ni)
    ei = ti + 1
    ok = ei < mkt.T
    ti, ni, ei = ti[ok], ni[ok], ei[ok]
    entry = mkt.o[ei, ni]
    ok = np.isfinite(entry) & (entry > 0)
    ti, ni, ei, entry = ti[ok], ni[ok], ei[ok], entry[ok]
    n = len(ei)
    exit_px = np.full(n, np.nan)
    days = np.zeros(n, dtype=int)
    live = np.ones(n, dtype=bool)
    last_close = entry.copy()
    s = rule.side
    stop_px = entry * (1 - s * rule.stop) if rule.stop else None
    tgt_px = entry * (1 + s * rule.target) if rule.target else None
    for k in range(rule.hold):
        di = ei + k
        inb = di < mkt.T
        dic = np.minimum(di, mkt.T - 1)
        o, h, l, c = (a[dic, ni] for a in (mkt.o, mkt.h, mkt.l, mkt.c))
        has = inb & np.isfinite(c) & live
        # delisted / data ends: exit at the last close we saw
        gone = live & ~has
        exit_px[gone] = last_close[gone]; days[gone] = k; live[gone] = False
        if rule.stop:
            adverse = l if s > 0 else h
            hit = has & live & ((adverse <= stop_px) if s > 0 else (adverse >= stop_px))
            fill = np.where((o <= stop_px) if s > 0 else (o >= stop_px), o, stop_px)
            if k == 0:  # entry is the open, so a "gap" on day 0 is not possible
                fill = stop_px
            exit_px[hit] = fill[hit]; days[hit] = k + 1; live[hit] = False
        if rule.target:
            fav = h if s > 0 else l
            hit = has & live & ((fav >= tgt_px) if s > 0 else (fav <= tgt_px))
            fill = np.where((o >= tgt_px) if s > 0 else (o <= tgt_px), o, tgt_px)
            if k == 0:
                fill = tgt_px
            exit_px[hit] = fill[hit]; days[hit] = k + 1; live[hit] = False
        last_close = np.where(has, c, last_close)
        if k == rule.hold - 1:
            exit_px[live] = last_close[live]; days[live] = k + 1; live[live] = False
    gross = s * (exit_px / entry - 1.0)
    raw = mkt.rc[ti, ni]
    raw = np.where(np.isfinite(raw) & (raw > 0), raw, entry)
    cost = fees_pct(raw) + 2 * rule.slip
    if s < 0:
        cost = cost + rule.borrow * np.maximum(days, 1) * 1.45 / 365.0  # calendar days
    return pd.DataFrame({
        "entry_date": mkt.dates[ei], "sym": mkt.cols[ni], "ti": ti, "ni": ni,
        "gross": gross, "net": gross - cost, "days": days})


def events(mkt: Market, signal: np.ndarray, hold: int, lo=DATA_START, hi=None):
    """Turn a boolean day-by-stock signal into (ti, ni), one open trade per stock."""
    hi = hi or HOLDOUT_START
    a, b = mkt.idx(lo), mkt.idx(hi)
    sig = signal.copy()
    sig[:a] = False
    sig[max(b - 1, 0):] = False   # entry day must be before `hi`
    ti, ni = np.nonzero(sig)
    order = np.lexsort((ti, ni))
    ti, ni = ti[order], ni[order]
    keep = np.ones(len(ti), dtype=bool)
    last_n, free_from = -1, -1
    for q in range(len(ti)):
        if ni[q] != last_n:
            last_n, free_from = ni[q], -1
        if ti[q] < free_from:
            keep[q] = False
        else:
            free_from = ti[q] + hold + 1
    ti, ni = ti[keep], ni[keep]
    order = np.argsort(ti, kind="stable")
    return ti[order], ni[order]


def account_sim(trades: pd.DataFrame, slots: int = 3, seeds: int = 20, start: float = 1270.0):
    """Tiny-account check: `slots` equal positions, same-day signals picked at random.

    Returns yearly % and average weekly % (compounded), averaged over seeds.
    Pooled per-trade averages mislead when signals cluster; this is the antidote.
    """
    if trades.empty:
        return {"per_year": 0.0, "per_week": 0.0, "worst_fall": 0.0, "taken": 0}
    t = trades.sort_values("entry_date").reset_index(drop=True)
    exit_date = t["entry_date"] + pd.to_timedelta(np.ceil(t["days"] * 1.45).astype(int), unit="D")
    span_days = max((exit_date.max() - t["entry_date"].min()).days, 30)
    out = []
    for seed in range(seeds):
        rng = np.random.default_rng(seed)
        order = t.assign(r=rng.random(len(t)), x=exit_date).sort_values(["entry_date", "r"])
        cash, open_pos, curve, taken = start, [], [], 0   # open_pos: (exit, stake, net)
        for ed, x, net in zip(order["entry_date"], order["x"], order["net"]):
            still = []
            for (px, stake, pn) in open_pos:
                if px <= ed:
                    cash += stake * (1 + pn)
                else:
                    still.append((px, stake, pn))
            open_pos = still
            if len(open_pos) < slots:
                equity = cash + sum(p[1] for p in open_pos)
                stake = min(cash, equity / slots)
                if stake > 50:
                    cash -= stake; open_pos.append((x, stake, net)); taken += 1
            curve.append(cash + sum(p[1] * (1 + min(p[2], 0)) for p in open_pos))
        final = cash + sum(p[1] * (1 + p[2]) for p in open_pos)
        curve = np.array(curve + [final])
        fall = float((curve / np.maximum.accumulate(curve) - 1).min())
        out.append((final / start, fall, taken))
    growth = np.mean([o[0] for o in out])
    yrs = span_days / 365.25
    return {"per_year": float(growth ** (1 / yrs) - 1) if growth > 0 else -1.0,
            "per_week": float(growth ** (1 / (yrs * 52)) - 1) if growth > 0 else -1.0,
            "worst_fall": float(np.mean([o[1] for o in out])),
            "taken": int(np.mean([o[2] for o in out]))}
