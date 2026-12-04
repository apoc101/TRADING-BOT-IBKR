"""Label events and simulate the chained setups for every symbol.
Usage: python 2_run.py <archive_5min_dir> <index_etf_dir> <work_dir>   (env LIMIT=n takes every nth stock)"""
import os, sys, zlib, numpy as np, pandas as pd, multiprocessing as mp
import engine as G
ARCH, IDX, WORK = sys.argv[1:4]
LOAD_FROM, START = 20171001, 20180101
INDEX = ["SPY", "QQQ", "IWM", "DIA"]

def calendar():
    d = np.load(f"{ARCH}/SPY.npz"); days = np.unique(d["date"]); days = days[days >= LOAD_FROM]
    ts = pd.to_datetime(days.astype(str)); wk = (ts - pd.Timestamp("2017-10-02")).days // 7
    return days, np.asarray(wk, dtype=np.int64)

def load(sym):
    if sym in INDEX:
        p = f"{IDX}/{sym}.npz" if os.path.exists(f"{IDX}/{sym}.npz") else f"{ARCH}/{sym}.npz"
        d = dict(np.load(p))
    else:
        parts = [dict(np.load(f"{ARCH}/{p}/{sym}.npz")) for p in ("old", "recent") if os.path.exists(f"{ARCH}/{p}/{sym}.npz")]
        d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    key = d["date"].astype(np.int64) * 100 + d["bar"]
    _, ix = np.unique(key, return_index=True)
    d = {k: v[ix] for k, v in d.items()}
    keep = (d["date"] >= LOAD_FROM) & (d["bar"] >= 0) & (d["bar"] < 78) & (d["l"] > 0)
    return {k: v[keep] for k, v in d.items()}

def one(sym):
    days, week = CAL
    d = load(sym)
    if len(d["date"]) < 5000: return None
    df = pd.DataFrame(d)
    g = df.groupby("date", sort=True)
    D = g.agg(n=("bar", "size"), o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"), bmax=("bar", "max"))
    D["dv"] = (df.c * df.v).groupby(df.date).sum()
    D["ds"] = np.r_[0, np.cumsum(D.n.values)[:-1]]
    pc = D.c.shift(1); ratio = D.o / pc
    split = (ratio < 0.75) | (ratio > 1.33)
    # back-adjust closes over split-like gaps so the daily trend filter is not broken by them
    f = np.where(split, ratio, 1.0); cum = np.cumprod(f[::-1])[::-1]; adj = D.c.values * np.r_[cum[1:], 1.0]
    adj = pd.Series(adj, index=D.index); ema = adj.ewm(span=20, adjust=False).mean()
    med = D.dv.rolling(20, min_periods=15).median().shift(1)
    full = (D.n == 78) & (D.bmax == 77)
    elig = full & (med > 10e6) & (pc > 5) & ~split & (D.index >= START) & (D.index.isin(days))
    liq = (med > 100e6)
    pdh = D.h.shift(1).where(~split); pdl = D.l.shift(1).where(~split)
    up = (adj > ema).shift(1, fill_value=False); dn = (adj < ema).shift(1, fill_value=False)
    wk = pd.Series(week, index=days).reindex(D.index).fillna(0).astype(np.int64).values
    A = lambda x, t: np.ascontiguousarray(np.asarray(x), dtype=t)
    o, h, l, c, v = (A(d[k], np.float64) for k in "ohlcv")
    ds, nbar = A(D.ds, np.int64), A(D.n, np.int64)
    elig_, liq_ = A(elig, np.bool_), A(liq.fillna(False), np.bool_)
    dates = A(D.index.values, np.float64)
    ev = np.zeros((G.NEV, 2, 4, int(week.max()) + 1, G.NH, 3))
    tr = np.zeros((int(os.environ.get("MAXTR", 400000)), G.NTC), np.float32); trn = np.zeros(1, np.int64)
    seed = zlib.crc32(sym.encode())
    G.run(0, o, h, l, c, v, A(d["bar"], np.int64), ds, nbar, elig_, liq_, A(pdh, np.float64), A(pdl, np.float64), A(up, np.bool_), wk, dates, ev, tr, trn, seed)
    G.run(1, -o, -l, -h, -c, v, A(d["bar"], np.int64), ds, nbar, elig_, liq_, A(-pdl, np.float64), A(-pdh, np.float64), A(dn, np.bool_), wk, dates, ev, tr, trn, seed + 1)
    return sym, ev, tr[:trn[0]].copy()

def init():
    global CAL
    CAL = calendar()

if __name__ == "__main__":
    init()
    stocks = sorted({f[:-4] for p in ("old", "recent") for f in os.listdir(f"{ARCH}/{p}")} - {"TJX"} - set(INDEX))
    if os.environ.get("LIMIT"): stocks = stocks[::int(os.environ["LIMIT"])]
    syms = INDEX + stocks
    tot = {"stock": 0, "index": 0}; n = 0
    os.makedirs(f"{WORK}/trades", exist_ok=True)
    with mp.Pool(4, initializer=init) as pool:
        for r in pool.imap_unordered(one, syms, chunksize=2):
            if r is None: continue
            sym, ev, tr = r
            tot["index" if sym in INDEX else "stock"] += ev
            np.save(f"{WORK}/trades/{sym}.npy", tr)
            n += 1
            if n % 25 == 0: print(n, flush=True)
    np.savez_compressed(f"{WORK}/events.npz", stock=tot["stock"], index=tot["index"], days=CAL[0], week=CAL[1])
    print("done", n)
