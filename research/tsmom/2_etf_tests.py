"""Volatility-adjusted TSMOM on US ETFs: strategy variants vs buy-and-hold and random benchmarks.

Design period 2006-2017, check period 2018 to 21 Nov 2025. The project's holdout (22 Nov 2025 on)
stays untouched. Run: python research/tsmom/2_etf_tests.py [design|check|all]
"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from engine import Costs, realized_vol, signal_days, simulate, stats, trailing_return  # noqa: E402
from tradebot.data.yahoo import CACHE  # noqa: E402

PERIODS = {"design": ("2006-01-01", "2017-12-31"), "check": ("2018-01-01", "2025-11-21"),
           "all": ("2006-01-01", "2025-11-21")}
UNLEV = ["SPY", "QQQ", "IWM", "DIA", "MDY", "EFA", "EEM", "EWJ", "EWU", "EWG", "FXI",
         "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU",
         "TLT", "IEF", "SHY", "LQD", "HYG", "TIP", "VNQ", "GLD", "SLV", "DBC", "USO", "UUP"]
CORE = ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "LQD", "HYG", "VNQ", "GLD", "DBC"]

d = pickle.load(open(CACHE / "tsmom_etf.pkl", "rb"))
C, O = d["Close"].copy(), d["Open"].copy()


def splice_leveraged(lev, under, k=3):
    """Before the real 3x ETF existed, build it from its index ETF: k x daily return, minus
    (k-1) x the short-rate proxy (SHY), minus a yearly drag calibrated so that the synthetic
    series matches the real ETF's return where both exist (2.65%/yr in total)."""
    r = C.pct_change(fill_method=None)
    syn = k * r[under] - (k - 1) * r["SHY"].fillna(0) - 0.0265 / 252
    first = C[lev].first_valid_index()
    syn_px = (1 + syn.loc[:first].fillna(0)).cumprod()
    syn_px = syn_px / syn_px.loc[first] * C.loc[first, lev]
    pre = syn_px.index[syn_px.index < first]
    C.loc[pre, lev] = syn_px[pre]
    gap = (O[under] / C[under].shift(1)).loc[pre]
    O.loc[pre, lev] = syn_px.shift(1)[pre] * (1 + k * (gap - 1))


for _lev, _u in [("TQQQ", "QQQ"), ("UPRO", "SPY"), ("TMF", "TLT")]:
    splice_leveraged(_lev, _u)


def add_inverse(under):
    """-1x daily inverse fund on `under` (SH, PSQ, RWM, TBF... exist for most of these), with a
    0.95%/yr fee. Lets a cash account take the short side of time-series momentum."""
    r = C[under].pct_change(fill_method=None)
    px = (1 - r - 0.0095 / 252).where(r.notna()).cumprod()
    first = C[under].first_valid_index()
    px.loc[first] = 1.0
    px = px.where(C[under].notna())
    gap = O[under] / C[under].shift(1)
    C["INV_" + under] = px
    O["INV_" + under] = px.shift(1) * (2 - gap)


for _u in ["SPY", "QQQ", "IWM", "EFA", "EEM", "TLT", "IEF", "LQD", "HYG", "VNQ", "GLD", "DBC"]:
    add_inverse(_u)
VOL = realized_vol(C, 60)


def tsmom_weights(universe, freq="M", lookbacks=(252,), target_vol=0.10, n_scale=None,
                  cap=1.0, blend=False, per_cap=0.5, signal_from=None, mode="normal", seed=0):
    """Long/flat TSMOM. Signal per ETF = sign of trailing return (or the average of signs for
    several lookbacks when blend=True, giving 0..1 in steps). Size = signal * target_vol / vol / N,
    so each holding contributes about the same risk. Total capped at `cap` (no borrowing)."""
    days = signal_days(C.index, freq)
    src = signal_from or {u: u for u in universe}   # e.g. trade TQQQ on QQQ's trend
    cl = C[[src[u] for u in universe]]
    cl.columns = universe
    sig = sum(np.sign(trailing_return(cl, lb)) for lb in lookbacks) / len(lookbacks)
    if not blend:
        sig = (sig > 0).astype(float)
    sig = sig.clip(lower=0)
    sig = sig.loc[days]
    if mode == "always":        # benchmark: same sizing, always invested (no timing)
        sig = sig.notna().astype(float).where(sig.notna())
    elif mode == "shift":       # benchmark: each ETF's own on/off pattern, moved 1-8 years
        rng = np.random.default_rng(seed)
        per_year = 12 if freq == "M" else 52
        for u in universe:
            col = sig[u].dropna()
            k = int(rng.integers(per_year, per_year * 8))
            sig.loc[col.index, u] = np.roll(col.values, k)
    n = n_scale or len(universe)
    w = sig * (target_vol / VOL[universe].loc[days]) / n
    w = w.clip(upper=per_cap)
    w = w.dropna(how="all").fillna(0)
    tot = w.sum(axis=1)
    w = w.div(np.maximum(tot / cap, 1.0), axis=0)
    return w


def tsmom_long_short(universe, lookbacks=(252,), target_vol=0.10, cap=1.0, per_cap=0.5,
                     mode="normal", seed=0, freq="M", **_):
    """Long when the trailing return is positive, the -1x inverse fund when it is negative."""
    days = signal_days(C.index, freq)
    sig = sum(np.sign(trailing_return(C[universe], lb)) for lb in lookbacks) / len(lookbacks)
    sig = sig.loc[days]
    if mode == "always":
        sig = sig.notna().astype(float).where(sig.notna())
    elif mode == "shift":
        rng = np.random.default_rng(seed)
        for u in universe:
            col = sig[u].dropna()
            sig.loc[col.index, u] = np.roll(col.values, int(rng.integers(12, 96)))
    size = (target_vol / VOL[universe].loc[days]) / len(universe)
    longs = (sig.clip(lower=0) * size).clip(upper=per_cap)
    shorts = ((-sig).clip(lower=0) * size).clip(upper=per_cap)
    shorts.columns = ["INV_" + u for u in universe]
    w = pd.concat([longs, shorts], axis=1).dropna(how="all").fillna(0)
    tot = w.sum(axis=1)
    return w.div(np.maximum(tot / cap, 1.0), axis=0)


def run(name, w, period, cash, costs, band=0.25, n_random=0, universe=None):
    s, e = PERIODS[period]
    res = simulate(C, O, w, cash, costs, band=band, start=s, end=e)
    st = stats(res.equity)
    tr = res.trades
    row = {"strategy": name, "period": period, "cash": cash, **st,
           "fees_pct_yr": res.fees / res.equity.mean() / (len(res.equity) / 252),
           "turnover_x_yr": res.turnover, "avg_invested": res.weights.sum(axis=1).mean(),
           "trades": len(tr), "avg_trade": tr["ret"].mean() if len(tr) else np.nan,
           "win_rate": (tr["ret"] > 0).mean() if len(tr) else np.nan}
    if n_random:
        kw = dict(universe)
        fn = tsmom_long_short if kw.pop("long_short", False) else tsmom_weights
        al = simulate(C, O, fn(**kw, mode="always"), cash, costs, band=band, start=s, end=e)
        sa = stats(al.equity)
        row["always_cagr"], row["always_sharpe"], row["always_dd"] = sa["cagr"], sa["sharpe"], sa["max_dd"]
        rs = []
        for k in range(n_random):
            rr = simulate(C, O, fn(**kw, mode="shift", seed=k), cash, costs, band=band, start=s, end=e)
            rs.append(stats(rr.equity)["sharpe"])
        row["beats_random"] = float(np.mean(np.array(rs) < st["sharpe"]))
        row["random_sharpe_med"] = float(np.median(rs))
    return row, res


def bench(period, cash, costs):
    s, e = PERIODS[period]
    rows = []
    spy = pd.DataFrame({"SPY": 1.0}, index=signal_days(C.index, "M"))
    rows.append(run("SPY buy and hold", spy, period, cash, costs, band=10)[0])
    sixty = pd.DataFrame({"SPY": 0.6, "IEF": 0.4}, index=signal_days(C.index, "M"))
    rows.append(run("60/40 SPY/IEF, monthly", sixty, period, cash, costs)[0])
    ew = pd.DataFrame(1 / len(CORE), index=signal_days(C.index, "M"), columns=CORE)
    rows.append(run("Equal weight 12 core ETFs", ew, period, cash, costs)[0])
    return rows


BLEND = (21, 63, 126, 252)
LEV = ["TQQQ", "UPRO", "TMF", "GLD"]
LEV_SRC = {"TQQQ": "QQQ", "UPRO": "SPY", "TMF": "TLT", "GLD": "GLD"}
VARIANTS = {
    "A 12m TSMOM, 12 core ETFs, 10% vol": dict(universe=CORE),
    "B blend 1/3/6/12m, 12 core, 10% vol": dict(universe=CORE, lookbacks=BLEND, blend=True),
    "C 12m TSMOM, 32 ETFs, 10% vol": dict(universe=UNLEV),
    "G 3/6/12m blend, 12 core, 20% vol": dict(universe=CORE, lookbacks=(63, 126, 252), blend=True, target_vol=0.20),
    "H 12m, 12 core, 40% vol (classic)": dict(universe=CORE, target_vol=0.40),
    "I TQQQ on QQQ 12m trend, 35% vol": dict(universe=["TQQQ"], signal_from=LEV_SRC, target_vol=0.35, per_cap=1.0),
    "J TQQQ on QQQ 3/6/12m blend, 35% vol": dict(universe=["TQQQ"], signal_from=LEV_SRC, lookbacks=(63, 126, 252), blend=True, target_vol=0.35, per_cap=1.0),
    "K UPRO/TQQQ/TMF/GLD 12m, 40% vol": dict(universe=LEV, signal_from=LEV_SRC, target_vol=0.40, per_cap=0.6),
    "M 12m long/short (inverse funds), 12 core, 10% vol": dict(universe=CORE, long_short=True),
    "N 12m long/short, 12 core, 40% vol": dict(universe=CORE, long_short=True, target_vol=0.40),
    "L UPRO/TQQQ/TMF/GLD blend, 40% vol": dict(universe=LEV, signal_from=LEV_SRC, lookbacks=(63, 126, 252), blend=True, target_vol=0.40, per_cap=0.6),
}

if __name__ == "__main__":
    period = sys.argv[1] if len(sys.argv) > 1 else "design"
    nrand = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    costs = Costs(slippage=0.0003)
    rows = []
    for cash in (1270, 12700):
        rows += bench(period, cash, costs)
        for name, kw in VARIANTS.items():
            fn = tsmom_long_short if kw.get("long_short") else tsmom_weights
            rows.append(run(name, fn(**{k: v for k, v in kw.items() if k != "long_short"}), period, cash, costs,
                            n_random=nrand if cash == 1270 else 0, universe=kw)[0])
    df = pd.DataFrame(rows)
    pd.set_option("display.width", 250, "display.max_columns", 30)
    fmt = df.copy()
    for k in ["cagr", "vol", "max_dd", "total", "fees_pct_yr", "avg_trade", "win_rate", "avg_invested",
              "always_cagr", "always_dd"]:
        fmt[k] = (fmt[k] * 100).round(1)
    for k in ["sharpe", "turnover_x_yr", "random_sharpe_med", "always_sharpe"]:
        if k in fmt:
            fmt[k] = fmt[k].round(2)
    print(fmt.drop(columns=["period", "total", "vol"]).to_string(index=False))
    out = Path(__file__).resolve().parent / "out"
    out.mkdir(exist_ok=True)
    df.to_csv(out / f"etf_{period}.csv", index=False)
