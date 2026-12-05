"""What did the chart look like the day BEFORE a no-catalyst breakout, and can it be traded?

James (5 Dec 2026): for movers with no catalyst, find the technical patterns that come before breakouts.
The research loop already tested buying ON the breakout day (coil, accumulation, first 52-week high, new
listing base: all FAIL), so this looks one day earlier.

Target: day t is a no-catalyst breakout = +15% close-to-close on 2x+ relative volume with no SEC 8-K in the
two-session look-back (events_news.parquet; Alpaca news only from Apr 2026). Features are known at the
close of t-1. Steps:
  1. lift table: for each setup feature, P(breakout tomorrow | bin) / P(breakout tomorrow), all stock-days
  2. a shallow boosted-tree score trained on 2017-2021, judged on 2022 to Nov 2025 (AUC, top-bucket hit rate)
  3. economics: buy the top-scored names each day, counting all the ones that do not break out.
     Entry at the close of t-1 (optimistic: market-on-close) or the open of t; exit at close of t, t+2, t+4.
     IBKR Tiered on the raw price ($500) + spread per side by tier.
Universe: $1+ raw price, $1m+/day median dollar volume, funds and TJX excluded.
Usage: python -I research/movers/setups.py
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
DESIGN_END, TEST_END = pd.Timestamp("2021-12-31"), pd.Timestamp("2025-11-28")
SLIP = {"main": 0.0005, "small": 0.0015, "micro": 0.006}


def roll(df, w, f, mp=None):
    r = df.rolling(w, min_periods=mp or max(2, int(w * 0.8)))
    return getattr(r, f)()


def features(p):
    c, o, h, l, v, rc = (p[k] for k in ("close", "open", "high", "low", "volume", "rclose"))
    prev = c.shift(1)
    ret = c / prev - 1
    rng = (h - l) / c
    F = {}
    F["ret1"] = ret
    F["ret5"] = c / c.shift(5) - 1
    F["ret20"] = c / c.shift(20) - 1
    F["ret60"] = c / c.shift(60) - 1
    F["range_ratio_5_60"] = roll(rng, 5, "mean") / roll(rng, 60, "mean")          # volatility compression
    F["nr7"] = (rng <= roll(rng, 7, "min")).astype("float32")                        # narrowest range of 7 days
    F["inside_day"] = ((h <= h.shift(1)) & (l >= l.shift(1))).astype("float32")
    sd20 = roll(ret, 20, "std")
    F["bbw_pct_1y"] = (sd20 / roll(sd20, 250, "max", 150))                            # band width vs its 1-year max
    F["base20"] = (roll(h, 20, "max") - roll(l, 20, "min")) / c                       # tightness of the last 20 days
    F["dist_20d_high"] = c / roll(h, 20, "max") - 1
    F["dist_52w_high"] = c / roll(h, 250, "max", 120) - 1
    F["dist_52w_low"] = c / roll(l, 250, "min", 120) - 1
    F["vol_dry_5_60"] = roll(v, 5, "mean") / roll(v, 60, "mean")                      # volume dry-up (<1) or build-up (>1)
    F["rvol1"] = v / roll(v.shift(1), 20, "median")
    up = v.where(ret > 0, 0.0); dn = v.where(ret < 0, 0.0)
    F["updown_vol_20"] = roll(up, 20, "sum") / (roll(dn, 20, "sum") + 1)              # accumulation
    F["sma50_gap"] = c / roll(c, 50, "mean") - 1
    F["sma200_gap"] = c / roll(c, 200, "mean", 150) - 1
    F["sma50_slope"] = roll(c, 50, "mean") / roll(c, 50, "mean").shift(10) - 1
    d = c.diff(); g = d.clip(lower=0); ls = (-d).clip(lower=0)
    F["rsi14"] = 100 - 100 / (1 + g.ewm(alpha=1 / 14, min_periods=14).mean() / (ls.ewm(alpha=1 / 14, min_periods=14).mean() + 1e-12))
    F["higher_lows_5"] = (l.diff() > 0).astype("float32").rolling(5).sum()
    F["clv"] = (c - l) / (h - l).replace(0, np.nan)
    F["upper_wick"] = (h - np.maximum(c, o)) / (h - l).replace(0, np.nan)
    big = (ret >= 0.15).astype("float32")
    F["movers_60d"] = big.rolling(60, min_periods=1).sum()                            # repeat mover / stock in play
    F["big_range_days_20"] = (rng >= 0.10).astype("float32").rolling(20, min_periods=1).sum()
    F["log_price"] = np.log(rc)
    F["log_dollar_vol"] = np.log(roll(c * v, 20, "median") + 1)
    F["days_listed"] = c.notna().cumsum()
    return {k: x.astype("float32") for k, x in F.items()}


def main():
    p = ad.load_shared(30)
    dates, cols = p["close"].index, np.array(p["close"].columns)
    T, N = p["close"].shape
    F = features(p)
    names = list(F)
    C, O, RC = (p[k].to_numpy("float64") for k in ("close", "open", "rclose"))
    dv = (p["close"] * p["volume"]).shift(1).rolling(20, min_periods=10).median().to_numpy()
    # target: tomorrow is a breakout (row t-1 carries the label of day t)
    ev = pd.read_parquet(OUT / "events_news.parquet")
    ev["nocat"] = (ev.k8_same == 0) & (ev.k8_lag == 0) & (ev.news_same == 0) & (ev.news_lag == 0)
    Yn = np.zeros((T, N), dtype=bool); Yc = np.zeros((T, N), dtype=bool)
    ci = {s: j for j, s in enumerate(cols)}
    for r in ev.itertuples():
        j = ci.get(r.sym)
        t = dates.searchsorted(r.date)
        if j is None or t < 1 or t >= T or dates[t] != r.date:
            continue
        (Yn if r.nocat else Yc)[t - 1, j] = True
    bad = np.isin(cols, list(ad.funds()) + ["TJX"])
    uni = (RC >= 1.0) & (dv >= 1e6) & ~bad[None, :] & np.isfinite(C)
    uni[:260] = False
    uni[dates > TEST_END] = False
    uni[-6:] = False
    tier = np.where((RC >= 5) & (dv >= 20e6), 2, np.where((RC >= 5) & (dv >= 3e6), 1, 0))
    ti, ni = np.nonzero(uni)
    print("stock-days", len(ti), "no-catalyst breakouts next day", Yn[ti, ni].sum(), "with catalyst", Yc[ti, ni].sum(), flush=True)
    X = np.column_stack([F[k].to_numpy()[ti, ni] for k in names]).astype("float32")
    yn, yc = Yn[ti, ni], Yc[ti, ni]
    d = dates[ti]
    design = d <= DESIGN_END
    tr_ = tier[ti, ni]

    # 1. lift table on design years (deciles), checked on test years
    rows = []
    for k, name in enumerate(names):
        x = X[:, k]
        ok = np.isfinite(x)
        try:
            edges = np.unique(np.nanquantile(x[ok & design], np.linspace(0, 1, 11)))
        except ValueError:
            continue
        if len(edges) < 3:
            edges = np.unique(x[ok & design])[:12]
            b = np.searchsorted(edges, x)
        else:
            b = np.clip(np.searchsorted(edges, x, side="right") - 1, 0, len(edges) - 2)
        for per, m in (("design", design), ("test", ~design)):
            mm = ok & m
            base_n, base_c = yn[mm].mean(), yc[mm].mean()
            for q in np.unique(b[mm]):
                s = mm & (b == q)
                rows.append(dict(feature=name, bin=int(q), lo=float(edges[min(q, len(edges) - 1)]),
                                 period=per, n=int(s.sum()), p_nocat=yn[s].mean(), lift_nocat=yn[s].mean() / base_n,
                                 lift_cat=yc[s].mean() / base_c))
    lift = pd.DataFrame(rows)
    lift.to_csv(OUT / "setups_lift.csv", index=False)
    # strongest single bins (both periods agree)
    pv = lift.pivot_table(index=["feature", "bin", "lo"], columns="period", values=["lift_nocat", "lift_cat", "n"])
    pv.columns = [f"{a}_{b}" for a, b in pv.columns]
    pv = pv.reset_index()
    pv["min_lift"] = pv[["lift_nocat_design", "lift_nocat_test"]].min(axis=1)
    top = pv.sort_values("min_lift", ascending=False).head(25)
    pd.set_option("display.width", 250, "display.max_rows", 200)
    print("\n== Setups that raise the odds of a no-catalyst breakout tomorrow (lift = x times the base rate)")
    print(f"base rate: design {yn[design].mean():.4%}, test {yn[~design].mean():.4%} of stock-days")
    print(top.round(3).to_string(index=False))

    # 2. score: boosted trees on design, judged on test
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    rng_ = np.random.default_rng(0)
    neg = np.flatnonzero(design & ~yn)
    keep = np.concatenate([np.flatnonzero(design & yn), rng_.choice(neg, size=min(len(neg), 1_500_000), replace=False)])
    w = np.where(yn[keep], 1.0, len(neg) / min(len(neg), 1_500_000))
    clf = HistGradientBoostingClassifier(max_depth=4, learning_rate=0.05, max_iter=300, min_samples_leaf=500,
                                         l2_regularization=1.0, random_state=0)
    clf.fit(X[keep], yn[keep], sample_weight=w)
    test = np.flatnonzero(~design)
    s_test = clf.predict_proba(X[test])[:, 1]
    print(f"\n== Score AUC on test years: no-catalyst {roc_auc_score(yn[test], s_test):.3f}, "
          f"with-catalyst {roc_auc_score(yc[test], s_test):.3f}")
    from sklearn.inspection import permutation_importance
    sub = rng_.choice(test, size=min(len(test), 300_000), replace=False)
    pi = permutation_importance(clf, X[sub], yn[sub], scoring="roc_auc", n_repeats=3, random_state=0)
    imp = pd.Series(pi.importances_mean, index=names).sort_values(ascending=False)
    print("feature importance (AUC drop):"); print(imp.head(12).round(4).to_string())

    # 3. economics: each test day buy the top-K scored names (all of them, breakout or not)
    score = np.full(len(ti), np.nan, dtype="float32")
    score[test] = s_test
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "score": score, "y": yn, "tier": tr_})
    df = df[np.isfinite(df.score)]
    # decile hit rates
    df["dec"] = df.groupby("date").score.rank(pct=True)
    print("\nhit rate of a no-catalyst breakout tomorrow by daily score bucket (test):")
    print(df.groupby(pd.cut(df.dec, [0, .5, .9, .99, .999, 1.0])).y.agg(["mean", "count"]).to_string())
    res = []
    for K in (1, 3, 10):
        pick = df[df.groupby("date").score.rank(ascending=False, method="first") <= K]
        for tiers, lab in (((0, 1, 2), "all"), ((1, 2), "main+small")):
            pk = pick[pick.tier.isin(tiers)]
            t0, n0 = pk.t.values, pk.n.values
            slip = np.select([pk.tier == 2, pk.tier == 1], [SLIP["main"], SLIP["small"]], SLIP["micro"])
            fee = en.fees_pct(RC[t0, n0]) + 2 * slip
            for entry in ("close_t-1", "open_t"):
                ep = C[t0, n0] if entry == "close_t-1" else O[t0 + 1, n0]
                for hold in (1, 3, 5):
                    xp = C[np.minimum(t0 + hold, T - 1), n0]
                    g = xp / ep - 1
                    ok = np.isfinite(g)
                    net = g[ok] - fee[ok]
                    yrs = pd.Series(net, index=pk.date.values[ok]).groupby(lambda x: x.year).mean()
                    res.append(dict(K=K, tiers=lab, entry=entry, hold=hold, n=int(ok.sum()), hit=pk.y.values[ok].mean(),
                                    gross=np.mean(g[ok]), net=np.mean(net), median=np.median(net),
                                    years_pos=f"{(yrs > 0).sum()}/{len(yrs)}"))
    res = pd.DataFrame(res)
    res.to_csv(OUT / "setups_econ.csv", index=False)
    print("\n== Buying the top-K setups each test day (2022 to Nov 2025), counting every pick")
    print(res.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
