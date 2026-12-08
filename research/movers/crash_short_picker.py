"""A short picker that weighs many factors at once (James, 5 Dec 2026 19:52).

Each day, among liquid in-play names ($3m+/day, price floor 1/2/5), predict the 5-day short result AFTER costs
(IBKR fees on the real share count, spread and an estimated borrow fee by price band) and short the best one.
Everything is walk-forward: rows of year y are predicted by a model trained only on rows dated before y
(15-day purge), and the crash/squeeze odds it uses as inputs are themselves walk-forward (crash_short_base.py).

Inputs: the 64 direction features (price action, volume, spike history, 8-K types, insider trades, reverse splits,
market backdrop), walk-forward crash and squeeze odds, size (market cap, shares outstanding, turnover, share-count
change), dollar volume, price band and the cost estimate itself.
Not yet in: borrow fee history, short interest / days to cover, daily short volume (waiting for the download),
news (headlines start 29 Apr 2026, too late to train on: shown as an overlay on Apr-Nov 2026 picks).

Outputs (MOVERS_CACHE): picker_trade_level.csv, picker_account.csv, picker_factors.csv, picker_importance.csv,
picker_news.csv, picker_last_week.csv
Usage: python -I research/movers/crash_short_picker.py
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402
from crash_short_price import BAND, SPREAD, SPLIT, WEEK, borrow_table, run_acct  # noqa: E402
from crash_short_account import GBP  # noqa: E402

FLOORS = (1.0, 2.0, 5.0)
DV_MIN = 3e6
SUB5_BORROW = 0.5
TEST_YEARS = range(2022, 2027)
EXTRA = ["log_price", "log_dv20", "log_mcap", "turnover1", "turnover20", "vol_5_20", "shares_chg90", "shares_chg365",
         "cost5", "band", "p_down15_wf", "p_up15_wf", "sc_wf"]
NEWS_DIR = Path("/mnt/project-files/backtesting-data/2026-12-04 news history/alpaca_news")


def prepare(base, floor):
    u = base[(base.dv20 >= DV_MIN) & (base.raw_close >= floor) & (base.symbol != "TJX")].copy()
    rc = u.raw_close.values
    u["band"] = np.select([(rc >= 5) & (u.dv20 >= 20e6), rc >= 5, rc >= 2, rc >= 1, rc >= 0.5], [2, 1, 3, 4, 5], 0)
    u["tier"] = u.band
    fee = en.fees_pct(rc, usd=250.0) + 2 * u.band.map(SPREAD).values
    bor = u.band.map(borrow_table(SUB5_BORROW)).values
    u["cost5"] = fee + bor * 5 / 252
    u["net5"] = u.gross5 - u.cost5
    u["net10"] = u.gross10 - (fee + bor * 10 / 252)
    u["log_price"] = np.log(u.raw_close)
    u["log_dv20"] = np.log(u.dv20)
    u["log_mcap"] = np.log(u.mcap.where(u.mcap > 0))
    return u


def walk_forward(u, feats):
    from sklearn.ensemble import HistGradientBoostingRegressor
    pred = pd.Series(np.nan, index=u.index)
    models = {}
    for y in TEST_YEARS:
        cut = pd.Timestamp(f"{y}-01-01")
        tr = u[(u.date >= "2019-01-01") & (u.date < cut - pd.Timedelta(days=15)) & u.net5.notna()]
        te = u[(u.date >= cut) & (u.date < pd.Timestamp(f"{y + 1}-01-01"))]
        if len(te) == 0:
            continue
        m = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=300, min_samples_leaf=400,
                                          l2_regularization=1.0, random_state=0)
        m.fit(tr[feats].to_numpy("float32"), tr.net5.clip(-0.6, 0.6).to_numpy())
        pred[te.index] = m.predict(te[feats].to_numpy("float32"))
        models[y] = (m, te.index)
    return pred, models


def top1(u, col, ascending, cond=None):
    x = u if cond is None else u[cond]
    x = x[x[col].notna()]
    r = x.groupby("t")[col].rank(ascending=ascending, method="first")
    return x[r == 1].sort_values("t")


def no_repeat(q, hold):
    last, keep = {}, []
    for r in q.itertuples():
        keep.append(not (r.symbol in last and r.t - last[r.symbol] < hold))
        if keep[-1]:
            last[r.symbol] = r.t
    return q[np.array(keep, bool)]


def trade_stats(q, hold, lab, floor):
    rows = []
    x = no_repeat(q, hold)
    x = x[x[f"net{hold}"].notna()]
    for per, m in (("2022-Nov 2025", x.date <= di.TEST_END), ("Dec 2025 on", x.date > di.TEST_END)):
        v = x[f"net{hold}"][m]
        if len(v) == 0:
            continue
        yrs = v.groupby(x.date[m].dt.year).mean()
        rows.append(dict(floor=floor, variant=lab, hold=hold, period=per, n=len(v), net=v.mean(), median=v.median(),
                         win=(v > 0).mean(), wo_best1pct=v.sort_values().iloc[:max(1, int(len(v) * .99))].mean(),
                         under5=(x.raw_close[m] < 5).mean(), squeezed30=(x[f"max_up{hold}"][m] >= 0.30).mean(),
                         years=" ".join(f"{yy}:{a:+.1%}" for yy, a in yrs.items())))
    return rows


def news_flags(u):
    files = sorted(NEWS_DIR.glob("news_*.csv.gz"))
    news = pd.concat([pd.read_csv(f, usecols=["created_at", "symbols", "headline"]) for f in files])
    news["symbol"] = news.symbols.astype(str).str.split(",")
    news = news.explode("symbol")
    news["ts"] = pd.to_datetime(news.created_at, utc=True).dt.tz_convert("America/New_York")
    from crash_short_news import HEAD_TYPES
    news["type"] = "other"
    for lab, pat in reversed(HEAD_TYPES):
        news.loc[news.headline.str.contains(pat, case=False, regex=True, na=False), "type"] = lab
    return news[["symbol", "ts", "type", "headline"]]


def main():
    from crash_short_base import realign
    base = realign(pd.read_parquet(OUT / "crash_base.parquet"))
    names = [c for c in base.columns[4:4 + 64]]
    feats = names + EXTRA
    pd.set_option("display.width", 260, "display.max_colwidth", 80)
    tl_rows, acc_rows, weeks, factor_rows, imp_rows, news_rows = [], [], [], [], [], []
    for floor in FLOORS:
        u = prepare(base, floor)
        u["pred"], models = walk_forward(u, feats)
        test = u[u.date >= "2022-01-01"]
        # daily IC of each ranking with the 5-day net result, test years
        for col, sign in (("pred", 1), ("p_down15_wf", 1), ("sc_wf", -1), ("sc", -1)):
            y = test[(test.date <= di.TEST_END) & test.net5.notna() & test[col].notna()]
            ic = y.groupby("date").apply(lambda g: (sign * g[col]).corr(g.net5, method="spearman"), include_groups=False)
            factor_rows.append(dict(floor=floor, kind="daily IC (2022-Nov 2025)", factor=col, value=ic.mean(),
                                    t=ic.mean() / ic.std() * np.sqrt(ic.notna().sum())))
        variants = {
            "picker top 1": top1(test, "pred", False),
            "picker top 1 if expected > +2%": top1(test, "pred", False, test.pred > 0.02),
            "picker top 1 if expected > +4%": top1(test, "pred", False, test.pred > 0.04),
            "crash odds (walk-forward) top 1": top1(test, "p_down15_wf", False),
            "crash odds (walk-forward) top 1 if 3%+": top1(test, "p_down15_wf", False, test.p_down15_wf >= 0.03),
            "frozen score top 1 (single 2017-21 fit)": top1(test, "sc", True),
        }
        Bk = None
        for lab, q in variants.items():
            for hold in (5, 10):
                tl_rows += trade_stats(q, hold, lab, floor)
                if Bk is None:
                    p = __import__("autolab.data", fromlist=["load_shared"]).load_shared(30)
                    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"),
                              RC=p["rclose"].to_numpy("float64"), dates=p["close"].index)
                tr, cv, st = run_acct(Bk, q, hold, SUB5_BORROW)
                pre, post = cv[cv.index < SPLIT], cv[cv.index >= SPLIT]
                ed = pd.to_datetime(tr.entry_date)
                tp = tr[ed < SPLIT]
                yr = pre.resample("YE").last()
                acc_rows.append(dict(floor=floor, variant=lab, hold=hold, pnl_2023_nov2025=pre.iloc[-1] - GBP,
                                     by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in
                                                      zip(yr.index, yr.values, np.r_[GBP, yr.values[:-1]])),
                                     worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(), trades=len(tp),
                                     avg_trade=tp.pnl_pct.mean(), win=(tp.pnl_gbp > 0).mean(),
                                     under5=tp.band.isin(["$2-5", "$1-2", "$0.50-1"]).mean() if len(tp) else np.nan,
                                     pnl_dec2025_on=post.iloc[-1] - pre.iloc[-1], end_value=cv.iloc[-1],
                                     worst_fall_all=(cv / cv.cummax() - 1).min(), peak_margin=st["peak_margin"]))
                if hold == 5:
                    exd = pd.to_datetime(tr.exit_date, errors="coerce")
                    wk = tr[((ed >= WEEK[0]) & (ed <= WEEK[1])) | ((exd >= WEEK[0]) & (exd <= WEEK[1]))]
                    weeks.append(wk.assign(floor=floor, variant=lab))
        print(f"floor ${floor}: done", flush=True)

        if floor == 2.0:
            # factor patterns inside the realistic pool: the day's top 10 by walk-forward crash odds, test years
            pool = test[(test.date <= di.TEST_END) & test.net5.notna()].copy()
            pool["ro"] = pool.groupby("t").p_down15_wf.rank(ascending=False, method="first")
            pool = pool[pool.ro <= 10]
            for f in ["p_down15_wf", "p_up15_wf", "log_mcap", "raw_close", "log_dv20", "turnover20", "turnover1", "rvol1",
                      "vol_5_20", "shares_chg365", "shares_chg90", "ret1", "ret5", "ret20", "ret60", "dist_52w_low",
                      "dist_52w_high", "sma50_gap", "since_spike", "spike_size", "ret_since_spike", "rsi14", "upper_wick",
                      "clv", "days_listed", "froth5", "spy_ret20", "k8_dilution_20d", "k8_agreement_20d", "revsplit_60d",
                      "insider_sell_90d", "cost5", "gap_next"]:
                x = pool[[f, "net5", "max_up5"]].dropna()
                if x[f].nunique() <= 3:
                    for v, g in x.groupby(f):
                        factor_rows.append(dict(floor=floor, kind="pool factor (top 10 by crash odds)", factor=f,
                                                bucket=f"= {v:g}", n=len(g), value=g.net5.mean(), median=g.net5.median(),
                                                squeezed30=(g.max_up5 >= 0.3).mean()))
                    continue
                x["q"] = pd.qcut(x[f].rank(method="first"), 5, labels=False)
                for k, g in x.groupby("q"):
                    factor_rows.append(dict(floor=floor, kind="pool factor (top 10 by crash odds)", factor=f,
                                            bucket=f"Q{k + 1} ({g[f].min():.3g} to {g[f].max():.3g})", n=len(g),
                                            value=g.net5.mean(), median=g.net5.median(),
                                            squeezed30=(g.max_up5 >= 0.3).mean()))
            # permutation importance of the picker, per test year, on the day's top 30 by prediction
            from sklearn.inspection import permutation_importance
            for y, (m, idx) in models.items():
                te = u.loc[idx]
                te = te[te.net5.notna() & (te.date <= di.TEST_END)]
                if len(te) < 1000:
                    continue
                te = te.sample(min(len(te), 15000), random_state=0)
                r = permutation_importance(m, te[feats].to_numpy("float32"), te.net5.clip(-0.6, 0.6).to_numpy(),
                                           n_repeats=3, random_state=0, scoring="r2")
                for f, v in zip(feats, r.importances_mean):
                    imp_rows.append(dict(year=y, factor=f, importance=v))
            # news overlay, Apr 29 - Nov 2026: the picker's top 5 a day
            news = news_flags(u)
            cand = u[(u.date >= "2026-04-29") & u.net5.notna()].copy()
            cand["rp"] = cand.groupby("t").pred.rank(ascending=False, method="first")
            cand = cand[cand.rp <= 5]
            dates = pd.DatetimeIndex(sorted(u.date.unique()))
            prev3 = {dd: dates[max(0, i - 3)] for i, dd in enumerate(dates)}
            nxt = {dd: dates[min(len(dates) - 1, i + 1)] for i, dd in enumerate(dates)}
            ns = news.set_index("symbol").sort_values("ts")
            flags = []
            for r in cand.itertuples():
                lo = pd.Timestamp(prev3[r.date]).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
                hi = pd.Timestamp(nxt[r.date]).tz_localize("America/New_York") + pd.Timedelta(hours=9, minutes=30)
                if r.symbol in ns.index:
                    g = ns.loc[[r.symbol]]
                    g = g[(g.ts >= lo) & (g.ts < hi)]
                else:
                    g = ns.iloc[:0]
                flags.append(dict(any=len(g) > 0, count=len(g), types=";".join(sorted(set(g.type))) if len(g) else ""))
            cand = pd.concat([cand.reset_index(drop=True), pd.DataFrame(flags)], axis=1)
            for lab, m in [("no headline in last 3 days", ~cand["any"]), ("any headline", cand["any"]),
                           ("1-2 headlines", cand["count"].between(1, 2)), ("3+ headlines", cand["count"] >= 3)]:
                g = cand[m]
                news_rows.append(dict(group=lab, n=len(g), net5=g.net5.mean(), median=g.net5.median(),
                                      squeezed30=(g.max_up5 >= 0.3).mean(), rank1_only_net5=g[g.rp == 1].net5.mean(),
                                      rank1_n=int((g.rp == 1).sum())))
            for lab in [h for h, _ in __import__("crash_short_news").HEAD_TYPES] + ["other"]:
                g = cand[cand.types.str.contains(re.escape(lab))]
                if len(g):
                    news_rows.append(dict(group=f"type: {lab}", n=len(g), net5=g.net5.mean(), median=g.net5.median(),
                                          squeezed30=(g.max_up5 >= 0.3).mean(), rank1_only_net5=g[g.rp == 1].net5.mean(),
                                          rank1_n=int((g.rp == 1).sum())))

    tl = pd.DataFrame(tl_rows)
    print("\n== Trade level (rank 1, no repeats; costs incl. borrow 3%/10%/50%)\n", tl.round(4).to_string(index=False))
    acc = pd.DataFrame(acc_rows)
    print("\n== GBP 2k account\n", acc.round(3).to_string(index=False))
    fac = pd.DataFrame(factor_rows)
    print("\n== Factors\n", fac.round(4).to_string(index=False))
    imp = pd.DataFrame(imp_rows)
    if len(imp):
        top = imp.groupby("factor").importance.agg(["mean", "min"]).sort_values("mean", ascending=False)
        print("\n== Picker permutation importance ($2+ floor; mean over test years, and worst year)\n", top.head(25).round(5).to_string())
        top.to_csv(OUT / "picker_importance.csv")
    nw = pd.DataFrame(news_rows)
    print("\n== News overlay (picker's top 5 a day, 29 Apr - Nov 2026, $2+ floor)\n", nw.round(4).to_string(index=False))
    wk = pd.concat(weeks)
    for (fl, lab), g in wk.groupby(["floor", "variant"], sort=False):
        print(f"\n-- last week, ${fl}+, {lab}, 5-day: £{g.pnl_gbp.sum():+.2f}")
        print(g[["entry_date", "exit_date", "symbol", "band", "shares", "entry_price", "exit_price", "pnl_gbp", "status"]].to_string(index=False))
    tl.to_csv(OUT / "picker_trade_level.csv", index=False)
    acc.to_csv(OUT / "picker_account.csv", index=False)
    fac.to_csv(OUT / "picker_factors.csv", index=False)
    nw.to_csv(OUT / "picker_news.csv", index=False)
    wk.to_csv(OUT / "picker_last_week.csv", index=False)


if __name__ == "__main__":
    main()
