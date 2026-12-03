"""Day-trading versions of the volatility signals: enter intraday at a set time, sell at the close the same day
or 1 to 3 days later. Usage: python 8_daytrade.py <daily_npz_dir> <yahoo_json_dir> <earnings.csv> <constituents.csv> <intraday.npz> [signals_out.pkl]"""
import sys, glob, os, pickle, numpy as np, pandas as pd
from common import yahoo
DD, YD, EF, CF, IF = sys.argv[1:6]
fr = {}
for f in glob.glob(DD + "/*.npz"):
    s = os.path.basename(f)[:-4]
    if s in ("TJX", "SPY", "QQQ", "IWM"): continue
    z = np.load(f)
    if len(z["date"]) < 300: continue
    fr[s] = pd.DataFrame({k: z[k] for k in "ohlcv"}, index=pd.to_datetime(z["date"].astype(str)))
have = sorted(fr)
P = {k: pd.DataFrame({s: fr[s][k] for s in have}).loc["2016-01-04":"2025-07-31"] for k in "ohlcv"}
o, h, l, c, v = (P[k] for k in "ohlcv"); idx = c.index
ed = pd.read_csv(EF, parse_dates=["date"]); ed["ticker"] = ed.ticker.str.replace(".", "-"); dated = set(ed.ticker) & set(have)
E = pd.DataFrame(False, index=idx, columns=have); pos = idx.searchsorted(ed.date.values)
for t, p_ in zip(ed.ticker.values, pos):
    if t in E.columns and p_ < len(idx): E.iat[p_, E.columns.get_loc(t)] = True
r1 = c.pct_change(fill_method=None); sd = r1.rolling(60).std().shift(1); vr = v / v.rolling(60).median().shift(1)
nod = [s for s in have if s not in dated]
PX = pd.DataFrame(False, index=idx, columns=have); PX[nod] = ((r1.abs() > 3 * sd) & (vr > 2))[nod]   # stand-in for delisted names
sh = lambda M, k: M.shift(k, fill_value=False)
# the stand-in needs the whole day's price and volume, so it only counts from the next day (no peeking)
earn_real = E | sh(E, 1)                                  # filed today or yesterday: today is a reaction day (real dates only)
earn_now = earn_real | sh(PX, 1)
earn_near = earn_now | sh(E, 2) | sh(PX, 2) | sh(E, -1) | sh(E, -2) | sh(E, -3)   # calendar dates ahead are known in advance
quiet = ~earn_near
Z = np.load(IF); zs = list(Z["syms"]); zd = pd.to_datetime(Z["dates"].astype(str)); A = Z["A"]
ci = [zs.index(s) for s in have]; ri = zd.get_indexer(idx)
A = A[ri][:, ci]; A[ri < 0] = np.nan
F = lambda k: pd.DataFrame(A[:, :, k].astype(float), index=idx, columns=have)
o5, c5 = F(0), F(1)
TIMES = ["0935", "0945", "1000", "1030", "1130", "1300", "1500"]
ent = {t: F(4 + 4 * j) for j, t in enumerate(TIMES)}; lo = {t: F(5 + 4 * j) for j, t in enumerate(TIMES)}
hi = {t: F(6 + 4 * j) for j, t in enumerate(TIMES)}; vw = {t: F(7 + 4 * j) for j, t in enumerate(TIMES)}
ent["0930"] = o5
gap = o / c.shift(1) - 1                                   # adjusted daily prices: safe across splits
dv = (c * v).rolling(20).mean().shift(1)
elig = (c.shift(1) > 5) & (dv > 10e6)
sec = pd.read_csv(CF).set_index("Symbol")["GICS Sector"]; sec.index = sec.index.str.replace(".", "-")
sector = pd.Series({s: sec.get(s, "Unknown") for s in have}); known = sector[sector != "Unknown"]
smed = r1[known.index].T.groupby(known).median().T
for s_ in sector[sector == "Unknown"].index: sector[s_] = smed.corrwith(r1[s_]).idxmax()
size3 = {}
def peer_median(X):
    out = pd.DataFrame(np.nan, index=idx, columns=have)
    for (y, m), chunk in X.groupby([idx.year, idx.month]):
        key = (y, m)
        if key not in size3:
            size = dv.loc[chunk.index[0]]
            ter = size.groupby(sector).transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=False) if x.notna().sum() >= 9 else 0)
            size3[key] = sector + "_" + ter.fillna(0).astype(int).astype(str)
        out.loc[chunk.index] = chunk.T.groupby(size3[key]).transform("median").T
    return out
vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(idx).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(idx).ffill()
fear = ((vix / v3) > 1).shift(1, fill_value=False)        # known before today's open
r5y = (c / c.shift(5) - 1).shift(1)                        # 5-day move up to yesterday's close
COST = 0.0010
PER = {"2016-20": ("2016-06-01", "2020-12-31"), "2021-25": ("2021-01-01", "2025-07-31")}
rows = []; keepsig = {}
def exits(t):
    """net return from entry at time t to the close 0..3 days later"""
    same = c5 / ent[t]
    return {k: same * (c.shift(-k) / c) * (1 - COST) ** 2 - 1 for k in (0, 1, 2, 3)}
rel_open = gap - peer_median(gap)
for t in ["0930"] + TIMES:
    X = exits(t)
    mv = (1 + gap) * (ent[t] / o5) - 1                    # move since yesterday's close
    intr = ent[t] / o5 - 1
    pm = peer_median(mv); rel = mv - pm
    if t != "0930":
        rng = (hi[t] - lo[t]) / o5; vspike = rng / rng.rolling(20).mean().shift(1)
        below_vwap = ent[t] / vw[t] - 1
    ok = elig & ent[t].notna()
    S = {
        "down 3%+ on the day, no earnings": (mv < -0.03) & quiet,
        "down 3%+ on the day, earnings": (mv < -0.03) & earn_real,
        "3%+ behind peers, no earnings": (rel < -0.03) & quiet,
        "5%+ behind peers, no earnings": (rel < -0.05) & quiet,
        "3%+ behind peers, no earnings, fear day": ((rel < -0.03) & quiet).mul(fear, axis=0),
        "3%+ behind peers, no earnings, calm day": ((rel < -0.03) & quiet).mul(~fear, axis=0),
        "down 3%+ WITH peers (peers down 2%+), no earnings": (mv < -0.03) & (pm < -0.02) & quiet,
        "3%+ ahead of peers, no earnings": (rel > 0.03) & quiet,
        "up 3%+ on the day, earnings": (mv > 0.03) & earn_real,
        "up 5%+ on the day, earnings": (mv > 0.05) & earn_real,
        "gapped up 3%+ at the open, earnings": (gap > 0.03) & earn_real,
        "gapped up 3%+ at the open, earnings, still above the open": (gap > 0.03) & earn_real & (intr >= 0),
        "gap was 5%+ behind peers at the open, no earnings": (rel_open < -0.05) & quiet,
        "gap was 5%+ behind peers, price now above the open, no earnings": (rel_open < -0.05) & quiet & (intr > 0),
        "gap was 3%+ behind peers at the open, no earnings": (rel_open < -0.03) & quiet,
        "8% faller into yesterday, 2%+ lower again today, no earnings": (r5y < -0.08) & (mv < -0.02) & quiet,
    }
    if t != "0930":
        S.update({
            "range 2.5x normal and down 2%+, no earnings": (vspike > 2.5) & (mv < -0.02) & quiet,
            "range 2.5x normal and up 2%+, no earnings": (vspike > 2.5) & (mv > 0.02) & quiet,
            "2%+ below VWAP, no earnings": (below_vwap < -0.02) & quiet,
            "gapped down 3%+, back above the open, no earnings": (gap < -0.03) & (intr > 0.005) & quiet,
            "gapped down 3%+, still falling (1%+ below open), no earnings": (gap < -0.03) & (intr < -0.01) & quiet,
            "3%+ behind peers, bounced 1%+ off the low, no earnings": (rel < -0.03) & (ent[t] / lo[t] - 1 > 0.01) & quiet,
        })
    for name, m in S.items():
        keepsig[(t, name)] = m & ok
        for k, f in X.items():
            mm = m & ok & f.notna(); mkt = f.where(ok).mean(axis=1)
            row = dict(time=t, signal=name, exit=["same day", "next day", "2 days", "3 days"][k])
            for pn, (a, b) in PER.items():
                tr = f.loc[a:b].where(mm.loc[a:b]).stack().dropna()
                if len(tr) < 50: row[f"n {pn}"] = len(tr); continue
                ex = f.loc[a:b].sub(mkt.loc[a:b], axis=0).where(mm.loc[a:b]).stack().dropna(); bd = ex.groupby(level=0).mean()
                bdn = tr.groupby(level=0).mean()
                row.update({f"n {pn}": len(tr), f"net {pn}": round(tr.mean() * 100, 2), f"win {pn}": round((tr > 0).mean() * 100),
                            f"edge {pn}": round(ex.mean() * 100, 2), f"day-avg net {pn}": round(bdn.mean() * 100, 2), f"day-avg edge {pn}": round(bd.mean() * 100, 2),
                            f"t {pn}": round(bd.mean() / bd.std() * len(bd) ** .5, 1)})
            rows.append(row)
    print(t, "done", flush=True)
res = pd.DataFrame(rows); res.to_csv("out_daytrade.csv", index=False)
if len(sys.argv) > 6:
    pickle.dump(dict(sig=keepsig, ent=ent, c5=c5, c=c, elig=elig), open(sys.argv[6], "wb"))
