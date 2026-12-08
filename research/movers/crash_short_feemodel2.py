"""Borrow-fee model v2, trained on REAL IBKR fee history (8 Dec 2026 pull), and the crash-odds short re-run 2019 on.

Model 1 (crash_short_borrow.fee_model) was fitted on one day of fees across all US stocks and ran ~2.5x low on our
picks. Model 2 is fitted on the crash universe itself ($5+, $3m+/day in-play rows) against the real daily IBKR fee
on that date, with crash-universe features. Checked out of time (train Dec 2021-Jun 2024, test Jul 2024-Nov 2025)
against model 1, then refitted on all real rows to price picks with no history (2019-21, delisted names).
Then the base rule and the pre-stated fee-cap lead (skip the day if decision-day fee > 300%/yr) are run on
2019-21 (where the cap was NOT chosen; fees are model 2 estimates), 2022-Nov 2025 and Dec 2025 on.
Usage: python -I research/movers/crash_short_feemodel2.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
import crash_short_audit as A  # noqa: E402
import crash_short_deposits as D  # noqa: E402
from crash_short_realfee import attach_real  # noqa: E402
from tradebot.data import shortdata  # noqa: E402

cb, en, ad, SPREAD = A.cb, A.en, A.ad, A.SPREAD
FEATS2 = cb.FEE_FEATS + ["p_down15_wf", "p_up15_wf", "turnover1", "turnover20", "vol_5_20", "shares_chg90",
                         "shares_chg365", "revsplit_60d", "short_ratio20", "short_ratio_chg"]


def main():
    from sklearn.ensemble import HistGradientBoostingRegressor
    base = pd.read_parquet(A.OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = ad.load_shared(30)
    dates = p["close"].index
    u["t"] = dates.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    u = cb.attach_short_data(u)
    m1, _, _ = cb.fee_model(u)
    u["fee_m1"] = np.expm1(m1.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
    u["tc"] = en.fees_pct(u.raw_close.values, usd=250.0) + 2 * u.band.map(SPREAD).values

    fh = shortdata.borrow(refresh=True)
    fh = fh[fh.date >= "2021-12-01"][["symbol", "date", "fee"]].dropna().sort_values("date")
    fh["date"] = fh.date.astype("datetime64[ns]")
    u = u.sort_values("date")
    u["date"] = u.date.astype("datetime64[ns]")
    u = pd.merge_asof(u, fh.rename(columns={"fee": "fee_t"}), on="date", by="symbol", direction="backward",
                      tolerance=pd.Timedelta(days=7))
    u["fee_t"] = u.fee_t / 100   # % a year -> fraction
    X = lambda d: d[FEATS2].to_numpy("float32")  # noqa: E731
    y = lambda d: np.log1p(d.fee_t.clip(0, 20).to_numpy() * 100)  # noqa: E731
    lab = u[u.fee_t.notna()]
    tr, te = lab[lab.date < "2024-07-01"], lab[(lab.date >= "2024-07-01") & (lab.date <= "2025-11-28")]
    kw = dict(max_depth=4, learning_rate=0.05, max_iter=400, min_samples_leaf=50, random_state=0)
    m2 = HistGradientBoostingRegressor(**kw).fit(X(tr), y(tr))
    pr2 = np.expm1(m2.predict(X(te))) / 100
    from sklearn.metrics import r2_score
    yt = te.fee_t.clip(0, 20)
    print(f"out-of-time test Jul 2024-Nov 2025 ({len(te)} rows, {te.symbol.nunique()} names): "
          f"R2 log-fee model2 {r2_score(y(te), np.log1p(pr2 * 100)):.2f} vs model1 {r2_score(y(te), np.log1p(te.fee_m1.clip(0, 20) * 100)):.2f}; "
          f"median real {yt.median():.0%}, model2 {np.median(pr2):.0%}, model1 {te.fee_m1.median():.0%}; "
          f"mean real {yt.mean():.0%}, model2 {pr2.mean():.0%}, model1 {te.fee_m1.mean():.0%}")
    m2 = HistGradientBoostingRegressor(**kw).fit(X(lab), y(lab))
    u["fee_m2"] = np.expm1(m2.predict(X(u))) / 100
    u["fee_dec"] = u.fee_t.fillna(u.fee_m2)          # what we'd know at the decision
    u = u.sort_values(["t", "p_down15_wf"], ascending=[True, False])

    fees_frac = fh.assign(fee=fh.fee / 100)
    run_dep = D.make_run_dep("2023-01-01")
    run19 = D.make_run_dep("2019-07-01")
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"), dates=dates)
    rows = []
    for hold in (5, 10):
        for rule in ("base", "skip day if fee > 300%"):
            q3 = A.picks(u, k=3)
            if rule != "base":
                top = q3.groupby("t").head(1)
                q3 = top[top.fee_dec <= 3.0]
            q1 = A.no_repeat(q3.groupby("t").head(1), hold)
            q1 = attach_real(q1, fees_frac, dates, hold)
            fee = q1.fee_real.fillna(q1.fee_m2)
            net = q1[f"gross{hold}"] - q1.tc - fee * hold / 252
            for name, a, b in A.PERIODS:
                g = net[(q1.date >= a) & (q1.date <= b)].dropna()
                yrs = g.groupby(q1.date[g.index].dt.year).mean()
                rows.append(dict(hold=hold, rule=rule, period=name, n=len(g), net=g.mean(), win=(g > 0).mean(),
                                 real_fee_share=q1.fee_real[g.index].notna().mean(),
                                 years=" ".join(f"{y_}:{v:+.1%}" for y_, v in yrs.items())))
            acc = attach_real(q3.copy(), fees_frac, dates, hold)
            acc["fee_est"] = acc.fee_real.fillna(acc.fee_m2)
            for lab_, fn, dep in (("2023, £250/m", run_dep, 250.0), ("Jul 2019, no deposits", run19, 0.0)):
                trd, cv, d = fn(Bk, acc, hold, dep)
                rows.append(dict(hold=hold, rule=rule, period=f"account {lab_}", n=len(trd), net=np.nan,
                                 years=f"end £{cv.iloc[-1]:,.0f} paid £{d:,.0f}; Nov 2025 £{cv[:'2025-11-28'].iloc[-1]:,.0f}; "
                                       f"worst fall {(cv / cv.cummax() - 1).min():.0%}; by year " +
                                       " ".join(f"{i.year}:{v:,.0f}" for i, v in cv.resample('YE').last().items())))
            print(rows[-1], flush=True)
    t = pd.DataFrame(rows)
    pd.set_option("display.width", 300, "display.max_colwidth", 200)
    print("\n", t.round(4).to_string(index=False))
    t.to_csv(A.OUT / "feemodel2_results.csv", index=False)


if __name__ == "__main__":
    main()
