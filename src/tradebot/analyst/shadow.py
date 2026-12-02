"""Shadow outcomes: every signal of the day, traded or not, replayed with the strategy's exits.

The paper trader buys only one or two reclaims a month, which is far too few to learn from. But on
any day a few S&P 500 stocks make the reclaim pattern at every score. Replaying each of them with the
same exits (and a matched random stock beside each) gives roughly 40 labelled examples a month, with
the features known at the time of the signal. That is the dataset the learning loop uses.

Exits are the ones used in every 10-year test (research/alpaca/2_candidate_test.py), so a shadow row
and a history row mean the same thing.
"""
from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd

from tradebot.paper import logic

DROP, FIRST_SIG, LAST_SIG, LAST_BAR = 2.5, 3, 21, 25     # bar 0 = 09:30 New York, bar 25 = 15:45
EXITS = ("r_target", "r_ratchet", "r_close", "r_5_25")


# --- exits (same as the 10-year tests) ----------------------------------------------
def exit_path(o, h, l, tp, sl):
    """Return on a buy at o[0]; o/h/l relative to the entry price, from the entry bar to the 15:45 bar."""
    n = len(o)
    for k in range(n):
        if k == n - 1:
            return o[k]
        if sl is not None and l[k] <= -sl / 100:
            return min(-sl / 100, o[k]) if k > 0 else -sl / 100
        if tp is not None and h[k] >= tp / 100:
            return max(tp / 100, o[k]) if k > 0 else tp / 100
    return o[-1]


def ratchet_path(o, h, l, tp=1.5, sl=4.0, step=0.005):
    """At +1.5% don't sell: the selling level steps up 0.5 points with bar closes, never down."""
    tp, stop, lvl = tp / 100, -sl / 100, None
    n = len(o)
    for k in range(n):
        if k == n - 1:
            return o[k]
        c = o[k + 1]
        if lvl is None:
            if l[k] <= stop:
                return min(stop, o[k]) if k > 0 else stop
            if h[k] >= tp:
                if c < tp:
                    return max(tp, o[k]) if k > 0 else tp
                lvl = tp + np.floor((c - tp) / step + 1e-9) * step
        else:
            if o[k] <= lvl:
                return o[k]
            if l[k] <= lvl:
                return lvl
            lvl = max(lvl, tp + np.floor((c - tp) / step + 1e-9) * step)
    return o[-1]


def outcomes(o, h, l, i_entry: int) -> dict | None:
    """All exit variants for a buy at the open of bar index i_entry. Needs bars up to 15:45."""
    if i_entry >= len(o):
        return None
    e = o[i_entry]
    ro, rh, rl = o[i_entry:] / e - 1, h[i_entry:] / e - 1, l[i_entry:] / e - 1
    return dict(entry=float(e), r_target=exit_path(ro, rh, rl, 1.5, 4.0), r_ratchet=ratchet_path(ro, rh, rl),
                r_close=exit_path(ro, rh, rl, None, None), r_5_25=exit_path(ro, rh, rl, 5.0, 2.5),
                max_up=float(rh[:-1].max()) if len(rh) > 1 else 0.0, max_down=float(rl[:-1].min()) if len(rl) > 1 else 0.0)


def cost_pct(price: float, cfg_an: dict, cfg_paper: dict) -> float:
    """Round-trip cost as a fraction: IBKR Tiered fees on a trade of trade_size_usd, plus the spread."""
    n = max(1, int(cfg_an["trade_size_usd"] // price))
    value = n * price
    fees = logic.fee(n, price, cfg_paper, "buy") + logic.fee(n, price, cfg_paper, "sell")
    return fees / value + cfg_an["spread_pct"] / 100


# --- signals ----------------------------------------------------------------------
def first_after(armed_cond: np.ndarray, fire_cond: np.ndarray, lo: int, hi: int, bar: np.ndarray) -> int | None:
    armed = False
    for k in range(len(bar)):
        if bar[k] > hi:
            break
        if armed and bar[k] >= lo and fire_cond[k]:
            return k
        if bar[k] >= lo and armed_cond[k]:
            armed = True
    return None


def first_true(cond: np.ndarray, lo: int, hi: int, bar: np.ndarray) -> int | None:
    for k in range(len(bar)):
        if lo <= bar[k] <= hi and cond[k]:
            return k
    return None


RULES = {
    # the live strategy: a 2.5% drop below VWAP, then the first close back at or above it
    "reclaim": lambda gap, bar: first_after(gap <= -DROP, gap >= 0, FIRST_SIG, LAST_SIG, bar),
    # the original candidate, kept for data: buy the first close 2.5% below VWAP
    "dip": lambda gap, bar: first_true(gap <= -DROP, FIRST_SIG, LAST_SIG, bar),
}


def full_day(b: pd.DataFrame) -> pd.DataFrame | None:
    """The day's 15-minute bars, or None unless every bar from 09:30 to 15:45 is there."""
    b = b.sort_values("bar")
    b = b[b["bar"] <= LAST_BAR]
    if len(b) != LAST_BAR + 1 or b["bar"].iloc[0] != 0 or not (np.diff(b["bar"].to_numpy()) == 1).all():
        return None
    return b.reset_index(drop=True)


def vwap_gap(b: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    o, h, l, c, v = (b[k].to_numpy(float) for k in "ohlcv")
    vw = b["vw"].to_numpy(float) if "vw" in b else np.full(len(b), np.nan)
    vwap = logic.session_vwap(vw, v, h, l, c)
    return vwap, (c / vwap - 1) * 100


def pick_random(day: str, sym: str, rule: str, pool: list[str]) -> str | None:
    pool = sorted(s for s in pool if s != sym)
    if not pool:
        return None
    seed = int(hashlib.sha256(f"{day}{sym}{rule}shadow".encode()).hexdigest()[:8], 16)
    return pool[np.random.default_rng(seed).integers(len(pool))]


def day_events(day: str, bars: dict[str, pd.DataFrame], sc: pd.DataFrame, cfg_an: dict, cfg_paper: dict,
               excluded: list[str], live_signals: dict | None = None, trades: pd.DataFrame | None = None,
               spy_prev: float | None = None) -> pd.DataFrame:
    """One row per (rule, stock) signal today with its features at the signal and every exit's result.

    bars: symbol -> today's 15-minute SIP bars with a `bar` column (SPY included for the market's move).
    sc: last night's scores.csv (index symbol). spy_prev: SPY's previous close.
    live_signals: symbol -> the paper trader's logged signal event (live score, decision, reason).
    """
    live_signals = live_signals or {}
    days = {s: d for s, b in bars.items() if (d := full_day(b)) is not None}
    spy = days.pop("SPY", None)
    spy_gap = vwap_gap(spy)[1] if spy is not None else None
    eligible = [s for s in days if s in sc.index and bool(sc.loc[s, "eligible"]) and s not in excluded]
    rows = []
    for sym in eligible:
        b = days[sym]
        bar = b["bar"].to_numpy()
        o, h, l, c, v = (b[k].to_numpy(float) for k in "ohlcv")
        _, gap = vwap_gap(b)
        prev = float(sc.loc[sym, "close"])
        for rule, find in RULES.items():
            i = find(gap, bar)
            if i is None or i + 1 > LAST_BAR - 1:
                continue
            out = outcomes(o, h, l, i + 1)
            if out is None:
                continue
            win = (bar >= FIRST_SIG) & (bar <= bar[i])
            arm = int(np.argmax(gap <= -DROP)) if (gap[:i + 1] <= -DROP).any() else i
            avg_shares = float(sc.loc[sym, "dollar_vol"]) / prev if prev else np.nan
            row = dict(rule=rule, date=day, symbol=sym, signal_bar=int(bar[i]), buy_bar=int(bar[i + 1]),
                       score=float(sc.loc[sym, "score"]) if pd.notna(sc.loc[sym, "score"]) else np.nan,
                       price=round(out["entry"], 4),
                       drop_depth_pct=round(float(np.nanmin(gap[win])), 3),
                       bars_below=int(bar[i] - bar[arm]),
                       day_change_pct=round((c[i] / prev - 1) * 100, 3),
                       gap_open_pct=round((o[0] / prev - 1) * 100, 3),
                       rvol=round(float(v[:i + 1].sum() / (avg_shares * (i + 1) / 26)), 3) if avg_shares else np.nan,
                       spy_day_pct=round((float(spy.c.iloc[i]) / spy_prev - 1) * 100, 3) if spy is not None and spy_prev else np.nan,
                       spy_vs_vwap_pct=round(float(spy_gap[i]), 3) if spy_gap is not None else np.nan,
                       dollar_vol=float(sc.loc[sym, "dollar_vol"]), liq_q=float(sc.loc[sym, "liq_q"]),
                       **{k: round(float(out[k]), 5) for k in (*EXITS, "max_up", "max_down")},
                       cost_pct=round(cost_pct(out["entry"], cfg_an, cfg_paper), 5))
            # matched random stock: same entry bar, same exits
            rs = pick_random(day, sym, rule, eligible)
            if rs is not None:
                rb = days[rs]
                ro = outcomes(*(rb[k].to_numpy(float) for k in "ohl"), i + 1)
                row.update(random_symbol=rs, random_r_ratchet=round(float(ro["r_ratchet"]), 5) if ro else np.nan)
            # what the live bot saw and did
            ls = live_signals.get(sym) if rule == "reclaim" else None
            row.update(live_score=ls.get("score") if ls else np.nan,
                       live_decision=(ls.get("decision") or "") if ls else "",
                       live_reason=(ls.get("why") or "") if ls else "")
            if trades is not None and len(trades) and rule == "reclaim":
                t = trades[(trades["date"] == day) & (trades["symbol"] == sym) & (trades["sleeve"] == "reclaim70")]
                if len(t):
                    t = t.iloc[0]
                    row.update(live_entry=float(t["entry_price"]),
                               live_net_pct=round(float(t["net_usd"]) / (float(t["entry_price"]) * float(t["qty"])) * 100, 3),
                               fill_vs_model_pct=round((float(t["entry_price"]) / out["entry"] - 1) * 100, 3))
            rows.append(row)
    return pd.DataFrame(rows)
