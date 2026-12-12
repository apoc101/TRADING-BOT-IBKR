"""Forward record of the crash-prone short picks with their confidence (5 Dec 2026).

Each night, score today's liquid in-play names ($5+, $3m+/day) with the frozen 2017-21 trees and append the
top 5 by the frozen score and the top 5 by crash odds P(down 15% tomorrow) to
/mnt/project-files/movers-research/crash_forward.jsonl (one row per symbol and day, both ranks on the row).
A later run fills in the 5- and 10-day short results once the bars exist, so the link between crash odds and
profit (crash_short_score.py) gets a clean out-of-sample test. Records only: no orders, no live config.
Usage: python -I research/movers/crash_short_forward.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import engine as en  # noqa: E402
import direction as di  # noqa: E402

LEDGER = Path("/mnt/project-files/movers-research/crash_forward.jsonl")
BORROW = {2: 0.03, 1: 0.10}
TOP = 5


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
    df = pd.DataFrame({"t": ti, "n": ni, "date": d, "sc": sc, "p_down15": pdn, "p_up15": pu, "tier": tier, "raw_close": rc})
    df = df[(df.tier >= 1) & (df.date > di.TEST_END)].copy()
    df["symbol"] = cols[df.n.values]
    df = df[df.symbol != "TJX"]
    df["rank_score"] = df.groupby("t").sc.rank(method="first")
    df["rank_odds"] = df.groupby("t").p_down15.rank(ascending=False, method="first")

    old = [json.loads(x) for x in LEDGER.read_text().splitlines()] if LEDGER.exists() else []
    have = {(r["date"], r["symbol"]) for r in old}
    last_day = dates[-1]
    new = df[(df.date == last_day) & ((df.rank_score <= TOP) | (df.rank_odds <= TOP))]
    rows = old + [dict(date=str(r.date.date()), symbol=r.symbol, rank_score=int(r.rank_score), rank_odds=int(r.rank_odds),
                       sc=round(float(r.sc), 4), p_down15=round(float(r.p_down15), 4), p_up15=round(float(r.p_up15), 4),
                       tier=int(r.tier), raw_close=round(float(r.raw_close), 2))
                  for r in new.itertuples() if (str(r.date.date()), r.symbol) not in have]
    # real IBKR borrow fee (% a year) and shares available on the decision day, from the shared store (8 Dec)
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
        from tradebot.data import shortdata
        bf = shortdata.borrow(refresh=True)
        bf = bf[bf.date >= pd.Timestamp(min(r["date"] for r in rows)) - pd.Timedelta(days=7)].sort_values("date")
        for r in rows:
            if "fee_ibkr" in r:
                continue
            g = bf[(bf.symbol == r["symbol"]) & (bf.date <= pd.Timestamp(r["date"]))].tail(1)
            if len(g) and (pd.Timestamp(r["date"]) - g.date.iloc[0]).days <= 4:
                r["fee_ibkr"] = round(float(g.fee.iloc[0]), 2)
                r["avail_ibkr"] = None if pd.isna(g.available.iloc[0]) else int(g.available.iloc[0])
    except Exception as e:  # noqa: BLE001
        print(f"borrow lookup failed: {e}")
    # fill outcomes where the bars now exist (entry at the next open, cover at the close of day 5 / day 10)
    pos = {dt: i for i, dt in enumerate(dates)}
    col = {s: i for i, s in enumerate(cols)}
    for r in rows:
        t, n = pos.get(pd.Timestamp(r["date"])), col.get(r["symbol"])
        if t is None or n is None or t + 1 >= len(dates):
            continue
        ep = O[t + 1, n]
        fee = float(en.fees_pct(np.array([r["raw_close"]]))[0]) + 2 * di.SLIP[r["tier"]]
        for h in (5, 10):
            if f"net{h}" not in r and t + h < len(dates) and np.isfinite(ep) and np.isfinite(C[t + h, n]):
                r[f"net{h}"] = round(float(1 - C[t + h, n] / ep - fee - BORROW[r["tier"]] * h / 252), 4)
            if f"net{h}_realfee" not in r and r.get("fee_ibkr") is not None and t + h < len(dates) \
                    and np.isfinite(ep) and np.isfinite(C[t + h, n]):
                r[f"net{h}_realfee"] = round(float(1 - C[t + h, n] / ep - fee - r["fee_ibkr"] / 100 * h / 252), 4)
    LEDGER.write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{last_day.date()}: +{len(rows) - len(old)} picks; ledger {len(rows)} rows; "
          f"with 5-day result {sum('net5' in r for r in rows)}")
    print(new.sort_values("rank_odds")[["symbol", "rank_score", "rank_odds", "p_down15", "p_up15", "raw_close"]]
          .round(4).to_string(index=False))


if __name__ == "__main__":
    main()
