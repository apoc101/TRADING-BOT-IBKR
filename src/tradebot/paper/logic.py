"""The paper trader's rules as plain functions, so they can be tested without Alpaca.

VWAP reclaim (as tested on 10 years of Alpaca history, research/alpaca/3_reclaim_and_bounce.py):
a 15-minute close 2.5%+ below the session VWAP (bar 3, 10:15 New York, or later), then the first
later close back at or above the VWAP (by the bar starting 15:00): buy at the next bar's open.
Sell: stop 4% down; at +1.5% the ratchet starts (selling level steps up 0.5 points with bar closes,
never down); everything is sold from the 15:45 bar.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


# --- signals ----------------------------------------------------------------------
def reclaim_bar(closes: np.ndarray, vwap: np.ndarray, bars: np.ndarray, drop_pct: float,
                first: int, last: int) -> int | None:
    """Bar number of the first reclaim of the day, or None. Arrays are the day's completed bars in order."""
    gap = (closes / vwap - 1) * 100
    armed = False
    for k in range(len(bars)):
        if bars[k] > last:
            break
        if bars[k] < first or not np.isfinite(gap[k]):
            continue
        if armed and gap[k] >= 0:
            return int(bars[k])
        if gap[k] <= -drop_pct:
            armed = True
    return None


def session_vwap(vw: np.ndarray, v: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    vw = np.where(np.isfinite(vw), vw, (h + l + c) / 3)
    cv = np.cumsum(v)
    return np.cumsum(vw * v) / np.where(cv > 0, cv, np.nan)


# --- exits ------------------------------------------------------------------------
def ratchet_level(close_ret: float, target: float, step: float, current: float | None) -> float | None:
    """Selling level (as a return on entry) once the close is at or above the target. Never comes down."""
    if close_ret < target:
        return current
    lvl = target + math.floor((close_ret - target) / step + 1e-9) * step
    return lvl if current is None else max(current, lvl)


# --- quotes and order prices ------------------------------------------------------
@dataclass
class Price:
    ok: bool
    limit: float | None
    method: str          # "ask", "bid", "last trade", or why it failed
    shown: int | None    # shares displayed on our side of the quote


def buy_price(q: dict | None, t: dict | None, age_q: float | None, age_t: float | None, cfg: dict) -> Price:
    """Limit price for a buy at the ask. Never invents a price: no fresh data means unresolved."""
    o = cfg["orders"]
    if q and q.get("ap") and q.get("bp") and age_q is not None and age_q <= o["quote_max_age_s"]:
        spread = (q["ap"] - q["bp"]) / ((q["ap"] + q["bp"]) / 2) * 100
        if spread <= o["quote_max_spread_pct"]:
            return Price(True, round(q["ap"] * (1 + o["limit_buffer_pct"] / 100), 2), "ask", int(q.get("as") or 0))
    if t and t.get("p") and age_t is not None and age_t <= o["quote_max_age_s"]:
        return Price(True, round(t["p"] * (1 + o["trade_fallback_premium_pct"] / 100), 2), "last trade",
                     int(q.get("as") or 0) if q else None)
    why = "no quote" if not q or not q.get("ap") else "stale quote" if (age_q or 1e9) > o["quote_max_age_s"] else "wide quote, no fresh trade"
    return Price(False, None, why, None)


def sell_price(q: dict | None, age_q: float | None, cfg: dict) -> Price:
    o = cfg["orders"]
    if q and q.get("bp") and q.get("ap") and age_q is not None and age_q <= o["quote_max_age_s"]:
        spread = (q["ap"] - q["bp"]) / ((q["ap"] + q["bp"]) / 2) * 100
        if spread <= o["quote_max_spread_pct"]:
            return Price(True, round(q["bp"] * (1 - o["limit_buffer_pct"] / 100), 2), "bid", int(q.get("bs") or 0))
    return Price(False, None, "no usable bid", None)


# --- sizing and limits ------------------------------------------------------------
def shares_for(price: float, shown: int | None, cfg: dict, mult: float = 1.0) -> tuple[int, str | None]:
    """Whole shares for one trade, or 0 and the reason. mult halves the size after a drawdown pause."""
    o = cfg["orders"]
    n = int(o["trade_size_usd"] * mult // price)
    if n == 0:
        if price > o["max_trade_usd"]:
            return 0, f"one share (${price:.0f}) costs more than ${o['max_trade_usd']}"
        n = 1
    if shown is not None and shown > 0:
        cap = int(shown * o["displayed_size_cap"])
        if cap < 1:
            return 0, f"size cap: 10% of {shown} shown shares is under one share"
        if cap < n:
            n = cap
    return n, None


def fee(shares: int, price: float, cfg: dict, side: str = "buy") -> float:
    """Estimated IBKR Tiered cost of one order: commission (per share, with a minimum and a cap),
    exchange and clearing fees per share, and on sells the regulatory fees."""
    r = cfg["risk"]
    value = shares * price
    cost = min(max(shares * r["fee_per_share_usd"], r["fee_min_usd"]), value * r["fee_max_pct"] / 100)
    cost += shares * (r.get("exchange_per_share_usd", 0) + r.get("clearing_per_share_usd", 0))
    if side == "sell":
        cost += value * r.get("sec_fee_pct", 0) / 100 + shares * r.get("finra_taf_per_share_usd", 0)
    return cost


def halt_check(day_start: float, realised_today: float, open_risk: float, new_risk: float, cfg: dict) -> str | None:
    """Daily loss halt: realised losses today plus planned risk on open trades and the new one."""
    limit = day_start * cfg["risk"]["daily_loss_halt_pct"] / 100
    used = max(0.0, -realised_today) + open_risk
    if used >= limit:
        return f"daily loss halt: ${used:.2f} of ${limit:.2f} already used"
    if used + new_risk > limit:
        return f"daily loss halt: this trade's ${new_risk:.2f} risk would take ${used:.2f} past ${limit:.2f}"
    return None


def tier_limits(rules: dict, balance_usd: float, gbp_usd: float) -> dict:
    from tradebot.config import risk_tier
    return risk_tier(rules, balance_usd / gbp_usd)


PRICE_BANDS = [0, 20, 50, 100, 250, 1e12]


def price_band(p: float) -> int:
    return int(np.searchsorted(PRICE_BANDS, p, side="right") - 1)


def account_limits(net_by_date: dict[str, float], start: float, today: str, risk: dict) -> tuple[str | None, float]:
    """Rulebook account limits from a sleeve's closed trades (date -> net USD that day).

    Returns (reason no new trades are allowed, or None; size multiplier).
    - stop: balance 15%+ below its peak -> no new trades until James restarts it
    - pause: on falling 10%+ below the peak, no new trades for 5 trading days, then half size for 2 weeks
    - bad week: losses this week of 5%+ of the week's starting balance -> no new trades until Monday
    """
    import pandas as pd

    t = pd.Timestamp(today)
    days = sorted(d for d in net_by_date if d < today)
    bal, peak, trigger, was_below = start, start, None, False
    for d in days:
        bal += net_by_date[d]
        peak = max(peak, bal)
        below = (peak - bal) / peak * 100 >= risk["pause_drawdown_pct"]
        if below and not was_below:
            trigger = pd.Timestamp(d)
        was_below = below
    bal_today = bal + net_by_date.get(today, 0.0)
    peak = max(peak, bal_today)
    dd = (peak - bal_today) / peak * 100
    if dd >= risk["stop_drawdown_pct"]:
        return f"stopped: balance {dd:.1f}% below its peak (limit {risk['stop_drawdown_pct']}%)", 0.0
    if dd >= risk["pause_drawdown_pct"] and not was_below:
        trigger = t
    week_start = (t - pd.Timedelta(days=t.weekday())).strftime("%Y-%m-%d")
    week_bal = start + sum(v for d, v in net_by_date.items() if d < week_start)
    week_net = sum(v for d, v in net_by_date.items() if week_start <= d <= today)
    if week_net <= -week_bal * risk["bad_week_loss_pct"] / 100:
        return f"bad week: down ${-week_net:.2f} this week (limit {risk['bad_week_loss_pct']}%)", 0.0
    if trigger is not None:
        pause_end = trigger + pd.offsets.BDay(risk["pause_days"])
        if t < pause_end:
            return f"paused after a {risk['pause_drawdown_pct']}% fall from the peak, until {pause_end.date()}", 0.0
        if t < pause_end + pd.offsets.BDay(5 * risk["resume_half_size_weeks"]):
            return None, 0.5
    return None, 1.0
