"""Turn the engine output into tables: the outcome book (per event), every chained variant, the random comparison.
Usage: python 3_analyse.py <work_dir> <out_dir>"""
import os, sys, glob, json, itertools, numpy as np, pandas as pd
import engine as G
WORK, OUT = sys.argv[1:3]
os.makedirs(OUT, exist_ok=True)
INDEX = ["SPY", "QQQ", "IWM", "DIA"]
SIZE = 500.0
PERIODS = {"2018-21": (20180101, 20211231), "2022-24": (20220101, 20241231), "2025-26": (20250101, 20261231)}
COLS = "chain level dir date bar0 sp disp bias disc av liq px lim week g0 g1 g2 g3 w0 w1 w2 w3 r0 r1 r2 r3 rw0 rw1 rw2 rw3 hold x1 x2 x3".split()
TN = ["1.5R", "2R", "3R", "close"]

# ---------------- outcome book ----------------
z = np.load(f"{WORK}/events.npz"); days, week = z["days"], z["week"]
wk_first = pd.Series(days).groupby(week).first()
rows = []
for grp in ("stock", "index"):
    ev = z[grp]                                   # event, side, time bucket, week, horizon, (n, sum, wins)
    for pn, (a, b) in PERIODS.items():
        wsel = wk_first.index[(wk_first >= a) & (wk_first <= b)].values
        for e, name in enumerate(G.EVENTS):
            for side, sl in (("both", slice(None)), ("long", slice(0, 1)), ("short", slice(1, 2))):
                x = ev[e, sl][:, :, wsel].sum(axis=(0, 1))          # week, horizon, stat
                n = x[:, 0, 0].sum()
                if n == 0: continue
                r = dict(group=grp, period=pn, event=name, side=side, n=int(n))
                for q, hn in enumerate(["+15m", "+30m", "+1h", "close"]):
                    r[f"bp_{hn}"] = 1e4 * x[:, q, 1].sum() / n
                    wm = x[:, q, 1][x[:, q, 0] > 0] / x[:, q, 0][x[:, q, 0] > 0]
                    r[f"t_{hn}"] = wm.mean() / (wm.std(ddof=1) / np.sqrt(len(wm))) if len(wm) > 5 else np.nan
                    r[f"win_{hn}"] = x[:, q, 2].sum() / n
                rows.append(r)
book = pd.DataFrame(rows); book.to_csv(f"{OUT}/outcome_book.csv", index=False)

# ---------------- trades ----------------
parts = []
for f in sorted(glob.glob(f"{WORK}/trades/*.npy")):
    a = np.load(f)
    if len(a) == 0: continue
    d = pd.DataFrame(a, columns=COLS); d["sym"] = os.path.basename(f)[:-4]; parts.append(d)
T = pd.concat(parts, ignore_index=True); del parts
T["index"] = T.sym.isin(INDEX)
T["date"] = T.date.round().astype(int)
sh = SIZE / T.px
comm = (np.minimum(np.maximum(0.35, 0.0035 * sh), 0.01 * SIZE) + 0.003 * sh) / SIZE
half = np.where(T["index"], 0.0001, np.where(T.liq > 0, 0.0005, 0.0010))
for t in range(4):
    T[f"n{t}"] = T[f"g{t}"] - 2 * comm - np.where(T.lim > 0, 0, half) - np.where(T[f"w{t}"] == 1, 0, half)
    T[f"rn{t}"] = T[f"r{t}"] - 2 * comm - half - np.where(T[f"rw{t}"] == 1, 0, half)
T["period"] = np.select([T.date <= 20211231, T.date <= 20241231], ["2018-21", "2022-24"], "2025-26")
T["sess"] = np.select([T.bar0 < 18, T.bar0 < 48], [0, 1], 2)          # 9:30-11:00, 11:00-13:30, 13:30-15:30
T["dispb"] = (T.disp >= 1.5).astype(int)
T["stopb"] = (T.sp >= 0.004).astype(int)
T.to_parquet(f"{WORK}/trades_all.parquet")
print("trades", len(T), "stocks", (~T["index"]).sum(), flush=True)

# cell sums, then every variant is a union of cells
keys = ["index", "period", "chain", "level", "dir", "sess", "bias", "disc", "dispb", "stopb"]
agg = {"n": ("g1", "size")}
for t in range(4):
    for p in ("n", "g", "rn", "r"):
        agg[f"{p}{t}"] = (f"{p}{t}", "sum")
    T[f"R{t}"] = T[f"g{t}"] / T.sp; T[f"rR{t}"] = T[f"r{t}"] / T.sp
    agg[f"R{t}"] = (f"R{t}", "sum"); agg[f"rR{t}"] = (f"rR{t}", "sum")
    T[f"q{t}"] = T[f"n{t}"] ** 2; agg[f"q{t}"] = (f"q{t}", "sum")
    T[f"win{t}"] = (T[f"n{t}"] > 0).astype(float); agg[f"win{t}"] = (f"win{t}", "sum")
C = T.groupby(keys).agg(**agg).reset_index()
C.to_parquet(f"{OUT}/cells.parquet")

def variants(C, idx):
    C = C[C["index"] == idx]
    out = []
    chain_levels = [(ch, lv) for ch in (0, 1, 2, 3, 4, 7, 8) for lv in (0, 1, 2, 3, -1)] + [(5, 4), (6, 4)]
    for (ch, lv), d, se, bi, di, dp, st in itertools.product(chain_levels, (-1, 0, 1), (-1, 0, 2), (-1, 1), (-1, 1), (-1, 1), (-1, 1)):
        m = C.chain == ch
        if lv >= 0: m &= C.level == lv
        if d >= 0: m &= C.dir == d
        if se >= 0: m &= C.sess == se
        if bi >= 0: m &= C.bias == 1
        if di >= 0: m &= C.disc == 1
        if dp >= 0: m &= C.dispb == 1
        if st >= 0: m &= C.stopb == 1
        s = C[m].groupby("period").sum(numeric_only=True)
        for t in range(4):
            r = dict(chain=G.CHAINS[ch], level="any" if lv < 0 else G.LEVELS[lv], side=["both", "long", "short"][d + 1],
                     session=["all day", "NY open 9:30-11:00", "", "afternoon 13:30-15:30"][se + 1], bias="with daily trend" if bi > 0 else "any",
                     zone="discount/premium" if di > 0 else "any", displacement=">=1.5 ATR" if dp > 0 else "any",
                     stop=">=0.4%" if st > 0 else "any", target=TN[t])
            for pn in PERIODS:
                if pn in s.index and s.loc[pn, "n"] > 0:
                    x = s.loc[pn]; n = x.n
                    r[f"n_{pn}"] = int(n); r[f"net_{pn}"] = 100 * x[f"n{t}"] / n; r[f"gross_{pn}"] = 100 * x[f"g{t}"] / n
                    r[f"R_{pn}"] = x[f"R{t}"] / n; r[f"win_{pn}"] = x[f"win{t}"] / n
                    sd = np.sqrt(max(x[f"q{t}"] / n - (x[f"n{t}"] / n) ** 2, 1e-12)); r[f"t_{pn}"] = (x[f"n{t}"] / n) / (sd / np.sqrt(n))
                    r[f"rnd_net_{pn}"] = 100 * x[f"rn{t}"] / n; r[f"rnd_R_{pn}"] = x[f"rR{t}"] / n
                else:
                    r[f"n_{pn}"] = 0
            out.append(r)
    return pd.DataFrame(out)

for idx, nm in ((False, "stocks"), (True, "index")):
    V = variants(C, idx); V.to_csv(f"{OUT}/variants_{nm}.csv", index=False)
    print(nm, len(V), flush=True)
