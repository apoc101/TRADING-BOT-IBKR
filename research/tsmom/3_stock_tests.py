"""Volatility-adjusted momentum on S&P 500 stocks (point-in-time members), monthly.

Score = 12-month return skipping the latest month, divided by the 12-month volatility.
Time-series rule: a stock is only held while its own 12-1 month return is positive.
Hold the top N by score, sized by inverse volatility (equal risk), fully invested otherwise.
Variants add a market rule (SPY's 12-month return must be positive, else cash).
Benchmarks: SPY, equal weight of all members, and N random members with the same sizing and
the same invested share (seeded, many runs). Yahoo lacks many delisted stocks, so results lean
optimistic (survivorship bias) for the strategy and the random picks alike.
"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from engine import Costs, realized_vol, signal_days, simulate, stats, trailing_return  # noqa: E402
from tradebot.data.yahoo import CACHE, membership  # noqa: E402

PERIODS = {"design": ("2006-01-01", "2017-12-31"), "check": ("2018-01-01", "2025-11-21")}

st = pickle.load(open(CACHE / "tsmom_stocks.pkl", "rb"))
et = pickle.load(open(CACHE / "tsmom_etf.pkl", "rb"))
C = pd.concat([st["Close"], et["Close"][["SPY"]]], axis=1)
O = pd.concat([st["Open"], et["Open"][["SPY"]]], axis=1).reindex_like(C)
V = st["Volume"].reindex_like(C)
C = C.loc[:, ~C.columns.duplicated()]
O = O.loc[:, ~O.columns.duplicated()]
C = C.drop(columns=[c for c in ["TJX"] if c in C])   # never TJX
DAYS = signal_days(C.index, "M")

vol252 = realized_vol(C, 252).loc[DAYS]
vol60 = realized_vol(C, 60).loc[DAYS]
mom = trailing_return(C, 252, skip=21).loc[DAYS]
ret6 = trailing_return(C, 126, skip=21).loc[DAYS]
dollar_vol = (C * V).rolling(20).median().loc[DAYS]

m = membership()
member = pd.DataFrame(False, index=DAYS, columns=C.columns)
for _, row in m.iterrows():
    if row["ticker"] not in member:
        continue
    end = row["end_date"] if pd.notna(row["end_date"]) else DAYS[-1]
    member.loc[(DAYS >= row["start_date"]) & (DAYS <= end), row["ticker"]] = True
member["SPY"] = False
eligible = member & (C.loc[DAYS] > 5) & (dollar_vol > 10e6) & mom.notna() & vol60.notna()
spy_up = (trailing_return(C[["SPY"]], 252).loc[DAYS]["SPY"] > 0)


def weights(n=10, score="voladj", market_rule=False, abs_rule=True):
    sc = (mom / vol252) if score == "voladj" else (ret6 / vol252 if score == "6m" else mom)
    sc = sc.where(eligible)
    if abs_rule:
        sc = sc.where(mom > 0)
    w = pd.DataFrame(0.0, index=DAYS, columns=C.columns)
    for d in DAYS:
        if market_rule and not spy_up.loc[d]:
            continue
        top = sc.loc[d].dropna().nlargest(n).index
        if len(top) == 0:
            continue
        iv = 1 / vol60.loc[d, top]
        w.loc[d, top] = iv / iv.sum() * min(1.0, len(top) / n)
    return w


def random_like(w, n, seed):
    rng = np.random.default_rng(seed)
    out = pd.DataFrame(0.0, index=DAYS, columns=C.columns)
    prev = []
    for d in DAYS:
        inv = w.loc[d].sum()
        if inv == 0:
            prev = []
            continue
        pool = eligible.columns[eligible.loc[d].values]
        k = int((w.loc[d] > 0).sum())
        # keep last month's random picks that are still eligible, like a ranking keeps winners,
        # replacing the same share of names the strategy replaced
        keep_n = len(set(w.loc[d][w.loc[d] > 0].index) & set(prev_strat.get("x", [])))
        keep = [p for p in prev if p in pool][:keep_n]
        rest = rng.choice([p for p in pool if p not in keep], size=max(k - len(keep), 0), replace=False)
        pick = list(keep) + list(rest)
        iv = 1 / vol60.loc[d, pick]
        out.loc[d, pick] = iv / iv.sum() * inv
        prev = pick
        prev_strat["x"] = list(w.loc[d][w.loc[d] > 0].index)
    return out


prev_strat = {}

VARIANTS = {
    "S1 top 10 vol-adj 12-1m, own trend up": dict(n=10),
    "S2 top 5 vol-adj 12-1m, own trend up": dict(n=5),
    "S3 top 10 + SPY 12m up, else cash": dict(n=10, market_rule=True),
    "S4 top 5 + SPY 12m up, else cash": dict(n=5, market_rule=True),
    "S5 top 10 raw 12-1m (no vol adj), own trend up": dict(n=10, score="raw"),
    "S6 top 20 vol-adj + SPY rule": dict(n=20, market_rule=True),
}

if __name__ == "__main__":
    period = sys.argv[1] if len(sys.argv) > 1 else "design"
    nrand = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    s, e = PERIODS[period]
    costs = Costs(slippage=0.0005)
    rows = []
    for cash in (1270, 12700):
        spy = pd.DataFrame({"SPY": 1.0}, index=DAYS)
        rows.append({"strategy": "SPY buy and hold", "cash": cash,
                     **stats(simulate(C, O, spy, cash, costs, band=10, start=s, end=e).equity)})
        ew = eligible.astype(float).div(eligible.sum(axis=1), axis=0)
        r = simulate(C, O, ew, cash, costs, band=0.5, start=s, end=e)
        rows.append({"strategy": "Equal weight all members", "cash": cash, **stats(r.equity),
                     "fees_pct_yr": r.fees / r.equity.mean() / (len(r.equity) / 252)})
        for name, kw in VARIANTS.items():
            w = weights(**kw)
            r = simulate(C, O, w, cash, costs, band=0.25, start=s, end=e)
            row = {"strategy": name, "cash": cash, **stats(r.equity),
                   "fees_pct_yr": r.fees / r.equity.mean() / (len(r.equity) / 252),
                   "trades": len(r.trades), "avg_trade": r.trades["ret"].mean(),
                   "win_rate": (r.trades["ret"] > 0).mean()}
            if cash == 1270 and nrand:
                rs = []
                for k in range(nrand):
                    prev_strat.clear()
                    rr = simulate(C, O, random_like(w, kw["n"], k), cash, costs, band=0.25, start=s, end=e)
                    rs.append(stats(rr.equity)["cagr"])
                row["beats_random"] = float(np.mean(np.array(rs) < row["cagr"]))
                row["random_cagr_med"] = float(np.median(rs))
            rows.append(row)
            print(name, cash, round(row["cagr"] * 100, 1), flush=True)
    df = pd.DataFrame(rows)
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"stocks_{period}.csv", index=False)
    f = df.copy()
    for k in ["cagr", "vol", "max_dd", "total", "fees_pct_yr", "avg_trade", "win_rate", "random_cagr_med"]:
        if k in f:
            f[k] = (f[k] * 100).round(1)
    f["sharpe"] = f["sharpe"].round(2)
    pd.set_option("display.width", 250)
    print(f.drop(columns=["total"]).to_string(index=False))
