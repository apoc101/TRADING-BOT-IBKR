"""Event study: does unusual after-hours + pre-market volume predict the regular session? (James, 5 Dec 2026)

Writes reports/extended_hours_study.md. Descriptive only (no settings are chosen here); the tradeable versions
go through the gates as families (ext_* in families.py).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import numpy as np
import pandas as pd

import extended
import sec_shares
from data import build_panel, funds
from engine import HOLDOUT_START, Market
from families import _memo


def features(mkt):
    def f():
        e = extended.build(mkt)
        df = mkt.df
        raw_avg = (df["volume"] * df["close"] / df["rclose"]).rolling(14, min_periods=10).mean().shift(1).to_numpy()
        ah_late = np.nan_to_num(e["ah_vol"]) - np.nan_to_num(e["ah16"])   # 17:00-20:00; the 16:00 bar holds closing prints
        ext = ah_late + np.nan_to_num(e["pm_vol"])
        ext_ratio = np.where(np.isfinite(e["pm_vol"]) | np.isfinite(e["ah_vol"]), ext / raw_avg, np.nan)
        prev_raw = df["rclose"].shift(1).to_numpy()
        pm_gap = e["pm_px"] / prev_raw - 1
        raw_open = mkt.o * mkt.rc / mkt.c
        shares = sec_shares.load(mkt)
        return {"ext_ratio": ext_ratio, "pm_gap": pm_gap, "pm_px": e["pm_px"], "raw_open": raw_open,
                "shares": shares, "cap": shares * prev_raw, "pm_vol": e["pm_vol"],
                "pm_ratio": e["pm_vol"] / raw_avg, "ah16_ratio": e["ah16"] / raw_avg}
    return _memo(mkt, "ext_features", f)


def md(t: pd.DataFrame) -> str:
    t = t.reset_index()
    head = "| " + " | ".join(map(str, t.columns)) + " |"
    sep = "|" + "---|" * len(t.columns)
    rows = ["| " + " | ".join(f"{v:.2f}" if isinstance(v, float) else str(v) for v in r) + " |" for r in t.itertuples(index=False)]
    return "\n".join([head, sep] + rows)


def share_bucket(shares):
    return pd.cut(shares, [0, 20e6, 50e6, 200e6, np.inf], labels=["<20m", "20-50m", "50-200m", ">200m"])


def main():
    mkt = Market(build_panel(7), funds())
    F = features(mkt)
    a, b = mkt.idx("2020-01-02"), mkt.idx(HOLDOUT_START)
    elig = (mkt.main | mkt.small)
    elig = np.vstack([elig[:1] & False, elig[:-1]])                     # tier known from yesterday
    ti, ni = np.nonzero(elig[a:b] & np.isfinite(F["ext_ratio"][a:b]) & np.isfinite(F["pm_gap"][a:b]))
    ti = ti + a
    nxt = lambda k: np.where(ti + k < mkt.T, mkt.c[np.minimum(ti + k, mkt.T - 1), ni], np.nan)
    d = pd.DataFrame({
        "ext": F["ext_ratio"][ti, ni], "gap": F["pm_gap"][ti, ni], "shares": F["shares"][ti, ni],
        "pm_to_open": F["raw_open"][ti, ni] / F["pm_px"][ti, ni] - 1,
        "open_to_close": mkt.c[ti, ni] / mkt.o[ti, ni] - 1,
        "open_to_3d": nxt(2) / mkt.o[ti, ni] - 1, "open_to_5d": nxt(4) / mkt.o[ti, ni] - 1,
        "pm_to_close": mkt.rc[ti, ni] / F["pm_px"][ti, ni] - 1,
    }).replace([np.inf, -np.inf], np.nan).dropna(subset=["ext", "gap", "open_to_close"])
    d = d[(d["open_to_close"].abs() < 2) & (d["pm_to_open"].abs() < 1)]
    d["ext_b"] = pd.cut(d["ext"], [0, 0.02, 0.05, 0.1, 0.25, 0.5, 1, np.inf],
                        labels=["<2%", "2-5%", "5-10%", "10-25%", "25-50%", "50-100%", ">100%"])
    d["gap_b"] = pd.cut(d["gap"], [-1, -0.10, -0.03, 0.03, 0.10, 0.25, np.inf],
                        labels=["<-10%", "-10..-3%", "flat", "+3..10%", "+10..25%", ">+25%"])
    d["sh_b"] = share_bucket(d["shares"])
    cols = ["pm_to_open", "open_to_close", "open_to_3d", "open_to_5d", "pm_to_close"]
    base = d[cols].mean()
    L = ["# After-hours + pre-market volume study (2020 to Nov 2025, holdout untouched)", "",
         f"{len(d):,} stock-days in the liquid tiers ($3m+/day, $5+, funds excluded). Extended volume = previous "
         "after-hours (17:00-20:00) + pre-market up to 09:00 New York, as a share of the stock's average daily volume. "
         "Returns are gross (before fees/spreads), in %, averaged per stock-day.", "",
         "Baseline (all stock-days): " + ", ".join(f"{c} {100 * base[c]:+.2f}" for c in cols), ""]

    def table(g, title):
        t = d.groupby(g, observed=True)[cols].agg(["mean"]).droplevel(1, axis=1) * 100
        t.insert(0, "n", d.groupby(g, observed=True).size())
        L.extend([f"## {title}", "", md(t), ""])

    table("ext_b", "By extended-hours volume")
    table(["gap_b", "ext_b"], "By pre-market gap and extended-hours volume")
    big = d[d["ext"] >= 0.25]
    if len(big):
        t = big.groupby(["gap_b", "sh_b"], observed=True)[cols].mean() * 100
        t.insert(0, "n", big.groupby(["gap_b", "sh_b"], observed=True).size())
        L.extend(["## Heavy extended volume (25%+ of a normal day) by gap and shares outstanding (SEC)", "",
                  md(t), ""])
    out = Path(__file__).parent / "reports" / "extended_hours_study.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
