"""Crash-prone short with lower price floors: $5 (current), $2, $1, $0.50 (James, 5 Dec 2026 19:47).

Still $3m+/day 20-day median dollar volume. The frozen 2017-21 trees are trained on exactly the original rows
($1+ price), so names between $0.50 and $1 are scored outside what the model saw.
Variants per floor: rank by the frozen score; same with a 3% crash-odds floor; rank by crash odds. Holds 5 and 10.

Costs by price band (per side spread; borrow a year):
  $5+ and $20m+/day 0.05%, 3%   |  $5+ 0.15%, 10%   |  $2-5 0.3%  |  $1-2 0.6%  |  $0.50-1 1.0%   (under $5: 50%, also 150%)
IBKR Tiered commission + exchange/clearing on the real share count (heavy on cheap stocks).
Margin (FINRA 4210, checked 5 Dec): a short under $5 needs the greater of $2.50 a share or 100% of value;
$5+ the greater of $5 a share or 30% (50% initial). The account skips a new short if the total would exceed equity.
GBP 2k from 1 Jan 2023, 5% a short, max 5 open, no stacking, no stop.
Usage: python -I research/movers/crash_short_price.py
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
from crash_short_account import FX, GBP, START, side_cost  # noqa: E402
from crash_short_intraday import OUT  # noqa: E402

SPLIT = pd.Timestamp("2025-12-01")
WEEK = (pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-04"))
FLOORS = (5.0, 2.0, 1.0, 0.5)
DV_MIN = 3e6
MAX_OPEN = 5
MIN_ODDS = 0.03
SPREAD = {2: 0.0005, 1: 0.0015, 3: 0.003, 4: 0.006, 5: 0.010}
BAND = {2: "$5+ big", 1: "$5+", 3: "$2-5", 4: "$1-2", 5: "$0.50-1"}


def borrow_table(sub5):
    return {2: 0.03, 1: 0.10, 3: sub5, 4: sub5, 5: sub5}


def margin(sh, price):
    v = sh * price
    return max(2.5 * sh, v) if price < 5 else max(5.0 * sh, 0.3 * v)


def run_acct(Bk, picks, hold, sub5):
    C, O, RC, dates = (Bk[k] for k in ("C", "O", "RC", "dates"))
    bt = borrow_table(sub5)
    days = np.flatnonzero(dates >= START)
    by_t = {t: g for t, g in picks.groupby("t")}
    eq = GBP * FX
    open_pos, trades, curve = [], [], []
    stats = dict(skipped_margin=0, peak_margin=0.0)

    def close(p, t, exit_raw):
        nonlocal eq
        k = t - p["t_in"] + 1
        cost = side_cost(p["sh"], exit_raw, sell=False) + SPREAD[p["tier"]] * p["sh"] * exit_raw
        pnl = p["sh"] * (p["ep"] - exit_raw) - p["cost_in"] - cost - bt[p["tier"]] * p["sh"] * p["ep"] * k / 252
        eq += pnl
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=dates[t].date(), symbol=p["sym"], band=BAND[p["tier"]],
                           shares=int(p["sh"]), entry_price=round(p["ep"], 3), exit_price=round(exit_raw, 3),
                           position_usd=round(p["sh"] * p["ep"], 2), pnl_gbp=round(pnl / FX, 2),
                           pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4), status="closed"))

    for t in days:
        g = by_t.get(t - 1)
        if g is not None:
            for r in g.itertuples():
                if len(open_pos) >= MAX_OPEN:
                    break
                if any(p["n"] == r.n for p in open_pos) or not np.isfinite(O[t, r.n]):
                    continue
                f = RC[t, r.n] / C[t, r.n]
                ep = O[t, r.n] * f
                equity_now = eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) for p in open_pos)
                sh = np.floor(0.05 * equity_now / ep)
                if sh < 1:
                    continue
                need = sum(margin(p["sh"], p["mark"] * p["f"]) for p in open_pos) + max(margin(sh, ep), 0.5 * sh * ep)
                if need > equity_now:
                    stats["skipped_margin"] += 1
                    continue
                cost_in = side_cost(sh, ep, sell=True) + SPREAD[int(r.tier)] * sh * ep
                open_pos.append(dict(t_in=t, n=r.n, sym=r.symbol, f=f, ep=ep, sh=sh, tier=int(r.tier), cost_in=cost_in,
                                     mark=O[t, r.n]))
        still = []
        for p in open_pos:
            k = t - p["t_in"] + 1
            if np.isfinite(C[t, p["n"]]):
                p["mark"] = C[t, p["n"]]
            if k >= hold:
                close(p, t, p["mark"] * p["f"])
                continue
            still.append(p)
        open_pos = still
        eqv = eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) - p["cost_in"] for p in open_pos)
        if open_pos and eqv > 0:
            stats["peak_margin"] = max(stats["peak_margin"], sum(margin(p["sh"], p["mark"] * p["f"]) for p in open_pos) / eqv)
        curve.append((dates[t], eqv / FX))
    for p in open_pos:
        k = days[-1] - p["t_in"] + 1
        mark = p["mark"] * p["f"]
        pnl = p["sh"] * (p["ep"] - mark) - p["cost_in"] - bt[p["tier"]] * p["sh"] * p["ep"] * k / 252
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=None, symbol=p["sym"], band=BAND[p["tier"]],
                           shares=int(p["sh"]), entry_price=round(p["ep"], 3), exit_price=round(mark, 3),
                           position_usd=round(p["sh"] * p["ep"], 2), pnl_gbp=round(pnl / FX, 2),
                           pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4), status=f"open, day {k} of {hold}"))
    return pd.DataFrame(trades), pd.Series(dict(curve)), stats


def main():
    B = di.build(live=True, min_price=min(FLOORS))
    C, O, RC, dv, ti, ni, XM, up, dn, d, cols, dates = (B[k] for k in ("C", "O", "RC", "dv", "ti", "ni", "XM", "up", "dn",
                                                                       "d", "cols", "dates"))
    rc, dvv = RC[ti, ni], dv[ti, ni]
    from sklearn.ensemble import HistGradientBoostingClassifier
    train = (d <= di.DESIGN_END) & (rc >= 1.0)          # the original training rows
    print("training rows", int(train.sum()), flush=True)
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    pu = HistGradientBoostingClassifier(**kw).fit(XM[train], up[train]).predict_proba(XM)[:, 1]
    pdn = HistGradientBoostingClassifier(**kw).fit(XM[train], dn[train]).predict_proba(XM)[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    tier = np.select([(rc >= 5) & (dvv >= 20e6), rc >= 5, rc >= 2, rc >= 1, rc >= 0.5], [2, 1, 3, 4, 5], 0)
    base = pd.DataFrame({"t": ti, "n": ni, "date": d, "sc": sc, "p_down15": pdn, "p_up15": pu, "tier": tier, "raw_close": rc,
                         "dv": dvv})
    base = base[(base.dv >= DV_MIN) & (base.tier > 0) & (base.date > di.DESIGN_END)].copy()
    base["symbol"] = cols[base.n.values]
    nT = len(dates)
    Bk = dict(C=C, O=O, RC=RC, dates=dates)

    tl_rows, acc_rows, weeks, mix_rows = [], [], [], []
    for floor in FLOORS:
        u = base[base.raw_close >= floor].copy()
        u["rank_score"] = u.groupby("t").sc.rank(method="first")
        u["rank_odds"] = u.groupby("t").p_down15.rank(ascending=False, method="first")
        variants = {
            "rank by score": u[u.rank_score == 1],
            "score, skip if odds < 3%": u[(u.rank_score == 1) & (u.p_down15 >= MIN_ODDS)],
            "rank by crash odds": u[u.rank_odds == 1],
        }
        for lab, q in variants.items():
            q = q.sort_values("t")
            for hold in (5, 10):
                # trade level, no repeat shorts in a stock within the hold
                last, keep = {}, []
                for r in q.itertuples():
                    keep.append(not (r.symbol in last and r.t - last[r.symbol] < hold))
                    if keep[-1]:
                        last[r.symbol] = r.t
                x = q[np.array(keep, bool) & (q.t.values + hold < nT)].copy()
                t0, n0 = x.t.values, x.n.values
                ep = O[t0 + 1, n0]
                fee = en.fees_pct(x.raw_close.values, usd=250.0) + 2 * x.tier.map(SPREAD).values
                x["net"] = 1 - C[t0 + hold, n0] / ep - fee - x.tier.map(borrow_table(0.5)).values * hold / 252
                x["cost"] = fee + x.tier.map(borrow_table(0.5)).values * hold / 252
                x = x[np.isfinite(x.net)]
                for per, m in (("2022-Nov 2025", x.date <= di.TEST_END), ("Dec 2025 on", x.date > di.TEST_END)):
                    v = x.net[m]
                    yrs = v.groupby(x.date[m].dt.year).mean()
                    tl_rows.append(dict(floor=floor, variant=lab, hold=hold, period=per, n=len(v), net=v.mean(),
                                        median=v.median(), win=(v > 0).mean(),
                                        wo_best1pct=v.sort_values().iloc[:int(len(v) * .99)].mean(),
                                        avg_cost=x.cost[m].mean(), under5=(x.raw_close[m] < 5).mean(),
                                        years=" ".join(f"{y}:{a:+.1%}" for y, a in yrs.items())))
                    if hold == 5 and per == "2022-Nov 2025":
                        for tb, g in x[m].groupby("tier"):
                            mix_rows.append(dict(floor=floor, variant=lab, band=BAND[tb], n=len(g), net=g.net.mean(),
                                                 median=g.net.median(), avg_cost=g.cost.mean(), crash_odds=g.p_down15.mean()))
                # account
                for sub5 in (0.5, 1.5):
                    tr, cv, st = run_acct(Bk, q, hold, sub5)
                    pre, post = cv[cv.index < SPLIT], cv[cv.index >= SPLIT]
                    ed = pd.to_datetime(tr.entry_date)
                    tp = tr[ed < SPLIT]
                    yr = pre.resample("YE").last()
                    acc_rows.append(dict(floor=floor, variant=lab, hold=hold, sub5_borrow=sub5,
                                         pnl_2023_nov2025=pre.iloc[-1] - GBP,
                                         by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in
                                                          zip(yr.index, yr.values, np.r_[GBP, yr.values[:-1]])),
                                         worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(), trades=len(tp),
                                         under5=(tp.band.isin(["$2-5", "$1-2", "$0.50-1"])).mean() if len(tp) else np.nan,
                                         avg_trade=tp.pnl_pct.mean(), win=(tp.pnl_gbp > 0).mean(),
                                         pnl_dec2025_on=post.iloc[-1] - pre.iloc[-1], end_value=cv.iloc[-1],
                                         worst_fall_all=(cv / cv.cummax() - 1).min(),
                                         skipped_for_margin=st["skipped_margin"], peak_margin_used=st["peak_margin"]))
                    if hold == 5 and sub5 == 0.5:
                        exd = pd.to_datetime(tr.exit_date, errors="coerce")
                        wk = tr[((ed >= WEEK[0]) & (ed <= WEEK[1])) | ((exd >= WEEK[0]) & (exd <= WEEK[1]))]
                        weeks.append(wk.assign(floor=floor, variant=lab))
        print(f"floor ${floor}: done", flush=True)

    pd.set_option("display.width", 260, "display.max_colwidth", 60)
    tl = pd.DataFrame(tl_rows)
    print("\n== Trade level (rank 1, no repeats; sub-$5 borrow 50%/yr)\n", tl.round(4).to_string(index=False))
    mix = pd.DataFrame(mix_rows)
    print("\n== By price band of the pick (2022-Nov 2025, 5-day)\n", mix.round(4).to_string(index=False))
    acc = pd.DataFrame(acc_rows)
    print("\n== GBP 2k account\n", acc.round(3).to_string(index=False))
    wk = pd.concat(weeks)
    for (fl, lab), g in wk.groupby(["floor", "variant"], sort=False):
        print(f"\n-- last week, ${fl}+, {lab}, 5-day: £{g.pnl_gbp.sum():+.2f}")
        print(g[["entry_date", "exit_date", "symbol", "band", "shares", "entry_price", "exit_price", "pnl_gbp", "pnl_pct",
                 "status"]].to_string(index=False))
    tl.to_csv(OUT / "price_floor_trade_level.csv", index=False)
    mix.to_csv(OUT / "price_floor_by_band.csv", index=False)
    acc.to_csv(OUT / "price_floor_account.csv", index=False)
    wk.to_csv(OUT / "price_floor_last_week.csv", index=False)


if __name__ == "__main__":
    main()
