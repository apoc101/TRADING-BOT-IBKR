"""Squeeze-tail control for the crash-odds short (pre-stated 12 Dec 2026, James approved the upgrade list).

A few squeezes (SDOT about -900% in June 2026) wipe out the base rule's +3%/trade. Two levers, fixed before running:
  sizing  flat   : 5% of equity a short (the base rule)
          squeeze: 5% x min(1, ref / p_up15_wf), ref = median walk-forward squeeze odds of 2019-21 picks
                   (known before the test window), so high-squeeze-odds names get smaller stakes
  cap     none / 30% / 50% / 100%: buy-to-cover stop at entry x (1 + cap). A day that opens above the stop exits at
          that open (gap through); otherwise a high above the stop exits at the stop plus 2% slippage.
  holds 5 and 10 days. 2 x 4 x 2 = 16 versions (the flat/none pair is the base rule), all logged as trials.

Test window: Dec 2021 to 28 Nov 2025 with real IBKR fees where known (fee model otherwise). Dec 2025 on is SEEN
(final-year lock) and only reported. 2019-21 (meme year, estimated fees only) is a stress check.
Pre-stated bar for "better than the base rule": in the test window the deposit account (GBP 2k from Jan 2022 plus
GBP 250 a month) ends higher AND its worst fall is at least 5 points smaller, AND per-trade net is not more than
0.5 points lower; and the 2019-21 worst fall is no worse. Anything that clears it goes to the research loop as a
candidate, never straight into the bot.

Usage: python -I research/movers/crash_short_tail.py <raw IBKR fee pull .csv.gz (fee_close column)>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_short_audit as A  # noqa: E402
import crash_short_realfee as R  # noqa: E402

cb = A.cb
from crash_short_account import FX, GBP, side_cost  # noqa: E402
from crash_short_price import SPREAD, margin  # noqa: E402

CAPS = (None, 0.30, 0.50, 1.00)
SIZINGS = ("flat", "squeeze")
SLIP = 0.02
MAX_OPEN = 5
TEST = ("2021-12-10", "2025-11-28")


def simulate(Bk, picks, hold, cap, start, end, dep_gbp=250.0):
    """Account: GBP 2k at start plus dep_gbp each new month; one new short a day, max 5 open, no stacking,
    FINRA 4210 margin, Tiered fees + spread, daily borrow from the pick's fee. Returns trades, curve, paid in."""
    C, O, H, RC, dates = (Bk[k] for k in ("C", "O", "H", "RC", "dates"))
    days = np.flatnonzero((dates >= pd.Timestamp(start)) & (dates <= pd.Timestamp(end)))
    by_t = {t: g for t, g in picks.groupby("t")}
    eq, paid, lastm = GBP * FX, GBP, None
    open_pos, trades, curve = [], [], []

    def close(p, t, exit_raw, why):
        nonlocal eq
        k = t - p["t_in"] + 1
        cost = side_cost(p["sh"], exit_raw, sell=False) + SPREAD[p["tier"]] * p["sh"] * exit_raw
        pnl = p["sh"] * (p["ep"] - exit_raw) - p["cost_in"] - cost - p["fee"] * p["sh"] * p["ep"] * k / 252
        eq += pnl
        trades.append(dict(entry_date=dates[p["t_in"]].date(), symbol=p["sym"], w=p["w"], why=why,
                           pnl_gbp=pnl / FX, pnl_pct=pnl / (p["sh"] * p["ep"])))

    for t in days:
        mth = (dates[t].year, dates[t].month)
        if lastm is not None and mth != lastm:
            eq += dep_gbp * FX
            paid += dep_gbp
        lastm = mth
        g = by_t.get(t - 1)
        if g is not None:
            for r in g.itertuples():
                if len(open_pos) >= MAX_OPEN or any(p["n"] == r.n for p in open_pos) or not np.isfinite(O[t, r.n]):
                    continue
                f = RC[t, r.n] / C[t, r.n]
                ep = O[t, r.n] * f
                equity_now = eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) for p in open_pos)
                sh = np.floor(0.05 * r.w * equity_now / ep)
                if sh < 1:
                    continue
                need = sum(margin(p["sh"], p["mark"] * p["f"]) for p in open_pos) + max(margin(sh, ep), 0.5 * sh * ep)
                if need > equity_now:
                    continue
                open_pos.append(dict(t_in=t, n=r.n, sym=r.symbol, f=f, ep=ep, sh=sh, w=r.w, tier=int(r.band),
                                     fee=float(r.fee_use), mark=O[t, r.n],
                                     cost_in=side_cost(sh, ep, sell=True) + SPREAD[int(r.band)] * sh * ep))
                break
        still = []
        for p in open_pos:
            n, f = p["n"], p["f"]
            if cap is not None:
                stop = p["ep"] * (1 + cap)
                if t > p["t_in"] and np.isfinite(O[t, n]) and O[t, n] * f >= stop:
                    close(p, t, O[t, n] * f, "gap stop")
                    continue
                if np.isfinite(H[t, n]) and H[t, n] * f >= stop:
                    close(p, t, stop * (1 + SLIP), "stop")
                    continue
            if np.isfinite(C[t, n]):
                p["mark"] = C[t, n]
            if t - p["t_in"] + 1 >= hold:
                close(p, t, p["mark"] * f, "time")
            else:
                still.append(p)
        open_pos = still
        curve.append((dates[t], (eq + sum(p["sh"] * (p["ep"] - p["mark"] * p["f"]) - p["cost_in"] for p in open_pos)) / FX))
    return pd.DataFrame(trades), pd.Series(dict(curve)), paid


def main():
    fees = R.load_fees(sys.argv[1])
    base = pd.read_parquet(A.OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = A.ad.load_shared(30)
    u["t"] = p["close"].index.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    u = cb.attach_short_data(u)
    m, _, _ = cb.fee_model(u)
    u["fee_est"] = np.expm1(m.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
    dates = p["close"].index
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), H=p["high"].to_numpy("float64"),
              RC=p["rclose"].to_numpy("float64"), dates=dates)

    q1 = A.picks(u, k=1)
    ref = float(q1[(q1.date >= "2019-01-01") & (q1.date <= "2021-12-09")].p_up15_wf.median())
    print(f"ref squeeze odds (median of 2019-21 top picks): {ref:.3f}")
    rows, trial_lines = [], []
    for hold in (5, 10):
        q3 = R.attach_real(A.picks(u, k=3), fees, dates, hold)
        q3["fee_use"] = q3.fee_real.fillna(q3.fee_est)
        for sizing in SIZINGS:
            q = q3.copy()
            q["w"] = 1.0 if sizing == "flat" else np.minimum(1.0, ref / q.p_up15_wf.clip(lower=1e-4))
            for cap in CAPS:
                res = {}
                for name, a, b, start in (("test Dec21-Nov25", *TEST, "2022-01-01"),
                                          ("stress 2019-21 (est fees)", "2019-01-01", "2021-12-09", "2019-07-01"),
                                          ("seen Dec25 on", "2025-11-29", "2099-01-01", "2025-12-01")):
                    qq = q if name.startswith(("test", "seen")) else q.assign(fee_use=q.fee_est)
                    tr, cv, paid = simulate(Bk, qq, hold, cap, start, b)
                    dd = float((cv / cv.cummax() - 1).min()) if len(cv) else np.nan
                    res[name] = dict(trades=len(tr), per_trade=float(tr.pnl_pct.mean()) if len(tr) else np.nan,
                                     worst_trade=float(tr.pnl_pct.min()) if len(tr) else np.nan,
                                     stops=int(tr.why.str.contains("stop").sum()) if len(tr) else 0,
                                     end=float(cv.iloc[-1]) if len(cv) else np.nan, paid=paid, worst_fall=dd)
                    rows.append(dict(hold=hold, sizing=sizing, cap="none" if cap is None else f"{cap:.0%}", period=name, **res[name]))
                trial_lines.append((hold, sizing, cap, res))
    t = pd.DataFrame(rows)
    pd.set_option("display.width", 250)
    print(t.round(4).to_string(index=False))
    t.to_csv(A.OUT / "tail_control.csv", index=False)

    # verdicts against the base rule (flat, no cap) of the same hold
    out = []
    for hold, sizing, cap, res in trial_lines:
        b = next(r for h, s, c, r in trial_lines if h == hold and s == "flat" and c is None)
        x, bx = res["test Dec21-Nov25"], b["test Dec21-Nov25"]
        st, bst = res["stress 2019-21 (est fees)"], b["stress 2019-21 (est fees)"]
        if sizing == "flat" and cap is None:
            verdict = "BASE"
        else:
            ok = (x["end"] > bx["end"] and x["worst_fall"] >= bx["worst_fall"] + 0.05
                  and x["per_trade"] >= bx["per_trade"] - 0.005 and st["worst_fall"] >= bst["worst_fall"])
            verdict = "BETTER (candidate for the research loop)" if ok else "FAIL"
        settings = f"hold {hold}, sizing {sizing}, cap {'none' if cap is None else f'{cap:.0%}'}"
        print(f"{settings}: {verdict}")
        out.append(dict(date="2026-12-12", idea="crash-odds short squeeze-tail control", settings=settings,
                        verdict=verdict, source="movers lab, crash_short_tail.py",
                        test_end_gbp=round(x["end"]), test_worst_fall=round(x["worst_fall"], 3),
                        test_per_trade=round(x["per_trade"], 4)))
    Path(A.OUT / "tail_trials.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__" and len(sys.argv) == 2:
    main()
