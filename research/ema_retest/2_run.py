"""Run every EMA retest variant over the archive. Usage: python 2_run.py <archive_5min_dir> <work_dir> [cfg ids to log trades for]"""
import os, sys, numpy as np, pandas as pd, multiprocessing as mp
import engine as G
ARCH, WORK = sys.argv[1], sys.argv[2]
WANT = [int(x) for x in sys.argv[3:]]
START = 20170101
ALLD = None

def calendar():
    d = np.load(f"{ARCH}/SPY.npz"); days = np.unique(d["date"]); days = days[days >= START]
    ts = pd.to_datetime(days.astype(str)); wk = ((ts - pd.Timestamp("2017-01-02")).days // 7).values
    return days, wk - wk.min()

def load(sym):
    if os.path.exists(f"{WORK}/etf5/{sym}.npz"):
        d = dict(np.load(f"{WORK}/etf5/{sym}.npz")); fac = None
    else:
        parts = [dict(np.load(f"{ARCH}/{p}/{sym}.npz")) for p in ("old", "recent") if os.path.exists(f"{ARCH}/{p}/{sym}.npz")]
        d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}; fac = FAC.get(sym)
    key = d["date"].astype(np.int64) * 100 + d["bar"]
    _, ix = np.unique(key, return_index=True)
    d = {k: v[ix] for k, v in d.items()}
    keep = (d["date"] >= START) & (d["bar"] >= 0) & (d["bar"] < 78) & (d["l"] > 0)
    d = {k: v[keep] for k, v in d.items()}
    return d, fac

def one(sym):
    days, week = CAL
    d, fac = load(sym)
    if len(d["date"]) < 5000: return None
    day5 = np.searchsorted(days, d["date"]); ok = days[np.minimum(day5, len(days)-1)] == d["date"]
    d = {k: v[ok] for k, v in d.items()}; day5 = day5[ok].astype(np.int64)
    nd = len(days); factor = np.ones(nd)
    if fac is not None:
        s = pd.Series(fac).reindex(days).ffill().bfill().fillna(1.0); factor = s.values
        # factor = split-adjusted / raw close; snap tiny noise to 1
        factor = np.where(np.abs(factor - 1) < 0.02, 1.0, factor)
    f5 = factor[day5]
    o, h, l, c = (d[k] * f5 for k in "ohlc"); v = d["v"]
    bar5 = d["bar"].astype(np.int64)
    # daily aggregates for eligibility (raw price > $5, 20-day median $ volume > $10m, known the day before)
    df = pd.DataFrame(dict(day=day5, dv=d["c"] * v, c=d["c"], ca=c)).groupby("day").agg(dv=("dv", "sum"), c=("c", "last"), ca=("ca", "last")).reindex(range(nd))
    med = df.dv.rolling(20, min_periods=15).median().shift(1); pc = df.c.shift(1)
    elig = ((med > 10e6) & (pc > 5)).fillna(False).values
    if sym in G_ETF: elig = df.c.shift(1).notna().values & (med > 10e6).fillna(False).values
    liq = (med > 100e6).fillna(False).values
    ca = df.ca.ffill(); e20 = ca.ewm(span=20, adjust=False).mean(); e50 = ca.ewm(span=50, adjust=False).mean()
    up = ((ca > e20) & (e20 > e50)).shift(1).fillna(False).values
    dn = ((ca < e20) & (e20 < e50)).shift(1).fillna(False).values
    elig, liq, up, dn = (np.ascontiguousarray(x, dtype=np.bool_) for x in (elig, liq, up, dn))
    factor = np.ascontiguousarray(factor, dtype=np.float64); week = np.ascontiguousarray(week, dtype=np.int64)
    o, h, l, c = (np.ascontiguousarray(x, dtype=np.float64) for x in (o, h, l, c))
    dayend5 = np.full(nd, -1, np.int64); dayend5[day5] = np.arange(len(day5))
    last = -1
    for i in range(nd):   # days with no bars inherit the previous day's last bar
        if dayend5[i] < 0: dayend5[i] = max(last, 0)
        last = dayend5[i]
    out = np.zeros((G.NCFG, int(week.max()) + 1, 5), np.float32)
    want = np.zeros(G.NCFG, np.bool_); want[WANT] = True
    trs = []
    rng = np.random.default_rng(abs(hash(sym)) % 2**32)
    for dirn in (0, 1):
        if dirn == 0: O, H, L, C, htf = o, h, l, c, up
        else: O, H, L, C, htf = -o, -l, -h, -c, dn
        for t, (name, k, flat, maxdays, nbars, prnd) in enumerate(G.TFS):
            if os.environ.get("TF") and name not in os.environ["TF"].split(","): continue
            tr = np.zeros((200000 if WANT else 1, 6)); trn = np.zeros(1, np.int64)
            rnd = rng.random(len(o))
            G.run_tf(t, k, flat, maxdays, nbars, prnd, dirn, O, H, L, C, day5, bar5, dayend5, elig, liq, factor, htf, week, out, want, tr, trn, rnd)
            if trn[0]:
                x = pd.DataFrame(tr[:trn[0]], columns="cfg j0 jx net gross why".split())
                x["sym"] = sym; x["d0"] = d["date"][x.j0.astype(int)]; x["b0"] = bar5[x.j0.astype(int)]
                x["d1"] = d["date"][x.jx.astype(int)]; x["b1"] = bar5[x.jx.astype(int)]
                trs.append(x)
    return sym, out, (pd.concat(trs) if trs else None)

def init():
    global CAL, FAC, G_ETF
    CAL = calendar()
    f = pd.read_parquet(f"{WORK}/split_factors.parquet")
    FAC = {s: g.set_index("date").factor for s, g in f.groupby("sym")}
    G_ETF = {x[:-4] for x in os.listdir(f"{WORK}/etf5")} - {"QQQ", "SPY"}

if __name__ == "__main__":
    init()
    etf = sorted(G_ETF)
    stocks = sorted({f[:-4] for p in ("old", "recent") for f in os.listdir(f"{ARCH}/{p}")} - {"TJX"} - G_ETF)
    if os.environ.get("LIMIT"): stocks = stocks[::int(os.environ["LIMIT"])]; etf = etf[:2]
    if os.environ.get("ONLY") == "stock": etf = []
    if os.environ.get("ONLY") == "etf": stocks = []
    tot = {"stock": 0, "etf": 0}; n = 0; trs = []
    with mp.Pool(4, initializer=init) as pool:
        for r in pool.imap_unordered(one, stocks + etf, chunksize=4):
            if r is None: continue
            sym, out, tr = r
            g = "etf" if sym in G_ETF else "stock"
            tot[g] = tot[g] + out.astype(np.float64)
            if tr is not None: trs.append(tr)
            n += 1
            if n % 25 == 0: print(n, flush=True)
    tag = os.environ.get("TAG", "all")
    np.savez_compressed(f"{WORK}/agg_{tag}.npz", stock=tot["stock"], etf=tot["etf"], days=CAL[0], week=CAL[1])
    if trs: pd.concat(trs).to_parquet(f"{WORK}/trades_{tag}.parquet")
    print("done", n)
