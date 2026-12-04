"""EVRL-style test, step 2: does an early extended-hours frenzy signal pay, long or short?

Trigger (known in real time): during the after-hours of d-1 or the premarket of d,
cumulative volume reaches k x shares outstanding AND the price is at least m above
the previous regular close. Entry at the OPEN of the next 15-min bar, paying the
extended-hours spread. Exits: d 09:30 open, d 10:30, d close, d+1 close, d+3 close.

Short the fade: for every triggered event, short at the open of d+2 (or d+3) and
hold 5 or 10 sessions (autolab engine, micro spread, 100%/yr borrow). Borrow was
often unavailable for these names; this assumes it was there, so it is a best case.

Catalyst: SEC 8-K accepted in the session before d-1's close (lagged, the EVRL
case), between d-1's close and the trigger (fresh), or none.
Costs: IBKR Tiered on the raw price ($500 trade) + spread per side: 2% in extended
hours, 1% in regular hours (micro-cap frenzy; a half-spread sensitivity is printed).
Usage: python -I research/movers/frenzy_eval.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autolab import data as ad  # noqa: E402
from autolab import engine as en  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
KS = (0.25, 0.5, 1.0)
MS = (0.10, 0.30)
SPREAD_EXT, SPREAD_REG = 0.02, 0.01
TEST_START = pd.Timestamp("2022-01-01")


def et(day, hhmm):
    return pd.Timestamp(f"{pd.Timestamp(day).date()} {hhmm}", tz="America/New_York")


def main():
    p = ad.load_shared(30)
    dates = p["close"].index
    C, RC = (p[k].to_numpy("float64") for k in ("close", "rclose"))
    cand = pd.read_parquet(OUT / "frenzy_candidates.parquet")
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted"])
    k8["ts"] = pd.to_datetime(k8.accepted).dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT")
    k8 = {s: np.sort(g.ts.dropna().values) for s, g in k8.groupby("ticker")}
    rows = []
    for day, g in cand.groupby("date"):
        f = OUT / "frenzy_bars" / f"{day.date()}.parquet"
        if not f.exists():
            continue
        b = pd.read_parquet(f)
        if b.empty:
            continue
        b["t"] = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York")
        bars = dict(tuple(b.groupby("sym")))
        t_ah, t_open, t_1030, t_close = et(g.prev.iloc[0], "16:00"), et(day, "09:30"), et(day, "10:30"), et(day, "16:00")
        for r in g.itertuples():
            x = bars.get(r.sym)
            if x is None:
                continue
            pc = RC[r.ti - 1, r.ni]
            pc2 = RC[r.ti - 2, r.ni]
            if not (np.isfinite(pc) and pc > 0):
                continue
            # skip split days: raw prices before and after a reverse split fake +1000% moves
            jump = (RC[r.ti, r.ni] / C[r.ti, r.ni]) / (pc / C[r.ti - 1, r.ni])
            if not (np.isfinite(jump) and 0.67 < jump < 1.5):
                continue
            ext = x[(x.t >= t_ah) & (x.t < t_open)].reset_index(drop=True)
            reg = x[(x.t >= t_open) & (x.t < t_close)]
            if ext.empty or reg.empty:
                continue
            open_px = reg.o.iloc[0]
            early = reg[reg.t < t_1030]
            px_1030 = early.c.iloc[-1] if len(early) else open_px
            close_d = RC[r.ti, r.ni]
            cum = ext.v.cumsum().to_numpy()
            ts_k8 = k8.get(r.sym, np.array([], dtype="datetime64[ns]"))
            for k in KS:
                for m in MS:
                    hit = np.flatnonzero((cum >= k * r.shares) & (ext.c.to_numpy() >= pc * (1 + m)))
                    if not len(hit):
                        continue
                    i = hit[0]
                    trig_t = ext.t.iloc[i]
                    if i + 1 < len(ext):
                        entry, entry_ext = ext.o.iloc[i + 1], True
                    else:
                        entry, entry_ext = open_px, False
                    if not entry > 0:
                        continue
                    trig_utc = trig_t.tz_convert("UTC").tz_localize(None).to_datetime64()
                    lag_a = et(dates[r.ti - 2], "16:00").tz_localize(None).to_datetime64()
                    lag_b = t_ah.tz_localize(None).to_datetime64()
                    tt = trig_t.tz_localize(None).to_datetime64()
                    fresh = ((ts_k8 >= lag_b) & (ts_k8 < tt)).any()
                    lagged = ((ts_k8 >= lag_a) & (ts_k8 < lag_b)).any()
                    se = SPREAD_EXT if entry_ext else SPREAD_REG
                    fee = en.fees_pct(np.array([entry]))[0]
                    def ret(exit_px, sx):
                        return exit_px / entry - 1, exit_px / entry - 1 - fee - se - sx
                    out = dict(date=day, sym=r.sym, ti=r.ti, ni=r.ni, k=k, m=m, shares=r.shares,
                               trig_time=trig_t.strftime("%H:%M"), trig_session="AH" if trig_t < et(day, "00:00") else "PM",
                               entry=entry, entry_ext=entry_ext, prev_close=pc,
                               day0_ret=pc / pc2 - 1 if pc2 > 0 else np.nan,
                               catalyst="fresh" if fresh else ("lagged" if lagged else "none"),
                               entry_vs_prev=entry / pc - 1, fee=fee, spread_in=se)
                    exits = {"open": (open_px if entry_ext else np.nan, SPREAD_REG),
                             "1030": (px_1030, SPREAD_REG), "close": (close_d, SPREAD_REG)}
                    for h in (1, 3):
                        if r.ti + h < len(dates) and np.isfinite(C[r.ti + h, r.ni]):
                            exits[f"d{h}"] = (close_d * C[r.ti + h, r.ni] / C[r.ti, r.ni], SPREAD_REG)
                        else:
                            exits[f"d{h}"] = (np.nan, SPREAD_REG)
                    for name, (px, sx) in exits.items():
                        g_, n_ = ret(px, sx) if np.isfinite(px) else (np.nan, np.nan)
                        out[f"g_{name}"], out[f"n_{name}"] = g_, n_
                    rows.append(out)
    ev = pd.DataFrame(rows)
    ev["period"] = np.where(ev.date >= TEST_START, "test", "design")
    ev.to_parquet(OUT / "frenzy_events.parquet")

    # short the fade (daily engine), one trade per triggered (sym, day) at k=0.25, m=0.10
    base = ev[(ev.k == 0.25) & (ev.m == 0.10)]
    mkt = en.Market(p, ad.funds())
    shorts = []
    for delay in (1, 2):
        for hold in (5, 10):
            rule = en.Rule(side=-1, hold=hold, slip=0.01, borrow=1.0)
            t = en.simulate(mkt, base.ti.values + delay, base.ni.values, rule)
            t = t.assign(ti=t.ti - delay).merge(base[["ti", "ni", "catalyst", "period", "shares"]], on=["ti", "ni"])
            t["delay"], t["hold"] = delay, hold
            shorts.append(t)
    sh = pd.concat(shorts)
    sh.to_parquet(OUT / "frenzy_shorts.parquet")

    pd.set_option("display.width", 250, "display.max_rows", 400)

    def stats(s):
        s = s.dropna()
        if len(s) < 5:
            return pd.Series(dtype=float)
        top3 = s.nlargest(3).sum() / len(s)
        return pd.Series({"n": len(s), "mean": s.mean(), "median": s.median(), "win": (s > 0).mean(),
                          "trim5": s.clip(s.quantile(.05), s.quantile(.95)).mean(), "mean_ex_top3": s.mean() - top3})

    print("triggered events by k, m:", ev.groupby(["k", "m"]).size().to_dict())
    for col in ("n_open", "n_1030", "n_close", "n_d1", "n_d3"):
        print(f"\n== LONG exit {col} (net)")
        print(ev.groupby(["k", "m", "period"])[col].apply(stats).unstack().round(3).to_string())
    print("\n== LONG by catalyst, k=0.25 m=0.10, exit 1030 / close")
    b = ev[(ev.k == 0.25) & (ev.m == 0.10)]
    for col in ("n_1030", "n_close", "n_d1"):
        print(col); print(b.groupby(["catalyst", "period"])[col].apply(stats).unstack().round(3).to_string())
    print("\n== LONG lagged catalyst + muted day-0 (EVRL template), all k/m")
    e2 = ev[(ev.catalyst == "lagged") & (ev.day0_ret < 0.25)]
    for col in ("n_1030", "n_close", "n_d1", "n_d3"):
        print(col); print(e2.groupby(["k", "m"])[col].apply(stats).unstack().round(3).to_string())
    print("\n== Half-spread sensitivity (k=0.25,m=0.10): mean net with 1%/0.5% spreads")
    adj = b.spread_in / 2 + SPREAD_REG / 2
    for col in ("n_open", "n_1030", "n_close", "n_d1"):
        print(col, round((b[col] + adj).mean(), 4), "median", round((b[col] + adj).median(), 4))
    print("\n== SHORT the fade (net, 100%/yr borrow, 1% spread)")
    print(sh.groupby(["delay", "hold", "period"]).net.apply(stats).unstack().round(3).to_string())
    print(sh.groupby(["delay", "hold", "catalyst"]).net.apply(stats).unstack().round(3).to_string())
    for d, h in ((1, 5), (2, 10)):
        y = sh[(sh.delay == d) & (sh.hold == h)]
        print(d, h, y.groupby(y.entry_date.dt.year).net.agg(["mean", "median", "count"]).round(3).to_dict("index"))


if __name__ == "__main__":
    main()
