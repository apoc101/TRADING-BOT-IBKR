"""Condition-triggered intraday entry (James 6 Dec 22:39: enter mid-day on the conditions, not the clock).

Universe: each day's 60 biggest opening gappers with 5-minute bars (intraday.py, 2017 on), long side only.
At every 15-minute check from 10:00 to 15:30 New York the stock is described by what is known at that moment:
  gap at the open, move since the open, distance from VWAP, place in the day's range so far, volume pace vs a
  normal day (pro rata), time of day, prior 20-day return and volatility, market-cap tier, estimated borrow fee,
  and the market backdrop bands (VIX, S&P trend, small-cap movers) known before the open.
Label: the return from that check's price to the close of the H-th session counting the entry day, after costs.
Model: gradient-boosted trees refit each year on earlier years only (a purge of H+5 sessions before the year).
Entry rule (trades): the first check of the day where the predicted net clears `thr`; one entry per stock a day,
at most 3 a day (earliest first). Records only; history uses 5-minute bar closes as fills plus spread.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

CHECKS = list(range(5, 72, 3))           # bar index of the check: 10:00 (bar 5 ends 10:00), then every 15 min to 15:30
FEATS = ["gap", "since_open", "vwap_dist", "range_pos", "vol_pace", "bar", "ret20", "vol20", "small", "fee",
         "vix", "trend", "movers"]


def _base(mkt):
    import intraday
    from families import _memo, tier_mask
    def build():
        cands = intraday.candidates(mkt)
        bars = intraday.load_bars(mkt, cands)
        t = cands["ti"].to_numpy(); n = cands["ni"].to_numpy()
        pc = mkt.df["rclose"].shift(1).to_numpy("float64")[t, n]
        o_raw = bars[:, 0, 0]
        keep = np.isfinite(o_raw) & np.isfinite(pc) & (o_raw / pc - 1 > 0.0)          # gap-up longs
        return t[keep], n[keep], bars[keep], pc[keep]
    return _memo(mkt, "intraday_model_base", build)


def frame(mkt, H: int) -> pd.DataFrame:
    """One row per (gapper day, check) with features and the H-session label."""
    from families import _memo, tier_mask, SLIP
    def build():
        import borrow_est, scenarios
        from engine import fees_pct
        t, n, bars, pc = _base(mkt)
        o_raw = bars[:, 0, 0]
        c = mkt.c
        ret20 = np.where(t >= 21, c[np.maximum(t - 1, 0), n] / c[np.maximum(t - 21, 0), n] - 1, np.nan)
        dr = pd.DataFrame(c).pct_change().rolling(20, min_periods=15).std().shift(1).to_numpy()
        vol20 = dr[t, n]
        small = (~mkt.main[np.maximum(t - 1, 0), n]).astype(float)
        fee = borrow_est.estimate(mkt, np.maximum(t - 1, 0), n); borrow_est.release()
        d = scenarios.daily(mkt)
        code = lambda a, labels: np.array([labels.index(x) if x in labels else np.nan for x in a], dtype=float)
        vix = code(d["vix"][t], ["<20", "20-30", "30+"]); trend = code(d["spy_trend"][t], ["down", "up"])
        movers = code(d["movers"][t], ["cold", "normal", "hot"])
        import intraday
        adv = intraday._avg_raw_volume(mkt)[t, n]
        fac = mkt.c[t, n] / mkt.rc[t, n]
        out = []
        cumv = np.nancumsum(bars[:, :, 4], axis=1)
        typ = (bars[:, :, 1] + bars[:, :, 2] + bars[:, :, 3]) / 3
        cumpv = np.nancumsum(typ * np.nan_to_num(bars[:, :, 4]), axis=1)
        hi = np.fmax.accumulate(np.nan_to_num(bars[:, :, 1], nan=-np.inf), axis=1)
        lo = np.fmin.accumulate(np.nan_to_num(bars[:, :, 2], nan=np.inf), axis=1)
        x = np.minimum(t + H - 1, mkt.T - 1)
        exit_px = c[x, n]
        complete = (t + H - 1) <= mkt.T - 1
        slip = np.where(small > 0, SLIP["small"], SLIP["main"])
        for k in CHECKS:
            last = bars[:, k, 3]
            vwap = cumpv[:, k] / np.where(cumv[:, k] > 0, cumv[:, k], np.nan)
            rng = hi[:, k] - lo[:, k]
            gross = exit_px / (last * fac) - 1
            net = gross - fees_pct(np.where(np.isfinite(last) & (last > 0), last, 1.0)) - 2 * slip
            out.append(pd.DataFrame({
                "t": t, "n": n, "k": k, "last": last,
                "gap": o_raw / pc - 1, "since_open": last / o_raw - 1, "vwap_dist": last / vwap - 1,
                "range_pos": (last - lo[:, k]) / np.where(rng > 0, rng, np.nan),
                "vol_pace": cumv[:, k] / (adv * (k + 1) / 78), "bar": float(k), "ret20": ret20, "vol20": vol20,
                "small": small, "fee": fee, "vix": vix, "trend": trend, "movers": movers,
                "gross": gross, "net": net, "complete": complete}))
        df = pd.concat(out, ignore_index=True)
        df = df[np.isfinite(df["last"]) & (df["last"] > 0)]
        df["year"] = pd.DatetimeIndex(mkt.dates[df["t"].to_numpy()]).year
        return df.reset_index(drop=True)
    return _memo(mkt, ("intraday_model_frame", H), build)


def predictions(mkt, H: int) -> pd.DataFrame:
    """Walk-forward predicted net per row: year Y is scored by a model fit on rows whose exit precedes Y."""
    from families import _memo
    def build():
        from sklearn.ensemble import HistGradientBoostingRegressor
        df = frame(mkt, H)
        pred = np.full(len(df), np.nan)
        dates = pd.DatetimeIndex(mkt.dates)
        ok_lab = df["complete"].to_numpy() & np.isfinite(df["net"].to_numpy()) & (np.abs(df["gross"].to_numpy()) < 3)
        rng = np.random.default_rng(0)
        for y in range(2019, dates[-1].year + 1):
            y0 = mkt.idx(f"{y}-01-01")
            tr = ok_lab & (df["t"].to_numpy() + H + 5 < y0)
            te = (df["year"].to_numpy() == y)
            if tr.sum() < 20000 or te.sum() == 0:
                continue
            idx = np.flatnonzero(tr)
            if len(idx) > 800000:
                idx = rng.choice(idx, 800000, replace=False)
            X = df[FEATS].to_numpy("float32")
            yv = np.clip(df["net"].to_numpy(), -0.5, 0.5)
            m = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=300, min_samples_leaf=500,
                                              l2_regularization=1.0, random_state=0)
            m.fit(X[idx], yv[idx])
            pred[te] = m.predict(X[te])
        return df.assign(pred=pred)
    return _memo(mkt, ("intraday_model_pred", H), build)


def entries(mkt, H: int, thr: float, max_day: int = 3) -> pd.DataFrame:
    """First check per stock-day whose prediction clears thr; at most max_day a day, earliest first."""
    df = predictions(mkt, H)
    df = df[np.isfinite(df["pred"]) & (df["pred"] >= thr)].sort_values(["t", "k", "pred"], ascending=[True, True, False])
    df = df.drop_duplicates(["t", "n"]).groupby("t", group_keys=False).head(max_day)
    return df
