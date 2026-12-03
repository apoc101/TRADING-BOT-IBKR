"""Volatility signals on individual stocks (long only, daily bars, buy next open).
Usage: python 3_stock_signals.py <daily_npz_dir> <yahoo_json_dir>"""
import sys, glob, os, numpy as np, pandas as pd
from common import yahoo
DD, YD = sys.argv[1], sys.argv[2]
fr = {}
for f in glob.glob(DD + "/*.npz"):
    s = os.path.basename(f)[:-4]
    if s == "TJX": continue                      # never trade TJX
    z = np.load(f)
    if len(z["date"]) < 300: continue
    fr[s] = pd.DataFrame({k: z[k] for k in "ohlcv"}, index=pd.to_datetime(z["date"].astype(str)))
ETFS = {"SPY", "IWM", "QQQ"}
P = {k: pd.DataFrame({s: d[k] for s, d in fr.items() if s not in ETFS}) for k in "ohlcv"}
P = {k: v.loc[:"2025-11-21"] for k, v in P.items()}     # holdout untouched
o, h, l, c, v = (P[k] for k in "ohlcv")
print("stocks", c.shape)
ret = c.pct_change(fill_method=None)
lr = np.log(c).diff()
rv5 = lr.rolling(5).std(); rv60 = lr.rolling(60).std().shift(5)       # 60-day vol ending before the 5-day window
park5 = (np.log(h / l) ** 2).rolling(5).mean() ** .5; park60 = ((np.log(h / l) ** 2).rolling(60).mean() ** .5).shift(5)
r5 = c / c.shift(5) - 1
dv = (c * v).rolling(20).mean()
elig = (c > 5) & (dv > 10e6) & rv60.notna()
COST = 0.0010  # per side
def fwd(hold):
    """net return buying next open, selling at the close `hold` days later"""
    return (c.shift(-hold) / o.shift(-1)) * (1 - COST) ** 2 - 1
vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(c.index).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(c.index).ffill()
ts = vix / v3
def report(name, mask, hold, rows):
    f = fwd(hold); m = mask & elig & f.notna()
    mkt = f.where(elig).mean(axis=1)                         # same-day average stock: the random benchmark
    for pn, (a, b) in {"design 2016-2020": ("2016-06-01", "2020-12-31"), "check 2021-Nov25": ("2021-01-01", "2025-11-21")}.items():
        mm = m.loc[a:b]; ff = f.loc[a:b]
        tr = ff.where(mm).stack().dropna()
        if len(tr) < 30: rows.append(dict(signal=name, hold=hold, period=pn, trades=len(tr))); continue
        ex = ff.sub(mkt.loc[a:b], axis=0).where(mm).stack().dropna()
        # day-clustered t-stat on excess: average per signal day
        byday = ex.groupby(level=0).mean()
        t = byday.mean() / byday.std() * len(byday) ** .5
        rows.append(dict(signal=name, hold=hold, period=pn, trades=len(tr), days=len(byday), avg_net=round(tr.mean() * 100, 2),
                         median=round(tr.median() * 100, 2), win=round((tr > 0).mean() * 100), random_same_days=round((tr.mean() - ex.mean()) * 100, 2),
                         excess=round(ex.mean() * 100, 2), t_excess=round(t, 1), worst5pct=round(tr.quantile(.05) * 100, 1)))
rows = []
volspike = rv5 / rv60
sigs = {
 "vol spike 2x": volspike > 2,
 "vol spike 3x": volspike > 3,
 "drop 8%+ in 5d": r5 < -0.08,
 "vol spike 2x + drop 8%": (volspike > 2) & (r5 < -0.08),
 "vol spike 3x + drop 8%": (volspike > 3) & (r5 < -0.08),
 "vol spike 2x + drop 15%": (volspike > 2) & (r5 < -0.15),
 "vol spike 2x, vol now falling (range today < 5d avg) + drop 8%": (volspike > 2) & (r5 < -0.08) & (np.log(h / l) < park5 * 0.7),
 "vol crush: 5d vol < 0.5x 60d (calm)": volspike < 0.5,
 "market fear (VIX>VIX3M) + drop 8%": (r5 < -0.08).mul(ts > 1, axis=0),
 "market fear ends (first day VIX<VIX3M after 3+ days above) + drop 8% in 10d": ((c / c.shift(10) - 1) < -0.08).mul((ts < 1) & (ts.shift(1) > 1) & (ts.shift(2) > 1) & (ts.shift(3) > 1), axis=0),
 "market fear (VIX>VIX3M), any stock": elig.mul(ts > 1, axis=0),
 "calm market (contango + VIX>realised), any stock": elig.mul((ts < 1) & (vix > lr.mean(axis=1).rolling(10).std() * 252 ** .5 * 100), axis=0),
}
for n, m in sigs.items():
    for hold in (1, 5, 10):
        report(n, m, hold, rows)
res = pd.DataFrame(rows); pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 80)
print(res.to_string(index=False)); res.to_csv("out_stock_signals.csv", index=False)

# low-volatility portfolio: each month hold the 30 calmest / 30 wildest eligible stocks (60-day vol), equal weight
me = c.index.to_series().groupby([c.index.year, c.index.month]).last().values
vol60 = lr.rolling(60).std()
oo = o.shift(-2) / o.shift(-1) - 1
port = {k: pd.Series(0.0, index=c.index) for k in ("low vol 30", "high vol 30", "all eligible")}
for i in range(len(me) - 1):
    d0, d1 = me[i], me[i + 1]
    e = elig.loc[d0]; vv = vol60.loc[d0][e].dropna().sort_values()
    if len(vv) < 100: continue
    span = (c.index > d0) & (c.index <= d1); span = pd.Series(span, index=c.index).shift(-1, fill_value=False).values  # align to open t+1
    for k, names in (("low vol 30", vv.index[:30]), ("high vol 30", vv.index[-30:]), ("all eligible", vv.index)):
        port[k][span] = oo.loc[span, names].mean(axis=1) - (0.002 / 21 if k != "all eligible" else 0)  # ~full turnover cost spread over month
from common import stats
spy = yahoo(f"{YD}/SPY.json"); spyoo = (spy["o"].shift(-2) / spy["o"].shift(-1) - 1).reindex(c.index)
for a, b in (("2016-09-01", "2020-12-31"), ("2021-01-01", "2025-11-21")):
    print(a, b, [stats(port[k].loc[a:b], k) for k in port], stats(spyoo.loc[a:b], "SPY"))
