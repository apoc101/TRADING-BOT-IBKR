"""Shared data, universe, costs and trade scoring for the stat arb tests."""
from __future__ import annotations

import os
import pickle
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "cache" / "statarb"
OUT = Path(__file__).resolve().parent / "out"
SECTOR_ETFS = ["XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB", "XLU", "XLRE", "XLC"]
ETFS = SECTOR_ETFS + ["SPY", "QQQ", "IWM", "DIA", "SH", "PSQ", "SDS", "SPXU", "SQQQ", "RWM", "DOG"]
DESIGN = ("2017-01-01", "2021-12-31")
CHECK = ("2022-01-01", "2025-11-21")     # 22 Nov 2025 onward stays untouched (holdout)
PANEL = os.environ.get("STATARB_PANEL", "sp500")     # "smid" = small and mid caps (today's list)
SLIP = 0.0010 if PANEL == "smid" else 0.0005   # per side; wider spreads away from the S&P 500
TAG = "_smid" if PANEL == "smid" else ""
MIN_FEE = 1.0                            # IBKR minimum per order, USD
SIZES = {"£300": 381.0, "£500": 635.0, "£2,000": 2540.0}   # trade sizes in USD at $1.27/£


class Data:
    def __init__(self):
        d = pickle.load(open(CACHE / ("daily_smid.pkl" if PANEL == "smid" else "daily.pkl"), "rb"))
        self.c, self.o, self.v = d["c"], d["o"], d["v"]
        self.dates = self.c.index
        self.stocks = [s for s in self.c.columns if s not in ETFS]
        self.ret = self.c.pct_change(fill_method=None)
        m = pd.read_csv(ROOT / "data" / "reference" / "sp500_membership.csv", parse_dates=["start_date", "end_date"])
        m["ticker"] = m["ticker"].str.replace("-", ".")
        member = pd.DataFrame(False, index=self.dates, columns=self.stocks)
        for t, s, e in m.itertuples(index=False):
            if t in member.columns:
                member.loc[s:(e if pd.notna(e) else None), t] = True
        dv = (self.c[self.stocks] * self.v[self.stocks]).rolling(20).median()
        # rulebook screen: S&P member on the day, above $5, over $10m traded a day
        if PANEL == "smid":                    # no membership history: price and turnover screen only
            member = member | True
        self.univ = member & (self.c[self.stocks] > 5) & (dv > 10e6)
        self.C = self.c.to_numpy()
        self.O = self.o.to_numpy()
        self.col = {s: i for i, s in enumerate(self.c.columns)}

    def sector_map(self, t: int, look: int = 252) -> pd.Series:
        """Point-in-time sector: the sector ETF each stock tracked best over the last year."""
        r = self.ret.iloc[t - look + 1: t + 1]
        etf = r[SECTOR_ETFS].dropna(axis=1, thresh=look // 2)
        st = r[self.stocks].dropna(axis=1, thresh=int(look * 0.95))
        z = lambda x: (x - x.mean()) / x.std()
        corr = z(st).fillna(0).T.to_numpy() @ z(etf).fillna(0).to_numpy() / look
        return pd.Series(etf.columns[corr.argmax(1)], index=st.columns)


def score(D: Data, tr: pd.DataFrame, fill: str = "close") -> pd.DataFrame:
    """Add per-trade returns. tr columns: sym, t_in, t_out (row numbers; signal known at that close),
    optional short (symbol shorted in the long/short version).
    fill 'close' = traded at that day's close; 'open' = at the next day's open."""
    tr = tr.copy()
    P = D.C if fill == "close" else D.O
    k = 0 if fill == "close" else 1
    n = len(D.dates)

    def leg(sym):
        j = tr[sym].map(D.col).to_numpy()
        a = P[np.minimum(tr.t_in.to_numpy() + k, n - 1), j]
        tout = np.minimum(tr.t_out.to_numpy() + k, n - 1)
        b = P[tout, j]
        bad = np.isnan(b)                      # delisted mid-trade: use last close seen
        if bad.any():
            Cf = pd.DataFrame(D.C).ffill().to_numpy()
            b[bad] = Cf[tout[bad], j[bad]]
        return b / a - 1

    tr["r_long"] = leg("sym")
    tr["r_short"] = leg("short") if "short" in tr else np.nan
    tr["hedge"] = "SH"
    tr["r_sh"] = leg("hedge")
    tr["days"] = tr.t_out - tr.t_in
    tr["date"] = D.dates[tr.t_in.to_numpy()]
    return tr.drop(columns="hedge").dropna(subset=["r_long"])


def random_match(D: Data, tr: pd.DataFrame, fill: str = "close", draws: int = 50, seed: int = 1) -> float:
    """Mean return of random universe stocks bought on the same days and held the same time."""
    rng = np.random.default_rng(seed)
    P = D.C if fill == "close" else D.O
    k = 0 if fill == "close" else 1
    n = len(D.dates)
    U = D.univ.to_numpy()
    scols = np.array([D.col[s] for s in D.stocks])
    Cf = pd.DataFrame(D.C).ffill().to_numpy()
    out = []
    for t_in, grp in tr.groupby("t_in"):
        cand = scols[U[t_in]]
        if len(cand) == 0:
            continue
        pick = rng.choice(cand, size=(len(grp), draws))
        tout = np.minimum(grp.t_out.to_numpy() + k, n - 1)[:, None]
        a = P[min(t_in + k, n - 1), pick]
        b = P[tout, pick]
        b = np.where(np.isnan(b), Cf[tout, pick], b)
        out.append(np.nanmean(b / a - 1, axis=1))
    return float(np.concatenate(out).mean()) if out else np.nan


def cost(orders: int, usd: float) -> float:
    """Round-trip cost as a fraction of one leg's value: IBKR $1 minimum per order plus slippage."""
    return orders * (MIN_FEE / usd + SLIP)


def tstat(x: pd.Series, dates: pd.Series) -> float:
    """t-stat on entry-day averages, so many trades on one day count once."""
    d = x.groupby(dates.to_numpy()).mean()
    return float(d.mean() / d.std(ddof=1) * np.sqrt(len(d))) if len(d) > 2 else np.nan


def summarise(D: Data, name: str, tr: pd.DataFrame, period: tuple[str, str], fill: str = "close") -> list[dict]:
    s = score(D, tr, fill)
    s = s[(s.date >= period[0]) & (s.date <= period[1])]
    if len(s) < 5:
        return []
    rnd = random_match(D, s, fill)
    rows = []
    modes = [("long only", s.r_long, 2), ("long + inverse ETF (SH)", s.r_long + s.r_sh, 4)]
    if s.r_short.notna().any():
        modes.append(("long/short (needs margin)", s.r_long - s.r_short, 4))
    yrs = (pd.Timestamp(period[1]) - pd.Timestamp(period[0])).days / 365.25
    for mode, r, orders in modes:
        row = dict(strategy=name, mode=mode, fill=fill, period=period[0][:4] + "-" + period[1][:4],
                   trades=len(r), per_year=round(len(r) / yrs), days=round(s.days.mean(), 1),
                   win=round((r > 0).mean() * 100, 1), gross=round(r.mean() * 100, 3),
                   t=round(tstat(r, s.date), 2),
                   random=round(rnd * 100, 3) if mode == "long only" else np.nan,
                   vs_random=round((r.mean() - rnd) * 100, 3) if mode == "long only" else np.nan)
        for lab, usd in SIZES.items():
            row[f"net {lab}"] = round((r.mean() - cost(orders, usd)) * 100, 3)
        rows.append(row)
    return rows
