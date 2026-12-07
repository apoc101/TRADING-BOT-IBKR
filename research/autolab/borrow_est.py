"""Per-stock borrow fee estimates for short ideas (movers lab fee model, research/movers/crash_short_borrow.py).

IBKR's borrow history isn't available, so the movers lab fits today's IBKR fee file (all US stocks) on price, size,
short interest, days to cover, short volume, run-up and volatility, and applies the fit to past days. Treat the
result as a ranking with the right order of magnitude, not a quote: fees drift, and a stock that later collapsed
can look dearer than it was. Short ideas report the per-stock estimate AND the flat tier rate; the gates use the
dearer of the two (ROUTINE.md).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

_MODEL = {}


def _movers():
    here = Path(__file__).resolve()
    for p in (here.parents[1], here.parents[1] / "movers", here.parents[2] / "src"):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import crash_short_borrow as cb
    import crash_short_base as cbase
    return cb, cbase


def _fit(cb, u):
    """cb.fee_model fits on the LAST day of the shared panel. At the 10 PM UK round that day's FINRA short volume
    is not out yet, so the short_ratio5 input is empty for every stock and the fit fails (7 Dec 2026). Fit instead
    on the latest panel day that has short-volume data, by handing fee_model a panel cut at that day."""
    import autolab.data as ad
    from tradebot.data import shortdata
    last_sv = pd.Timestamp(shortdata.short_volume(2018).date.max())
    orig = ad.load_shared

    def cut(*a, **k):
        p = orig(*a, **k)
        if p is not None and p["close"].index[-1] > last_sv:
            p = {key: v.loc[:last_sv] for key, v in p.items()}
        return p
    ad.load_shared = cut
    try:
        uu = u.copy()                                   # fee_model also looks its rows up in that panel; its copy
        uu["date"] = uu["date"].clip(upper=last_sv)     # of the rows is thrown away, so clipping the dates is safe
        return cb.fee_model(uu)
    finally:
        ad.load_shared = orig


def estimate(mkt, ti: np.ndarray, ni: np.ndarray) -> np.ndarray:
    """Estimated borrow fee in % a year for (day index, column index) pairs, using data known on day ti."""
    cb, cbase = _movers()
    p = mkt.df
    dates, cols = mkt.dates, np.asarray(mkt.cols)
    if "pf" not in _MODEL:
        S = cbase.shares_matrix(dates, cols)
        _MODEL["S"] = S
        pf = cb.panel_features({k: p[k] for k in ("close", "rclose", "volume")}, S)
        _MODEL["pf"] = {k: np.asarray(v, dtype="float32") for k, v in pf.items()}   # halves memory
    S, pf = _MODEL["S"], _MODEL["pf"]
    u = pd.DataFrame({"date": dates[ti], "symbol": cols[ni], "shares": S[ti, ni]})
    for k in ("ret20", "ret60", "dist_52w_low", "dist_52w_high", "days_listed"):
        u[k] = pf[k][ti, ni]
    u["_order"] = np.arange(len(u))
    u = cb.attach_short_data(u)
    if "m" not in _MODEL:
        m, _, r2 = _fit(cb, u)
        _MODEL["m"], _MODEL["r2"] = m, r2
    pos = {d: i for i, d in enumerate(dates)}
    col = {s: i for i, s in enumerate(cols)}
    t2 = u["date"].map(pos).to_numpy().astype(int)
    n2 = u["symbol"].map(col).to_numpy().astype(int)
    for k, v in pf.items():
        u[k] = v[t2, n2]
    X = u[cb.FEE_FEATS].to_numpy("float32")
    fee = np.expm1(_MODEL["m"].predict(X))
    out = np.full(len(ti), np.nan)
    out[u["_order"].to_numpy()] = fee
    dtc = np.full(len(ti), np.nan)
    dtc[u["_order"].to_numpy()] = u["dtc"].to_numpy("float64")
    _MODEL["last_dtc"] = dtc
    return out


def release():
    """Drop the whole-panel feature arrays (a few GB); the fitted model is kept."""
    _MODEL.pop("pf", None); _MODEL.pop("S", None)


def days_to_cover(mkt, ti, ni) -> np.ndarray:
    """FINRA days to cover known on day ti (public date, 45-day tolerance); NaN if unknown."""
    cb, _ = _movers()
    u = pd.DataFrame({"date": mkt.dates[ti], "symbol": np.asarray(mkt.cols)[ni], "shares": np.nan,
                      "_order": np.arange(len(ti))})
    u = cb.attach_short_data(u)
    out = np.full(len(ti), np.nan)
    out[u["_order"].to_numpy()] = u["dtc"].to_numpy("float64")
    return out
