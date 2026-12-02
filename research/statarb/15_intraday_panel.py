"""Pack the 5-minute Alpaca archive into one array for the intraday tests.

Reads project files backtesting-data/raw-alpaca-bars/5min/ (root files, old/ to Nov 2024, recent/ after)
and writes data/cache/statarb/intraday_{close,volume}.npy as [day, bar 0..77, stock] float32, plus the day's
first-bar open, with the day and symbol lists. Prices are unadjusted, which is fine inside one session.
"""
import os
import pickle
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from common import CACHE, Data

SRC = "/mnt/project-files/backtesting-data/raw-alpaca-bars/5min/"


def load(sym: str):
    parts = []
    for sub in ("", "old/", "recent/"):
        p = f"{SRC}{sub}{sym}.npz"
        if os.path.exists(p):
            z = np.load(p)
            parts.append({k: z[k] for k in ("date", "bar", "o", "c", "v")})
            if sub == "":
                break
    if not parts:
        return sym, None
    return sym, {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


if __name__ == "__main__":
    D = Data()
    days = np.array([int(d.strftime("%Y%m%d")) for d in D.dates])
    syms = [s for s in D.stocks]
    C = np.full((len(days), 78, len(syms)), np.nan, dtype=np.float32)
    V = np.zeros((len(days), 78, len(syms)), dtype=np.float32)
    O = np.full((len(days), len(syms)), np.nan, dtype=np.float32)
    have = []
    with ThreadPoolExecutor(8) as ex:
        for n, (sym, d) in enumerate(ex.map(load, [s.replace(".", "-") for s in syms])):
            j = n
            if d is None:
                d2 = load(syms[n])[1]
                if d2 is None:
                    continue
                d = d2
            di = np.searchsorted(days, d["date"])
            ok = (di < len(days)) & (days[np.minimum(di, len(days) - 1)] == d["date"]) & (d["bar"] < 78)
            C[di[ok], d["bar"][ok], j] = d["c"][ok]
            V[di[ok], d["bar"][ok], j] = d["v"][ok]
            first = ok & (d["bar"] == 0)
            O[di[first], j] = d["o"][first]
            have.append(syms[n])
            if n % 100 == 0:
                print(n, sym, flush=True)
    np.save(CACHE / "intraday_close.npy", C)
    np.save(CACHE / "intraday_volume.npy", V)
    np.save(CACHE / "intraday_open.npy", O)
    pickle.dump((days, syms, have), open(CACHE / "intraday_meta.pkl", "wb"))
    print("stocks with bars", len(have), "of", len(syms), "coverage", float(np.isfinite(C).mean()))
