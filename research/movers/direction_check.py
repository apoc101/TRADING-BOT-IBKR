"""Honest check of the one promising slice from direction.py.

direction.py's best row (score "sc", top 3 a day, $5+ and $3m+/day, buy next open, hold 5 days) made
+0.79%/trade net over 525 test trades, but it picked the top 3 from ALL in-play names and then kept only
the liquid ones, and it was the best of 72 rows. This script:
  1. ranks within the liquid in-play names only (what a live bot would do),
  2. buys at the NEXT OPEN (the score uses the close, so a close entry would peek),
  3. compares with random liquid in-play names picked on the same days (1,000 draws),
  4. splits by year and against IWM over the same holding window,
  5. reports the design-period (in-sample) number too, for scale,
  6. tests the mirror image (short the lowest-scored names) and profiles both ends.
Usage: python -I research/movers/direction_check.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402

SLIP = di.SLIP
HOLDS = (3, 5, 10)
KS = (1, 3, 5)


def main():
    B = di.build()
    T, C, O, RC, dv, ti, ni, XM = (B[k] for k in ("T", "C", "O", "RC", "dv", "ti", "ni", "XM"))
    up, dn, d, design, test, cols = (B[k] for k in ("up", "dn", "d", "design", "test", "cols"))
    from sklearn.ensemble import HistGradientBoostingClassifier
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    sc = np.log(cu.predict_proba(XM)[:, 1] + 1e-6) - np.log(cd.predict_proba(XM)[:, 1] + 1e-6)

    rc, dvv = RC[ti, ni], dv[ti, ni]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    liq = tier >= 1
    j_iwm = list(cols).index("IWM")
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "sc": sc, "tier": tier, "design": design})[liq].reset_index(drop=True)
    t0, n0 = df.t.values, df.n.values
    ep = O[np.minimum(t0 + 1, T - 1), n0]
    fee = en.fees_pct(RC[t0, n0]) + 2 * np.where(df.tier.values == 2, SLIP[2], SLIP[1])
    for h in HOLDS:
        ex = C[np.minimum(t0 + h, T - 1), n0]
        df[f"g{h}"] = ex / ep - 1
        df[f"net{h}"] = df[f"g{h}"] - fee
        df[f"iwm{h}"] = C[np.minimum(t0 + h, T - 1), j_iwm] / O[np.minimum(t0 + 1, T - 1), j_iwm] - 1
    df["rk"] = df.groupby("date")["sc"].rank(ascending=False, method="first")
    df["nday"] = df.groupby("date")["sc"].transform("size")
    print(f"liquid in-play stock-days: design {int(df.design.sum())}, test {int((~df.design).sum())}; "
          f"median names per test day {df[~df.design].groupby('date').size().median():.0f}")

    rng = np.random.default_rng(0)
    rows = []
    for per, m in (("design (in-sample)", df.design.values), ("test 2022-Nov 2025", ~df.design.values)):
        sub = df[m]
        for K in KS:
            pk = sub[sub.rk <= K]
            for h in HOLDS:
                net = pk[f"net{h}"].dropna()
                exc = (pk[f"g{h}"] - pk[f"iwm{h}"]).dropna()
                yrs = net.groupby(pk.loc[net.index, "date"].dt.year).mean()
                # random: same days, same count per day, drawn from that day's liquid in-play names
                g = sub[["date", f"net{h}"]].dropna()
                code = g.date.factorize()[0]
                v = g[f"net{h}"].values
                kday = pk.loc[net.index].groupby("date").size()
                kmap = np.zeros(code.max() + 1, dtype=int)
                kk = pd.Series(kday).reindex(g.date.drop_duplicates().values).fillna(0).astype(int).values
                kmap[: len(kk)] = kk
                start = np.r_[0, np.flatnonzero(np.diff(code[np.argsort(code, kind="stable")])) + 1]
                draws = np.empty(400)
                for i in range(400):
                    o = np.lexsort((rng.random(len(v)), code))
                    pos = np.arange(len(v)) - start[code[o]]
                    take = pos < kmap[code[o]]
                    draws[i] = v[o][take].mean()
                rows.append(dict(period=per, K=K, hold=h, n=len(net), net=net.mean(), median=net.median(),
                                 win=(net > 0).mean(), vs_iwm=exc.mean(), random_mean=draws.mean(),
                                 beats_random_p=(draws >= net.mean()).mean(),
                                 years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items())))
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 260, "display.max_colwidth", 80)
    print(res.round(4).to_string(index=False))
    res.to_csv(di.OUT / "direction_check.csv", index=False)
    # all liquid in-play names, no score, as the reference line (row-weighted; the random line is day-weighted)
    for per, m in (("design", df.design.values), ("test", ~df.design.values)):
        s = df[m]
        print(per, "all liquid in-play, hold 5:", f"{s['net5'].mean():+.4f} net (day-weighted {s.groupby('date').net5.mean().mean():+.4f}), "
              f"vs IWM {(s['g5'] - s['iwm5']).mean():+.4f}")
        pk = s[s.rk <= 5].net5.dropna()
        print(f"  top-5 hold 5: mean {pk.mean():+.4f}, without the best 1% {pk.sort_values().iloc[:int(len(pk) * .99)].mean():+.4f}, "
              f"winsorised 1% {pk.clip(pk.quantile(.01), pk.quantile(.99)).mean():+.4f}")

    # the mirror image: SHORT the most crash-prone liquid in-play names (lowest score), next open, hold h.
    # cost = Tiered fees + spread + borrow (3%/yr for $20m+/day, 10%/yr for $3m-20m/day)
    print("\n== SHORT the lowest-scored liquid in-play names (needs margin + borrow)")
    srows = []
    for h in HOLDS:
        df[f"s{h}"] = -df[f"g{h}"] - fee - np.where(df.tier.values == 2, 0.03, 0.10) * h / 252
    for per, m in (("design (in-sample)", df.design.values), ("test 2022-Nov 2025", ~df.design.values)):
        s = df[m].copy()
        s["rb"] = s.groupby("date")["sc"].rank(ascending=True, method="first")
        for K in (3, 5, 10):
            for h in HOLDS:
                q = s[s.rb <= K][[f"s{h}", "date", f"iwm{h}"]].dropna()
                x = q[f"s{h}"]
                yrs = x.groupby(q.date.dt.year).mean()
                rnd = []
                for _ in range(200):
                    r = s.assign(u=rng.random(len(s)))
                    rnd.append(r[r.groupby("date")["u"].rank() <= K][f"s{h}"].mean())
                rnd = np.array(rnd)
                srows.append(dict(period=per, K=K, hold=h, n=len(x), net=x.mean(), median=x.median(), win=(x > 0).mean(),
                                  winsor1=x.clip(x.quantile(.01), x.quantile(.99)).mean(), worst=x.min(),
                                  random_short=rnd.mean(), beats_random_p=(rnd >= x.mean()).mean(),
                                  vs_iwm_short=(x + q[f"iwm{h}"]).mean(),
                                  years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items())))
    sres = pd.DataFrame(srows)
    print(sres.round(4).to_string(index=False))
    sres.to_csv(di.OUT / "direction_short_check.csv", index=False)

    # what the two ends look like (test period medians)
    XL = XM[liq]
    tm = ~df.design.values
    rb = df.groupby("date")["sc"].rank(ascending=True, method="first").values
    prof = pd.DataFrame({"clue": B["names"],
                         "all_liquid_inplay": np.nanmedian(XL[tm], axis=0),
                         "crash_prone_bottom3": np.nanmedian(XL[tm & (rb <= 3)], axis=0),
                         "top3": np.nanmedian(XL[tm & (df.rk.values <= 3)], axis=0),
                         "mean_all": np.nanmean(XL[tm], axis=0),
                         "mean_bottom3": np.nanmean(XL[tm & (rb <= 3)], axis=0),
                         "mean_top3": np.nanmean(XL[tm & (df.rk.values <= 3)], axis=0)})
    print("\n== Profile (test period)")
    print(prof.round(3).to_string(index=False))
    prof.to_csv(di.OUT / "direction_profile.csv", index=False)


if __name__ == "__main__":
    main()
