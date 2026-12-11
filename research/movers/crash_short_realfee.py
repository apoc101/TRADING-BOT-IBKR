"""Re-run the crash-odds short on REAL IBKR borrow fees (James's PC pull, 8 Dec 2026, ibkr_borrow_pull.py).

Pre-stated (trials.jsonl): same base rule as the audit ($5+, $3m+/day, top-1 walk-forward crash odds >= 3%, next open,
5- and 10-day holds, no repeats). Only the borrow input changes: the mean IBKR fee over the holding days, from the
historical FEE_RATE bars, where the stock has history; else the old estimate (flagged). Reports coverage, real vs
estimated fee on the same picks, net per trade by period, the GBP 2k account and James's deposit benchmark.
Fee history starts Dec 2021 and covers only names IBKR still lists (delisted names keep the estimate).
Usage: python -I research/movers/crash_short_realfee.py <path to ibkr_fee_history.csv.gz>
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_short_audit as A  # noqa: E402

cb, en, ad, SPREAD = A.cb, A.en, A.ad, A.SPREAD


def load_fees(path: str) -> pd.DataFrame:
    f = pd.read_csv(path)
    f["date"] = pd.to_datetime(f["date"].astype(str).str[:10])
    f = f.dropna(subset=["fee_close"])
    # Checked 8 Dec 2026 against IBKR's FTP file on the same day for 1,256 names: FTP feerate (% a year) is
    # 99.8x the FEE_RATE bar, so the bars are a FRACTION a year (AAL 0.0041 = 0.41%). No conversion needed.
    unit = 1.0
    f["fee"] = f.fee_close * unit
    return f[["symbol", "date", "fee"]]


def attach_real(q: pd.DataFrame, fees: pd.DataFrame, dates: pd.DatetimeIndex, hold: int) -> pd.DataFrame:
    q = q.copy()
    by = {s: g.set_index("date").fee.sort_index() for s, g in fees.groupby("symbol")}
    real = []
    for r in q.itertuples():
        s = by.get(r.symbol)
        if s is None or r.t + 1 >= len(dates):
            real.append(np.nan); continue
        a, b = dates[r.t + 1], dates[min(r.t + hold, len(dates) - 1)]
        w = s.loc[a:b]
        if len(w) == 0:
            w = s.loc[:a].tail(1)
            if len(w) and (a - w.index[-1]).days > 7:
                w = w.iloc[0:0]
        real.append(w.mean() if len(w) else np.nan)
    q["fee_real"] = real
    return q


def main():
    fees = load_fees(sys.argv[1])
    base = pd.read_parquet(A.OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2019-01-01")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = ad.load_shared(30)
    # crash_base.parquet stores panel row/column positions from the day it was built; the shared panel grows
    # (new listings shift columns), so re-map t and n by date and symbol every time.
    u["t"] = p["close"].index.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    u = cb.attach_short_data(u)
    m, _, _ = cb.fee_model(u)
    u["fee_est"] = np.expm1(m.predict(u[cb.FEE_FEATS].to_numpy("float32"))) / 100
    u["tc"] = en.fees_pct(u.raw_close.values, usd=250.0) + 2 * u.band.map(SPREAD).values
    dates = p["close"].index
    rows = []
    for hold in (5, 10):
        q = A.no_repeat(A.picks(u), hold)
        q = q[q.date >= "2021-12-10"]
        q = attach_real(q, fees, dates, hold)
        q["fee_use"] = q.fee_real.fillna(q.fee_est)
        q["net_est"] = q[f"gross{hold}"] - q.tc - q.fee_est * hold / 252
        q["net_real"] = q[f"gross{hold}"] - q.tc - q.fee_use * hold / 252
        cov = q.fee_real.notna().mean()
        both = q[q.fee_real.notna()]
        print(f"\nhold {hold}: picks {len(q)}, real fee coverage {cov:.0%}; on covered picks mean fee real {both.fee_real.mean():.0%} vs est {both.fee_est.mean():.0%}, median real {both.fee_real.median():.0%} vs est {both.fee_est.median():.0%}; real fee >100%/yr on {(both.fee_real > 1).mean():.0%}")
        for name, a, b in [("Dec 2021-Nov 2025", "2021-12-10", "2025-11-28"), ("Dec 2025 on (seen)", "2025-11-29", "2099")]:
            g = q[(q.date >= a) & (q.date <= b)]
            for col in ("net_est", "net_real"):
                s = A.stats(g[col])
                rows.append(dict(hold=hold, period=name, fees=col, **s,
                                 years=" ".join(f"{y}:{v:+.1%}" for y, v in g.groupby(g.date.dt.year)[col].mean().items())))
            gc = g[g.fee_real.notna()]
            rows.append(dict(hold=hold, period=name, fees="net_real, covered picks only", **A.stats(gc["net_real"])))
        q.to_csv(A.OUT / f"realfee_picks_{hold}.csv", index=False)
    t = pd.DataFrame(rows)
    print("\n", t.round(4).to_string(index=False))
    t.to_csv(A.OUT / "realfee_summary.csv", index=False)

    # accounts: GBP 2k from 2023 (and James's deposit benchmark), real fee where known
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"), dates=dates)
    import crash_short_deposits as D  # noqa: E402  (same run_acct with a monthly deposit)
    run_dep = D.make_run_dep("2023-01-01")
    for hold in (5, 10):
        q3 = A.picks(u, k=3)
        q3 = attach_real(q3, fees, dates, hold)
        for lab, fcol in (("estimated fees", "fee_est"), ("real IBKR fees", None)):
            qq = q3.copy()
            if fcol is None:
                qq["fee_est"] = qq.fee_real.fillna(qq.fee_est)
            for dep in (0.0, 250.0):
                tr, cv, d = run_dep(Bk, qq, hold, dep)
                print(f"account hold {hold}, {lab}, deposit £{dep:.0f}/m: end £{cv.iloc[-1]:,.0f} (paid in £{d:,.0f}), "
                      f"Nov 2025 £{cv[:'2025-11-28'].iloc[-1]:,.0f}, worst fall {(cv / cv.cummax() - 1).min():.0%}")


if __name__ == "__main__" and len(sys.argv) == 2:
    main()


def caps(fee_path: str):
    """Pre-stated 8 Dec: skip picks whose real IBKR fee ON THE DECISION DAY is above a cap (known at entry);
    either take the next-ranked name (of the top 3) or skip the day. Trade level, 5 and 10 days, plus accounts."""
    fees = load_fees(fee_path)
    base = pd.read_parquet(A.OUT / "crash_base.parquet")
    u = base[(base.dv20 >= 3e6) & (base.raw_close >= 5) & (base.symbol != "TJX") & (base.date >= "2021-12-10")].copy()
    u["band"] = np.where(u.dv20 >= 20e6, 2, 1)
    p = ad.load_shared(30)
    u["t"] = p["close"].index.get_indexer(u.date)
    u["n"] = pd.Index(p["close"].columns).get_indexer(u.symbol)
    u = u[(u.t >= 0) & (u.n >= 0)].copy()
    dates = p["close"].index
    u["tc"] = en.fees_pct(u.raw_close.values, usd=250.0) + 2 * u.band.map(SPREAD).values
    f = fees.sort_values("date")
    uu = u.sort_values("date")
    uu = pd.merge_asof(uu, f.rename(columns={"fee": "fee_t"}).astype({"date": "datetime64[ns]"}),
                       left_on=uu.date.astype("datetime64[ns]"), right_on="date", by="symbol",
                       direction="backward", tolerance=pd.Timedelta(days=7), suffixes=("", "_f"))
    u = uu.drop(columns=[c for c in uu.columns if c.startswith("key_") or c == "date_f"])
    import crash_short_deposits as D
    run_dep = D.make_run_dep("2023-01-01")
    Bk = dict(C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"), dates=dates)
    out = []
    for hold in (5, 10):
        for cap in (None, 3.0, 2.0, 1.0, 0.5):
            for mode in (("next", "skip") if cap else ("none",)):
                q3 = A.picks(u, k=3)
                if cap is not None:
                    ok = q3.fee_t.isna() | (q3.fee_t <= cap)
                    if mode == "skip":
                        top = q3.groupby("t").head(1)
                        q3 = top[ok.loc[top.index]]
                    else:
                        q3 = q3[ok]
                q1 = A.no_repeat(q3.groupby("t").head(1), hold)
                q1 = attach_real(q1, fees, dates, hold)
                net = q1[f"gross{hold}"] - q1.tc - q1.fee_real.fillna(q1.fee_t).fillna(1.0) * hold / 252
                g = net[(q1.date <= "2025-11-28")]
                acc = q3.copy()
                acc = attach_real(acc, fees, dates, hold)
                acc["fee_est"] = acc.fee_real.fillna(acc.fee_t).fillna(1.0)
                tr, cv, d = run_dep(Bk, acc, hold, 250.0)
                out.append(dict(hold=hold, cap=cap, mode=mode, n=len(g), net=g.mean(), win=(g > 0).mean(),
                                years=" ".join(f"{y}:{v:+.1%}" for y, v in g.groupby(q1.date[g.index].dt.year).mean().items()),
                                seen_n=int((q1.date > "2025-11-28").sum()), seen_net=net[q1.date > "2025-11-28"].mean(),
                                dep_end=cv.iloc[-1], dep_nov25=cv[:"2025-11-28"].iloc[-1], worst_fall=(cv / cv.cummax() - 1).min()))
                print(out[-1], flush=True)
    t = pd.DataFrame(out)
    print("\n", t.round(4).to_string(index=False))
    t.to_csv(A.OUT / "realfee_caps.csv", index=False)


if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[2] == "caps":
    caps(sys.argv[1])
