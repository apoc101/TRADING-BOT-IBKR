"""Borrow fees, short interest, days to cover and short volume as add-ons to walk-forward crash odds (5 Dec 2026).

Data (tradebot.data.shortdata, branch research-data finra/):
  - FINRA short interest twice a month since Dec 2017, used from its public date (settlement + 8 business days)
  - FINRA daily short volume (off-exchange) since 2017
  - IBKR's borrow file for 5 Dec 2026 only: the iborrowdesk history download was refused, so past borrow fees are
    ESTIMATED by a model fitted on today's cross-section of in-play names (fee vs price, size, short interest, days to
    cover, short volume, run-up, filings). Fee levels drift over time; treat the estimate as a ranking, not a quote.
Base rule: $5+ and $3m+/day in-play names, the day's top walk-forward crash-odds name if its odds are 3%+, hold 5.
Outputs (MOVERS_CACHE): borrow_factors.csv, borrow_rules.csv, borrow_account.csv, borrow_today.csv
Usage: python -I research/movers/crash_short_borrow.py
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
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402
from crash_short_price import SPREAD, SPLIT, WEEK, margin  # noqa: E402
from crash_short_account import FX, GBP, START, side_cost  # noqa: E402
from tradebot.data import shortdata  # noqa: E402

FLOOR, DV_MIN, MIN_ODDS, MAX_OPEN = 5.0, 3e6, 0.03, 5


def attach_short_data(u):
    syms = set(u.symbol)
    si = shortdata.short_interest(refresh=False)
    si = si[si.symbol.isin(syms)].dropna(subset=["short_interest"]).sort_values("public_date")
    si["public_date"] = si.public_date.astype("datetime64[ns]")
    u = u.assign(date=u.date.astype("datetime64[ns]")).sort_values("date")
    u = pd.merge_asof(u, si[["public_date", "symbol", "short_interest", "avg_daily_volume", "days_to_cover"]],
                      left_on="date", right_on="public_date", by="symbol", direction="backward",
                      tolerance=pd.Timedelta(days=45))
    u["si_pct"] = u.short_interest / u.shares
    u["dtc"] = u.days_to_cover.where(u.days_to_cover < 900)
    sv = shortdata.short_volume(2018)
    sv = sv[sv.symbol.isin(syms)].sort_values(["symbol", "date"])
    sv["date"] = sv.date.astype("datetime64[ns]")
    sv["short_ratio5"] = sv.groupby("symbol").short_ratio.transform(lambda s: s.rolling(5, min_periods=3).mean())
    sv["short_ratio20"] = sv.groupby("symbol").short_ratio.transform(lambda s: s.rolling(20, min_periods=10).mean())
    u = u.merge(sv[["date", "symbol", "short_ratio", "short_ratio5", "short_ratio20"]], on=["date", "symbol"], how="left")
    u["short_ratio_chg"] = u.short_ratio5 - u.short_ratio20
    return u


FEE_FEATS = ["log_price", "log_mcap", "si_pct", "dtc", "short_ratio5", "ret20", "ret60", "dist_52w_low",
             "dist_52w_high", "vol20", "log_dv20", "days_listed"]


def panel_features(p, shares):
    """Fee-model inputs for every stock on every day, from the shared panel (no in-play filter)."""
    C, RC, V = (p[k].to_numpy("float64") for k in ("close", "rclose", "volume"))
    c = pd.DataFrame(C)
    out = {
        "log_price": np.log(RC),
        "log_mcap": np.log(shares * RC),
        "ret20": (c / c.shift(20) - 1).to_numpy(),
        "ret60": (c / c.shift(60) - 1).to_numpy(),
        "dist_52w_low": (c / c.rolling(252, min_periods=60).min() - 1).to_numpy(),
        "dist_52w_high": (c / c.rolling(252, min_periods=60).max() - 1).to_numpy(),
        "vol20": c.pct_change().rolling(20, min_periods=10).std().to_numpy(),
        "log_dv20": np.log((c * pd.DataFrame(V)).rolling(20, min_periods=10).median().to_numpy()),
        "days_listed": np.cumsum(np.isfinite(C), axis=0).astype(float),
    }
    return out


def fee_model(u):
    """Fit log(1+fee) on today's IBKR fees across ALL US stocks; inputs are panel features + short data."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    from sklearn.model_selection import cross_val_score
    from crash_short_base import shares_matrix
    p = __import__("autolab.data", fromlist=["load_shared"]).load_shared(30)
    dates, cols = p["close"].index, np.array(p["close"].columns)
    S = shares_matrix(dates, cols)
    pf = panel_features(p, S)
    # FINRA short volume is published after the close, so the newest panel day can have none (8 Dec fix):
    # fit on the latest day, within the last 5, whose short-volume input is mostly filled.
    for t in range(len(dates) - 1, len(dates) - 6, -1):
        df = pd.DataFrame({k: v[t] for k, v in pf.items()})
        df["symbol"], df["date"], df["shares"] = cols, dates[t], S[t]
        df = df[np.isfinite(df.log_price)]
        df = attach_short_data(df)
        if df.short_ratio5.notna().mean() > 0.5:
            break
    fees = shortdata.borrow(refresh=False)
    fees = fees[fees.date <= dates[t]]
    f = fees[fees.date == fees.date.max()][["symbol", "fee"]]
    tr = df.merge(f, on="symbol").dropna(subset=["fee"])
    X, y = tr[FEE_FEATS].to_numpy("float32"), np.log1p(tr.fee.clip(0, 2000).to_numpy())
    m = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.05, max_iter=400, min_samples_leaf=30, random_state=0)
    r2 = cross_val_score(m, X, y, cv=5, scoring="r2").mean()
    m.fit(X, y)
    hi = tr.fee > 50
    print(f"fee model: {len(tr)} US stocks with today's IBKR fee (median {tr.fee.median():.2f}%/yr, {hi.mean():.0%} over 50%), "
          f"5-fold R2 {r2:.2f}", flush=True)
    # history of the same inputs for the candidate rows
    pos = {d: i for i, d in enumerate(dates)}
    col = {s_: i for i, s_ in enumerate(cols)}
    ti = u.date.map(pos).to_numpy()
    ni = u.symbol.map(col).to_numpy()
    for k, v in pf.items():
        if k not in ("ret20", "ret60", "dist_52w_low", "dist_52w_high", "days_listed"):  # those already in u
            u[k] = v[ti.astype(int), ni.astype(int)]
    u["vol20"] = pf["vol20"][ti.astype(int), ni.astype(int)]
    return m, tr, r2


def run_acct(Bk, picks, hold):
    """GBP 2k, 5% a short, max 5, no stacking, FINRA 4210 margin; borrow from each pick's estimated fee."""
    C, O, RC, dates = (Bk[k] for k in ("C", "O", "RC", "dates"))
    days = np.flatnonzero(dates >= START)
    by_t = {t: g for t, g in picks.groupby("t")}
    eq = GBP * FX
    open_pos, trades, curve = [], [], []

    def close(p, t, exit_raw):
        nonlocal eq
        k = t - p["t_in"] + 1
        cost = side_cost(p["sh"], exit_raw, sell=False) + SPREAD[p["tier"]] * p["sh"] * exit_raw
        pnl = p["sh"] * (p["ep"] - exit_raw) - p["cost_in"] - cost - p["fee"] * p["sh"] * p["ep"] * k / 252
        eq += pnl
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=dates[t].date(), symbol=p["sym"],
                           fee=round(p["fee"] * 100, 1), shares=int(p["sh"]), entry_price=round(p["ep"], 2),
                           exit_price=round(exit_raw, 2), pnl_gbp=round(pnl / FX, 2),
                           pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4), status="closed"))

    for t in days:
        g = by_t.get(t - 1)
        if g is not None:
            for r in g.itertuples():
                if len(open_pos) >= MAX_OPEN or any(p["n"] == r.n for p in open_pos) or not np.isfinite(O[t, r.n]):
                    continue
                f = RC[t, r.n] / C[t, r.n]
                ep = O[t, r.n] * f
                equity_now = eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) for p in open_pos)
                sh = np.floor(0.05 * equity_now / ep)
                if sh < 1:
                    continue
                need = sum(margin(p["sh"], p["mark"] * p["f"]) for p in open_pos) + max(margin(sh, ep), 0.5 * sh * ep)
                if need > equity_now:
                    continue
                open_pos.append(dict(t_in=t, n=r.n, sym=r.symbol, f=f, ep=ep, sh=sh, tier=int(r.band), fee=float(r.fee_est),
                                     cost_in=side_cost(sh, ep, sell=True) + SPREAD[int(r.band)] * sh * ep, mark=O[t, r.n]))
                break   # one new short a day
        still = []
        for p in open_pos:
            if np.isfinite(C[t, p["n"]]):
                p["mark"] = C[t, p["n"]]
            if t - p["t_in"] + 1 >= hold:
                close(p, t, p["mark"] * p["f"])
            else:
                still.append(p)
        open_pos = still
        curve.append((dates[t], (eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) - p["cost_in"] for p in open_pos)) / FX))
    for p in open_pos:
        k = days[-1] - p["t_in"] + 1
        mark = p["mark"] * p["f"]
        pnl = p["sh"] * (p["ep"] - mark) - p["cost_in"] - p["fee"] * p["sh"] * p["ep"] * k / 252
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=None, symbol=p["sym"], fee=round(p["fee"] * 100, 1),
                           shares=int(p["sh"]), entry_price=round(p["ep"], 2), exit_price=round(mark, 2),
                           pnl_gbp=round(pnl / FX, 2), pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4),
                           status=f"open, day {k} of {hold}"))
    return pd.DataFrame(trades), pd.Series(dict(curve))


def main():
    pd.set_option("display.width", 250, "display.max_colwidth", 80)
    from crash_short_base import realign
    base = realign(pd.read_parquet(OUT / "crash_base.parquet"))
    u = base[(base.dv20 >= DV_MIN) & (base.raw_close >= FLOOR) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    rc = u.raw_close.values
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    u = attach_short_data(u)
    print("coverage: short interest", f"{u.si_pct.notna().mean():.0%}", "short volume", f"{u.short_ratio5.notna().mean():.0%}")

    m, tr, r2 = fee_model(u)
    u["fee_est"] = np.expm1(m.predict(u[FEE_FEATS].to_numpy("float32"))) / 100
    fee_cost = u.fee_est * 5 / 252
    trade_cost = en.fees_pct(rc, usd=250.0) + 2 * u.band.map(SPREAD).values
    u["net5"] = u.gross5 - trade_cost - fee_cost
    u["net5_flat"] = u.gross5 - trade_cost - u.band.map({2: 0.03, 1: 0.10}).values * 5 / 252

    # today's actual fees for the crash-short candidates
    fees = shortdata.borrow(refresh=False)
    today = fees[fees.date == fees.date.max()][["symbol", "fee", "available"]]
    rec = base[(base.date >= "2026-11-20") & (base.dv20 >= 3e6) & (base.raw_close >= 2)].copy()
    rec["ro"] = rec.groupby("t").p_down15_wf.rank(ascending=False, method="first")
    rec = rec[rec.ro <= 5].merge(today, on="symbol", how="left")
    print("\n== IBKR borrow today (5 Dec) for recent top-5 crash-odds names\n",
          rec[["date", "symbol", "raw_close", "p_down15_wf", "fee", "available"]].round(3).to_string(index=False))
    print("fee bands among them:", pd.cut(rec.fee, [-1, 1, 5, 20, 50, 100, 1e6]).value_counts().sort_index().to_dict())
    rec.to_csv(OUT / "borrow_today.csv", index=False)

    test = u[(u.date >= "2022-01-01")].copy()
    tt = test[(test.date <= di.TEST_END) & test.net5.notna()].copy()
    # factor patterns inside the pool (day's top 10 by crash odds)
    tt["ro"] = tt.groupby("t").p_down15_wf.rank(ascending=False, method="first")
    pool = tt[tt.ro <= 10]
    rows = []
    for f in ["si_pct", "dtc", "short_ratio5", "short_ratio_chg", "fee_est"]:
        x = pool[[f, "net5", "gross5", "max_up5"]].dropna()
        x["q"] = pd.qcut(x[f].rank(method="first"), 5, labels=False)
        for k, g in x.groupby("q"):
            rows.append(dict(factor=f, bucket=f"Q{k + 1} ({g[f].min():.3g} to {g[f].max():.3g})", n=len(g), net5=g.net5.mean(),
                             gross5=g.gross5.mean(), median=g.net5.median(), squeezed30=(g.max_up5 >= 0.3).mean()))
    fac = pd.DataFrame(rows)
    print("\n== Inside the pool (top 10 by crash odds, $5+, 2022-Nov 2025)\n", fac.round(4).to_string(index=False))

    # rules: top crash-odds name passing the filter, odds 3%+
    def pick(df, cond):
        x = df[(df.p_down15_wf >= MIN_ODDS) & cond(df)]
        r = x.groupby("t").p_down15_wf.rank(ascending=False, method="first")
        return x[r <= 3].sort_values(["t", "p_down15_wf"], ascending=[True, False])
    qs = pool.dtc.quantile(0.8)
    rules = {
        "base: top crash odds 3%+": lambda d: pd.Series(True, index=d.index),
        "skip est. fee > 50%/yr": lambda d: d.fee_est <= 0.50,
        "skip est. fee > 20%/yr": lambda d: d.fee_est <= 0.20,
        "skip days to cover > 5": lambda d: ~(d.dtc > 5),
        f"skip days to cover in top 20% (> {qs:.1f})": lambda d: ~(d.dtc > qs),
        "skip short interest > 20% of shares": lambda d: ~(d.si_pct > 0.20),
        "only if short volume ratio rising": lambda d: d.short_ratio_chg > 0,
        "only if short volume ratio falling": lambda d: d.short_ratio_chg <= 0,
    }
    p = __import__("autolab.data", fromlist=["load_shared"]).load_shared(30)
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"),
              dates=p["close"].index)
    rrows, arows, weeks = [], [], []
    for lab, cond in rules.items():
        q = pick(test, cond)
        first = q.groupby("t").head(1)
        for per, msk in (("2022-Nov 2025", first.date <= di.TEST_END), ("Dec 2025 on", first.date > di.TEST_END)):
            v = first.net5[msk].dropna()
            yrs = v.groupby(first.date[msk].dt.year).mean()
            rrows.append(dict(rule=lab, period=per, days=len(v), net5=v.mean(), median=v.median(), win=(v > 0).mean(),
                              squeezed30=(first.max_up5[msk] >= 0.3).mean(), avg_fee_est=first.fee_est[msk].mean(),
                              years=" ".join(f"{y}:{a:+.1%}" for y, a in yrs.items())))
        tr_, cv = run_acct(Bk, q, 5)
        pre, post = cv[cv.index < SPLIT], cv[cv.index >= SPLIT]
        ed = pd.to_datetime(tr_.entry_date)
        yr = pre.resample("YE").last()
        arows.append(dict(rule=lab, pnl_2023_nov2025=pre.iloc[-1] - GBP,
                          by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in zip(yr.index, yr.values, np.r_[GBP, yr.values[:-1]])),
                          worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(), trades=int((ed < SPLIT).sum()),
                          pnl_dec2025_on=post.iloc[-1] - pre.iloc[-1], end_value=cv.iloc[-1], worst_fall_all=(cv / cv.cummax() - 1).min()))
        exd = pd.to_datetime(tr_.exit_date, errors="coerce")
        weeks.append(tr_[((ed >= WEEK[0]) & (ed <= WEEK[1])) | ((exd >= WEEK[0]) & (exd <= WEEK[1]))].assign(rule=lab))
    rr, acc = pd.DataFrame(rrows), pd.DataFrame(arows)
    print("\n== Rules, trade level (first pick a day; borrow = estimated fee)\n", rr.round(4).to_string(index=False))
    print("\n== GBP 2k account, 5-day hold, borrow = estimated fee\n", acc.round(3).to_string(index=False))
    wk = pd.concat(weeks)
    for lab, g in wk.groupby("rule", sort=False):
        print(f"\n-- last week, {lab}: £{g.pnl_gbp.sum():+.2f}")
        print(g[["entry_date", "exit_date", "symbol", "fee", "entry_price", "exit_price", "pnl_gbp", "status"]].to_string(index=False))
    fac.to_csv(OUT / "borrow_factors.csv", index=False)
    rr.to_csv(OUT / "borrow_rules.csv", index=False)
    acc.to_csv(OUT / "borrow_account.csv", index=False)
    wk.to_csv(OUT / "borrow_last_week.csv", index=False)
    pd.DataFrame({"feature": FEE_FEATS}).assign(r2=r2).to_csv(OUT / "borrow_fee_model.csv", index=False)


if __name__ == "__main__":
    os.environ.setdefault("SHORTDATA_CACHE", str(Path.home() / ".cache" / "shortdata"))
    main()
