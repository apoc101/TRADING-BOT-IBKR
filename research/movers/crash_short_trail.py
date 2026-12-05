"""Trailing / profit-lock exits for the crash-prone in-play short (James, 5 Dec 2026).

Question: instead of always covering at the close of session 5, can a stop that follows the price down once the
short is in profit capture more of the collapse and react faster?

Test years only (2022 to 28 Nov 2025, from crash_short_trades.csv written by direction_trades.py); the Dec 2025+
holdout is NOT used to pick an exit.

Exit rules (daily bars; conservative ordering: the stop for day k uses lows up to day k-1, so a same-day
low-then-high is never assumed to help):
  fixed      cover at the close of session H (H = 5, 10, 20)
  trail      once the lowest low since entry is at least A% below entry (A = 0, 10, 20), keep a buy-stop at
             lowest low x (1 + W) (W = 10%, 20%, 30%); a gap above the stop fills at the open; else cover at H
  target     cover when the low reaches T% below entry (T = 20%, 30%), else at H
  news       cover at the first open after a new SEC 8-K is accepted during the hold (any 8-K, or only "good news"
             types: 1.01 agreement, 2.02 results, 7.01/8.01 news/PR, with no 3.02 share sale); a filing between the
             signal close and the entry open cancels the trade. (Crawler/Alpaca headlines start Apr 2026, inside
             the holdout, so 8-Ks stand in for "a positive catalyst arrives".)
Stop fills get an extra 1% slippage. Fees/spread as in direction_trades.py; borrow charged per session held.
Usage: python -I research/movers/crash_short_trail.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autolab import data as ad  # noqa: E402

OUT = Path.home() / ".cache" / "movers"
SLIP_STOP = 0.01
BORROW = {2: 0.03, 1: 0.10}


def main():
    p = ad.load_shared(30)
    dates, cols = p["close"].index, list(p["close"].columns)
    O, H, L, C = (p[k].to_numpy("float64") for k in ("open", "high", "low", "close"))
    tr = pd.read_csv(OUT / "crash_short_trades.csv", parse_dates=["date"])
    tr["t"] = dates.get_indexer(tr.date)
    ci = {s: j for j, s in enumerate(cols)}
    tr["n"] = tr.symbol.map(ci)
    tr = tr[(tr.t >= 0) & tr.n.notna()].copy()
    tr["n"] = tr.n.astype(int)
    t0, n0 = tr.t.values, tr.n.values
    ep = O[t0 + 1, n0]
    cost = tr.fee.values  # round-trip fees + spread (fraction)
    rate = np.vectorize(BORROW.get)(tr.tier.values)

    # first open after each new 8-K, as a session number k counted from the signal day (k=1 = entry open)
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    k8["ny"] = pd.to_datetime(k8.accepted).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    k8 = k8[k8.ticker.isin(set(tr.symbol))]
    items = k8["items"].fillna("")
    k8["good"] = items.str.contains(r"1\.01|2\.02|7\.01|8\.01") & ~items.str.contains(r"3\.02")
    day = k8.ny.dt.normalize()
    di_ = dates.searchsorted(day.values)
    after_open = (di_ < len(dates)) & (dates[np.minimum(di_, len(dates) - 1)] == day.values) & \
        ((k8.ny.dt.hour * 60 + k8.ny.dt.minute) >= 570).values
    k8["open_idx"] = di_ + after_open.astype(int)
    m = tr[["t", "symbol"]].reset_index().merge(k8[["ticker", "ny", "good", "open_idx"]], left_on="symbol", right_on="ticker")
    sig_close = pd.to_datetime(dates[m.t.values]) + pd.Timedelta(hours=16)
    m = m[m.ny.values > sig_close.values]
    m["k"] = m.open_idx - m.t
    news_k = {}
    for lab, mm in (("any", m), ("good", m[m.good])):
        first = mm.groupby("index").k.min()
        news_k[lab] = tr.index.map(first).to_numpy(dtype="float64")

    def simulate(kind, Hmax, A=0.0, W=0.0, Tgt=0.0):
        if kind.startswith("news"):
            kk = news_k[kind.split("_")[1]]
            skip = kk == 1
            use = (kk >= 2) & (kk <= Hmax)
            kidx = np.where(use, kk, Hmax).astype(int)
            exitp = np.where(use, O[t0 + kidx, n0], C[t0 + Hmax, n0])
            net = 1 - exitp / ep - cost - rate * kidx / 252
            net[skip] = np.nan
            return net, kidx
        exitp = np.full(len(t0), np.nan)
        held = np.full(len(t0), Hmax)
        low = np.full(len(t0), np.inf)
        done = np.zeros(len(t0), bool)
        for k in range(1, Hmax + 1):
            o, h, lo, c = O[t0 + k, n0], H[t0 + k, n0], L[t0 + k, n0], C[t0 + k, n0]
            if kind == "trail":
                armed = np.isfinite(low) & (low <= ep * (1 - A))
                stop = low * (1 + W)
                gap = ~done & armed & (k > 1) & (o >= stop)
                hit = ~done & armed & ~gap & (h >= stop)
                exitp = np.where(gap, o * (1 + SLIP_STOP), np.where(hit, stop * (1 + SLIP_STOP), exitp))
                held = np.where(gap | hit, k, held)
                done |= gap | hit
            elif kind == "target":
                tgt = ep * (1 - Tgt)
                gap = ~done & (k > 1) & (o <= tgt)
                hit = ~done & ~gap & (lo <= tgt)
                exitp = np.where(gap, o, np.where(hit, tgt, exitp))
                held = np.where(gap | hit, k, held)
                done |= gap | hit
            low = np.fmin(low, np.where(np.isfinite(lo), lo, np.inf))
            if k == Hmax:
                exitp = np.where(done, exitp, c)
        net = 1 - exitp / ep - cost - rate * held / 252
        return net, held

    rows = []
    variants = [("fixed", h, 0, 0, 0) for h in (5, 10, 20)]
    variants += [("trail", h, a, w, 0) for h in (5, 10, 20) for a in (0.0, 0.10, 0.20) for w in (0.10, 0.20, 0.30)]
    variants += [("target", h, 0, 0, t) for h in (5, 10, 20) for t in (0.20, 0.30)]
    variants += [(k, h, 0, 0, 0) for k in ("news_any", "news_good") for h in (5, 10)]
    books = {"rank 1, no repeats": (tr["rank"] == 1) & ~tr.repeat, "bottom 3, no repeats": ~tr.repeat}
    for kind, h, a, w, tg in variants:
        net, held = simulate(kind, h, a, w, tg)
        for bname, m in books.items():
            x = pd.Series(net[m.values], index=tr.date.values[m.values]).dropna()
            yrs = x.groupby(x.index.year).mean()
            label = {"fixed": f"cover at close of day {h}",
                     "trail": f"trail {w:.0%} above lowest low once {a:.0%} in profit, max {h} days",
                     "target": f"take profit at -{tg:.0%}, max {h} days",
                     "news_any": f"cover after any new 8-K, max {h} days",
                     "news_good": f"cover after a 'good news' 8-K, max {h} days"}[kind]
            rows.append(dict(book=bname, exit=label, kind=kind, max_days=h, n=len(x), net=x.mean(), median=x.median(),
                             win=(x > 0).mean(), without_best_1pct=x.sort_values().iloc[:int(len(x) * .99)].mean(),
                             avg_days=held[m.values].mean(), worst_year=yrs.min(),
                             years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items())))
    base5, _ = simulate("fixed", 5)
    for lab in ("any", "good"):
        kk = news_k[lab]
        hit = (kk >= 1) & (kk <= 5)
        for bname, mb in books.items():
            mm = mb.values
            print(f"{bname}: {lab} 8-K during the 5-day hold on {hit[mm].mean():.0%} of trades; those trades held "
                  f"to day 5 made {np.nanmean(base5[mm & hit]):+.2%} vs {np.nanmean(base5[mm & ~hit]):+.2%} for the rest")
    res = pd.DataFrame(rows)
    res.to_csv(OUT / "crash_short_trail.csv", index=False)
    pd.set_option("display.width", 260, "display.max_colwidth", 70, "display.max_rows", 200)
    for b in books:
        print(f"\n== {b} (test 2022 to Nov 2025)")
        print(res[res.book == b].sort_values("net", ascending=False).drop(columns=["book", "kind"]).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
