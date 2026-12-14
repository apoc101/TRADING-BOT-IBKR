"""Scenario bands: what works when (James, 5 Dec 2026).

Every test reports its out-of-sample trades by scenario, on three layers. The bands are FIXED HERE IN ADVANCE and
are never tuned on results. Everything is known before the entry day's open (values are lagged one day).

  1. The stock itself     stock_vol  its 10-day realised volatility vs its own 250-day normal: calm <0.75x,
                                     normal 0.75-1.5x, hot >1.5x
  2. Its group            movers     5-day average count of liquid stocks up 20%+ in a day (how hot the
                                     small-cap/momentum crowd is): cold <1.5, normal 1.5-4, hot >4 (set from the
                                     count's own spread since 2017: about 40% / 40% / 20% of days)
                          follow     did yesterday's 10%+ movers keep running (5-day average next-day return):
                                     fading <0, running >=0
  3. The market           vix        VIX close: <20, 20-30, 30+ (CBOE history; falls back to SPY realised vol + 4)
                          spy_trend  SPY above or below its 200-day average
                          spy_vol    S&P 20-day realised volatility vs its 1-year normal: quiet <0.75x,
                                     normal 0.75-1.5x, stormy >1.5x

Reporting only. A rule that says "only trade when X" is a new idea: state it before testing, it counts in the
luck bar, and it must pass the walk-forward like any other.
"""
from __future__ import annotations

import io

import numpy as np
import pandas as pd
import requests

from data import CACHE, SHARED
from families import _memo, day_ret, follow_through

VIX_URL = "https://raw.githubusercontent.com/datasets/finance-vix/main/data/vix-daily.csv"
LAYERS = {"stock_vol": ["calm", "normal", "hot"], "movers": ["cold", "normal", "hot"],
          "follow": ["fading", "running"], "vix": ["<20", "20-30", "30+"],
          "spy_trend": ["up", "down"], "spy_vol": ["quiet", "normal", "stormy"]}
MIN_TRADES = 30          # a band with fewer trades is shown but flagged as too thin to read


def _vix(mkt) -> np.ndarray:
    """VIX close per panel day (NaN where unknown)."""
    df = None
    for src in ("web", CACHE / "vix.csv", SHARED / "vix.csv"):
        try:
            if src == "web":
                txt = requests.get(VIX_URL, timeout=30).text
                df = pd.read_csv(io.StringIO(txt))
                if len(df) < 1000:
                    raise ValueError("short VIX file")
                for dst in (CACHE / "vix.csv", SHARED / "vix.csv"):
                    try:
                        dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(txt)
                    except OSError:
                        pass
            else:
                df = pd.read_csv(src)
            break
        except Exception:
            df = None
    if df is None:
        return np.full(mkt.T, np.nan)
    df.columns = [c.strip().lower() for c in df.columns]
    s = pd.Series(df["close"].to_numpy("float64"), index=pd.to_datetime(df["date"]))
    return s[~s.index.duplicated()].reindex(mkt.dates).ffill(limit=3).to_numpy()


def daily(mkt) -> dict:
    """Band label per day for the market and group layers, and per day x stock for the stock layer."""
    def f():
        lag = lambda a: np.concatenate([[np.nan], np.asarray(a, dtype="float64")[:-1]])
        out = {}
        spy = mkt.df["close"]["SPY"]
        r = spy.pct_change()
        rv20 = r.rolling(20, min_periods=15).std() * np.sqrt(252) * 100
        norm = rv20.rolling(250, min_periods=120).mean()
        vix = _vix(mkt)
        vix = np.where(np.isfinite(vix), vix, rv20.to_numpy() + 4)            # fallback when the file is missing
        v = lag(vix)
        out["vix"] = np.select([v < 20, v < 30, v >= 30], ["<20", "20-30", "30+"], default="")
        ma = lag(spy.rolling(200, min_periods=150).mean()); px = lag(spy)
        out["spy_trend"] = np.select([px >= ma, px < ma], ["up", "down"], default="")
        q = lag(rv20 / norm)
        out["spy_vol"] = np.select([q < 0.75, q <= 1.5, q > 1.5], ["quiet", "normal", "stormy"], default="")
        dr = day_ret(mkt)
        n20 = pd.Series(((mkt.main | mkt.small) & (dr >= 0.20)).sum(1).astype(float))
        m = lag(n20.rolling(5, min_periods=3).mean())
        out["movers"] = np.select([m < 1.5, m <= 4, m > 4], ["cold", "normal", "hot"], default="")
        ft = follow_through(mkt)                                              # already known before day t
        out["follow"] = np.select([ft < 0, ft >= 0], ["fading", "running"], default="")
        ret = pd.DataFrame(dr)
        s10 = ret.rolling(10, min_periods=8).std(); s250 = ret.rolling(250, min_periods=120).std()
        out["_stock_ratio"] = (s10 / s250).shift(1).to_numpy("float32")
        return out
    return _memo(mkt, "scenario_daily", f)


def tag(mkt, trades: pd.DataFrame) -> pd.DataFrame:
    """Add one column per layer to a trades frame, by entry day (and stock for stock_vol)."""
    d = daily(mkt)
    ei = mkt.dates.get_indexer(pd.to_datetime(trades["entry_date"]))
    ok = ei >= 0
    out = trades.copy()
    for k in ("vix", "spy_trend", "spy_vol", "movers", "follow"):
        out[k] = np.where(ok, d[k][np.maximum(ei, 0)], "")
    if "ni" in trades:
        q = np.where(ok, d["_stock_ratio"][np.maximum(ei, 0), trades["ni"].to_numpy()], np.nan)
        out["stock_vol"] = np.select([q < 0.75, q <= 1.5, q > 1.5], ["calm", "normal", "hot"], default="")
    else:
        out["stock_vol"] = ""
    return out


def table(mkt, trades: pd.DataFrame) -> dict:
    """{layer: {band: {"n", "net", "win", "thin"}}} for a trades frame with entry_date, ni, net."""
    if trades is None or len(trades) == 0:
        return {}
    t = tag(mkt, trades)
    res = {}
    for layer, bands in LAYERS.items():
        res[layer] = {}
        for b in bands:
            x = t.loc[t[layer] == b, "net"]
            res[layer][b] = {"n": int(len(x)), "net": float(x.mean()) if len(x) else None,
                             "win": float((x > 0).mean()) if len(x) else None, "thin": bool(len(x) < MIN_TRADES)}
    return res


def markdown(sc: dict) -> str:
    """One compact table: a row per layer, bands across (net %/trade and trade count; * = under 30 trades)."""
    if not sc:
        return "_no trades_"
    names = {"stock_vol": "Stock's own volatility", "movers": "20%+ movers (group heat)",
             "follow": "Movers following through", "vix": "VIX", "spy_trend": "S&P trend",
             "spy_vol": "S&P volatility vs normal"}
    rows = ["| Layer | Band: net per trade (trades) |", "|---|---|"]
    for layer, bands in sc.items():
        cells = []
        for b, v in bands.items():
            cells.append(f"{b}: n/a (0)" if not v["n"] else f"{b}: {100 * v['net']:+.2f}% ({v['n']}{'*' if v['thin'] else ''})")
        rows.append(f"| {names.get(layer, layer)} | " + " · ".join(cells) + " |")
    return "\n".join(rows)


def today(mkt) -> dict:
    """The scenario the NEXT session opens in (from the latest panel day), for context and the allocator."""
    d = daily(mkt)
    # daily() is lagged one day, so recompute the unlagged last value by shifting forward
    spy = mkt.df["close"]["SPY"]; r = spy.pct_change()
    rv20 = (r.rolling(20, min_periods=15).std() * np.sqrt(252) * 100)
    vix = _vix(mkt)[-1]
    vix = float(vix) if np.isfinite(vix) else float(rv20.iloc[-1] + 4)
    q = float(rv20.iloc[-1] / rv20.rolling(250, min_periods=120).mean().iloc[-1])
    n20 = pd.Series(((mkt.main | mkt.small) & (day_ret(mkt) >= 0.20)).sum(1).astype(float)).rolling(5, min_periods=3).mean().iloc[-1]
    return {"as_of": str(mkt.dates[-1].date()),
            "vix": "<20" if vix < 20 else "20-30" if vix < 30 else "30+", "vix_level": round(vix, 2),
            "spy_trend": "up" if spy.iloc[-1] >= spy.rolling(200, min_periods=150).mean().iloc[-1] else "down",
            "spy_vol": "quiet" if q < 0.75 else "normal" if q <= 1.5 else "stormy",
            "movers": "cold" if n20 < 1.5 else "normal" if n20 <= 4 else "hot", "movers_5d_avg": round(float(n20), 1),
            **_today_follow_and_stock(mkt)}


def _today_follow_and_stock(mkt) -> dict:
    """The follow and stock_vol layers for the NEXT session (unlagged; asked for by the pipeline thread 12 Dec so live
    labels aren't blank). stock_vol is a {symbol: band} map for today's main and small tier stocks."""
    liquid = (mkt.main | mkt.small)
    dr = day_ret(mkt)
    mover = np.vstack([np.zeros((1, mkt.N), bool), (liquid & (dr >= 0.10))[:-1]])
    with np.errstate(invalid="ignore"), __import__("warnings").catch_warnings():
        __import__("warnings").simplefilter("ignore")
        ft_daily = pd.Series(np.nanmean(np.where(mover & np.isfinite(dr), dr, np.nan), axis=1))
    ft = ft_daily.rolling(5, min_periods=3).mean().iloc[-1]
    ret = pd.DataFrame(dr)
    q = (ret.rolling(10, min_periods=8).std() / ret.rolling(250, min_periods=120).std()).iloc[-1].to_numpy("float64")
    band = np.select([q < 0.75, q <= 1.5, q > 1.5], ["calm", "normal", "hot"], default="")
    sv = {str(mkt.cols[n]): str(band[n]) for n in np.flatnonzero(liquid[-1] & (band != ""))}
    return {"follow": ("fading" if ft < 0 else "running") if np.isfinite(ft) else "",
            "follow_5d_avg": round(float(ft) * 100, 2) if np.isfinite(ft) else None, "stock_vol": sv}
