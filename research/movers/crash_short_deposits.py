"""Benchmark James set on 5 Dec 2026: GBP 2k from 1 Jan 2023 plus GBP 250 on the first trading day of each month,
crash-odds short base rule (top-1 walk-forward odds >=3%, $5+, $3m+/day, next open, 5% of equity, max 5 open),
IBKR Tiered, estimated per-stock borrow. Result: end GBP 36,825 on 4 Dec 2026 (paid in 13,750), worst fall 26%.
Usage: python -I research/movers/crash_short_deposits.py
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_short_audit as A  # noqa: E402

cb = A.cb


def make_run_dep(start="2023-01-01"):
    """crash_short_borrow.run_acct plus a monthly deposit on the first trading day of each month."""
    src = inspect.getsource(cb.run_acct)
    src = src.replace("def run_acct(Bk, picks, hold):", "def run_dep(Bk, picks, hold, dep_gbp=250.0):")
    src = src.replace("    for t in days:\n", "    deposited = GBP\n    lastm = None\n    for t in days:\n        mth = (dates[t].year, dates[t].month)\n        if lastm is not None and mth != lastm:\n            eq += dep_gbp * FX; deposited += dep_gbp\n        lastm = mth\n")
    src = src.replace("    return pd.DataFrame(trades), pd.Series(dict(curve))", "    return pd.DataFrame(trades), pd.Series(dict(curve)), deposited")
    ns = vars(cb).copy()
    ns["START"] = pd.Timestamp(start)
    exec(src, ns)
    return ns["run_dep"]


def main():
    run_dep = make_run_dep()
    base = pd.read_parquet(A.OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = A.ad.load_shared(30)
    # crash_base.parquet stores panel row/column positions from the day it was built; the shared panel grows
    # (new listings shift columns), so re-map t and n by date and symbol every time.
    u["t"] = p["close"].index.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    u = cb.attach_short_data(u)
    m, _, _ = cb.fee_model(u)
    u["fee_est"] = np.expm1(m.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"), dates=p["close"].index)
    q = A.picks(u, k=3)
    for hold in (5, 10):
        for dep in (0.0, 250.0):
            tr, cv, d = run_dep(Bk, q, hold, dep)
            print(f"\nhold {hold} deposit {dep}: end £{cv.iloc[-1]:,.0f} on {cv.index[-1].date()}, deposited £{d:,.0f}, gain £{cv.iloc[-1]-d:,.0f}, worst fall {(cv/cv.cummax()-1).min():.0%}, trades {len(tr)}")
            print("  value end Nov 2025:", round(cv[:"2025-11-28"].iloc[-1]), " year-ends:", {i.year: round(v) for i, v in cv.resample("YE").last().items()})
            print("  worst trade:", tr.loc[tr.pnl_gbp.idxmin(), ["entry_date", "symbol", "pnl_gbp"]].tolist())


if __name__ == "__main__":
    main()
