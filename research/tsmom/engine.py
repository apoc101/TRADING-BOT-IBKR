"""Daily portfolio simulator for the volatility-adjusted time-series momentum (TSMOM) tests.

Signals use closes up to and including the signal day (last trading day of the week or month).
Trades happen at the next day's open, the way a once-a-day pass before the open would trade.
Costs per order: IBKR fixed pricing (0.005 USD a share, 1 USD minimum, at most 1% of the order)
plus a slippage allowance per side (half the spread). Fractional shares are allowed (IBKR and
Alpaca both offer them), so the 1 USD minimum is what bites at a small account size.
Positions are only traded when they open, close, or drift more than `band` from target, to save fees.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

YEAR = 252


@dataclass
class Costs:
    per_share: float = 0.005
    minimum: float = 1.0
    max_pct: float = 0.01
    slippage: float = 0.0005   # per side, fraction of the order value
    share_price: float = 50.0  # per-share fee uses a typical price: adjusted history can show
                               # cents for a stock that really traded at $40, inflating share counts

    def fee(self, value: float, price: float) -> float:
        if value <= 0:
            return 0.0
        f = max(self.minimum, self.per_share * value / self.share_price)
        return min(f, self.max_pct * value) + self.slippage * value


@dataclass
class Result:
    equity: pd.Series
    weights: pd.DataFrame
    fees: float
    turnover: float
    trades: pd.DataFrame = field(default_factory=pd.DataFrame)


def signal_days(index: pd.DatetimeIndex, freq: str) -> pd.DatetimeIndex:
    """Last trading day of each period ('M' month, 'W' week)."""
    s = pd.Series(index, index=index)
    key = index.to_period("M" if freq == "M" else "W-FRI")
    return pd.DatetimeIndex(s.groupby(key).max().values)


def simulate(close: pd.DataFrame, open_: pd.DataFrame, targets: pd.DataFrame, start_cash: float,
             costs: Costs, band: float = 0.25, start: str | None = None, end: str | None = None) -> Result:
    """targets: weights (rows = signal days, cols = symbols), set at that day's close, traded next open."""
    close = close.loc[start:end]
    open_ = open_.reindex_like(close)
    cols = close.columns
    tg = targets.reindex(columns=cols).fillna(0.0)
    tg = tg[(tg.index >= close.index[0]) & (tg.index <= close.index[-1])]
    exec_on = {}
    idx = close.index
    for d in tg.index:
        pos = idx.searchsorted(d, side="right")
        if pos < len(idx):
            exec_on[idx[pos]] = tg.loc[d].values

    c = close.values
    o = open_.values
    o = np.where(np.isnan(o), c, o)
    n = len(cols)
    h = np.zeros(n)                    # dollars held per symbol
    cash = start_cash
    last_px = np.full(n, np.nan)
    eq = np.empty(len(idx))
    wrec = {}
    fees_total = 0.0
    traded = 0.0
    inv = np.zeros(n)
    out = np.zeros(n)
    opened = [None] * n
    trades = []

    def close_pos(j, d, value):
        nonlocal cash, fees_total
        f = costs.fee(value, last_px[j])
        cash += value - f
        fees_total += f
        out[j] += value - f
        trades.append((cols[j], opened[j], d, inv[j], out[j]))
        inv[j] = out[j] = 0.0
        opened[j] = None

    for t, d in enumerate(idx):
        px_c = c[t]
        px_o = o[t]
        valid = ~np.isnan(px_c)
        if t > 0:
            gap = np.where(valid & ~np.isnan(last_px), px_o / last_px, 1.0)
            h *= gap
        # a held symbol whose data has ended is sold at its last price
        dead = (h > 0) & ~valid
        for j in np.where(dead)[0]:
            v = h[j]
            h[j] = 0.0
            close_pos(j, d, v)
        if d in exec_on:
            w = np.where(valid, exec_on[d], 0.0)
            E = cash + h.sum()
            target = w * E
            for j in np.where((target > 0) | (h > 0))[0]:
                diff = target[j] - h[j]
                if target[j] > 0 and h[j] > 0 and abs(diff) < band * target[j]:
                    continue
                if diff == 0:
                    continue
                if target[j] == 0:
                    v = h[j]
                    h[j] = 0.0
                    last_px[j] = px_o[j]
                    close_pos(j, d, v)
                    traded += v
                    continue
                f = costs.fee(abs(diff), px_o[j])
                fees_total += f
                traded += abs(diff)
                if diff > 0:
                    if opened[j] is None:
                        opened[j] = d
                    inv[j] += diff + f
                    cash -= diff + f
                else:
                    out[j] += -diff - f
                    cash += -diff - f
                h[j] = target[j]
            wrec[d] = h / max(cash + h.sum(), 1e-9)
        intraday = np.where(valid, px_c / px_o, 1.0) if d in exec_on else None
        if intraday is not None:
            h *= intraday
        else:
            if t > 0:
                h *= np.where(valid, px_c / px_o, 1.0)
        last_px = np.where(valid, px_c, last_px)
        eq[t] = cash + h.sum()

    equity = pd.Series(eq, index=idx)
    tr = pd.DataFrame(trades, columns=["symbol", "opened", "closed", "paid_in", "taken_out"])
    if len(tr):
        tr["ret"] = tr["taken_out"] / tr["paid_in"] - 1
    years = len(idx) / YEAR
    return Result(equity, pd.DataFrame(wrec, index=cols).T, fees_total,
                  traded / max(equity.mean(), 1) / years, tr)


def stats(eq: pd.Series) -> dict:
    r = eq.pct_change().dropna()
    years = len(r) / YEAR
    cagr = (eq.iloc[-1] / eq.iloc[0]) ** (1 / years) - 1
    vol = r.std() * np.sqrt(YEAR)
    dd = (eq / eq.cummax() - 1).min()
    return {"cagr": cagr, "vol": vol, "sharpe": (r.mean() * YEAR) / vol if vol > 0 else np.nan,
            "max_dd": dd, "total": eq.iloc[-1] / eq.iloc[0] - 1}


# ---------- signal helpers ----------

def realized_vol(close: pd.DataFrame, window: int = 60) -> pd.DataFrame:
    r = close.pct_change(fill_method=None)
    return r.rolling(window, min_periods=int(window * 0.8)).std() * np.sqrt(YEAR)


def trailing_return(close: pd.DataFrame, days: int, skip: int = 0) -> pd.DataFrame:
    return close.shift(skip) / close.shift(days) - 1
