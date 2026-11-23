"""The seven checks and the score out of 100, on daily prices.

Everything is computed from data up to and including each day's close, so a
score on day t can be acted on at the open of day t+1 with no look-ahead.
Where the rulebook describes a check in words, the exact definition chosen
here is written next to it. None of these definitions was tuned on results.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from tradebot.data import yahoo


@dataclass
class Panel:
    """Aligned daily data and features, as date x symbol frames."""
    open: pd.DataFrame
    high: pd.DataFrame
    low: pd.DataFrame
    close: pd.DataFrame
    volume: pd.DataFrame
    atr: pd.DataFrame            # 14-day average true range, in price units
    eligible: pd.DataFrame       # tradeable that day (bool)
    is_lse: pd.Series            # London-listed tracker (bool per symbol)
    is_leveraged: pd.Series
    is_inverse: pd.Series
    industry: pd.Series
    weak_market: pd.Series       # S&P 500 below its 200-day average (bool per day)
    checks: dict[str, pd.DataFrame]   # points per check
    score: pd.DataFrame
    rs_pct: pd.DataFrame         # relative-strength percentile, for tie-breaks
    setup_kind: pd.DataFrame     # 0 none, 1 dip, 2 breakout


def prepare(data: dict[str, pd.DataFrame], end: str | None = None) -> dict[str, pd.DataFrame]:
    """Align everything to US trading days, optionally hiding data after `end`."""
    days = data["Close"][yahoo.MARKET].dropna().index
    if end is not None:
        days = days[days <= pd.Timestamp(end)]
    keep = [c for c in data["Close"].columns
            if not c.endswith(".L") or c in yahoo.LEVERAGED + yahoo.INVERSE]
    out = {f: data[f].reindex(days)[keep].copy() for f in yahoo.FIELDS}
    lse = [c for c in keep if c.endswith(".L")]
    if lse:
        # Yahoo's London tracker history has bad ticks. Blank any bar whose close is
        # far from the median of the previous five, and clamp wild highs and lows.
        c = out["Close"][lse]
        ratio = c / c.shift(1).rolling(5, min_periods=1).median()
        bad = (ratio < 0.5) | (ratio > 1.6)
        for f in yahoo.FIELDS:
            out[f][lse] = out[f][lse].mask(bad)
        body_hi = np.maximum(out["Open"][lse], out["Close"][lse])
        body_lo = np.minimum(out["Open"][lse], out["Close"][lse])
        out["High"][lse] = np.minimum(out["High"][lse], body_hi * 1.15)
        out["Low"][lse] = np.maximum(out["Low"][lse], body_lo * 0.85)
        # UK holidays on US trading days: carry the last close as a flat bar.
        first = out["Close"][lse].apply(pd.Series.first_valid_index)
        filled = out["Close"][lse].ffill()
        for c in lse:
            filled.loc[filled.index < first[c], c] = np.nan
        for f in ["Open", "High", "Low"]:
            out[f][lse] = out[f][lse].fillna(filled)
        out["Close"][lse] = filled
        out["Volume"][lse] = out["Volume"][lse].fillna(0)
    return out


def build_panel(data: dict[str, pd.DataFrame], rules: dict, end: str | None = None) -> Panel:
    d = prepare(data, end)
    O, H, L, C, V = (d[f] for f in yahoo.FIELDS)
    spy = C[yahoo.MARKET]
    cols = [c for c in C.columns if c != yahoo.MARKET]
    O, H, L, C, V = O[cols], H[cols], L[cols], C[cols], V[cols]
    sc, uni = rules["scoring"], rules["universe"]["us_core"]

    is_lse = pd.Series([c.endswith(".L") for c in cols], index=cols)
    is_inv = pd.Series([c in yahoo.INVERSE for c in cols], index=cols)
    is_lev = is_lse & ~is_inv | pd.Series([c in yahoo.LEVERAGED for c in cols], index=cols)

    prev_c = C.shift(1)
    tr = np.maximum(H - L, np.maximum((H - prev_c).abs(), (L - prev_c).abs()))
    atr = tr.rolling(14, min_periods=14).mean()
    atr_pct = atr / C * 100
    sma50 = C.rolling(50, min_periods=50).mean()
    sma200 = C.rolling(200, min_periods=200).mean()
    vol50 = V.rolling(50, min_periods=30).mean()

    # --- who is tradeable each day -------------------------------------------------
    member = pd.DataFrame(False, index=C.index, columns=cols)
    for row in yahoo.membership().itertuples():
        if row.ticker in member.columns:
            end_d = row.end_date if pd.notna(row.end_date) else C.index[-1]
            member.loc[row.start_date:end_d, row.ticker] = True
    dollar_vol = (C * V).rolling(20, min_periods=20).median()
    eligible = member & (C > uni["min_price_usd"]) & (dollar_vol > uni["min_dollar_volume_usd"])
    eligible |= pd.DataFrame(np.outer(np.ones(len(C), bool), is_lev.values), index=C.index, columns=cols)
    eligible &= sma200.notna() & atr.notna()
    excluded = [s for s in rules["universe"]["excluded_symbols"] if s in cols]
    eligible[excluded] = False
    eligible.loc[:, is_inv[is_inv].index] = False  # inverse trackers are bought by the hedge rule only

    weak = spy < spy.rolling(200, min_periods=200).mean()
    if rules.get("rulebook_version", 1) == 2:
        checks, kind = _checks_v2(sc, C, H, atr, atr_pct)
    else:
        checks, kind = _checks_v1(rules, O, H, L, C, V, atr, atr_pct, sma50, sma200, vol50, eligible, is_lse, weak)
    gain = (C / C.shift(63) - 1 + C / C.shift(126) - 1) / 2
    rs_pct = gain.where(eligible).rank(axis=1, pct=True)
    score = sum(checks.values()).where(eligible)

    sectors = yahoo.sectors()
    industry = pd.Series({c: sectors["GICS Sub-Industry"].get(c, f"unknown:{c}") for c in cols})
    industry[is_lse[is_lse].index] = [f"tracker:{c}" for c in is_lse[is_lse].index]

    return Panel(O, H, L, C, V, atr, eligible, is_lse, is_lev, is_inv, industry, weak, checks, score, rs_pct, kind)


def _checks_v2(sc: dict, C, H, atr, atr_pct):
    """Version 2 checks: a pullback in a volatile stock with room back up to its recent high."""
    p = sc["params"]
    lo, hi = p["volatility_band_pct"]
    volfit = ((atr_pct >= lo) & (atr_pct <= hi)) * sc["volatility_fit"]
    depth = (C.rolling(5).max() - C) / atr
    is_pullback = (depth >= p["pullback_atr"][0]) & (depth < p["pullback_atr"][1])
    room = ((H.rolling(60).max() - C) >= p["room_to_run_min_atr"] * atr) * sc["room_to_run"]
    fall = (C / C.shift(20) - 1 <= -p["recent_fall_pct"] / 100) * sc["recent_fall"]
    checks = {"volatility_fit": volfit, "pullback": is_pullback * sc["pullback"],
              "room_to_run": room, "recent_fall": fall}
    return checks, is_pullback * 1


def _checks_v1(rules, O, H, L, C, V, atr, atr_pct, sma50, sma200, vol50, eligible, is_lse, weak):
    """Version 1 checks, as agreed on 23 November 2026."""
    sc, cols = rules["scoring"], list(C.columns)
    # --- 1. market health (15): S&P above its 200-day average (10), and more than
    #        half the list above its own 50-day average (5)
    stocks = eligible.loc[:, ~is_lse.values]
    breadth = ((C > sma50) & eligible)[stocks.columns].sum(axis=1) / stocks.sum(axis=1).replace(0, np.nan)
    mh_pts = (~weak) * 10 + (breadth > 0.5) * 5
    market = pd.DataFrame(np.outer(mh_pts.values, np.ones(len(cols))), index=C.index, columns=cols)
    market *= sc["market_health"] / 15

    # --- 2. stock trend (20): above 50-day (7), above 200-day (7), 50-day above 200-day (6)
    trend = ((C > sma50) * 7 + (C > sma200) * 7 + (sma50 > sma200) * 6) * sc["stock_trend"] / 20

    # --- 3. relative strength (15): average of 3- and 6-month gains in the top third of the list
    gain = (C / C.shift(63) - 1 + C / C.shift(126) - 1) / 2
    rs_pct = gain.where(eligible).rank(axis=1, pct=True)
    rel = (rs_pct >= 1 - sc["relative_strength_top_fraction"]) * sc["relative_strength"]

    # --- 4. setup (20): a dip inside an uptrend, or a break above a tight range
    typical = (H + L + C) / 3
    vwap10 = (typical * V).rolling(10).sum() / V.rolling(10).sum().replace(0, np.nan)
    dip = (C > sma200) & (C < C.shift(3)) & ((vwap10 - C) >= atr)
    prior_high = H.rolling(20).max().shift(1)
    width = ((H.rolling(20).max() - L.rolling(20).min()) / atr).shift(1)
    tight = width < width.rolling(250, min_periods=120).median()
    breakout = (C > prior_high) & tight
    kind = dip * 1 + (breakout & ~dip) * 2
    setup = (kind > 0) * sc["setup"]

    # --- 5. volume (10): dip on lighter volume than usual, or breakout on 1.5x usual volume
    dip_vol = V.rolling(3).mean() < vol50
    brk_vol = V > 1.5 * vol50
    volume = (((kind == 1) & dip_vol) | ((kind == 2) & brk_vol)) * sc["volume"]

    # --- 6. volatility fit (10): typical daily range between 1.5% and 6% of price
    lo, hi = sc["volatility_band_pct"]
    volfit = ((atr_pct >= lo) & (atr_pct <= hi)) * sc["volatility_fit"]

    # --- 7. room to run (10): distance up to the 60-day high is at least twice the stop distance
    stop_dist = rules["exits"]["stop_atr"] * atr
    room = ((H.rolling(60).max() - C) >= sc["room_to_run_min_ratio"] * stop_dist) * sc["room_to_run"]

    checks = {"market_health": market, "stock_trend": trend, "relative_strength": rel, "setup": setup,
              "volume": volume, "volatility_fit": volfit, "room_to_run": room}
    return checks, kind

