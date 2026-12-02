"""Daily round: the stat arb thread's quiet peer-drop signal (5-day or 1-day move against same-sector, similar-size
peers, in the stock's own standard deviations, no earnings) crossed with volatility conditions, held 1 to 5 days.
Usage: python 11_daily_vol_statarb.py <daily_npz_dir> <yahoo_json_dir> <earnings.csv> <constituents.csv> <membership.csv> [signals_out.pkl]"""
import sys, glob, os, pickle, numpy as np, pandas as pd
from common import yahoo
DD, YD, EF, CF, MF = sys.argv[1:6]
fr = {}
for f in glob.glob(DD + "/*.npz"):
    s = os.path.basename(f)[:-4]
    if s in ("TJX", "SPY", "QQQ", "IWM"): continue
    z = np.load(f)
    if len(z["date"]) < 300: continue
    fr[s] = pd.DataFrame({k: z[k] for k in "ohlcv"}, index=pd.to_datetime(z["date"].astype(str)))
have = sorted(fr)
P = {k: pd.DataFrame({s: fr[s][k] for s in have}).loc[:"2025-07-31"] for k in "ohlcv"}
o, h, l, c, v = (P[k] for k in "ohlcv"); idx = c.index
ed = pd.read_csv(EF, parse_dates=["date"]); ed["ticker"] = ed.ticker.str.replace(".", "-"); dated = set(ed.ticker) & set(have)
E = pd.DataFrame(False, index=idx, columns=have); pos = idx.searchsorted(ed.date.values)
for t, p_ in zip(ed.ticker.values, pos):
    if t in E.columns and p_ < len(idx): E.iat[p_, E.columns.get_loc(t)] = True
r1 = c.pct_change(fill_method=None); sd1 = r1.rolling(60).std().shift(1); vr = v / v.rolling(60).median().shift(1)
PX = pd.DataFrame(False, index=idx, columns=have); nod = [s for s in have if s not in dated]
PX[nod] = ((r1.abs() > 3 * sd1) & (vr > 2))[nod]          # stand-in for delisted names; known at that day's close
sh = lambda M, k: M.shift(k, fill_value=False)
behind = E | PX
for k in range(1, 6): behind = behind | sh(E, k) | sh(PX, k)           # earnings today or in the last 5 days
due = sh(E, -1) | sh(E, -2) | sh(E, -3)                                # calendar dates in the next 3 days (real only)
quiet = ~behind & ~due
m = pd.read_csv(MF, parse_dates=["start_date", "end_date"]); m["ticker"] = m.ticker.str.replace(".", "-")
member = pd.DataFrame(False, index=idx, columns=have)
for t, s_, e_ in m[["ticker", "start_date", "end_date"]].itertuples(index=False):
    if t in member.columns: member.loc[s_:(e_ if pd.notna(e_) else None), t] = True
dv = (c * v).rolling(20).mean()
elig = member & (c > 5) & (dv > 10e6) & sd1.notna()        # S&P 500 member on the day: no hindsight in the list
sec = pd.read_csv(CF).set_index("Symbol")["GICS Sector"]; sec.index = sec.index.str.replace(".", "-")
sector = pd.Series({s: sec.get(s, "Unknown") for s in have}); known = sector[sector != "Unknown"]
smed = r1[known.index].T.groupby(known).median().T
for s_ in sector[sector == "Unknown"].index: sector[s_] = smed.corrwith(r1[s_]).idxmax()
labs = {}
def peer_median(X):
    out = pd.DataFrame(np.nan, index=idx, columns=have)
    for (y, mth), chunk in X.groupby([idx.year, idx.month]):
        if (y, mth) not in labs:
            size = dv.shift(1).loc[chunk.index[0]]
            ter = size.groupby(sector).transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=False) if x.notna().sum() >= 9 else 0)
            labs[(y, mth)] = sector + "_" + ter.fillna(0).astype(int).astype(str)
        out.loc[chunk.index] = chunk.T.groupby(labs[(y, mth)]).transform("median").T
    return out
rel1 = r1 - peer_median(r1); rsd = rel1.rolling(60).std().shift(1)
r5 = c / c.shift(5) - 1; rel5 = r5 - peer_median(r5)
z5 = rel5 / (rel1.rolling(60).std().shift(5) * 5 ** .5); z1 = rel1 / rsd
vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(idx).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(idx).ffill()
spy = yahoo(f"{YD}/SPY.json")["c"].reindex(idx).ffill(); rv10 = np.log(spy).diff().rolling(10).std() * 252 ** .5 * 100
volrank = sd1.rank(axis=1, pct=True)
rngpos = (c - l) / (h - l).replace(0, np.nan)             # where in the day's range it closed (1 = at the high)
widerange = ((h - l) / c) > 2 * ((h - l) / c).rolling(20).mean().shift(1)
day = lambda cond: pd.DataFrame(np.repeat(cond.to_numpy()[:, None], len(have), 1), index=idx, columns=have)
COND = {
    "any day": day(vix > 0), "VIX under 15": day(vix < 15), "VIX 15 to 20": day((vix >= 15) & (vix < 20)), "VIX 20 to 25": day((vix >= 20) & (vix < 25)),
    "VIX 25 to 30": day((vix >= 25) & (vix < 30)), "VIX over 30": day(vix >= 30), "VIX over 20": day(vix >= 20), "VIX over 25": day(vix >= 25),
    "VIX above VIX3M": day(vix > v3), "VIX up 20% in 5 days": day(vix / vix.shift(5) > 1.2), "VIX above realised by 5+": day(vix - rv10 > 5),
    "VIX below realised": day(vix < rv10), "VIX over 20 and falling today": day((vix >= 20) & (vix < vix.shift(1))),
    "wildest third of stocks": volrank > 2 / 3, "calmest third of stocks": volrank < 1 / 3,
    "VIX over 20, wildest third": day(vix >= 20) & (volrank > 2 / 3),
}
BASE = {
    "5-day drop 2 sd behind peers": z5 < -2, "5-day drop 3 sd behind peers": z5 < -3,
    "1-day drop 2.5 sd behind peers": z1 < -2.5, "1-day drop 4 sd behind peers": z1 < -4,
    "1-day drop 2.5 sd, closed in top half of its range": (z1 < -2.5) & (rngpos > 0.5),
    "1-day drop 2.5 sd on a wide-range day, closed in bottom quarter": (z1 < -2.5) & widerange & (rngpos < 0.25),
    "any stock": c > 0,
}
COST = 0.0010
FW = {("close", k): (c.shift(-k) / c) * (1 - COST) ** 2 - 1 for k in (1, 2, 3, 5)}
FW.update({("next open", k): (c.shift(-k) / o.shift(-1)) * (1 - COST) ** 2 - 1 for k in (1, 2, 3, 5)})
PER = {"2016-20": ("2016-06-01", "2020-12-31"), "2021-25": ("2021-01-01", "2025-07-31")}
rows = []; keep = {}
for bn, b in BASE.items():
    for cn, cd in COND.items():
        if bn == "any stock" and "third" in cn: continue
        msk = b & cd & elig & (quiet if bn != "any stock" else True)
        keep[(bn, cn)] = msk
        for (ent, k), f in FW.items():
            mm = msk & f.notna(); mkt = f.where(elig).mean(axis=1)
            row = dict(signal=bn, condition=cn, entry=ent, hold=k)
            for pn, (a, b_) in PER.items():
                tr = f.loc[a:b_].where(mm.loc[a:b_]).stack().dropna()
                if len(tr) < 40: row[f"n {pn}"] = len(tr); continue
                ex = f.loc[a:b_].sub(mkt.loc[a:b_], axis=0).where(mm.loc[a:b_]).stack().dropna()
                bd, bn_ = ex.groupby(level=0).mean(), tr.groupby(level=0).mean()
                row.update({f"n {pn}": len(tr), f"days {pn}": len(bd), f"net {pn}": round(tr.mean() * 100, 2), f"dayavg net {pn}": round(bn_.mean() * 100, 2),
                            f"dayavg edge {pn}": round(bd.mean() * 100, 2), f"t {pn}": round(bd.mean() / bd.std() * len(bd) ** .5, 1)})
            rows.append(row)
res = pd.DataFrame(rows); res.to_csv("out_daily_vol_statarb.csv", index=False)
if len(sys.argv) > 6: pickle.dump(dict(sig=keep, o=o, c=c, h=h, l=l, z5=z5, vix=vix, elig=elig), open(sys.argv[6], "wb"))
pd.set_option("display.width", 300); pd.set_option("display.max_rows", 400); pd.set_option("display.max_colwidth", 60)
g = res[(res.entry == "close") & (res.hold == 3)]
print(g.drop(columns=["entry", "hold", "days 2016-20", "days 2021-25"]).to_string(index=False))
