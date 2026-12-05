"""Profit targets that cover early and free a slot for another short (James, 5 Dec 2026).

Same account as crash_short_account.py (£2,000, 5% of equity per short, at most 5 open, never two in one stock,
IBKR Tiered on the real share count, spread, borrow 3%/10% a year), plus:
  target   a buy-to-cover limit at entry x (1 - T), T in {none, 10, 15, 20, 30, 50%}; it fills when the day's low
           reaches it (at the open if the stock gaps below it)
  refill   "1 a day": only the day's single most crash-prone name (the frozen rule)
           "fill slots": each morning short the day's 3 most crash-prone names in order while slots are free
  max hold 5 sessions (frozen) or 10
Decision years are Jan 2023 to Nov 2025. Dec 2025 onward was already looked at once for the frozen rule, so it is
shown only as an illustration; last week's trades are listed for each target.
Usage: python -I research/movers/crash_short_targets.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import direction as di  # noqa: E402
from crash_short_account import BORROW, FX, GBP, SLIP, START, side_cost  # noqa: E402

MAX_OPEN = 5
SPLIT = pd.Timestamp("2025-12-01")
WEEK = (pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-04"))


def build_picks():
    B = di.build(live=True)
    RC, dv, ti, ni, XM, up, dn, d, cols = (B[k] for k in ("RC", "dv", "ti", "ni", "XM", "up", "dn", "d", "cols"))
    from sklearn.ensemble import HistGradientBoostingClassifier
    design = d <= di.DESIGN_END
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    sel = d >= START - pd.Timedelta(days=10)
    pdn = cd.predict_proba(XM[sel])[:, 1]
    sc = np.log(cu.predict_proba(XM[sel])[:, 1] + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti[sel], ni[sel]], dv[ti[sel], ni[sel]]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    df = pd.DataFrame({"t": ti[sel], "n": ni[sel], "sc": sc, "p_down15": pdn, "tier": tier})
    df = df[df.tier >= 1]
    df["rank"] = df.groupby("t").sc.rank(method="first")
    df = df[df["rank"] <= 3].sort_values(["t", "rank"])
    df["symbol"] = cols[df.n.values]
    return B, df


def run(B, picks, target, refill, hold):
    C, O, RC, dates = (B[k] for k in ("C", "O", "RC", "dates"))
    L = B["p"]["low"].to_numpy("float64")
    days = np.flatnonzero(dates >= START)
    by_t = {t: g for t, g in picks.groupby("t")}
    eq = GBP * FX
    open_pos, trades, curve = [], [], []

    def close(p, t, exit_raw, why):
        nonlocal eq
        k = t - p["t_in"] + 1
        cost = side_cost(p["sh"], exit_raw, sell=False) + SLIP[p["tier"]] * p["sh"] * exit_raw
        borrow = BORROW[p["tier"]] * p["sh"] * p["ep"] * k / 252
        pnl = p["sh"] * (p["ep"] - exit_raw) - p["cost_in"] - cost - borrow
        eq += pnl
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=dates[t].date(), symbol=p["sym"], rank=p["rank"],
                           shares=int(p["sh"]), entry_price=round(p["ep"], 2), exit_price=round(exit_raw, 2),
                           position_usd=round(p["sh"] * p["ep"], 2), pnl_gbp=round(pnl / FX, 2),
                           pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4), exit_reason=why, status="closed"))

    for t in days:
        # 1) new shorts at today's open from yesterday's ranked list
        g = by_t.get(t - 1)
        if g is not None:
            take = g if refill == "fill slots" else g[g["rank"] == 1]
            for r in take.itertuples():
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
                cost_in = side_cost(sh, ep, sell=True) + SLIP[int(r.tier)] * sh * ep
                open_pos.append(dict(t_in=t, n=r.n, sym=r.symbol, rank=int(r.rank), f=f, ep=ep, sh=sh, tier=int(r.tier),
                                     cost_in=cost_in, mark=O[t, r.n]))
        # 2) targets during the day, then the planned exit at the close
        still = []
        for p in open_pos:
            k = t - p["t_in"] + 1
            o, lo, c = O[t, p["n"]] * p["f"], L[t, p["n"]] * p["f"], C[t, p["n"]] * p["f"]
            if target is not None and np.isfinite(lo):
                tgt = p["ep"] * (1 - target)
                if k > 1 and o <= tgt:
                    close(p, t, o, f"gapped below the {target:.0%} target")
                    continue
                if lo <= tgt:
                    close(p, t, tgt, f"{target:.0%} target hit")
                    continue
            if np.isfinite(c):
                p["mark"] = c / p["f"]
            if k >= hold:
                close(p, t, p["mark"] * p["f"], f"day {hold} close")
                continue
            still.append(p)
        open_pos = still
        curve.append((dates[t], (eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) - p["cost_in"] for p in open_pos)) / FX))
    for p in open_pos:
        k = days[-1] - p["t_in"] + 1
        mark = p["mark"] * p["f"]
        pnl = p["sh"] * (p["ep"] - mark) - p["cost_in"] - BORROW[p["tier"]] * p["sh"] * p["ep"] * k / 252
        trades.append(dict(entry_date=dates[p["t_in"]].date(), exit_date=None, symbol=p["sym"], rank=p["rank"],
                           shares=int(p["sh"]), entry_price=round(p["ep"], 2), exit_price=round(mark, 2),
                           position_usd=round(p["sh"] * p["ep"], 2), pnl_gbp=round(pnl / FX, 2),
                           pnl_pct=round(pnl / (p["sh"] * p["ep"]), 4), exit_reason="", status=f"open, day {k} of {hold}"))
    cv = pd.Series(dict(curve))
    return pd.DataFrame(trades), cv


def main():
    B, picks = build_picks()
    rows, weeks = [], {}
    for hold in (5, 10):
        for refill in ("1 a day", "fill slots"):
            for target in (None, 0.10, 0.15, 0.20, 0.30, 0.50):
                tr, cv = run(B, picks, target, refill, hold)
                pre, post = cv[cv.index < SPLIT], cv[cv.index >= SPLIT]
                ed = pd.to_datetime(tr.entry_date)
                tp, tq = tr[ed < SPLIT], tr[ed >= SPLIT]
                lab = "none" if target is None else f"{target:.0%}"
                rows.append(dict(max_hold=hold, refill=refill, target=lab,
                                 pnl_2023_nov2025=pre.iloc[-1] - GBP, worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(),
                                 trades_2023_nov2025=len(tp), avg_trade_2023_nov2025=tp.pnl_pct.mean(),
                                 hit_target=(tp.exit_reason.str.contains("target")).mean(),
                                 pnl_dec2025_dec2026=post.iloc[-1] - pre.iloc[-1], trades_since=len(tq),
                                 end_value=cv.iloc[-1], worst_fall_all=(cv / cv.cummax() - 1).min()))
                if hold == 5:
                    wk = tr[((ed >= WEEK[0]) & (ed <= WEEK[1])) |
                            (tr.exit_date.notna() & (pd.to_datetime(tr.exit_date) >= WEEK[0]) & (pd.to_datetime(tr.exit_date) <= WEEK[1]))]
                    weeks[(refill, lab)] = wk
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 260, "display.max_colwidth", 60)
    print(res.round(3).to_string(index=False))
    res.to_csv(di.OUT / "targets_summary.csv", index=False)
    out = []
    for (refill, lab), wk in weeks.items():
        print(f"\n== Last week, max hold 5, {refill}, target {lab}: P/L £{wk.pnl_gbp.sum():+.2f}")
        print(wk[["entry_date", "exit_date", "symbol", "rank", "shares", "entry_price", "exit_price", "pnl_gbp", "pnl_pct",
                  "exit_reason", "status"]].to_string(index=False))
        out.append(wk.assign(refill=refill, target=lab))
    pd.concat(out).to_csv(di.OUT / "targets_last_week.csv", index=False)


if __name__ == "__main__":
    main()
