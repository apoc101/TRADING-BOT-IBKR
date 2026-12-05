"""Crash odds as the confidence measure (James, 5 Dec 2026 19:18: does our score line up with profit?).

crash_short_score.py found the day's rank-1 pick makes money only when the model's own crash odds
P(down 15% tomorrow) are 3%+; about half the rank-1 picks fall under that and lose. It also found crash odds alone
rank names better than the up/down ratio the frozen rule uses. Two variants, both chosen AFTER seeing the test-year
bands (exploratory, logged in trials.jsonl):
  (a) frozen rule, but no short on a day when the rank-1 pick's crash odds are under 3%
  (b) rank by crash odds (highest first) instead of the ratio
Same account as crash_short_targets.run: GBP 2k from 1 Jan 2023, 5% a short, max 5 open, no stacking, no stop.
Usage: python -I research/movers/crash_short_odds.py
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
import crash_short_targets as ct  # noqa: E402
from crash_short_account import GBP  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402

BORROW = {2: 0.03, 1: 0.10}
MIN_ODDS = 0.03


def main():
    B = di.build(live=True)
    C, O, RC, dv, ti, ni, XM, up, dn, d, cols, dates = (B[k] for k in ("C", "O", "RC", "dv", "ti", "ni", "XM", "up", "dn",
                                                                       "d", "cols", "dates"))
    from sklearn.ensemble import HistGradientBoostingClassifier
    design = d <= di.DESIGN_END
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    pu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design]).predict_proba(XM)[:, 1]
    pdn = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design]).predict_proba(XM)[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti, ni], dv[ti, ni]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "sc": sc, "p_down15": pdn, "tier": tier, "raw_close": rc})
    df = df[(df.tier >= 1) & (df.date > di.DESIGN_END)].copy()
    df["symbol"] = cols[df.n.values]
    df["rank_score"] = df.groupby("t").sc.rank(method="first")
    df["rank_odds"] = df.groupby("t").p_down15.rank(ascending=False, method="first")

    variants = {
        "frozen (rank by score)": df[df.rank_score == 1].assign(rank=1),
        "frozen, skip if crash odds < 3%": df[(df.rank_score == 1) & (df.p_down15 >= MIN_ODDS)].assign(rank=1),
        "rank by crash odds": df[df.rank_odds == 1].assign(rank=1),
    }

    # trade level: rank 1, no repeat shorts in the same stock within the hold, 2022-Nov 2025 and Dec 2025 on
    nT = len(dates)
    rows = []
    for lab, q in variants.items():
        q = q.sort_values("t")
        for hold in (5, 10):
            last, keep = {}, []
            for r in q.itertuples():
                keep.append(not (r.symbol in last and r.t - last[r.symbol] < hold))
                if keep[-1]:
                    last[r.symbol] = r.t
            x = q[np.array(keep) & (q.t.values + hold < nT)].copy()
            t0, n0 = x.t.values, x.n.values
            ep = O[t0 + 1, n0]
            fee = en.fees_pct(x.raw_close.values) + 2 * np.vectorize(di.SLIP.get)(x.tier.values)
            x["net"] = 1 - C[t0 + hold, n0] / ep - fee - np.vectorize(BORROW.get)(x.tier.values) * hold / 252
            for per, m in (("2022-Nov 2025", x.date <= di.TEST_END), ("Dec 2025 on", x.date > di.TEST_END)):
                v = x.net[m]
                yrs = v.groupby(x.date[m].dt.year).mean()
                rows.append(dict(variant=lab, hold=hold, period=per, n=len(v), net=v.mean(), median=v.median(),
                                 win=(v > 0).mean(), wo_best1pct=v.sort_values().iloc[:int(len(v) * .99)].mean(),
                                 crash_odds=x.p_down15[m].mean(),
                                 years=" ".join(f"{y}:{a:+.1%}" for y, a in yrs.items())))
    tl = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print("== Trade level (rank 1, no repeats)\n", tl.round(4).to_string(index=False))

    # account
    Bk = dict(p=B["p"], C=C, O=O, RC=RC, dates=dates)
    arows, weeks = [], []
    for lab, q in variants.items():
        for hold in (5, 10):
            tr, cv = ct.run(Bk, q, None, "1 a day", hold)
            pre, post = cv[cv.index < ct.SPLIT], cv[cv.index >= ct.SPLIT]
            ed = pd.to_datetime(tr.entry_date)
            tp = tr[ed < ct.SPLIT]
            yr = pre.resample("YE").last()
            arows.append(dict(variant=lab, max_hold=hold, pnl_2023_nov2025=pre.iloc[-1] - GBP,
                              by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in zip(yr.index, yr.values, np.r_[GBP, yr.values[:-1]])),
                              worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(), trades=len(tp),
                              avg_trade=tp.pnl_pct.mean(), win=(tp.pnl_gbp > 0).mean(),
                              pnl_dec2025_dec2026=post.iloc[-1] - pre.iloc[-1], end_value=cv.iloc[-1],
                              worst_fall_all=(cv / cv.cummax() - 1).min()))
            if hold == 5:
                wk = tr[((ed >= ct.WEEK[0]) & (ed <= ct.WEEK[1])) |
                        (tr.exit_date.notna() & (pd.to_datetime(tr.exit_date, errors="coerce") >= ct.WEEK[0]) &
                         (pd.to_datetime(tr.exit_date, errors="coerce") <= ct.WEEK[1]))]
                weeks.append(wk.assign(variant=lab))
    acc = pd.DataFrame(arows)
    print("\n== GBP 2k account\n", acc.round(3).to_string(index=False))
    wk = pd.concat(weeks)
    for lab, g in wk.groupby("variant", sort=False):
        print(f"\n-- last week, {lab}, 5-day hold: £{g.pnl_gbp.sum():+.2f}")
        print(g[["entry_date", "exit_date", "symbol", "shares", "entry_price", "exit_price", "pnl_gbp", "pnl_pct", "status"]].to_string(index=False))
    # the day's rank-1 crash odds for last week's frozen picks
    lw = df[(df.date >= ct.WEEK[0] - pd.Timedelta(days=7)) & (df.rank_score == 1)][["date", "symbol", "p_down15"]]
    print("\n-- frozen rank-1 picks, recent signal days, with crash odds\n", lw.round(4).to_string(index=False))
    tl.to_csv(OUT / "odds_trade_level.csv", index=False)
    acc.to_csv(OUT / "odds_account.csv", index=False)
    wk.to_csv(OUT / "odds_last_week.csv", index=False)


if __name__ == "__main__":
    main()
