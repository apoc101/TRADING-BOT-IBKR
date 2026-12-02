"""Per stock and day, pull prices at set times of day out of the 5-minute archive.
Bars are numbered from the 9:30 open (bar 0 = 9:30-9:35). Usage: python 7_intraday_features.py <archive_dir> <out.npz>"""
import sys, os, glob, numpy as np
arch, out = sys.argv[1], sys.argv[2]
files = {}
for f in glob.glob(arch + "/**/*.npz", recursive=True):
    files.setdefault(os.path.basename(f)[:-4], []).append(f)
syms = sorted(files)
TIMES = {"0935": 1, "0945": 3, "1000": 6, "1030": 12, "1130": 24, "1300": 42, "1500": 66}   # entry = open of this bar
alld = set(); per = {}
for n_, s in enumerate(syms):
    parts = [np.load(f) for f in sorted(files[s], key=lambda x: ("old" not in x, "recent" in x))]
    cat = {k: np.concatenate([p[k] for p in parts]) for k in ("date", "bar", "o", "h", "l", "c", "v")}
    order = np.lexsort((cat["bar"], cat["date"])); cat = {k: v[order] for k, v in cat.items()}
    key = cat["date"].astype(np.int64) * 1000 + cat["bar"]; _, ui = np.unique(key, return_index=True); cat = {k: v[ui] for k, v in cat.items()}
    keep = (cat["bar"] >= 0) & (cat["bar"] <= 77); cat = {k: v[keep] for k, v in cat.items()}
    d, b = cat["date"], cat["bar"]
    starts = np.flatnonzero(np.r_[True, d[1:] != d[:-1]]); ends = np.r_[starts[1:], len(d)]
    rec = np.full((len(starts), 4 + 4 * len(TIMES)), np.nan)
    for i, (a, e) in enumerate(zip(starts, ends)):
        bb = b[a:e]
        rec[i, 0] = cat["o"][a]; rec[i, 1] = cat["c"][e - 1]; rec[i, 2] = bb[0]; rec[i, 3] = bb[-1]
        pv = np.cumsum(cat["c"][a:e] * cat["v"][a:e]); vv = np.cumsum(cat["v"][a:e])
        for j, (nm, k) in enumerate(TIMES.items()):
            p = np.searchsorted(bb, k)                    # first bar at or after the entry time
            if p == 0 or p >= e - a or bb[p] > k + 2: continue
            rec[i, 4 + 4 * j] = cat["o"][a + p]                         # entry price
            rec[i, 5 + 4 * j] = cat["l"][a:a + p].min()                 # low so far
            rec[i, 6 + 4 * j] = cat["h"][a:a + p].max()                 # high so far
            rec[i, 7 + 4 * j] = pv[p - 1] / vv[p - 1] if vv[p - 1] > 0 else np.nan   # VWAP so far
    per[s] = (d[starts], rec); alld |= set(d[starts].tolist())
    if n_ % 50 == 0: print(n_, len(syms), flush=True)
dates = np.array(sorted(alld)); pos = {x: i for i, x in enumerate(dates)}
A = np.full((len(dates), len(syms), 4 + 4 * len(TIMES)), np.nan, dtype=np.float32)
for j, s in enumerate(syms):
    dd, rec = per[s]; A[[pos[x] for x in dd.tolist()], j] = rec
np.savez_compressed(out, dates=dates, syms=np.array(syms), A=A, times=np.array(list(TIMES)))
print("done", A.shape)
