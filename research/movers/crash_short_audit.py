"""Audit of the crash-odds short (James, 5 Dec 2026 21:18): strengths, weaknesses, improvement candidates.

Base rule: in-play names, $5+, $3m+/day; each day short the top walk-forward crash-odds name if its odds are 3%+,
at the next open; cover at the close of day 5; never two shorts in one stock. Costs: IBKR Tiered, spread
0.05%/0.15% a side, borrow = per-stock estimated fee (crash_short_borrow.fee_model).
Everything here is descriptive on already-seen data: improvement candidates are leads, to be gated by the loop.
Usage: python -I research/movers/crash_short_audit.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
os.environ.setdefault("SHORTDATA_CACHE", str(Path.home() / ".cache" / "shortdata"))
from autolab import engine as en  # noqa: E402
from autolab import data as ad  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402
from crash_short_price import SPREAD  # noqa: E402
import crash_short_borrow as cb  # noqa: E402

PERIODS = [("2019-21 (incl. meme year)", "2019-01-01", "2021-12-31"), ("2022-Nov 2025", "2022-01-01", "2025-11-28"),
           ("Dec 2025 on", "2025-11-29", "2099-01-01")]


def picks(u, floor=0.03, k=1, cond=None, rank_col="p_down15_wf"):
    x = u[u[rank_col].notna() & (u.p_down15_wf >= floor)]
    if cond is not None:
        x = x[cond(x)]
    r = x.groupby("t")[rank_col].rank(ascending=False, method="first")
    return x[r <= k].sort_values(["t", rank_col], ascending=[True, False])


def no_repeat(q, hold):
    last, keep = {}, []
    for r in q.itertuples():
        keep.append(not (r.symbol in last and r.t - last[r.symbol] < hold))
        if keep[-1]:
            last[r.symbol] = r.t
    return q[np.array(keep, bool)]


def stats(v):
    v = v.dropna()
    if len(v) == 0:
        return dict(n=0)
    s = v.sort_values()
    return dict(n=len(v), net=v.mean(), median=v.median(), win=(v > 0).mean(), worst=v.min(),
                wo_best5pct=s.iloc[:int(len(v) * .95)].mean(), wo_best1pct=s.iloc[:int(len(v) * .99)].mean())


def by_period(x, col, label, extra=None):
    rows = []
    for name, a, b in PERIODS:
        g = x[(x.date >= a) & (x.date <= b)]
        yrs = g.groupby(g.date.dt.year)[col].mean()
        rows.append(dict(test=label, period=name, **stats(g[col]), years=" ".join(f"{y}:{m:+.1%}" for y, m in yrs.items()),
                         **(extra or {})))
    return rows


def main():
    pd.set_option("display.width", 260, "display.max_colwidth", 90)
    base = pd.read_parquet(OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = ad.load_shared(30)
    # crash_base.parquet stores panel row/column positions from the day it was built; the shared panel grows
    # (new listings shift columns), so re-map t and n by date and symbol every time.
    u["t"] = p["close"].index.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    u = cb.attach_short_data(u)
    m, _, _ = cb.fee_model(u)
    u["fee_est"] = np.expm1(m.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
    tc = en.fees_pct(u.raw_close.values, usd=250.0) + 2 * u.band.map(SPREAD).values
    u["tc"] = tc
    for h in (5, 10):
        u[f"net{h}"] = u[f"gross{h}"] - tc - u.fee_est * h / 252
    C, O, H = (p[k].to_numpy("float64") for k in ("close", "open", "high"))
    dates = p["close"].index
    nT = len(dates)
    out = {}

    # 1. base by period, incl. 2019-21
    q5 = no_repeat(picks(u), 5)
    q10 = no_repeat(picks(u), 10)
    rows = by_period(q5, "net5", "base, 5-day") + by_period(q10, "net10", "base, 10-day")
    out["1 base by period"] = pd.DataFrame(rows)

    # 2. concentration and tails (5-day, 2022-Nov 2025 and all)
    rows = []
    for name, a, b in PERIODS + [("all 2019-2026", "2019-01-01", "2099-01-01")]:
        g = q5[(q5.date >= a) & (q5.date <= b) & q5.net5.notna()]
        if len(g) == 0:
            continue
        tot = g.net5.sum()
        bysym = g.groupby("symbol").net5.sum().sort_values(ascending=False)
        mon = g.groupby(g.date.dt.to_period("M")).net5.sum()
        streak, cur = 0, 0
        for v in g.sort_values("t").net5:
            cur = cur + 1 if v < 0 else 0
            streak = max(streak, cur)
        rows.append(dict(period=name, trades=len(g), stocks=g.symbol.nunique(), top10_trades_share=g.net5.nlargest(10).sum() / tot,
                         top10_stocks_share=bysym.head(10).sum() / tot, lost_20pct_plus=(g.net5 <= -0.20).mean(),
                         lost_50pct_plus=(g.net5 <= -0.50).mean(), worst_trade=g.net5.min(),
                         rose_50pct_intraday=(g.max_up5 >= 0.5).mean(), rose_100pct_intraday=(g.max_up5 >= 1.0).mean(),
                         worst_intraday=g.max_up5.max(), gained_20pct_plus=(g.net5 >= 0.20).mean(),
                         months_positive=(mon > 0).mean(), worst_month_sum=mon.min(), longest_losing_streak=streak,
                         median_fee_est=g.fee_est.median()))
    out["2 concentration and tails"] = pd.DataFrame(rows)
    worst = q5[q5.net5.notna()].nsmallest(12, "net5")[["date", "symbol", "raw_close", "p_down15_wf", "fee_est", "net5", "max_up5"]]
    out["2b worst trades"] = worst

    # 3. data integrity
    rows = []
    allp = picks(u)
    late = allp[allp.t + 5 < nT]
    rows.append(dict(check="picks with no price at day 5 (halt / delisting): dropped from trade stats",
                     value=int(late.gross5.isna().sum()), of=len(late)))
    rows.append(dict(check="picks whose entry open is missing", value=int(late.entry_adj.isna().sum()), of=len(late)))
    g = q5[q5.net5.notna()]
    rows.append(dict(check="winners over 80% in 5 days (possible split artefacts; check by hand)", value=int((g.gross5 > 0.8).sum()), of=len(g)))
    rows.append(dict(check="picks with a reverse split in the previous 60 days", value=int((g.revsplit_60d > 0).sum()), of=len(g)))
    rows.append(dict(check="  their mean net (vs others)", value=round(g[g.revsplit_60d > 0].net5.mean(), 4), of=round(g[g.revsplit_60d == 0].net5.mean(), 4)))
    rows.append(dict(check="profit without the >80% winners (mean net)", value=round(g[g.gross5 <= 0.8].net5.mean(), 4), of=round(g.net5.mean(), 4)))
    rows.append(dict(check="picks with shares outstanding unknown", value=int(g.shares.isna().sum()), of=len(g)))
    rows.append(dict(check="picks with short interest unknown", value=int(g.si_pct.isna().sum()), of=len(g)))
    out["3 data integrity"] = pd.DataFrame(rows)
    out["3b biggest winners (check for artefacts)"] = g.nlargest(12, "gross5")[["date", "symbol", "raw_close", "revsplit_60d", "gross5", "gross10", "max_down5"]]

    # 4. sensitivity: costs, entry, settings
    rows = []
    t0, n0 = q5.t.to_numpy(), q5.n.to_numpy()
    okk = t0 + 5 < nT
    for lab, extra in (("extra 0.5% cost a trade", 0.005), ("extra 1% cost a trade", 0.01), ("extra 2% cost a trade", 0.02),
                       ("extra 3% cost a trade", 0.03)):
        rows += by_period(q5.assign(x=q5.net5 - extra), "x", lab)
    for mult in (2, 3):
        rows += by_period(q5.assign(x=q5.gross5 - q5.tc - mult * q5.fee_est * 5 / 252), "x", f"borrow fee x{mult}")
    rows += by_period(q5.assign(x=q5.gross5 - q5.tc - 0.10 * 5 / 252), "x", "borrow flat 10%/yr (optimistic)")
    # entry one day late (open of t+2), same exit
    late_gross = np.full(len(q5), np.nan)
    ok2 = t0 + 5 < nT
    late_gross[ok2] = 1 - C[t0[ok2] + 5, n0[ok2]] / O[t0[ok2] + 2, n0[ok2]]
    rows += by_period(q5.assign(x=late_gross - q5.tc - q5.fee_est * 4 / 252), "x", "enter one day late")
    # entry at the first day's close instead of the open
    cl = np.full(len(q5), np.nan)
    cl[okk] = 1 - C[t0[okk] + 5, n0[okk]] / C[t0[okk] + 1, n0[okk]]
    rows += by_period(q5.assign(x=cl - q5.tc - q5.fee_est * 5 / 252), "x", "enter at the first day's close")
    # entry fills 2% / 5% worse when the stock gaps down at the open (short-sale rule / thin borrow)
    for lab, fl in (("odds floor 2%", 0.02), ("odds floor 5%", 0.05), ("odds floor 8%", 0.08), ("odds floor 12%", 0.12)):
        rows += by_period(no_repeat(picks(u, floor=fl), 5), "net5", lab)
    for k in (2, 3):
        rows += by_period(no_repeat(picks(u, k=k), 5), "net5", f"top {k} a day")
    rows += by_period(no_repeat(picks(u, rank_col="p_down15"), 5), "net5", "frozen single-fit odds (2022+ only is out of sample)")
    rows += by_period(no_repeat(picks(u, cond=lambda d: d.dv20 >= 20e6), 5), "net5", "only $20m+/day names")
    rows += by_period(no_repeat(picks(u, cond=lambda d: d.dv20 < 20e6), 5), "net5", "only $3-20m/day names")
    rows += by_period(no_repeat(picks(u, cond=lambda d: d.mcap >= 300e6), 5), "net5", "only market cap $300m+")
    rows += by_period(no_repeat(picks(u, cond=lambda d: ~(d.mcap >= 300e6)), 5), "net5", "only market cap under $300m / unknown")
    out["4 sensitivity"] = pd.DataFrame(rows)

    # 5. regimes (5-day, 2019 on)
    g = q5[q5.net5.notna()].copy()
    vix = pd.read_csv("/mnt/project-files/autolab/cache/vix.csv")
    vix.columns = [c.lower() for c in vix.columns]
    dcol = [c for c in vix.columns if "date" in c][0]
    vcol = [c for c in vix.columns if c != dcol][-1]
    vix[dcol] = pd.to_datetime(vix[dcol]).astype("datetime64[ns]")
    g = pd.merge_asof(g.assign(date=g.date.astype("datetime64[ns]")).sort_values("date"), vix[[dcol, vcol]].sort_values(dcol),
                      left_on="date", right_on=dcol, direction="backward")
    rows = []
    for lab, ser in (("VIX", pd.cut(g[vcol], [0, 15, 20, 30, 100])), ("spiking stocks market-wide (5-day avg)", pd.qcut(g.froth5, 4)),
                     ("S&P above its 200-day", g.spy_above200), ("S&P 20-day return", pd.qcut(g.spy_ret20, 4)),
                     ("crash odds", pd.cut(g.p_down15_wf, [0.03, 0.05, 0.08, 0.12, 0.2, 1])),
                     ("weekday of entry", (g.date + pd.offsets.BDay(1)).dt.day_name())):
        for k, x in g.groupby(ser, observed=True):
            rows.append(dict(layer=lab, band=str(k), **stats(x.net5), squeezed50=(x.max_up5 >= 0.5).mean()))
    out["5 regimes"] = pd.DataFrame(rows)

    # 6. improvement candidates (trade level, same picks unless a filter)
    rows = []
    def stop_net(q, h, lvl, slip=0.02):
        hit = q[f"max_up{h}"] >= lvl
        return np.where(hit, -(lvl + slip) - q.tc - q.fee_est * 2 / 252, q[f"net{h}"])
    for lvl in (0.3, 0.5, 0.75, 1.0):
        rows += by_period(q5.assign(x=stop_net(q5, 5, lvl)), "x", f"5-day + stop {lvl:.0%} above entry (2% slip; gaps ignored)")
    for lvl in (0.5, 1.0):
        rows += by_period(q10.assign(x=stop_net(q10, 10, lvl)), "x", f"10-day + stop {lvl:.0%} above entry")
    rows += by_period(q10, "net10", "10-day hold")
    filt = {
        "skip days to cover > 5": lambda d: ~(d.dtc > 5),
        "skip short-volume ratio jump (> +3.8 pts vs 20-day)": lambda d: ~(d.short_ratio_chg > 0.038),
        "skip both (days to cover > 5, short-volume jump)": lambda d: ~(d.dtc > 5) & ~(d.short_ratio_chg > 0.038),
        "skip if last spike 19+ sessions ago": lambda d: ~(d.since_spike >= 19),
        "need 2x+ above 52-week low": lambda d: d.dist_52w_low >= 1.0,
        "skip when S&P below its 200-day": lambda d: d.spy_above200 > 0,
        "skip the day after a 30%+ up day (enter a day later instead)": lambda d: ~(d.ret1 >= 0.30),
    }
    for lab, cond in filt.items():
        rows += by_period(no_repeat(picks(u, cond=cond), 5), "net5", lab)
    # sizing by crash odds: weighted mean
    for name, a, b in PERIODS:
        x = q5[(q5.date >= a) & (q5.date <= b) & q5.net5.notna()]
        if len(x):
            w = x.p_down15_wf.clip(upper=0.3)
            rows.append(dict(test="size in proportion to crash odds (capped at 30%)", period=name, n=len(x),
                             net=(w * x.net5).sum() / w.sum(), median=np.nan, win=np.nan, worst=x.net5.min()))
            w2 = (1 / (1 + 10 * x.p_up15_wf)).values
            rows.append(dict(test="size down when squeeze odds are high", period=name, n=len(x),
                             net=(w2 * x.net5).sum() / w2.sum(), median=np.nan, win=np.nan, worst=x.net5.min()))
    out["6 improvement candidates"] = pd.DataFrame(rows)

    # 7. account runs incl. 2019-21 start, base and the two most promising combos
    rows = []
    Bk = dict(C=C, O=O, RC=p["rclose"].to_numpy("float64"), dates=dates)
    combos = {"base": None, "skip days to cover > 5 and short-volume jump": filt["skip both (days to cover > 5, short-volume jump)"],
              "odds floor 5%": "floor5"}
    for start in ("2019-07-01", "2023-01-01"):
        cb.START = pd.Timestamp(start)
        for lab, cond in combos.items():
            q = picks(u, floor=0.05, k=3) if cond == "floor5" else picks(u, k=3, cond=cond)
            for hold in (5, 10):
                tr, cv = cb.run_acct(Bk, q, hold)
                yr = cv.resample("YE").last()
                rows.append(dict(start=start, rule=lab, hold=hold, end_value=cv.iloc[-1], trades=len(tr),
                                 worst_fall=(cv / cv.cummax() - 1).min(),
                                 worst_fall_date=str((cv / cv.cummax() - 1).idxmin().date()),
                                 by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in zip(yr.index, yr.values, np.r_[2000.0, yr.values[:-1]])),
                                 worst_trade_gbp=tr.pnl_gbp.min(), worst_trade=str(tr.loc[tr.pnl_gbp.idxmin(), ["entry_date", "symbol"]].tolist())))
    out["7 accounts"] = pd.DataFrame(rows)

    for k, v in out.items():
        print(f"\n== {k}\n", v.round(4).to_string(index=False))
        v.to_csv(OUT / f"audit_{k.split()[0]}.csv", index=False)


if __name__ == "__main__":
    main()
