"""Transparent Fear & Greed proxy built from CNN's published components, as a cross-check.

Each component is ranked against its own trailing 252 trading days (0 = most fearful, 100 = most
greedy), then the components are averaged. Point in time: day t uses data up to t's close.
  momentum    SPY vs its 125-day average
  strength    (52-week highs - 52-week lows) / members, S&P members that day
  breadth     20-day net up-volume share across S&P members (stands in for McClellan volume)
  volatility  SPY 20-day realised vol vs its 50-day average (inverted); VIX not in the Alpaca feed
  safe haven  SPY 20-day return minus TLT 20-day return
  junk bonds  HYG 20-day return minus IEF 20-day return (credit spread stand-in)
  put/call    not available from the free feeds: left out
Then re-tests the RSI(2)<10 dip trades with proxy buckets instead of the real index.
"""
import numpy as np
import pandas as pd

from common import DESIGN_END, ETFS, OUT, fear_greed, fee_frac, load_daily, membership_mask

d = load_daily()
c, v = d["c"], d["v"]
idx = c.index
stocks = [s for s in c.columns if s not in ETFS]
C = c[stocks]
mem = membership_mask(idx, C.columns)


def rank252(s: pd.Series) -> pd.Series:
    return 100 * s.rolling(252, min_periods=126).apply(lambda w: (w[:-1] < w[-1]).mean(), raw=True)


spy, tlt, hyg, ief = c["SPY"], c["TLT"], c["HYG"], c["IEF"]
hi = (C >= C.rolling(252).max()) & mem
lo = (C <= C.rolling(252).min()) & mem
comp = pd.DataFrame({
    "momentum": spy / spy.rolling(125).mean() - 1,
    "strength": (hi.sum(1) - lo.sum(1)) / mem.sum(1),
    "breadth": ((np.sign(C.diff()) * v[stocks]).where(mem).sum(1).rolling(20).sum()
                / v[stocks].where(mem).sum(1).rolling(20).sum()),
    "volatility": -(spy.pct_change().rolling(20).std() / spy.pct_change().rolling(20).std().rolling(50).mean()),
    "safe_haven": spy.pct_change(20) - tlt.pct_change(20),
    "junk_bonds": hyg.pct_change(20) - ief.pct_change(20),
})
ranks = comp.apply(rank252)
proxy = ranks.mean(1)
fg = fear_greed(idx)
both = pd.DataFrame({"proxy": proxy, "cnn": fg}).dropna()
print("correlation proxy vs CNN:", round(both.corr().iloc[0, 1], 3), "days:", len(both))
for p, sl in [("2016-2020 (archive part)", slice("2016", "2020")), ("2021-2026 (CNN API part)", slice("2021", "2026"))]:
    print(p, round(both.loc[sl].corr().iloc[0, 1], 3))
out = ranks.assign(proxy=proxy, cnn=fg)
out.round(2).to_csv(OUT / "fear_greed_proxy_daily.csv")

trades = pd.read_pickle(OUT.parents[2] / "data" / "cache" / "rsifg" / "trades.pkl")
tr = trades[("RSI2<10", "any", "none", "fixed 5d")].copy()
tr["proxy"] = proxy.reindex(tr["date"]).values
tr["net1000"] = tr["ret"] - fee_frac(tr["px"].values, 1000)
tr["period"] = np.where(tr["date"] <= DESIGN_END, "design", "check")
tr["proxy_bucket"] = pd.cut(tr["proxy"], [-1, 25, 45, 55, 75, 101])
b = tr.groupby(["period", "proxy_bucket"], observed=True).agg(trades=("ret", "size"), gross=("ret", "mean"),
                                                              net1000=("net1000", "mean"))
b[["gross", "net1000"]] *= 100
print(b.round(3))
b.round(3).to_csv(OUT / "proxy_buckets.csv")
