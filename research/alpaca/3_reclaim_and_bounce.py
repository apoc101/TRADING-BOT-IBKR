"""The two sibling ideas from the system plan, on the same Alpaca 15-minute data and rules as the candidate.

VWAP reclaim: a 15-minute close 2.5%+ below the session VWAP (from 10:15 New York), then buy on the first later
  close back at or above the VWAP (signal by 15:00), at the next bar's open. Variant "half": first close back
  within 1.25% of the VWAP (half the drop recovered).
RSI oversold bounce: RSI(7) on 15-minute bars, counted from the day's first bar (valid from 11:15), falls
  below 25, then buy on the first close back above 30 (signal 11:15 to 15:00), at the next bar's open.
  Variant "deep": RSI below 20, back above 25.

Same as the candidate: point-in-time S&P 500, rulebook-eligible the evening before, never TJX, one trade per
stock per day per rule, sells at +1.5% / -4% / 15:45 open, also the ratchet and hold-to-close; fees 0.32%
(250 GBP trades) and 0.15% (1,000 GBP). Results split by evening score.

Data limit: only days with a 2.5%+ high-to-low range were downloaded (1b_download_signal_days.py). That covers
every reclaim (it needs the 2.5% drop first) but not RSI bounces on calmer days, so the bounce test covers the
more volatile days only.

Writes data/cache/alpaca/siblings_trades.csv and prints the tables.
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.argv = sys.argv[:1] + ["15Min"]
spec = importlib.util.spec_from_file_location("cand", HERE / "2_candidate_test.py")
cand = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cand)
D, TF = cand.D, cand.TF
COST250, COST1000 = cand.COST250, cand.COST1000


def rsi(c: np.ndarray, n: int = 7) -> np.ndarray:
    d = np.diff(c, prepend=c[0])
    up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    out = np.full(len(c), np.nan)
    if len(c) <= n:
        return out
    au, ad = up[1:n + 1].mean(), dn[1:n + 1].mean()
    for k in range(n, len(c)):
        if k > n:
            au = (au * (n - 1) + up[k]) / n
            ad = (ad * (n - 1) + dn[k]) / n
        out[k] = 100.0 if ad == 0 else 100 - 100 / (1 + au / ad)
    return out


def first_after(cond_a: np.ndarray, cond_b: np.ndarray, lo: int, hi: int, bar: np.ndarray) -> int | None:
    """Index of the first bar in [lo, hi] where cond_b holds, after cond_a has held at an earlier bar (>= lo)."""
    armed = False
    for k in range(len(bar)):
        if bar[k] > hi:
            break
        if armed and bar[k] >= lo and cond_b[k]:
            return k
        if bar[k] >= lo and cond_a[k]:
            armed = True
    return None


def symbol_trades(sym: str) -> list[dict]:
    f = D / TF / f"{sym}.parquet"
    if not f.exists() or sym not in cand.score_prev.columns or sym == "SPY":
        return []
    b = pd.read_parquet(f)
    if b.empty:
        return []
    b["date"] = b["t"].dt.tz_localize(None).dt.normalize()
    b["bar"] = ((b["t"].dt.hour * 60 + b["t"].dt.minute - 570) // 15).astype(int)
    sc, el = cand.score_prev[sym], cand.elig_prev[sym]
    out = []
    for day, g in b.groupby("date", sort=False):
        if day not in sc.index or not el.get(day, False) or not np.isfinite(sc.get(day, np.nan)):
            continue
        g = g.sort_values("bar")
        bar = g["bar"].to_numpy()
        if len(g) < 20 or bar[0] != 0 or not (np.diff(bar) == 1).all():
            continue
        o, h, l, c, v = (g[k].to_numpy(float) for k in "ohlcv")
        vw = g["vw"].to_numpy(float)
        vw = np.where(np.isfinite(vw), vw, (h + l + c) / 3)
        vwap = np.cumsum(vw * v) / np.where(np.cumsum(v) > 0, np.cumsum(v), np.nan)
        gap = (c / vwap - 1) * 100
        r7 = rsi(c, 7)
        rules = {
            "reclaim": first_after(gap <= -2.5, gap >= 0, 3, 21, bar),
            "reclaim_half": first_after(gap <= -2.5, gap >= -1.25, 3, 21, bar),
            "rsi_bounce": first_after(r7 < 25, r7 > 30, 7, 21, bar),
            "rsi_deep": first_after(r7 < 20, r7 > 25, 7, 21, bar),
        }
        for rule, i in rules.items():
            if i is None or i + 1 >= len(g):
                continue
            entry = o[i + 1]
            ro, rh, rl = o[i + 1:] / entry - 1, h[i + 1:] / entry - 1, l[i + 1:] / entry - 1
            out.append(dict(rule=rule, date=day, symbol=sym, score=float(sc[day]), buy_bar=int(bar[i + 1]),
                            r_target=cand.exit_path(ro, rh, rl, 1.5, 4.0), r_ratchet=cand.ratchet_path(ro, rh, rl, 1.5, 4.0),
                            r_close=cand.exit_path(ro, rh, rl, None, None), r_5_25=cand.exit_path(ro, rh, rl, 5.0, 2.5)))
    return out


if __name__ == "__main__":
    syms = sorted(x.stem for x in (D / TF).glob("*.parquet"))
    rows = []
    for k, s in enumerate(syms):
        rows += symbol_trades(s)
    t = pd.DataFrame(rows)
    t["year"] = t["date"].dt.year
    t.to_csv(D / "siblings_trades.csv", index=False)
    t["band"] = pd.cut(t["score"], [-1, 49.99, 69.99, 101], labels=["under 50", "50-69", "70+"])
    hold = t["date"] >= t["date"].max() - pd.DateOffset(years=1)

    def summ(g):
        return pd.Series(dict(trades=len(g), win_pct=(g.r_target > 0).mean() * 100,
                              target_before=g.r_target.mean() * 100, target_after_250=(g.r_target.mean() - COST250) * 100,
                              ratchet_after_250=(g.r_ratchet.mean() - COST250) * 100, ratchet_after_1000=(g.r_ratchet.mean() - COST1000) * 100,
                              close_after_250=(g.r_close.mean() - COST250) * 100, t5_25_after_250=(g.r_5_25.mean() - COST250) * 100,
                              t_stat=(g.r_target.mean() - COST250) / (g.r_target.std() / np.sqrt(len(g)))))

    print("\n== By rule and score (% a trade) ==")
    print(t.groupby(["rule", "band"], observed=True).apply(summ).round(2).to_string())
    print("\n== By rule, all scores ==")
    print(t.groupby("rule").apply(summ).round(2).to_string())
    print("\n== By rule, before vs last 12 months, target exit before fees ==")
    print(t.groupby(["rule", hold]).r_target.agg(["count", "mean"]).assign(mean=lambda x: x["mean"] * 100).round(3).to_string())
    print("\n== By rule and year, ratchet before fees ==")
    print(t.pivot_table(index="year", columns="rule", values="r_ratchet", aggfunc="mean").mul(100).round(2).to_string())
    for rule, g in t.groupby("rule"):
        for name, cost in [("250", COST250), ("1000", COST1000)]:
            eq = cand.account(g.assign(**{"r_1.5_4.0": g.r_ratchet}), cost)
            print(f"Account {rule} ratchet, {name} GBP fees: end {eq.iloc[-1]:.3f}x, worst fall {(eq / eq.cummax() - 1).min() * 100:.1f}%")
