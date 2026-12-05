"""Does the crash score line up with short profit? (James, 5 Dec 2026 19:18)

The crash-prone in-play short ranks liquid in-play names ($5+, $3m+/day) each day by
sc = log P(up 15% tomorrow) - log P(down 15% tomorrow), from boosted trees trained on 2017-21 only.
This script asks whether a lower score (more crash-prone) means more short profit, and in what way.

  A. Daily rank correlation (information coefficient) between crash-proneness and the 5/10-day short result.
  B. Deciles: by the day's relative rank and by the absolute score.
  C. Daily rank bands (1, 2, 3, 4-5, ...), 5- and 10-day holds, by year.
  D. Rank-1 picks split by their absolute crash odds (is a minimum bar worth a trial?).
  E. Crash odds x squeeze odds grid (the score is a ratio of the two).
  F. Sizing by confidence vs equal size, for the daily bottom-3 book.
  G. Biotech vs the rest by rank band.

Test period 2022 to 28 Nov 2025. Dec 2025 on (already opened for the frozen rule) is shown separately and only
as a check; nothing here is a new rule. Costs: IBKR Tiered fees, spread 0.05%/0.15% a side, borrow 3%/10% a year.
Outputs in MOVERS_CACHE (default ~/.cache/movers): score_vs_profit_*.csv
Usage: python -I research/movers/crash_short_score.py
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
BORROW = {2: 0.03, 1: 0.10}
HOLDS = (5, 10)


def summarise(x: pd.DataFrame, col: str) -> dict:
    v = x[col].dropna()
    if len(v) == 0:
        return dict(n=0)
    srt = v.sort_values()
    return dict(n=len(v), net=v.mean(), median=v.median(), win=(v > 0).mean(),
                net_wo_best1pct=srt.iloc[:max(1, int(len(v) * 0.99))].mean(),
                crash30=x.loc[v.index, "crash30"].mean(), squeeze30=x.loc[v.index, "squeeze30"].mean())


def daily_ic(x: pd.DataFrame, sig: str, col: str) -> pd.Series:
    """Spearman correlation per day between signal (higher = more crash-prone) and the short result."""
    y = x.dropna(subset=[col])
    y = y[y.groupby("date")[col].transform("size") >= 5]
    r1 = y.groupby("date")[sig].rank()
    r2 = y.groupby("date")[col].rank()
    z = pd.DataFrame({"date": y.date, "a": r1, "b": r2})
    return z.groupby("date").apply(lambda g: np.corrcoef(g.a, g.b)[0, 1], include_groups=False).dropna()


def main():
    B = di.build(live=True)
    C, O, RC, dv, ti, ni, XM = (B[k] for k in ("C", "O", "RC", "dv", "ti", "ni", "XM"))
    up, dn, d, dates, cols, p = (B[k] for k in ("up", "dn", "d", "dates", "cols", "p"))
    H, L = p["high"].to_numpy("float64"), p["low"].to_numpy("float64")
    design = d <= di.DESIGN_END
    from sklearn.ensemble import HistGradientBoostingClassifier
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    pu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design]).predict_proba(XM)[:, 1]
    pdn = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design]).predict_proba(XM)[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti, ni], dv[ti, ni]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "symbol": cols[ni], "sc": sc, "p_up15": pu, "p_down15": pdn,
                       "tier": tier, "raw_close": rc})
    df = df[(df.tier >= 1) & (df.date > di.DESIGN_END)].copy()
    df["rank"] = df.groupby("date")["sc"].rank(ascending=True, method="first")
    df["n_day"] = df.groupby("date")["sc"].transform("size")
    df["pct_rank"] = (df["rank"] - 1) / (df.n_day - 1).clip(lower=1)   # 0 = most crash-prone that day
    df["crashy"] = -df.sc
    nT = len(dates)
    t0, n0 = df.t.to_numpy(), df.n.to_numpy()
    ok1 = t0 + 1 < nT
    ep = np.where(ok1, O[np.minimum(t0 + 1, nT - 1), n0], np.nan)
    fee = en.fees_pct(df.raw_close.to_numpy()) + 2 * np.vectorize(di.SLIP.get)(df.tier.to_numpy())
    rate = np.vectorize(BORROW.get)(df.tier.to_numpy())
    for h in HOLDS:
        ok = t0 + h < nT
        ex = np.where(ok, C[np.minimum(t0 + h, nT - 1), n0], np.nan)
        df[f"net{h}"] = 1 - ex / ep - fee - rate * h / 252
    ok5 = t0 + 5 < nT
    lo = np.full(len(df), np.nan)
    hi = np.full(len(df), np.nan)
    idx = np.flatnonzero(ok5)
    lo[idx] = np.min(np.stack([L[t0[idx] + k, n0[idx]] for k in range(1, 6)]), axis=0)
    hi[idx] = np.max(np.stack([H[t0[idx] + k, n0[idx]] for k in range(1, 6)]), axis=0)
    df["crash30"] = np.where(ok5, (lo / ep - 1) <= -0.30, np.nan)
    df["squeeze30"] = np.where(ok5, (hi / ep - 1) >= 0.30, np.nan)
    df = df[np.isfinite(ep)]
    df["period"] = np.where(df.date <= di.TEST_END, "test 2022-Nov 2025", "Dec 2025 on (seen)")
    df["year"] = df.date.dt.year
    periods = ["test 2022-Nov 2025", "Dec 2025 on (seen)"]
    print(f"liquid in-play rows: {len(df)}; test {int((df.period == periods[0]).sum())}, later {int((df.period == periods[1]).sum())}")

    # ---- A. information coefficient ----
    rows = []
    for per in periods:
        x = df[df.period == per]
        for sig, lab in (("crashy", "crash score (-sc)"), ("p_down15", "crash odds only"), ("p_up15", "squeeze odds only")):
            for h in HOLDS:
                ic = daily_ic(x, sig, f"net{h}")
                yrs = ic.groupby(ic.index.year).mean()
                rows.append(dict(period=per, signal=lab, hold=h, days=len(ic), mean_ic=ic.mean(),
                                 t_stat=ic.mean() / ic.std() * np.sqrt(len(ic)), days_positive=(ic > 0).mean(),
                                 years=" ".join(f"{y}:{v:+.3f}" for y, v in yrs.items())))
    A = pd.DataFrame(rows)
    print("\n== A. Daily rank correlation with the short result (positive = signal picks better shorts)\n",
          A.round(4).to_string(index=False))

    # ---- B. deciles ----
    rows = []
    test = df[df.period == periods[0]]
    cuts = np.quantile(test.sc, np.linspace(0, 1, 11)[1:-1])
    df["abs_decile"] = 1 + np.searchsorted(cuts, df.sc.to_numpy())
    df["rel_decile"] = 1 + np.minimum((df.pct_rank * 10).astype(int), 9)
    for per in periods:
        x = df[df.period == per]
        for kind in ("rel_decile", "abs_decile"):
            for k, g in x.groupby(kind):
                for h in HOLDS:
                    rows.append(dict(period=per, kind="relative (day's rank)" if kind == "rel_decile" else "absolute score",
                                     decile=int(k), hold=h, p_down15=g.p_down15.mean(), p_up15=g.p_up15.mean(),
                                     **summarise(g, f"net{h}")))
    Bt = pd.DataFrame(rows)
    show = Bt[(Bt.hold == 5)].drop(columns=["hold"])
    print("\n== B. Deciles (1 = most crash-prone), 5-day hold\n", show.round(4).to_string(index=False))

    # ---- C. daily rank bands ----
    bands = [0, 1, 2, 3, 5, 10, 20, 1e9]
    labs = ["1", "2", "3", "4-5", "6-10", "11-20", "21+"]
    df["rank_band"] = pd.cut(df["rank"], bands, labels=labs)
    rows = []
    for per in periods:
        x = df[df.period == per]
        for k, g in x.groupby("rank_band", observed=True):
            for h in HOLDS:
                yrs = g.groupby("year")[f"net{h}"].mean()
                rows.append(dict(period=per, rank_band=k, hold=h, p_down15=g.p_down15.mean(), **summarise(g, f"net{h}"),
                                 years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items())))
    Ct = pd.DataFrame(rows)
    print("\n== C. Daily rank bands\n", Ct.round(4).to_string(index=False))

    # ---- D. rank-1 picks by absolute crash odds (no repeat shorts within 5 sessions) ----
    r1 = df[df["rank"] == 1].sort_values("t")
    last, keep = {}, []
    for r in r1.itertuples():
        keep.append(not (r.symbol in last and r.t - last[r.symbol] < 5))
        if keep[-1]:
            last[r.symbol] = r.t
    r1 = r1[np.array(keep)].copy()
    r1["odds_band"] = pd.cut(r1.p_down15, [0, 0.03, 0.06, 0.10, 0.20, 1.0],
                             labels=["under 3%", "3-6%", "6-10%", "10-20%", "20%+"])
    rows = []
    for per in periods:
        x = r1[r1.period == per]
        for k, g in x.groupby("odds_band", observed=True):
            for h in HOLDS:
                rows.append(dict(period=per, crash_odds=k, hold=h, **summarise(g, f"net{h}")))
        for h in HOLDS:
            ic = np.corrcoef(x.p_down15.rank(), x[f"net{h}"].rank())[0, 1] if x[f"net{h}"].notna().all() else \
                x[["p_down15", f"net{h}"]].dropna().corr(method="spearman").iloc[0, 1]
            rows.append(dict(period=per, crash_odds="rank corr. within rank-1 picks", hold=h, net=ic, n=len(x)))
    Dt = pd.DataFrame(rows)
    print("\n== D. Rank-1 picks (no repeats) by their own crash odds\n", Dt.round(4).to_string(index=False))

    # ---- E. crash odds x squeeze odds grid (test, all liquid in-play) ----
    qd = np.quantile(test.p_down15, [1 / 3, 2 / 3, 0.9])
    qu = np.quantile(test.p_up15, [1 / 3, 2 / 3, 0.9])
    df["dn_band"] = pd.cut(df.p_down15, [-1, *qd, 2], labels=["low", "mid", "high", "top 10%"])
    df["up_band"] = pd.cut(df.p_up15, [-1, *qu, 2], labels=["low", "mid", "high", "top 10%"])
    rows = []
    for per in periods:
        x = df[df.period == per]
        for (a, b), g in x.groupby(["dn_band", "up_band"], observed=True):
            rows.append(dict(period=per, crash_odds=a, squeeze_odds=b, **summarise(g, "net5")))
    Et = pd.DataFrame(rows)
    piv = Et[Et.period == periods[0]].pivot(index="crash_odds", columns="squeeze_odds", values="net")
    pivn = Et[Et.period == periods[0]].pivot(index="crash_odds", columns="squeeze_odds", values="n")
    print(f"\n== E. Mean 5-day short net by crash odds (rows) x squeeze odds (cols), test\n"
          f"   crash-odds cuts {np.round(qd, 4)}, squeeze-odds cuts {np.round(qu, 4)}\n",
          piv.round(4).to_string(), "\n", pivn.to_string())

    # ---- F. sizing by confidence (bottom-3 book, every signal) ----
    rows = []
    for per in periods:
        bk = df[(df.period == per) & (df["rank"] <= 3)].dropna(subset=["net5"]).copy()
        bk["w_equal"] = 1.0
        bk["w_rank"] = 4 - bk["rank"]                       # 3, 2, 1
        bk["w_odds"] = bk.p_down15 / bk.p_down15.mean()
        bk["w_ratio"] = (-bk.sc).clip(lower=0.1)
        bk["w_rank1_only"] = (bk["rank"] == 1).astype(float)
        for w in ("w_equal", "w_rank", "w_odds", "w_ratio", "w_rank1_only"):
            day = bk.groupby("date").apply(lambda g: (g[w] * g.net5).sum() / max(g[w].sum(), 1e-9), include_groups=False)
            rows.append(dict(period=per, sizing=w[2:], per_dollar=(bk[w] * bk.net5).sum() / bk[w].sum(),
                             day_mean=day.mean(), day_sd=day.std(), day_ratio=day.mean() / day.std()))
    Ft = pd.DataFrame(rows)
    print("\n== F. Sizing the bottom-3 book by confidence (return per dollar, per-day book)\n", Ft.round(4).to_string(index=False))

    # ---- G. biotech vs the rest ----
    try:
        from crash_short_intraday import BIO
        from direction_trades import alpaca_assets
        nm = alpaca_assets().set_index("symbol")["name"]
        df["bio"] = df.symbol.map(nm).fillna("").str.contains(BIO)
        rows = []
        for per in periods:
            x = df[df.period == per]
            for (b, k), g in x.groupby(["bio", "rank_band"], observed=True):
                rows.append(dict(period=per, biotech=bool(b), rank_band=k, **summarise(g, "net5")))
            for b in (False, True):
                ic = daily_ic(x[x.bio == b], "crashy", "net5")
                rows.append(dict(period=per, biotech=b, rank_band="daily IC", net=ic.mean(), n=len(ic)))
        Gt = pd.DataFrame(rows)
        print("\n== G. Biotech vs the rest (names from Alpaca; delisted names count as not biotech)\n",
              Gt.round(4).to_string(index=False))
    except Exception as e:  # noqa: BLE001
        print("biotech split skipped:", e)
        Gt = pd.DataFrame()

    for name, t in (("ic", A), ("deciles", Bt), ("rank_bands", Ct), ("rank1_odds", Dt), ("odds_grid", Et),
                    ("sizing", Ft), ("biotech", Gt)):
        t.to_csv(OUT / f"score_vs_profit_{name}.csv", index=False)
    print("wrote", OUT / "score_vs_profit_*.csv")


if __name__ == "__main__":
    main()
