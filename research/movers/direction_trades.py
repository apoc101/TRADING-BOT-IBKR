"""The crash-prone in-play short, trade by trade (James, 5 Dec 2026: stops, borrow, confidence, margin, examples).

Rule (from direction_check.py): each day, among liquid in-play names ($5+, $3m+/day), short the 3 with the
lowest direction score (boosted trees trained on 2017-21 only), at the next open, cover at the close 5
sessions later. Test period 2022 to 28 Nov 2025; the locked holdout (Dec 2025 on) is not read.

Outputs (MOVERS_CACHE, default ~/.cache/movers):
  crash_short_trades.csv   every test trade with its reasons, model odds, worst move against, result
  crash_short_stops.csv    stop-loss variants
  crash_short_borrow.csv   result at borrow fees from 3% to 300% a year
  crash_short_confidence.csv  result by score strength (daily rank and score band)
  crash_short_account.csv  margin-account simulation ($2,500, fixed % per trade, max open shorts)
  crash_short_live.csv     today's candidates with Alpaca shortable / easy-to-borrow flags
Usage: python -I research/movers/direction_trades.py
"""
from __future__ import annotations

import json
import os
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402

HOLD = 5
STOPS = (None, 0.15, 0.25, 0.40, 0.60)
STOP_SLIP = 0.01          # extra 1% on a stop fill (squeezes run through stops)
BORROW = {2: 0.03, 1: 0.10}  # base case a year: $20m+/day, $3m-20m/day


def alpaca_assets():
    key, sec = os.environ.get("APCA_API_KEY_ID"), os.environ.get("APCA_API_SECRET_KEY")
    if not key:
        return None
    req = urllib.request.Request("https://paper-api.alpaca.markets/v2/assets?status=active&asset_class=us_equity",
                                 headers={"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec})
    with urllib.request.urlopen(req, timeout=60) as r:
        return pd.DataFrame(json.load(r))


def reasons(row):
    bits = []
    if np.isfinite(row.since_spike):
        bits.append(f"+{row.spike_size:.0%} day {int(row.since_spike)} sessions ago")
    bits.append(f"{row.dist_52w_low + 1:.1f}x its 52-week low, {row.dist_52w_high:.0%} from its high")
    bits.append(f"{row.sma50_gap:+.0%} vs 50-day")
    bits.append(f"volume {row.rvol1:.1f}x normal")
    if row.revsplit_60d > 0:
        bits.append("reverse split in last 60 days")
    if row.k8_dilution_20d > 0:
        bits.append(f"{int(row.k8_dilution_20d)} share-sale 8-K(s) in 20 days")
    if row.k8_agreement_20d > 0:
        bits.append(f"{int(row.k8_agreement_20d)} agreement 8-K(s) in 20 days")
    if row.insider_buy_30d > 0:
        bits.append("insider buying in last 30 days")
    return "; ".join(bits)


def main():
    B = di.build(live=True)
    T, C, O, RC, dv, ti, ni, XM, names = (B[k] for k in ("T", "C", "O", "RC", "dv", "ti", "ni", "XM", "names"))
    up, dn, d, dates, cols, p = (B[k] for k in ("up", "dn", "d", "dates", "cols", "p"))
    H = p["high"].to_numpy("float64")
    design = d <= di.DESIGN_END
    test = (d > di.DESIGN_END) & (d <= di.TEST_END)
    live = d == dates[-1]
    from sklearn.ensemble import HistGradientBoostingClassifier
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    pu, pdn = cu.predict_proba(XM)[:, 1], cd.predict_proba(XM)[:, 1]
    sc = np.log(pu + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti, ni], dv[ti, ni]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    keep = ["since_spike", "spike_size", "dist_52w_low", "dist_52w_high", "sma50_gap", "rvol1", "ret20",
            "revsplit_60d", "k8_dilution_20d", "k8_agreement_20d", "insider_buy_30d"]
    base = pd.DataFrame({"t": ti, "n": ni, "date": d, "symbol": cols[ni], "sc": sc, "p_up15": pu, "p_down15": pdn,
                         "tier": tier, "raw_close": rc, "dollar_vol_m": dvv / 1e6})
    for k in keep:
        base[k] = XM[:, names.index(k)]
    base["rank"] = np.nan
    liq = base.tier >= 1
    base.loc[liq, "rank"] = base[liq].groupby("date")["sc"].rank(ascending=True, method="first")

    # ---- every test-period liquid in-play row, with 5-day short outcome (for confidence) ----
    tl = base[liq & test].copy()
    t0, n0 = tl.t.values, tl.n.values
    ep = O[t0 + 1, n0]
    fee = en.fees_pct(RC[t0, n0]) + 2 * np.where(tl.tier.values == 2, di.SLIP[2], di.SLIP[1])
    bor = np.vectorize(BORROW.get)(tl.tier.values) * HOLD / 252
    tl["gross_short"] = 1 - C[t0 + HOLD, n0] / ep
    tl["net_short"] = tl.gross_short - fee - bor
    tl["fee"], tl["borrow"] = fee, bor
    hi = np.max(np.stack([H[t0 + k, n0] for k in range(1, HOLD + 1)]), axis=0)
    tl["worst_against"] = hi / ep - 1
    # stops
    for s in STOPS:
        if s is None:
            continue
        stop = ep * (1 + s)
        exitp = C[t0 + HOLD, n0].copy()
        done = np.zeros(len(t0), bool)
        for k in range(1, HOLD + 1):
            o_k, h_k = O[t0 + k, n0], H[t0 + k, n0]
            gap = (~done) & (k > 1) & (o_k >= stop)
            hit = (~done) & ~gap & (h_k >= stop)
            exitp = np.where(gap, o_k * (1 + STOP_SLIP), exitp)
            exitp = np.where(hit, stop * (1 + STOP_SLIP), exitp)
            done |= gap | hit
        tl[f"net_stop{int(s * 100)}"] = 1 - exitp / ep - fee - bor
        tl[f"stopped{int(s * 100)}"] = done
    tl["entry_raw"] = ep * RC[t0, n0] / C[t0, n0]
    tl["exit_raw"] = C[t0 + HOLD, n0] * RC[t0, n0] / C[t0, n0]

    book = tl[tl["rank"] <= 3].copy().sort_values(["t", "rank"])
    print(f"test trades (bottom 3 a day): {len(book)}; base net {book.net_short.mean():+.4f}")
    # a real book would not short the same stock again while a short in it is still open
    last, keep_ = {}, []
    for r in book.itertuples():
        keep_.append(not (r.symbol in last and r.t - last[r.symbol] < HOLD))
        if keep_[-1]:
            last[r.symbol] = r.t
    book["repeat"] = ~np.array(keep_)
    for lab, x in (("every signal", book), ("no repeat shorts", book[~book.repeat]),
                   ("rank 1 only", book[book["rank"] == 1]), ("rank 1, no repeats", book[(book["rank"] == 1) & ~book.repeat])):
        v = x.net_short
        print(f"  {lab:20s} n {len(v):5d} net {v.mean():+.4f} median {v.median():+.4f} without best 1% "
              f"{v.sort_values().iloc[:int(len(v) * .99)].mean():+.4f} top-10 stocks' share of profit "
              f"{x.groupby('symbol').net_short.sum().nlargest(10).sum() / v.sum():.0%} stop40 {x.net_stop40.mean():+.4f} | "
              + " ".join(f"{y}:{m:+.1%}" for y, m in v.groupby(x.date.dt.year).mean().items()))

    # stops
    srows = []
    for s in STOPS:
        col = "net_short" if s is None else f"net_stop{int(s * 100)}"
        x = book[col]
        yrs = x.groupby(book.date.dt.year).mean()
        srows.append(dict(stop="none" if s is None else f"{int(s * 100)}% above entry", net=x.mean(), median=x.median(),
                          win=(x > 0).mean(), worst=x.min(),
                          stopped=np.nan if s is None else book[f"stopped{int(s * 100)}"].mean(),
                          years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items())))
    stops = pd.DataFrame(srows)
    print("\n== Stop losses (bottom 3, hold 5, base borrow)\n", stops.round(4).to_string(index=False))

    # borrow
    brows = []
    for rate in (0.03, 0.10, 0.25, 0.50, 1.00, 2.00, 3.00):
        for col in ("net_short", "net_stop40"):
            x = book[col] + book.borrow - rate * HOLD / 252
            brows.append(dict(borrow_a_year=f"{rate:.0%}", stop="none" if col == "net_short" else "40%", net=x.mean(),
                              median=x.median()))
    borrow = pd.DataFrame(brows)
    print("\n== Borrow fee sensitivity (every trade charged the same rate)\n", borrow.round(4).to_string(index=False))

    # confidence: by daily rank and by absolute score band
    tl["rank_band"] = pd.cut(tl["rank"], [0, 1, 2, 3, 5, 10, 20, 1e9], labels=["1", "2", "3", "4-5", "6-10", "11-20", "21+"])
    conf_r = tl.groupby("rank_band", observed=True).agg(n=("net_short", "size"), net=("net_short", "mean"),
                                                        median=("net_short", "median"), win=("net_short", lambda v: (v > 0).mean()),
                                                        p_down15_model=("p_down15", "mean"), worst_against=("worst_against", "median"))
    qs = tl.sc.quantile([0.005, 0.01, 0.02, 0.05, 0.10, 0.25, 0.5]).values
    tl["score_band"] = pd.cut(tl.sc, [-np.inf, *qs, np.inf],
                              labels=["lowest 0.5%", "0.5-1%", "1-2%", "2-5%", "5-10%", "10-25%", "25-50%", "top half"])
    conf_s = tl.groupby("score_band", observed=True).agg(n=("net_short", "size"), net=("net_short", "mean"),
                                                         median=("net_short", "median"), win=("net_short", lambda v: (v > 0).mean()),
                                                         p_down15_model=("p_down15", "mean"), worst_against=("worst_against", "median"))
    print("\n== Confidence: by daily rank (1 = most crash-prone that day)\n", conf_r.round(4).to_string())
    print("\n== Confidence: by score band across all liquid in-play test days\n", conf_s.round(4).to_string())
    # calibration of P(down 15% tomorrow)
    tt = test & liq.values
    cal = pd.DataFrame({"p": pdn[tt], "dn": dn[tt]})
    cal["bin"] = pd.qcut(cal.p, 10, labels=False, duplicates="drop")
    print("\n== Calibration: model P(down 15% tomorrow) vs what happened (test, liquid in-play)\n",
          cal.groupby("bin").agg(model=("p", "mean"), actual=("dn", "mean"), n=("p", "size")).round(4).to_string())

    # ---- account simulation: margin account, daily mark-to-market ----
    arows = []
    test_days = np.flatnonzero((dates > di.DESIGN_END) & (dates <= di.TEST_END))
    for start_eq in (2500.0,):
        for per_day in (1, 3):
            for frac in (0.05, 0.10):
                for max_open in ((5,) if per_day == 1 else (10,)):
                    for s in (None, 0.40):
                        eq, open_pos, curve = start_eq, [], []
                        cand = book[book["rank"] <= per_day].sort_values(["t", "rank"])
                        by_t = {t: g for t, g in cand.groupby("t")}
                        realised = 0.0
                        for t in test_days:
                            # exits and stops on day t
                            still = []
                            for pos in open_pos:
                                k = t - pos["t_entry"] + 1  # session number of the hold (1 = entry day)
                                o_k, h_k, c_k = O[t, pos["n"]], H[t, pos["n"]], C[t, pos["n"]]
                                exitp = None
                                if s is not None:
                                    stop = pos["ep"] * (1 + s)
                                    if k > 1 and o_k >= stop:
                                        exitp = o_k * (1 + STOP_SLIP)
                                    elif h_k >= stop:
                                        exitp = stop * (1 + STOP_SLIP)
                                if exitp is None and k >= HOLD:
                                    exitp = c_k
                                if exitp is None or not np.isfinite(exitp):
                                    if exitp is None:
                                        pos["mark"] = c_k if np.isfinite(c_k) else pos["mark"]
                                        still.append(pos)
                                        continue
                                    exitp = pos["mark"]
                                pnl = pos["size"] * (1 - exitp / pos["ep"] - pos["fee"] - pos["bor_day"] * k)
                                realised += pnl
                                eq += pnl
                            open_pos = still
                            # new entries at today's open from yesterday's signals
                            g = by_t.get(t - 1)
                            if g is not None and eq > 0:
                                for _, r in g.iterrows():
                                    if len(open_pos) >= max_open:
                                        break
                                    if any(p_["n"] == int(r.n) for p_ in open_pos):
                                        continue  # never stack a second short on a stock already shorted
                                    epx = O[t, int(r.n)]
                                    if not np.isfinite(epx):
                                        continue
                                    pos = dict(t_entry=t, n=int(r.n), ep=epx, size=eq * frac, fee=r.fee,
                                               bor_day=r.borrow / HOLD, mark=epx)
                                    # same-day stop check for the entry day
                                    open_pos.append(pos)
                                    if s is not None and H[t, pos["n"]] >= epx * (1 + s):
                                        pnl = pos["size"] * (1 - (1 + s) * (1 + STOP_SLIP) - pos["fee"] - pos["bor_day"])
                                        eq += pnl
                                        open_pos.pop()
                            mtm = sum(p_["size"] * (1 - p_["mark"] / p_["ep"]) for p_ in open_pos)
                            short_val = sum(p_["size"] * p_["mark"] / p_["ep"] for p_ in open_pos)
                            curve.append((dates[t], eq + mtm, short_val))
                        cv = pd.DataFrame(curve, columns=["date", "equity", "short_value"]).set_index("date")
                        e = cv.equity
                        yrs = (e.index[-1] - e.index[0]).days / 365.25
                        cagr = (e.iloc[-1] / start_eq) ** (1 / yrs) - 1 if e.iloc[-1] > 0 else -1
                        dd = (e / e.cummax() - 1).min()
                        lev = (cv.short_value / e.clip(lower=1)).max()
                        yr = e.resample("YE").last().pct_change()
                        yr.iloc[0] = e.resample("YE").last().iloc[0] / start_eq - 1
                        arows.append(dict(start=start_eq, new_per_day=per_day, size_pct=frac, max_open=max_open,
                                          stop="none" if s is None else f"{int(s * 100)}%", end_equity=e.iloc[-1],
                                          cagr=cagr, worst_fall=dd, worst_day=e.pct_change().min(),
                                          max_short_to_equity=lev,
                                          years=" ".join(f"{i.year}:{v:+.0%}" for i, v in yr.items())))
    acct = pd.DataFrame(arows)
    print("\n== Margin account simulation, 2022 to Nov 2025 ($2,500 start, daily mark-to-market)\n",
          acct.round(3).to_string(index=False))

    # ---- examples ----
    book["reasons"] = book.apply(reasons, axis=1)
    ex_cols = ["date", "symbol", "rank", "repeat", "raw_close", "entry_raw", "exit_raw", "p_up15", "p_down15", "worst_against",
               "net_short", "net_stop40", "reasons"]
    rng = np.random.default_rng(7)
    sample = book.iloc[rng.choice(len(book), 12, replace=False)].sort_values("date")
    pd.set_option("display.width", 320, "display.max_colwidth", 200)
    print("\n== 12 random trades\n", sample[ex_cols].round({"raw_close": 2, "entry_raw": 2, "exit_raw": 2, "p_up15": 3, "p_down15": 3, "worst_against": 3, "net_short": 3, "net_stop40": 3}).to_string(index=False))
    print("\n== 6 best\n", book.nlargest(6, "net_short")[ex_cols].round({"net_short": 3, "net_stop40": 3, "worst_against": 3}).to_string(index=False))
    print("\n== 6 worst\n", book.nsmallest(6, "net_short")[ex_cols].round({"net_short": 3, "net_stop40": 3, "worst_against": 3}).to_string(index=False))

    # ---- today's candidates + borrow flags ----
    lv = base[live & liq.values].sort_values("sc").head(10).copy()
    lv["reasons"] = lv.apply(reasons, axis=1)
    allliq_today = base[live & liq.values]
    try:
        a = alpaca_assets()
    except Exception as exc:  # noqa: BLE001
        print("alpaca assets failed:", exc)
        a = None
    if a is not None:
        a = a.set_index("symbol")
        for k in ("shortable", "easy_to_borrow", "margin_requirement_short"):
            lv[k] = lv.symbol.map(a[k]) if k in a else np.nan
        etb_all = allliq_today.symbol.map(a["easy_to_borrow"]).mean()
        print(f"\nAlpaca easy-to-borrow: {etb_all:.0%} of all {len(allliq_today)} liquid in-play names today; "
              f"{lv.easy_to_borrow.mean():.0%} of the 10 most crash-prone")
        # history proxy: test-period short names that still trade, flagged today
        hist = book.drop_duplicates("symbol")
        print(f"Test-period short names still listed and easy to borrow today: "
              f"{hist.symbol.map(a['easy_to_borrow']).mean():.0%} of {hist.symbol.isin(a.index).sum()} still listed "
              f"({len(hist)} names in all)")
    print(f"\n== Most crash-prone liquid in-play names at the close of {dates[-1].date()} (not a trade list)\n",
          lv.drop(columns=["t", "n"]).round({"sc": 3, "p_up15": 3, "p_down15": 3}).to_string(index=False))

    out = di.OUT
    book.drop(columns=["t", "n"]).to_csv(out / "crash_short_trades.csv", index=False)
    stops.to_csv(out / "crash_short_stops.csv", index=False)
    borrow.to_csv(out / "crash_short_borrow.csv", index=False)
    pd.concat([conf_r.reset_index().rename(columns={"rank_band": "band"}).assign(kind="daily rank"),
               conf_s.reset_index().rename(columns={"score_band": "band"}).assign(kind="score band")]).to_csv(
        out / "crash_short_confidence.csv", index=False)
    acct.to_csv(out / "crash_short_account.csv", index=False)
    lv.drop(columns=["t", "n"]).to_csv(out / "crash_short_live.csv", index=False)


if __name__ == "__main__":
    main()
