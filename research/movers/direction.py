"""Among "in play" stocks, what tilts the next big move UP rather than DOWN?

Follow-up to setups.py (James, 5 Dec 2026): the "something big may happen here" flag predicts big moves
but not their direction. This script takes only in-play stock-days (50%+ below the 52-week high, 2+ days
with a 10%+ range in the last 20, a +15% day in the last 60; $1+, $1m+/day) and asks which clues known at
that close separate tomorrow's +15% breakouts from tomorrow's -15% crashes.

Clue groups (all known at the close of t-1):
  chart     - the 28 setups.py features
  market    - SPY 1/5/20-day return, SPY above its 200-day, SPY 20-day volatility, IWM 5-day return,
              market froth (how many stocks rose 15%+ that day and over the last 5 days)
  spike     - the stock's last +15% day: sessions since, return since, did its next day follow through
  filings   - SEC 8-Ks in the last 1/5/20 sessions by item (3.02 unregistered share sale = dilution,
              1.01 material agreement, 2.02 results, 7.01/8.01 news, 5.07 shareholder vote, 3.01 listing notice)
  insiders  - open-market insider buys / sells in the last 30 and 90 days ($)
  structure - reverse split in the last 60 sessions, days listed, day of week
Design 2017-21 / test 2022 to Nov 2025. Two boosted-tree classifiers (P up 15%, P down 15%); score = their
log ratio. Economics: buy the top in-play names by score, counting every pick, IBKR Tiered + spread.
Usage: python -I research/movers/direction.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import data as ad  # noqa: E402
from autolab import engine as en  # noqa: E402
import setups as se  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
DESIGN_END, TEST_END = pd.Timestamp("2021-12-31"), pd.Timestamp("2025-11-28")
SLIP = {2: 0.0005, 1: 0.0015, 0: 0.006}
ITEMS = {"3.02": "dilution", "1.01": "agreement", "2.02": "results", "7.01": "news", "8.01": "news",
         "5.07": "vote", "3.01": "listing_notice", "5.02": "exec_change", "2.03": "debt"}


def date_index_matrix(dates, cols, df, sym_col, date_col, value_col=None, how="count"):
    """Daily (T x N) matrix of counts or sums of dated rows, aligned to the trading calendar (next session
    for non-trading days)."""
    M = np.zeros((len(dates), len(cols)), dtype="float32")
    ci = {s: j for j, s in enumerate(cols)}
    j = df[sym_col].map(ci)
    t = dates.searchsorted(pd.to_datetime(df[date_col]).values)
    ok = j.notna().values & (t < len(dates))
    jj, tt = j.values[ok].astype(int), t[ok]
    vals = np.ones(ok.sum(), dtype="float32") if value_col is None else df[value_col].values[ok].astype("float32")
    np.add.at(M, (tt, jj), vals)
    return M


def trailing(M, w):
    c = np.cumsum(np.nan_to_num(M), axis=0)
    out = c.copy()
    out[w:] = c[w:] - c[:-w]
    return out


def build(live=False, min_price=1.0):
    """live=True keeps the most recent days (to score today's names); results after TEST_END stay unread.
    min_price: raw-close floor of the scored universe (the frozen model was trained on $1+ rows)."""
    p = ad.load_shared(30)
    dates, cols = p["close"].index, np.array(p["close"].columns)
    T, N = p["close"].shape
    F = se.features(p)
    C, O, RC = (p[k].to_numpy("float64") for k in ("close", "open", "rclose"))
    dv = (p["close"] * p["volume"]).shift(1).rolling(20, min_periods=10).median().to_numpy()
    ret = np.vstack([np.full((1, N), np.nan), C[1:] / C[:-1] - 1])
    bad = np.isin(cols, list(ad.funds()) + ["TJX"])
    uni = (RC >= min_price) & (dv >= 1e6) & ~bad[None, :] & np.isfinite(C)
    uni[:260] = False
    if not live:
        uni[dates > TEST_END] = False; uni[-6:] = False
    inplay = (F["dist_52w_high"].to_numpy() <= -0.48) & (F["big_range_days_20"].to_numpy() >= 2) & (F["movers_60d"].to_numpy() >= 1)
    rows = uni & inplay
    ti, ni = np.nonzero(rows)
    print("in-play stock-days", len(ti), flush=True)

    X = {k: F[k].to_numpy()[ti, ni] for k in F}
    # market
    j_spy, j_iwm = list(cols).index("SPY"), list(cols).index("IWM")
    spy = pd.Series(C[:, j_spy], index=dates); iwm = pd.Series(C[:, j_iwm], index=dates)
    mk = pd.DataFrame({"spy_ret1": spy.pct_change(), "spy_ret5": spy.pct_change(5), "spy_ret20": spy.pct_change(20),
                       "spy_above200": (spy > spy.rolling(200).mean()).astype(float),
                       "spy_vol20": spy.pct_change().rolling(20).std(), "iwm_ret5": iwm.pct_change(5)})
    big = np.where(uni | (dv >= 1e6), ret >= 0.15, False)
    mk["froth1"] = big.sum(1); mk["froth5"] = pd.Series(big.sum(1), index=dates).rolling(5).mean()
    for k in mk:
        X[k] = mk[k].to_numpy()[ti]
    # last spike behaviour
    spike = ret >= 0.15
    last = np.full((T, N), -1, dtype=np.int32)
    cur = np.full(N, -1, dtype=np.int32)
    for t in range(T):
        cur = np.where(spike[t], t, cur)
        last[t] = cur
    L = last[ti, ni]
    X["since_spike"] = np.where(L >= 0, ti - L, np.nan)
    X["ret_since_spike"] = np.where(L >= 0, C[ti, ni] / C[np.maximum(L, 0), ni] - 1, np.nan)
    nxt_ok = (L >= 0) & (L + 1 <= ti)
    X["spike_follow"] = np.where(nxt_ok, C[np.minimum(L + 1, T - 1), ni] / C[np.maximum(L, 0), ni] - 1, np.nan)
    X["spike_size"] = np.where(L >= 0, ret[np.maximum(L, 0), ni], np.nan)
    # filings by item (accepted New York time; after 16:00 counts for the next session)
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    ts = pd.to_datetime(k8.accepted)
    k8["day"] = ts.dt.normalize() + pd.to_timedelta((ts.dt.hour >= 16).astype(int), unit="D")
    all8 = date_index_matrix(dates, cols, k8, "ticker", "day")
    for w in (1, 5, 20):
        X[f"k8_{w}d"] = trailing(all8, w)[ti, ni]
    ex = k8.assign(item=k8["items"].fillna("").str.split(",")).explode("item")
    ex["grp"] = ex.item.str.strip().map(ITEMS)
    for g in sorted(set(ITEMS.values())):
        M = date_index_matrix(dates, cols, ex[ex.grp == g].drop_duplicates(["ticker", "day"]), "ticker", "day")
        X[f"k8_{g}_20d"] = trailing(M, 20)[ti, ni]
        X[f"k8_{g}_5d"] = trailing(M, 5)[ti, ni]
    # insiders
    ins = pd.read_csv(OUT / "sec" / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "value_usd"])
    ins["ticker"] = ins.ticker.astype(str).str.strip('"')
    for side in ("buy", "sell"):
        M = date_index_matrix(dates, cols, ins[ins.side == side], "ticker", "filing_date", "value_usd")
        for w in (30, 90):
            X[f"insider_{side}_{w}d"] = np.log1p(trailing(M, w)[ti, ni])
    # structure
    ratio = RC / C
    rj = np.vstack([np.full((1, N), np.nan), ratio[1:] / ratio[:-1]])
    rs = pd.DataFrame(rj > 1.8).rolling(60, min_periods=1).max().to_numpy() > 0
    X["revsplit_60d"] = rs[ti, ni].astype("float32")
    X["dow"] = dates.dayofweek.values[ti].astype("float32")

    names = list(X)
    XM = np.column_stack([np.asarray(X[k], dtype="float32") for k in names])
    nxt1 = ret[np.minimum(ti + 1, T - 1), ni]
    nxt3 = C[np.minimum(ti + 3, T - 1), ni] / C[ti, ni] - 1
    up, dn = nxt1 >= 0.15, nxt1 <= -0.15
    d = dates[ti]
    design = d <= DESIGN_END
    test = ~design
    return dict(F=F, p=p, dates=dates, cols=cols, T=T, N=N, C=C, O=O, RC=RC, dv=dv, ret=ret, ti=ti, ni=ni, XM=XM, names=names,
                nxt1=nxt1, nxt3=nxt3, up=up, dn=dn, d=d, design=design, test=test)


def main():
    B = build()
    T, C, O, RC, dv, ti, ni, XM, names = (B[k] for k in ("T", "C", "O", "RC", "dv", "ti", "ni", "XM", "names"))
    nxt1, nxt3, up, dn, d, design, test = (B[k] for k in ("nxt1", "nxt3", "up", "dn", "d", "design", "test"))
    print(f"P(up15) design {up[design].mean():.2%} test {up[test].mean():.2%} | P(down15) design {dn[design].mean():.2%} test {dn[test].mean():.2%}")

    # single-clue tilt: up/down ratio by decile, design vs test
    rows_ = []
    for k, name in enumerate(names):
        x = XM[:, k]; ok = np.isfinite(x)
        e = np.unique(np.nanquantile(x[ok & design], np.linspace(0, 1, 6)))
        if len(e) < 3:
            e = np.unique(x[ok & design])[:6]
            b = np.searchsorted(e, x)
        else:
            b = np.clip(np.searchsorted(e, x, side="right") - 1, 0, len(e) - 2)
        for per, m in (("design", design), ("test", test)):
            for q in np.unique(b[ok & m]):
                s = ok & m & (b == q)
                rows_.append(dict(clue=name, bin=int(q), lo=float(e[min(q, len(e) - 1)]), period=per, n=int(s.sum()),
                                  p_up=up[s].mean(), p_dn=dn[s].mean(), next1=np.nanmean(nxt1[s]), next3=np.nanmean(nxt3[s])))
    tilt = pd.DataFrame(rows_)
    tilt["up_dn_ratio"] = tilt.p_up / tilt.p_dn.replace(0, np.nan)
    tilt.to_csv(OUT / "direction_tilt.csv", index=False)
    pv = tilt.pivot_table(index=["clue", "bin", "lo"], columns="period", values=["up_dn_ratio", "next3", "n"]).reset_index()
    pv.columns = ["_".join([str(x) for x in c if x != ""]) for c in pv.columns]
    base_ratio = up[design].mean() / dn[design].mean()
    pv["agree_up"] = pv[["up_dn_ratio_design", "up_dn_ratio_test"]].min(axis=1)
    pv["agree_next3"] = np.where(np.sign(pv.next3_design) == np.sign(pv.next3_test),
                                 np.sign(pv.next3_design) * pv[["next3_design", "next3_test"]].abs().min(axis=1), 0)
    pd.set_option("display.width", 260, "display.max_rows", 200)
    print(f"\nbase up/down ratio (design) {base_ratio:.2f}")
    print("== Clues that tilt toward UP (both periods)")
    print(pv.sort_values("agree_up", ascending=False).head(15).round(4).to_string(index=False))
    print("== Clues with the best 3-day drift (same sign both periods)")
    print(pv.sort_values("agree_next3", ascending=False).head(12).round(4).to_string(index=False))
    print("== ... and the worst")
    print(pv.sort_values("agree_next3").head(12).round(4).to_string(index=False))

    # models
    from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
    from sklearn.metrics import roc_auc_score
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    fin = design & np.isfinite(nxt3)
    rg = HistGradientBoostingRegressor(loss="absolute_error", **kw).fit(XM[fin], np.clip(nxt3[fin], -0.5, 0.5))
    pu, pdn = cu.predict_proba(XM[test])[:, 1], cd.predict_proba(XM[test])[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    r3 = rg.predict(XM[test])
    bigm = up[test] | dn[test]
    print(f"\nTest AUC up-vs-down among big moves: ratio score {roc_auc_score(up[test][bigm], sc[bigm]):.3f}, "
          f"3-day regressor {roc_auc_score(up[test][bigm], r3[bigm]):.3f}")
    from sklearn.inspection import permutation_importance
    pi = permutation_importance(cu, XM[test], up[test], scoring="roc_auc", n_repeats=3, random_state=0)
    print("P(up) importance:", pd.Series(pi.importances_mean, index=names).sort_values(ascending=False).head(10).round(4).to_dict())

    df = pd.DataFrame({"t": ti[test], "n": ni[test], "date": d[test], "sc": sc, "r3": r3, "up": up[test], "dn": dn[test],
                       "nxt1": nxt1[test], "nxt3": nxt3[test]})
    df["tier"] = np.where((RC[df.t, df.n] >= 5) & (dv[df.t, df.n] >= 20e6), 2, np.where((RC[df.t, df.n] >= 5) & (dv[df.t, df.n] >= 3e6), 1, 0))
    for s in ("sc", "r3"):
        df["q"] = pd.qcut(df[s], 10, labels=False, duplicates="drop")
        print(f"\nTest deciles by {s}:")
        print(df.groupby("q")[["up", "dn", "nxt1", "nxt3"]].mean().round(4).to_string())
    res = []
    for s in ("sc", "r3"):
        for K in (1, 3, 5):
            pk = df[df.groupby("date")[s].rank(ascending=False, method="first") <= K]
            for tiers, lab in (((0, 1, 2), "all"), ((1, 2), "$5+ $3m+")):
                q = pk[pk.tier.isin(tiers)]
                t0, n0 = q.t.values, q.n.values
                fee = en.fees_pct(RC[t0, n0]) + 2 * np.vectorize(SLIP.get)(q.tier.values)
                for entry in ("close", "open"):
                    ep = C[t0, n0] if entry == "close" else O[np.minimum(t0 + 1, T - 1), n0]
                    for hold in (1, 3, 5):
                        g = C[np.minimum(t0 + hold, T - 1), n0] / ep - 1
                        ok = np.isfinite(g)
                        net = g[ok] - fee[ok]
                        yrs = pd.Series(net, index=q.date.values[ok]).groupby(lambda x: x.year).mean()
                        res.append(dict(score=s, K=K, tiers=lab, entry=entry, hold=hold, n=int(ok.sum()),
                                        gross=g[ok].mean(), net=net.mean(), median=np.median(net),
                                        years_pos=f"{(yrs > 0).sum()}/{len(yrs)}"))
    res = pd.DataFrame(res)
    res.to_csv(OUT / "direction_econ.csv", index=False)
    print("\n== Buying the top in-play names by direction score each test day (2022 to Nov 2025)")
    print(res.sort_values("net", ascending=False).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
