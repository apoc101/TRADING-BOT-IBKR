"""The intraday candidate (config/experiments/intraday_candidate.yaml) on years of Alpaca 15-minute history.

Rule: stock in the S&P 500 that day (point-in-time list) and eligible under the rulebook, rulebook v1 score
at the previous close; first 15-minute close 2.5% or more below the session VWAP between 10:15 and 15:00
New York; buy at the next bar's open (10:30 to 15:00); sell at +1.5%, at -4%, or at the 15:45 open.
Fills inside a bar: a stop or target touched is filled at that level, or at the bar's open if the bar opens
beyond it. Costs per round trip: 0.32% at 250 GBP a trade, 0.15% at 1,000 GBP (commission plus bid/ask).

Writes data/cache/alpaca/candidate_trades.csv and prints the tables used in the report.
"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from tradebot.config import load_rulebook  # noqa: E402
from tradebot.scoring.engine import build_panel  # noqa: E402

pd.set_option("display.width", 250)
D = ROOT / "data" / "cache" / "alpaca"
TF = sys.argv[1] if len(sys.argv) > 1 else "15Min"
COST250, COST1000 = 0.0032, 0.0015
DEPTH, FIRST_SIG, LAST_SIG = -2.5, 3, 21          # signal bars 10:15..15:00 closes (bar 0 = 09:30)
COMBOS = [(1.5, 4.0), (2.5, 2.5), (5.0, 2.5), (None, None)]

rules = load_rulebook()
daily = pickle.load(open(D / "daily.pkl", "rb"))
p = build_panel(daily, rules)
score_prev = p.score.shift(1)                       # known the evening before
elig_prev = p.eligible.shift(1, fill_value=False)
spy_d = p.close.columns  # noqa: F841


def exit_path(o, h, l, tp, sl):
    """Return on a buy at o[0]; o/h/l are relative to the entry price, bars from the entry bar to the day's last bar."""
    n = len(o)
    for k in range(n):
        if k == n - 1:
            return o[k]                              # sold at the open of the last bar (15:45)
        if sl is not None and l[k] <= -sl / 100:
            return min(-sl / 100, o[k]) if k > 0 else -sl / 100
        if tp is not None and h[k] >= tp / 100:
            return max(tp / 100, o[k]) if k > 0 else tp / 100
    return o[-1]


def ratchet_path(o, h, l, tp, sl, step=0.005):
    """James's ratchet, cautious version (research/intraday_vwap/13_ratchet_target.py): at the target do not sell;
    the selling level steps up 0.5 points with the bar closes and never comes down; sell on a fall back to it."""
    tp, stop, lvl = tp / 100, -sl / 100, None
    n = len(o)
    for k in range(n):
        if k == n - 1:
            return o[k]
        c = o[k + 1]                                   # close of bar k ~ open of bar k+1
        if lvl is None:
            if l[k] <= stop:
                return min(stop, o[k]) if k > 0 else stop
            if h[k] >= tp:
                if c < tp:
                    return max(tp, o[k]) if k > 0 else tp
                lvl = tp + np.floor((c - tp) / step + 1e-9) * step
        else:
            if o[k] <= lvl:
                return o[k]
            if l[k] <= lvl:
                return lvl
            lvl = max(lvl, tp + np.floor((c - tp) / step + 1e-9) * step)
    return o[-1]


def spy_stretch() -> pd.Series:
    """SPY (price - session VWAP) / VWAP in units of its 10-day average daily range, by 15-minute bar close."""
    b = pd.read_parquet(D / TF / "SPY.parquet")
    b["date"] = b["t"].dt.tz_localize(None).dt.normalize()
    b["bar"] = ((b["t"].dt.hour * 60 + b["t"].dt.minute - 570) // 15).astype(int)
    vw = b["vw"].fillna((b["h"] + b["l"] + b["c"]) / 3)
    pv = (vw * b["v"]).groupby(b["date"]).cumsum()
    vv = b["v"].groupby(b["date"]).cumsum()
    vwap = pv / vv
    adr = ((daily["High"]["SPY"] - daily["Low"]["SPY"]) / daily["Close"]["SPY"]).rolling(10).mean().shift(1)
    st = (b["c"] - vwap) / vwap / b["date"].map(adr)
    return pd.Series(st.to_numpy(), index=pd.MultiIndex.from_arrays([b["date"], b["bar"]]))


SPY_ST = spy_stretch()


def symbol_trades(sym: str) -> list[dict]:
    f = D / TF / f"{sym}.parquet"
    if not f.exists() or sym not in score_prev.columns:
        return []
    b = pd.read_parquet(f)
    if b.empty:
        return []
    b["date"] = b["t"].dt.tz_localize(None).dt.normalize()
    b["bar"] = ((b["t"].dt.hour * 60 + b["t"].dt.minute - 570) // 15).astype(int)
    sc = score_prev[sym]
    el = elig_prev[sym]
    out = []
    for day, g in b.groupby("date", sort=False):
        if day not in sc.index or not el.get(day, False) or not np.isfinite(sc.get(day, np.nan)):
            continue
        g = g.sort_values("bar")
        bar = g["bar"].to_numpy()
        if len(g) < 20 or bar[0] != 0:
            continue                                  # skip thin days and half days with missing bars
        o, h, l, c, v = (g[k].to_numpy(float) for k in "ohlcv")
        vw = g["vw"].to_numpy(float)
        vw = np.where(np.isfinite(vw), vw, (h + l + c) / 3)
        vwap = np.cumsum(vw * v) / np.where(np.cumsum(v) > 0, np.cumsum(v), np.nan)
        gap = (c / vwap - 1) * 100
        ok = (gap <= DEPTH) & (bar >= FIRST_SIG) & (bar <= LAST_SIG)
        if not ok.any():
            continue
        i = int(np.argmax(ok))
        if i + 1 >= len(g) or bar[i + 1] != bar[i] + 1:
            continue
        entry = o[i + 1]
        ro, rh, rl = o[i + 1:] / entry - 1, h[i + 1:] / entry - 1, l[i + 1:] / entry - 1
        rec = dict(date=day, symbol=sym, score=float(sc[day]), buy_bar=int(bar[i + 1]), below_vwap=float(gap[i]),
                   entry=float(entry), max_up=float(rh.max()), max_down=float(rl.min()))
        for tp, sl in COMBOS:
            rec[f"r_{tp}_{sl}"] = exit_path(ro, rh, rl, tp, sl)
        rec["r_ratchet"] = ratchet_path(ro, rh, rl, 1.5, 4.0)
        rec["spy_stretch"] = float(SPY_ST.get((day, int(bar[i])), np.nan))
        out.append(rec)
    return out


def summarise(t: pd.DataFrame, col: str = "r_1.5_4.0") -> dict:
    r = t[col]
    se = r.std(ddof=1) / np.sqrt(len(r)) if len(r) > 1 else np.nan
    return dict(trades=len(r), days=t["date"].nunique(), win_pct=(r > 0).mean() * 100,
                before_fees=r.mean() * 100, after_250=(r.mean() - COST250) * 100, after_1000=(r.mean() - COST1000) * 100,
                t_stat_after_250=(r.mean() - COST250) / se if se else np.nan)


def account(t: pd.DataFrame, cost: float, col: str = "r_1.5_4.0", per_trade: float = 0.25, max_open: int = 4) -> pd.Series:
    """1,000 GBP cash account, a quarter of equity in each trade, buys in time order. Settled cash only (US T+1):
    money used today comes back tomorrow, so each day's buys are capped by cash (= all of it, as every trade is
    flat by the close and settles next morning) and at most four a day. Equity by trading day."""
    eq, curve = 1.0, {}
    for day, g in t.sort_values(["date", "buy_bar"]).groupby("date"):
        g = g.head(max_open)
        eq *= 1 + per_trade * (g[col] - cost).sum()
        curve[day] = eq
    return pd.Series(curve)


if __name__ == "__main__":
    syms = sorted(x.stem for x in (D / TF).glob("*.parquet"))
    rows = []
    for k, s in enumerate(syms):
        rows += symbol_trades(s)
        if k % 100 == 0:
            print(f"{k}/{len(syms)}", flush=True)
    t = pd.DataFrame(rows)
    t["year"] = t["date"].dt.year
    t.to_csv(D / "candidate_trades.csv", index=False)
    hold = t["date"] >= t["date"].max() - pd.DateOffset(years=1)
    bands = {"70+": t["score"] >= 70, "50-69": (t["score"] >= 50) & (t["score"] < 70), "under 50": t["score"] < 50}

    print(f"\nAll drops of 2.5%+ below VWAP: {len(t)} trades, {t['date'].min().date()} to {t['date'].max().date()}")
    print("\n== By score, +1.5% / -4% ==")
    print(pd.DataFrame({k: summarise(t[m]) for k, m in bands.items()}).T.round(2).to_string())
    print("\n== Score 70+, by year ==")
    c = t[bands["70+"]]
    print(pd.DataFrame({y: summarise(g) for y, g in c.groupby("year")}).T.round(2).to_string())
    print("\n== Score 70+, before the last 12 months vs last 12 months ==")
    print(pd.DataFrame({"2016 to Nov 2025": summarise(c[~hold[c.index]]), "last 12 months": summarise(c[hold[c.index]])}).T.round(2).to_string())
    print("\n== Score 70+, other exits (after 0.32% fees, % per trade) ==")
    print({col: round((c[col].mean() - COST250) * 100, 3) for col in c.columns if col.startswith("r_")})
    for name, cost in [("250 GBP trades", COST250), ("1,000 GBP fees level", COST1000)]:
        eq = account(c, cost)
        yr = eq.groupby(eq.index.year).last()
        yr = yr / yr.shift(1, fill_value=1.0) - 1
        dd = (eq / eq.cummax() - 1).min()
        print(f"\nAccount, {name}: end {eq.iloc[-1]:.3f}x, worst fall {dd * 100:.1f}%, by year %:", (yr * 100).round(1).to_dict())

    print("\n== Market-not-falling filter (SPY no more than 0.15 of its daily range below its VWAP at the signal) ==")
    mf = t["spy_stretch"] > -0.15
    print(pd.DataFrame({f"{k} {'filter on' if f else 'no filter'}": summarise(t[m & (mf if f else True)]) for k, m in bands.items() for f in (False, True)}).T.round(2).to_string())
    cf = t[bands["70+"] & mf]
    print("\n== Score 70+ with filter, by year ==")
    print(pd.DataFrame({y: summarise(g) for y, g in cf.groupby("year")}).T.round(2).to_string())
    print("\n== Score 70+ with filter, before vs last 12 months ==")
    print(pd.DataFrame({"2016 to Nov 2025": summarise(cf[~hold[cf.index]]), "last 12 months": summarise(cf[hold[cf.index]])}).T.round(2).to_string())
    print("\n== Ratchet (cautious, 15-min bars) vs plain +1.5% target ==")
    for nm, sub in [("70+", c), ("70+ filter", cf), ("all", t)]:
        print(nm, {k: summarise(sub, k) for k in ["r_1.5_4.0", "r_ratchet"]})
    for nm, sub in [("70+ filter", cf)]:
        for col in ["r_1.5_4.0", "r_ratchet"]:
            for name, cost in [("250 GBP trades", COST250), ("1,000 GBP fees level", COST1000)]:
                eq = account(sub, cost, col)
                yr = eq.groupby(eq.index.year).last(); yr = yr / yr.shift(1, fill_value=1.0) - 1
                print(f"Account {nm} {col} {name}: end {eq.iloc[-1]:.3f}x, worst fall {(eq / eq.cummax() - 1).min() * 100:.1f}%, by year %:", (yr * 100).round(1).to_dict())
