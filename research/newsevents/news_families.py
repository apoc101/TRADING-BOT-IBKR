"""News and filing event ideas, written as research/autolab Families so they go through the same
referee (walk-forward, 300+ trades, +0.5%/trade net, steady years, random stocks, deflated Sharpe,
small account, locked holdout from 1 Dec 2025).

Every idea has a reason behind it and a small grid. A signal fires at the close of the reaction
day (see sec_events.py) and the engine buys or shorts at the next open.
"""
from __future__ import annotations

import numpy as np

from families import Family, day_ret, gap, range_pos, roll, tier_mask, vol_ratio, _with  # autolab
import sec_events as se

CTX: dict = {}          # filled by run.py: "k8" (8-K rows), "ins" (insider rows), cached grids


def _memo(key, fn):
    if key not in CTX:
        CTX[key] = fn()
    return CTX[key]


def _shape(mkt):
    return mkt.T, mkt.N


def k8_any(mkt, want: set, without: set = frozenset()):
    """Reaction days with an 8-K carrying any item in `want` and none in `without` that day."""
    def f():
        k = CTX["k8"]
        items = k["items"].str.split(",")
        has = items.apply(lambda x: bool(want & set(x)))
        bad = items.apply(lambda x: bool(without & set(x)))
        T, N = _shape(mkt)
        yes = se.grid(T, N, k.loc[has, "ri"].to_numpy(), k.loc[has, "ni"].to_numpy())
        if without:
            no = se.grid(T, N, k.loc[bad, "ri"].to_numpy(), k.loc[bad, "ni"].to_numpy())
            yes &= ~no
        return yes
    return _memo(("k8", tuple(sorted(want)), tuple(sorted(without))), f)


def ins(mkt, side: str, officer: bool = False, no_plan: bool = False):
    """Per day: summed value and filing count of insider trades on that side (T x N each)."""
    def f():
        i = CTX["ins"]
        i = i[i["side"] == side]
        if officer:
            i = i[i["officer"]]
        if no_plan:
            i = i[~i["plan"]]
        T, N = _shape(mkt)
        ri, ni = i["ri"].to_numpy(), i["ni"].to_numpy()
        return (se.grid(T, N, ri, ni, i["value_usd"].to_numpy(float), "sum"),
                se.grid(T, N, ri, ni, i["filings"].to_numpy(float), "sum"))
    return _memo(("ins", side, officer, no_plan), f)


def ret_n(mkt, n):
    return _memo(("ret", n), lambda: mkt.c / mkt.df["close"].shift(n).to_numpy("float64") - 1)


# ---------- insider signals ----------
def s_insider_buy(mkt, tier, min_value, min_filings, officer):
    v, n = ins(mkt, "buy", officer=bool(officer))
    v10, n10 = se.trailing_sum(v, 10), se.trailing_sum(n, 10)
    return tier_mask(mkt, tier) & (n > 0) & (v10 >= min_value) & (n10 >= min_filings)


def s_insider_buy_dip(mkt, tier, drop):
    v, n = ins(mkt, "buy")
    return tier_mask(mkt, tier) & (n > 0) & (se.trailing_sum(v, 10) >= 1e5) & (_with(ret_n(mkt, 20)) <= -drop)


def s_insider_sell(mkt, tier, min_value, min_filings):
    v, n = ins(mkt, "sell", officer=True, no_plan=True)
    return tier_mask(mkt, tier) & (n > 0) & (se.trailing_sum(v, 10) >= min_value) & (se.trailing_sum(n, 10) >= min_filings)


# ---------- 8-K signals ----------
MATERIAL = {"1.01", "7.01", "8.01", "2.01"}
EARN = {"2.02"}


def s_material_gap_hold(mkt, tier, g):
    ev = k8_any(mkt, MATERIAL, EARN)
    return (tier_mask(mkt, tier) & ev & (_with(gap(mkt)) >= g) & (_with(range_pos(mkt)) >= 0.75)
            & (_with(vol_ratio(mkt)) >= 3) & (mkt.c > mkt.o))


def s_material_gap_fade(mkt, tier, g):
    ev = k8_any(mkt, MATERIAL, EARN)
    return (tier_mask(mkt, tier) & ev & (_with(gap(mkt)) >= g) & (mkt.c < mkt.o)
            & (_with(range_pos(mkt)) <= 0.3))


def s_dilution(mkt, tier, max_ret):
    ev = k8_any(mkt, {"3.02"}, EARN)
    return tier_mask(mkt, tier) & ev & (np.nan_to_num(day_ret(mkt), nan=1.0) <= max_ret)


def s_distress(mkt, tier):
    return tier_mask(mkt, tier) & k8_any(mkt, se.ITEMS_DISTRESS)


def s_exec_exit(mkt, tier, max_ret):
    ev = k8_any(mkt, {"5.02"}, EARN | {"5.07"})
    return tier_mask(mkt, tier) & ev & (np.nan_to_num(day_ret(mkt), nan=1.0) <= max_ret)


def s_earn_gap_hold(mkt, tier, g):
    ev = k8_any(mkt, EARN)
    return (tier_mask(mkt, tier) & ev & (_with(gap(mkt)) >= g) & (mkt.c >= mkt.o)
            & (_with(range_pos(mkt)) >= 0.5))


def s_earn_crash(mkt, tier, g):
    ev = k8_any(mkt, EARN)
    return (tier_mask(mkt, tier) & ev & (np.nan_to_num(gap(mkt), nan=0.0) <= -g) & (mkt.c <= mkt.o))


FAMILIES = [
    Family("news_insider_buy_long",
           "Buy after insiders buy their own stock on the open market (they know the business; buys are rare and costly to fake).",
           +1, {"min_value": [1e5, 1e6], "min_filings": [1, 3], "officer": [0, 1], "hold": [5, 20]},
           s_insider_buy, ("min_value", "min_filings", "officer"), added="2026-12-04"),
    Family("news_insider_buy_dip_long",
           "Buy when insiders buy after a 20-day fall (insiders call the bottom; the market overreacted).",
           +1, {"drop": [0.15, 0.30], "hold": [10, 20], "stop": [None, 0.15]},
           s_insider_buy_dip, ("drop",), added="2026-12-04"),
    Family("news_insider_sell_short",
           "Short after the CEO or CFO sells a lot outside a pre-set 10b5-1 plan (discretionary selling).",
           -1, {"min_value": [1e6, 5e6], "min_filings": [1, 3], "hold": [5, 20]},
           s_insider_sell, ("min_value", "min_filings"), added="2026-12-04"),
    Family("news_8k_material_gap_long",
           "Buy a non-earnings 8-K (deal, contract, Reg FD update) that gaps up and closes strong on 3x volume (real news drifts).",
           +1, {"g": [0.05, 0.10], "hold": [3, 10, 20]},
           s_material_gap_hold, ("g",), added="2026-12-04"),
    Family("news_8k_material_fade_short",
           "Short a non-earnings 8-K gap up that sells off all day (promotional news; trapped buyers).",
           -1, {"g": [0.10, 0.20], "hold": [3, 10], "stop": [None, 0.15]},
           s_material_gap_fade, ("g",), added="2026-12-04"),
    Family("news_8k_dilution_short",
           "Short after an 8-K reporting unregistered share sales (item 3.02: dilution, often more to come).",
           -1, {"max_ret": [0.0, -0.05], "hold": [5, 10, 20], "stop": [None, 0.20]},
           s_dilution, ("max_ret",), added="2026-12-04"),
    Family("news_8k_distress_short",
           "Short after a distress 8-K: bankruptcy, debt acceleration, impairment, delisting notice, or restatement.",
           -1, {"hold": [5, 10, 20], "stop": [None, 0.20]},
           s_distress, (), added="2026-12-04"),
    Family("news_8k_exec_exit_short",
           "Short when an executive-change 8-K (item 5.02, not results or AGM) is met with a selloff.",
           -1, {"max_ret": [-0.03, -0.07], "hold": [5, 20]},
           s_exec_exit, ("max_ret",), added="2026-12-04"),
    Family("news_8k_earnings_big_gap_long",
           "Buy a 10%+ earnings gap that holds (stricter than the failed 3% S&P version; aims at big movers).",
           +1, {"g": [0.10, 0.20], "hold": [5, 20]},
           s_earn_gap_hold, ("g",), added="2026-12-04"),
    Family("news_8k_earnings_crash_short",
           "Short a 10%+ earnings gap down that keeps falling on the day (bad results get digested slowly).",
           -1, {"g": [0.10, 0.20], "hold": [5, 20]},
           s_earn_crash, ("g",), added="2026-12-04"),
]
