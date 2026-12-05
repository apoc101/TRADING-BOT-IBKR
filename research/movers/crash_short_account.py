"""£2,000 account running the frozen crash-prone in-play short from 1 Jan 2023 to the latest close.

Pre-registered in project files movers-research/trials.jsonl (5 Dec 2026) BEFORE this was first run; it is the
first and only look at Dec 2025 onwards for this idea. Do not tune anything on its output.

Rule (inplay_crash_short_v1):
  - score = direction.py boosted trees (P up 15% / P down 15% next day), trained on 2017-21 only
  - after each close, take liquid in-play names ($5+, $3m+/day 20-day median); the single lowest score is the pick
  - short it at the next open; skip if already short it; at most 5 open; size = 5% of equity (10% alternative)
  - no stop; cover at the close of the 5th session (entry day = session 1)
  - costs: IBKR Tiered on the actual share count each side (+$0.0032/share exchange/clearing, regulatory fee on
    the sale), spread 0.05% a side ($20m+/day) or 0.15% ($3m-20m), borrow 3% / 10% a year on the entry value
  - £2,000 start held in USD at a fixed $1.27 per £ (currency moves ignored)
Usage: python -I research/movers/crash_short_account.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import direction as di  # noqa: E402
from direction_trades import reasons  # noqa: E402

GBP = 2000.0
FX = 1.27
START = pd.Timestamp("2023-01-01")
HOLD, MAX_OPEN = 5, 5
SLIP = {2: 0.0005, 1: 0.0015}
BORROW = {2: 0.03, 1: 0.10}


def side_cost(shares, price, sell):
    value = shares * price
    comm = np.minimum(np.maximum(0.0035 * shares, 0.35), 0.01 * value) + 0.0032 * shares
    return comm + (0.0000278 * value if sell else 0.0)


def run(B, picks, frac, borrow_rate=None, skip=frozenset()):
    borrow_rate = borrow_rate or (lambda sym, tier: BORROW[tier])
    T, C, O, RC, dates, cols = (B[k] for k in ("T", "C", "O", "RC", "dates", "cols"))
    days = np.flatnonzero(dates >= START)
    by_t = picks.set_index("t")
    eq_realised = GBP * FX
    open_pos, trades, curve = [], [], []
    for t in days:
        still = []
        for p in open_pos:
            k = t - p["t_in"] + 1
            c = C[t, p["n"]]
            if np.isfinite(c):
                p["mark"] = c
            if k >= HOLD or (not np.isfinite(c) and k >= HOLD):
                exit_raw = p["mark"] * p["f"]
                cost = side_cost(p["shares"], exit_raw, sell=False) + SLIP[p["tier"]] * p["shares"] * exit_raw
                borrow = borrow_rate(p["sym"], p["tier"]) * p["shares"] * p["entry_raw"] * k / 252
                pnl = p["shares"] * (p["entry_raw"] - exit_raw) - p["cost_in"] - cost - borrow
                eq_realised += pnl
                trades.append(dict(signal_date=dates[p["t_in"] - 1].date(), entry_date=dates[p["t_in"]].date(),
                                   exit_date=dates[t].date(), symbol=p["sym"], shares=int(p["shares"]),
                                   entry_price=round(p["entry_raw"], 2), exit_price=round(exit_raw, 2),
                                   position_usd=round(p["shares"] * p["entry_raw"], 2),
                                   fees_usd=round(p["cost_in"] + cost, 2), borrow_usd=round(borrow, 2),
                                   pnl_usd=round(pnl, 2), pnl_gbp=round(pnl / FX, 2),
                                   pnl_pct=round(pnl / (p["shares"] * p["entry_raw"]), 4), status="closed",
                                   p_down15=round(p["p_down15"], 3), why=p["why"]))
            else:
                still.append(p)
        open_pos = still
        # new short at today's open from yesterday's pick
        if (t - 1) in by_t.index and len(open_pos) < MAX_OPEN:
            r = by_t.loc[t - 1]
            n = int(r.n)
            if cols[n] not in skip and not any(p["n"] == n for p in open_pos) and np.isfinite(O[t, n]):
                f = RC[t, n] / C[t, n]
                entry_raw = O[t, n] * f
                equity_now = eq_realised + sum(p["shares"] * (p["entry_raw"] - p["mark"] * p["f"]) for p in open_pos)
                shares = np.floor(frac * equity_now / entry_raw)
                if shares >= 1:
                    tier = int(r.tier)
                    cost_in = side_cost(shares, entry_raw, sell=True) + SLIP[tier] * shares * entry_raw
                    open_pos.append(dict(t_in=t, n=n, sym=cols[n], f=f, entry_raw=entry_raw, shares=shares,
                                         mark=C[t, n] if np.isfinite(C[t, n]) else O[t, n], tier=tier, cost_in=cost_in,
                                         p_down15=r.p_down15, why=r.why))
        unreal = sum(p["shares"] * (p["entry_raw"] - p["mark"] * p["f"]) - p["cost_in"] for p in open_pos)
        curve.append(dict(date=dates[t], equity_usd=eq_realised + unreal, open=len(open_pos),
                          short_value_usd=sum(p["shares"] * p["mark"] * p["f"] for p in open_pos)))
    for p in open_pos:  # still open at the last close: mark to market
        k = days[-1] - p["t_in"] + 1
        mark_raw = p["mark"] * p["f"]
        borrow = borrow_rate(p["sym"], p["tier"]) * p["shares"] * p["entry_raw"] * k / 252
        pnl = p["shares"] * (p["entry_raw"] - mark_raw) - p["cost_in"] - borrow
        trades.append(dict(signal_date=dates[p["t_in"] - 1].date(), entry_date=dates[p["t_in"]].date(),
                           exit_date=None, symbol=p["sym"], shares=int(p["shares"]), entry_price=round(p["entry_raw"], 2),
                           exit_price=round(mark_raw, 2), position_usd=round(p["shares"] * p["entry_raw"], 2),
                           fees_usd=round(p["cost_in"], 2), borrow_usd=round(borrow, 2), pnl_usd=round(pnl, 2),
                           pnl_gbp=round(pnl / FX, 2), pnl_pct=round(pnl / (p["shares"] * p["entry_raw"]), 4),
                           status=f"open (session {k} of {HOLD}, marked at last close)", p_down15=round(p["p_down15"], 3),
                           why=p["why"]))
    cv = pd.DataFrame(curve).set_index("date")
    cv["equity_gbp"] = cv.equity_usd / FX
    return pd.DataFrame(trades), cv


def summary(tr, cv, label):
    e = cv.equity_gbp
    out = [f"### {label}",
           f"start £{GBP:,.0f} -> £{e.iloc[-1]:,.0f} on {e.index[-1].date()} (P/L £{e.iloc[-1] - GBP:+,.0f}, {e.iloc[-1] / GBP - 1:+.1%})",
           f"worst fall {(e / e.cummax() - 1).min():.1%}, worst day {e.pct_change().min():.1%}, "
           f"most short exposure {(cv.short_value_usd / cv.equity_usd).max():.0%} of equity"]
    closed = tr[tr.status == "closed"]
    out.append(f"trades {len(tr)} ({len(closed)} closed), win rate {(closed.pnl_usd > 0).mean():.0%}, "
               f"fees £{tr.fees_usd.sum() / FX:,.0f}, borrow £{tr.borrow_usd.sum() / FX:,.0f}, "
               f"average trade {closed.pnl_pct.mean():+.2%}, median {closed.pnl_pct.median():+.2%}")
    ye = e.resample("YE").last()
    prev = pd.concat([pd.Series([GBP], index=[e.index[0] - pd.Timedelta(days=1)]), ye]).shift(1).iloc[1:]
    out.append("by year: " + ", ".join(f"{i.year} £{v - p_:+,.0f} ({v / p_ - 1:+.0%})" for i, v, p_ in zip(ye.index, ye.values, prev.values)))
    split = pd.Timestamp(di.HOLDOUT_START) if hasattr(di, "HOLDOUT_START") else pd.Timestamp("2025-12-01")
    pre, post = e[e.index < split], e[e.index >= split]
    if len(post):
        out.append(f"to 28 Nov 2025 (test years): £{pre.iloc[-1] - GBP:+,.0f}; Dec 2025 to {e.index[-1].date()} "
                   f"(never seen before): £{post.iloc[-1] - pre.iloc[-1]:+,.0f} ({post.iloc[-1] / pre.iloc[-1] - 1:+.1%}), "
                   f"worst fall in that stretch {(post / post.cummax() - 1).min():.1%}")
        cl_post = closed[pd.to_datetime(closed.entry_date) >= split]
        out.append(f"  trades since Dec 2025: {len(cl_post)}, average {cl_post.pnl_pct.mean():+.2%}, win rate {(cl_post.pnl_usd > 0).mean():.0%}")
    return "\n".join(out)


def main():
    B = di.build(live=True)
    T, RC, dv, ti, ni, XM, names = (B[k] for k in ("T", "RC", "dv", "ti", "ni", "XM", "names"))
    up, dn, d, dates, cols = (B[k] for k in ("up", "dn", "d", "dates", "cols"))
    design = d <= di.DESIGN_END
    from sklearn.ensemble import HistGradientBoostingClassifier
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    pu, pdn = cu.predict_proba(XM)[:, 1], cd.predict_proba(XM)[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti, ni], dv[ti, ni]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "symbol": cols[ni], "sc": sc, "p_up15": pu, "p_down15": pdn, "tier": tier})
    for k in ["since_spike", "spike_size", "dist_52w_low", "dist_52w_high", "sma50_gap", "rvol1", "ret20",
              "revsplit_60d", "k8_dilution_20d", "k8_agreement_20d", "insider_buy_30d"]:
        df[k] = XM[:, names.index(k)]
    df = df[(df.tier >= 1) & (df.date >= START - pd.Timedelta(days=10))]
    picks = df.loc[df.groupby("t")["sc"].idxmin()].copy()
    picks["why"] = picks.apply(reasons, axis=1)

    out = di.OUT
    txt = []
    for frac, tag in ((0.05, "main"), (0.10, "alt10")):
        tr, cv = run(B, picks, frac)
        tr.to_csv(out / f"gbp2k_trades_{tag}.csv", index=False)
        cv.to_csv(out / f"gbp2k_equity_{tag}.csv")
        s = summary(tr, cv, f"{frac:.0%} of equity per short")
        print(s, flush=True)
        txt.append(s)
        if tag == "main":
            wk0, wk1 = pd.Timestamp("2026-11-30").date(), pd.Timestamp("2026-12-04").date()
            wk = tr[((tr.entry_date >= wk0) & (tr.entry_date <= wk1)) |
                    (tr.exit_date.notna() & (tr.exit_date.astype(str) >= str(wk0)) & (tr.exit_date.astype(str) <= str(wk1)))]
            pd.set_option("display.width", 300, "display.max_colwidth", 200)
            print("\n== Trades entered or covered 30 Nov - 4 Dec 2026\n", wk.to_string(index=False))
            wk.to_csv(out / "gbp2k_last_week.csv", index=False)
            nxt = picks[picks.t == T - 1]
            print("\nPick at the close of", dates[-1].date(), "(would be shorted at Monday's open):",
                  nxt[["symbol", "p_down15", "why"]].to_string(index=False))
    # borrow sensitivity (5% sizing): flat 100%/yr; names Alpaca flags hard-to-borrow today at 200%/yr; skip them
    from direction_trades import alpaca_assets
    try:
        a = alpaca_assets().set_index("symbol")
        etb = set(a.index[a.easy_to_borrow.astype(bool)])
    except Exception as exc:  # noqa: BLE001
        print("alpaca assets failed:", exc)
        etb = None
    variants = [("borrow 100% a year on every short", lambda s_, t_: 1.0, frozenset())]
    if etb is not None:
        hard = frozenset(set(picks.symbol) - etb)
        variants += [("names not easy-to-borrow at Alpaca today charged 200% a year", lambda s_, t_: 2.0 if s_ in hard else BORROW[t_], frozenset()),
                     ("names not easy-to-borrow at Alpaca today skipped", None, hard)]
    for lab, fn, sk in variants:
        tr, cv = run(B, picks, 0.05, fn, sk)
        s = summary(tr, cv, f"5% of equity, {lab}")
        print(s, flush=True)
        txt.append(s)
    (out / "gbp2k_summary.txt").write_text("\n\n".join(txt))


if __name__ == "__main__":
    main()
