"""Round 2: volatility signals on stocks with real earnings dates, sector/size peer groups and sector-level fear.
Usage: python 5_round2.py <daily_npz_dir> <yahoo_json_dir> <earnings_dates.csv> <sp500_constituents.csv>"""
import sys, glob, os, numpy as np, pandas as pd
from common import yahoo
DD, YD, EF, CF = sys.argv[1:5]
fr = {}
for f in glob.glob(DD + "/*.npz"):
    s = os.path.basename(f)[:-4]
    if s in ("TJX", "SPY", "QQQ", "IWM"): continue
    z = np.load(f)
    if len(z["date"]) < 300: continue
    fr[s] = pd.DataFrame({k: z[k] for k in "ohlcv"}, index=pd.to_datetime(z["date"].astype(str)))
ed = pd.read_csv(EF, parse_dates=["date"]); ed["ticker"] = ed.ticker.str.replace(".", "-")
ALL = len(sys.argv) > 5 and sys.argv[5] == "all"       # "all": keep delisted stocks too (no survivorship bias)
dated = set(fr) & set(ed.ticker)                              # stocks with real earnings dates
have = sorted(fr) if ALL else sorted(dated)
P = {k: pd.DataFrame({s: fr[s][k] for s in have}).loc[:"2025-07-31"] for k in "ohlcv"}   # earnings file ends Aug 2025
o, h, l, c, v = (P[k] for k in "ohlcv")
idx = c.index
E = pd.DataFrame(False, index=idx, columns=have)
pos = idx.searchsorted(ed.date.values)
for t, p_ in zip(ed.ticker.values, pos):
    if t in E.columns and p_ < len(idx): E.iat[p_, E.columns.get_loc(t)] = True
print("stocks with earnings dates", len(have), "earnings events", int(E.values.sum()))
def within(M, back, fwd_):   # any True from t-back .. t+fwd_
    x = M.astype(float); out = x.copy() * 0
    for k in range(-fwd_, back + 1): out = out + x.shift(k, fill_value=0)
    return out > 0
if ALL:   # stocks without filed dates: treat a 3-sigma day on double volume as "earnings"
    r1 = c.pct_change(fill_method=None); sd = r1.rolling(60).std().shift(1); vr = v / v.rolling(60).median().shift(1)
    loud = (r1.abs() > 3 * sd) & (vr > 2)
    nod = [s_ for s_ in have if s_ not in dated]
    E[nod] = loud[nod]
news = within(E, 6, 0)            # earnings filed in the last 6 days or today (reaction may be the next day)
Ereal = E.copy()
if ALL: Ereal[[s_ for s_ in have if s_ not in dated]] = False
ahead = within(Ereal, 0, 6)       # earnings due inside the holding window (calendar dates only: no peeking at the stand-in)
lr = np.log(c).diff()
rv5 = lr.rolling(5).std(); rv60 = lr.rolling(60).std().shift(5); spike = rv5 / rv60
r5 = c / c.shift(5) - 1
dv = (c * v).rolling(20).mean()
elig = (c > 5) & (dv > 10e6) & rv60.notna()
sec = pd.read_csv(CF).set_index("Symbol")["GICS Sector"]; sec.index = sec.index.str.replace(".", "-")
sector = pd.Series({s: sec.get(s, "Unknown") for s in have})
if ALL:   # delisted stocks have no sector on file: give each the sector whose median daily return it tracked best
    r1_ = c.pct_change(fill_method=None); known = sector[sector != "Unknown"]
    smed = r1_[known.index].T.groupby(known).median().T
    for s_ in sector[sector == "Unknown"].index:
        sector[s_] = smed.corrwith(r1_[s_]).idxmax()
# peer group = same sector and same size third (size = value traded a day, refreshed monthly)
grp_med = {}
def peer_median(X, by_size=True):
    out = pd.DataFrame(np.nan, index=idx, columns=have)
    for (y, m), chunk in X.groupby([idx.year, idx.month]):
        d0 = chunk.index[0]; size = dv.shift(1).loc[d0]
        lab = sector.copy()
        if by_size:
            ter = size.groupby(sector).transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=False) if x.notna().sum() >= 9 else 0)
            lab = sector + "_" + ter.fillna(0).astype(int).astype(str)
        out.loc[chunk.index] = chunk.T.groupby(lab).transform("median").T
    return out
r5_sec, r5_peer = peer_median(r5, False), peer_median(r5, True)
sp_sec, sp_peer = peer_median(spike, False), peer_median(spike, True)
vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(idx).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(idx).ffill()
fear = (vix / v3) > 1
vstretch = vix > 1.2 * vix.rolling(10).mean()
COST = 0.0010
def fwd(hold): return (c.shift(-hold) / o.shift(-1)) * (1 - COST) ** 2 - 1
FW = {hh: fwd(hh) for hh in (3, 5, 10, 20)}
PER = {"2016-2020": ("2016-06-01", "2020-12-31"), "2021-Jul25": ("2021-01-01", "2025-07-31")}
rows = []
def report(name, mask, holds=(5, 10)):
    for hold in holds:
        f = FW[hold]; m = mask & elig & f.notna(); mkt = f.where(elig).mean(axis=1)
        row = dict(signal=name, hold=hold)
        for pn, (a, b) in PER.items():
            mm, ff = m.loc[a:b], f.loc[a:b]
            tr = ff.where(mm).stack().dropna()
            if len(tr) < 30: row.update({f"n {pn}": len(tr)}); continue
            ex = ff.sub(mkt.loc[a:b], axis=0).where(mm).stack().dropna(); byday = ex.groupby(level=0).mean()
            row.update({f"n {pn}": len(tr), f"days {pn}": len(byday), f"net {pn}": round(tr.mean() * 100, 2), f"win {pn}": round((tr > 0).mean() * 100),
                        f"vs random {pn}": round(ex.mean() * 100, 2), f"t {pn}": round(byday.mean() / byday.std() * len(byday) ** .5, 1)})
        rows.append(row)
drop = r5 < -0.08
A = lambda s: s.mul(1, axis=0)
report("A1 drop 8% in 5d: all", drop)
report("A2 drop 8%: earnings behind it", drop & news)
report("A3 drop 8%: no earnings", drop & ~news)
report("A4 drop 8%: no earnings, none due", drop & ~news & ~ahead)
report("A5 vol spike 2x + drop 8%: earnings", drop & (spike > 2) & news)
report("A6 vol spike 2x + drop 8%: no earnings, none due", drop & (spike > 2) & ~news & ~ahead)
report("A7 fear day + drop 8%: no earnings, none due", (drop & ~news & ~ahead).mul(fear, axis=0))
report("A8 fear day + drop 8%: earnings", (drop & news).mul(fear, axis=0))
# peer-relative
rel_sec, rel_peer = r5 - r5_sec, r5 - r5_peer
idio = spike / sp_peer
quiet = ~news & ~ahead
report("B1 5% behind sector, no earnings", (rel_sec < -0.05) & quiet)
report("B2 5% behind sector+size peers, no earnings", (rel_peer < -0.05) & quiet)
report("B3 8% behind peers, no earnings", (rel_peer < -0.08) & quiet)
report("B4 8% behind peers, own vol spiked 2x peers' (stock-specific shock), no earnings", (rel_peer < -0.08) & (idio > 2) & quiet)
report("B5 8% behind peers, own vol in line with peers (<1.3x), no earnings", (rel_peer < -0.08) & (idio < 1.3) & quiet)
report("B6 drop 8% WITH peers (within 3% of peers), peers' vol spiked 1.5x (group shock), no earnings", drop & (rel_peer > -0.03) & (sp_peer > 1.5) & quiet)
report("B7 any stock, sector vol spiked 2x (sector fear)", elig & (sp_sec > 2))
report("B8 drop 8%, sector vol spiked 2x, no earnings", drop & (sp_sec > 2) & quiet)
report("B9 drop 8%, sector vol spiked 2x, market calm (VIX<VIX3M), no earnings", (drop & (sp_sec > 2) & quiet).mul(~fear, axis=0))
report("B10 vol well above peers 2x, no drop (|5d move|<3%), no earnings", (idio > 2) & (r5.abs() < 0.03) & quiet)
# other volatility ideas
hi20 = c >= c.rolling(20).max()
report("C1 squeeze breakout: 5d vol < half normal and 20-day high", (spike < 0.5) & hi20 & quiet, (5, 10, 20))
report("C2 20-day high alone", hi20 & quiet, (5, 10, 20))
report("C3 VIX 20% above its 10-day average, any stock", elig.mul(vstretch, axis=0))
report("C4 VIX 20% above 10-day average + drop 8%, no earnings", (drop & quiet).mul(vstretch, axis=0))
E2 = E.shift(-2, fill_value=False)
report("C5 earnings run-up: buy the day before earnings, sell the day after", E2, (3,))
react = c / c.shift(2) - 1; justE = within(E, 1, 0)
report("C6 jumped 5%+ on earnings: buy and hold", justE & (react > 0.05), (5, 10, 20))
report("C7 fell 5%+ on earnings: buy and hold", justE & (react < -0.05), (5, 10, 20))
rng = (h - l) / c; calm_day = rng < 0.6 * rng.rolling(20).mean().shift(1)
report("C8 drop 8% then a calm day (range < 60% of normal), no earnings", drop & calm_day & quiet)
vol_rank = rv60.rank(axis=1, pct=True)
report("C9 drop 8%, calmest third of stocks, no earnings", drop & (vol_rank < 1 / 3) & quiet)
report("C10 drop 8%, wildest third of stocks, no earnings", drop & (vol_rank > 2 / 3) & quiet)
zdrop = r5 / (rv60 * 5 ** .5)
report("C11 drop of 3+ of the stock's own normal 5-day moves, no earnings", (zdrop < -3) & quiet)
report("C12 drop of 3+ normal moves, earnings", (zdrop < -3) & news)
res = pd.DataFrame(rows); pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 200)
print(res.to_string(index=False)); res.to_csv("out_round2_all.csv" if ALL else "out_round2.csv", index=False)
if ALL and os.environ.get("SIGNALS_OUT"):       # hand the lead candidates to 6_account_sim.py
    import pickle
    pickle.dump(dict(o=o, c=c, elig=elig, sig={
        "drop 8%, no earnings, none due": drop & quiet & elig,
        "drop 8%, earnings behind it": drop & news & elig,
        "drop 8%, any": drop & elig,
        "8% behind peers, no earnings": (rel_peer < -0.08) & quiet & elig,
        "fear day + drop 8%, no earnings": (drop & quiet & elig).mul(fear, axis=0),
        "calm day + drop 8%, no earnings": (drop & quiet & elig).mul(~fear, axis=0)}), open(os.environ["SIGNALS_OUT"], "wb"))
