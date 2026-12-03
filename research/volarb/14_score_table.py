"""Build the table the intraday volatility scores are fitted on: one row per stock per time of day,
with only what is known at that moment, and what happened next (to the next mark, to the close, to the next close).
Usage: python 14_score_table.py <daily_npz_dir> <yahoo_json_dir> <earnings.csv> <constituents.csv> <membership.csv> <intraday.npz> <out.npz>"""
import sys, glob, os, numpy as np, pandas as pd
from common import yahoo
DD, YD, EF, CF, MF, IF, OUT = sys.argv[1:8]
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
PX = pd.DataFrame(False, index=idx, columns=have); nod = [s for s in have if s not in dated]; PX[nod] = ((r1.abs() > 3 * sd) & (vr > 2))[nod]
sh = lambda M, k: M.shift(k, fill_value=False)
earn_now = E | sh(E, 1) | sh(PX, 1)
earn_recent = sh(E, 2) | sh(E, 3) | sh(E, 4) | sh(E, 5) | sh(PX, 2) | sh(PX, 3) | sh(PX, 4) | sh(PX, 5)
earn_due = sh(E, -1) | sh(E, -2) | sh(E, -3)
m = pd.read_csv(MF, parse_dates=["start_date", "end_date"]); m["ticker"] = m.ticker.str.replace(".", "-")
member = pd.DataFrame(False, index=idx, columns=have)
for t, s_, e_ in m[["ticker", "start_date", "end_date"]].itertuples(index=False):
    if t in member.columns: member.loc[s_:(e_ if pd.notna(e_) else None), t] = True
dv = (c * v).rolling(20).mean().shift(1)
elig = member & (c.shift(1) > 5) & (dv > 10e6) & sd.notna()
Z = np.load(IF); zs = list(Z["syms"]); zd = pd.to_datetime(Z["dates"].astype(str)); A = Z["A"]; TIMES = list(Z["times"])
ci = [zs.index(s) for s in have]; ri = zd.get_indexer(idx); A = A[ri][:, ci]; A[ri < 0] = np.nan
F = lambda k: pd.DataFrame(A[:, :, k].astype(float), index=idx, columns=have)
o5, c5 = F(0), F(1)
ent = {t: F(4 + 4 * j) for j, t in enumerate(TIMES)}; lo = {t: F(5 + 4 * j) for j, t in enumerate(TIMES)}
hi = {t: F(6 + 4 * j) for j, t in enumerate(TIMES)}; vw = {t: F(7 + 4 * j) for j, t in enumerate(TIMES)}
gap = o / c.shift(1) - 1
sec = pd.read_csv(CF).set_index("Symbol")["GICS Sector"]; sec.index = sec.index.str.replace(".", "-")
sector = pd.Series({s: sec.get(s, "Unknown") for s in have}); known = sector[sector != "Unknown"]
smed = r1[known.index].T.groupby(known).median().T
for s_ in sector[sector == "Unknown"].index: sector[s_] = smed.corrwith(r1[s_]).idxmax()
labs = {}
def peer_median(X):
    out = pd.DataFrame(np.nan, index=idx, columns=have)
    for (y, mth), chunk in X.groupby([idx.year, idx.month]):
        if (y, mth) not in labs:
            size = dv.loc[chunk.index[0]]
            ter = size.groupby(sector).transform(lambda x: pd.qcut(x.rank(method="first"), 3, labels=False) if x.notna().sum() >= 9 else 0)
            labs[(y, mth)] = sector + "_" + ter.fillna(0).astype(int).astype(str)
        out.loc[chunk.index] = chunk.T.groupby(labs[(y, mth)]).transform("median").T
    return out
vix = yahoo(f"{YD}/^VIX.json")["c"].reindex(idx).ffill(); v3 = yahoo(f"{YD}/^VIX3M.json")["c"].reindex(idx).ffill()
day = lambda s_: np.repeat(s_.to_numpy()[:, None], len(have), 1)
r5y = (c / c.shift(5) - 1).shift(1); rel1y = (r1 - peer_median(r1)).shift(1)
volrank = sd.rank(axis=1, pct=True)
NAMES = ["move_sd", "from_open_sd", "gap_sd", "vs_peers_sd", "peers_move_sd", "market_move", "vs_vwap_sd", "range_spike", "pos_in_range", "vix", "vix_term", "vix_5d_chg",
         "vol_rank", "five_day_move_sd", "earn_now", "earn_recent", "earn_due", "time", "log_turnover", "yday_vs_peers_sd", "daily_vol", "breadth_down"]
blocks = []
for j, t in enumerate(TIMES):
    e = ent[t]; mv = (1 + gap) * (e / o5) - 1; pm = peer_median(mv); ok = elig & e.notna() & c5.notna()
    rng = (hi[t] - lo[t]) / o5; spike = rng / rng.rolling(20).mean().shift(1)
    mkt = mv.where(elig).median(axis=1); breadth = ((mv / sd) < -1).where(elig).mean(axis=1)
    feats = [mv / sd, (e / o5 - 1) / sd, gap / sd, (mv - pm) / sd, pm / sd, day(mkt), (e / vw[t] - 1) / sd, spike, (e - lo[t]) / (hi[t] - lo[t]).replace(0, np.nan),
             day(vix.shift(1)), day((vix / v3).shift(1)), day((vix / vix.shift(5) - 1).shift(1)), volrank, r5y / (sd * 5 ** .5), earn_now.astype(float), earn_recent.astype(float),
             earn_due.astype(float), day(pd.Series(float(j), index=idx)), np.log(dv), rel1y / sd, sd, day(breadth)]
    nxt = ent[TIMES[j + 1]] if j + 1 < len(TIMES) else c5
    ys = [nxt / e - 1, c5 / e - 1, (c5 / e) * (c.shift(-1) / c) - 1]
    M = ok.to_numpy(); rr, cc = np.nonzero(M)
    X = np.column_stack([np.asarray(f, dtype=float)[rr, cc] if not isinstance(f, np.ndarray) else f[rr, cc] for f in feats]).astype(np.float32)
    Y = np.column_stack([np.asarray(y_, dtype=float)[rr, cc] for y_ in ys]).astype(np.float32)
    blocks.append((rr.astype(np.int32), cc.astype(np.int16), np.full(len(rr), j, np.int8), X, Y)); print(t, len(rr), flush=True)
np.savez(OUT, day=np.concatenate([b[0] for b in blocks]), stock=np.concatenate([b[1] for b in blocks]), tix=np.concatenate([b[2] for b in blocks]),
         X=np.concatenate([b[3] for b in blocks]), Y=np.concatenate([b[4] for b in blocks]), names=np.array(NAMES), dates=idx.strftime("%Y%m%d").astype(int).to_numpy(),
         syms=np.array(have), times=np.array(TIMES))
