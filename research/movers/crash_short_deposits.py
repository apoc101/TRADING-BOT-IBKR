"""Benchmark James set on 5 Dec 2026: GBP 2k from 1 Jan 2023 plus GBP 250 on the first trading day of each month,
crash-odds short base rule (top-1 walk-forward odds >=3%, $5+, $3m+/day, next open, 5% of equity, max 5 open),
IBKR Tiered, estimated per-stock borrow. Result: end GBP 36,825 on 4 Dec 2026 (paid in 13,750), worst fall 26%.
Usage: python -I research/movers/crash_short_deposits.py
"""
sys.path.insert(0, "/home/user/trading-bot-ibkr/research/movers")
import numpy as np, pandas as pd
import crash_short_audit as A
cb = A.cb
src = inspect.getsource(cb.run_acct)
src = src.replace("def run_acct(Bk, picks, hold):", "def run_dep(Bk, picks, hold, dep_gbp=250.0):")
src = src.replace("    for t in days:\n", "    deposited = GBP\n    lastm = None\n    for t in days:\n        mth = (dates[t].year, dates[t].month)\n        if lastm is not None and mth != lastm:\n            eq += dep_gbp * FX; deposited += dep_gbp\n        lastm = mth\n")
src = src.replace("    return pd.DataFrame(trades), pd.Series(dict(curve))", "    return pd.DataFrame(trades), pd.Series(dict(curve)), deposited")
ns = vars(cb).copy(); exec(src, ns); run_dep = ns["run_dep"]
en, ad, SPREAD = A.en, A.ad, A.SPREAD
base = pd.read_parquet(A.OUT / "crash_base.parquet")
u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
u = cb.attach_short_data(u)
m, _, _ = cb.fee_model(u)
u["fee_est"] = np.expm1(m.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
p = ad.load_shared(30)
Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"), dates=p["close"].index)
ns["START"] = pd.Timestamp("2023-01-01")
q = A.picks(u, k=3)
for hold in (5, 10):
    for dep in (0.0, 250.0):
        tr, cv, d = run_dep(Bk, q, hold, dep)
        # deposits through each date for profit-by-year
        print(f"\nhold {hold} deposit {dep}: end £{cv.iloc[-1]:,.0f} on {cv.index[-1].date()}, deposited £{d:,.0f}, gain £{cv.iloc[-1]-d:,.0f}, worst fall {(cv/cv.cummax()-1).min():.0%}, trades {len(tr)}")
        nov = cv[:"2025-11-28"].iloc[-1]
        print("  value end Nov 2025:", round(nov), " year-ends:", {i.year: round(v) for i, v in cv.resample('YE').last().items()})
        print("  worst trade:", tr.loc[tr.pnl_gbp.idxmin(), ["entry_date","symbol","pnl_gbp"]].tolist())
