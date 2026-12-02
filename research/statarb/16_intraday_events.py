"""Intraday stat arb events on 5-minute bars.

At every 15-minute mark from 10:00 to 15:00 New York, for each S&P 500 member: its 30-minute return minus
its sector's average 30-minute return, in units of the stock's own usual size of move (60-day daily
standard deviation against the market, scaled to 30 minutes). An event is a gap beyond 2.5 sd either way.
Entry is one 5-minute bar after the mark. Outcomes: the stock's return minus its sector's over the next
30 and 60 minutes and to the close ("edge"), and the raw return. Features known at the mark are saved for
the score: the gap, the gap since the open, volume against usual for that time of day, the market's own
30-minute move, how many stocks are out of line at that mark, time of day, yesterday's 5-day peer gap,
yesterday's market volatility rank, share price.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, SECTOR_ETFS, Data

D = Data()
days, syms, have = pickle.load(open(CACHE / "intraday_meta.pkl", "rb"))
C = np.load(CACHE / "intraday_close.npy", mmap_mode="r")
V = np.load(CACHE / "intraday_volume.npy", mmap_mode="r")
O = np.load(CACHE / "intraday_open.npy")
T, _, N = C.shape
U = D.univ.to_numpy()
R = D.ret[syms].to_numpy()
mkt = np.nanmean(np.where(U, R, np.nan), axis=1, keepdims=True)
SIG = pd.DataFrame(R - mkt).rolling(60, min_periods=40).std().shift(1).to_numpy()   # usual daily move vs market
z5, _ = pickle.load(open(CACHE / "size_peer_signals.pkl", "rb"))
Z5 = np.vstack([np.full((1, N), np.nan), z5[:-1]])                                 # yesterday's daily peer gap
spy = D.c["SPY"]
VOLRANK = (spy.pct_change().rolling(20).std().rolling(252).rank(pct=True)).shift(1).to_numpy()
MARKS = list(range(5, 66, 3))                                                       # bar closes at 10:00 ... 15:00
K = 2.5

# usual 30-minute volume for each mark: average of the previous 20 sessions
V30 = np.stack([np.asarray(V[:, b - 5: b + 1, :]).sum(1) for b in MARKS], axis=1)   # [day, mark, stock]
cs = np.cumsum(np.nan_to_num(V30), axis=0)
USUAL = np.full_like(V30, np.nan)
USUAL[20:] = (cs[19:-1] - np.vstack([np.zeros((1,) + cs.shape[1:]), cs[:-21]])) / 20

sec_idx = np.full((T, N), -1, dtype=np.int16)
for t0 in range(252, T, 21):
    sec = D.sector_map(t0)
    code = sec.map({e: i for i, e in enumerate(SECTOR_ETFS)})
    sec_idx[t0 + 1: t0 + 22, [syms.index(s) for s in sec.index]] = code.to_numpy()
S = len(SECTOR_ETFS)


def sector_mean(x: np.ndarray, M: np.ndarray) -> np.ndarray:
    """x: (N,) returns with NaN; M: (N, S) one-hot of valid members. Returns each stock's sector mean."""
    ok = np.isfinite(x)
    num = np.where(ok, x, 0.0) @ M
    den = ok.astype(np.float32) @ M
    with np.errstate(invalid="ignore", divide="ignore"):
        m = num / den
    return m


rows = []
for t in range(300, T):
    P = np.asarray(C[t], dtype=np.float64)                 # (78, N)
    u = U[t - 1] & (sec_idx[t] >= 0) & np.isfinite(SIG[t]) & np.isfinite(O[t])
    if u.sum() < 100 or np.isfinite(P[77]).sum() < 100:
        continue
    P = pd.DataFrame(P).ffill().to_numpy()
    M = np.zeros((N, S), dtype=np.float32)
    M[np.flatnonzero(u), sec_idx[t][u]] = 1.0
    sx = np.where(u, sec_idx[t], 0)
    s30 = SIG[t] * np.sqrt(6 / 78)
    done = np.zeros((2, N), dtype=bool)                    # one buy and one short event per stock per day
    for mi, b in enumerate(MARKS):
        r30 = P[b] / (O[t] if b == 5 else P[b - 6]) - 1     # 10:00 mark: from the open (bar -1 would be the close)
        sm = sector_mean(np.where(u, r30, np.nan), M)
        z = (r30 - sm[sx]) / s30
        rd = P[b] / O[t] - 1
        zd = (rd - sector_mean(np.where(u, rd, np.nan), M)[sx]) / (SIG[t] * np.sqrt((b + 1) / 78))
        out = u & np.isfinite(z) & (np.abs(z) > K)
        nout = int(out.sum())
        if nout == 0:
            continue
        mk30 = np.nanmean(r30[u])
        e = b + 1
        outs = {}
        for name, x in (("30m", min(e + 6, 77)), ("60m", min(e + 12, 77)), ("close", 77)):
            r = P[x] / P[e] - 1
            outs[name] = (r, r - sector_mean(np.where(u, r, np.nan), M)[sx])
        for side, sgn in ((0, 1), (1, -1)):
            pick = np.flatnonzero(out & (sgn * z < 0) & ~done[side])
            if len(pick) == 0:
                continue
            done[side, pick] = True
            for j in pick:
                rows.append((t, b, j, sgn, z[j], zd[j], V30[t, mi, j] / USUAL[t, mi, j] if USUAL[t, mi, j] > 0 else np.nan,
                             mk30, nout, Z5[t, j], VOLRANK[t], P[b, j],
                             outs["30m"][0][j], outs["30m"][1][j], outs["60m"][0][j], outs["60m"][1][j],
                             outs["close"][0][j], outs["close"][1][j]))
    if t % 250 == 0:
        print(D.dates[t].date(), len(rows), flush=True)
ev = pd.DataFrame(rows, columns=["t", "bar", "j", "side", "z", "zday", "volx", "mkt30", "crowd", "z5", "volrank", "price",
                                 "r30", "e30", "r60", "e60", "rclose", "eclose"])
ev["date"] = D.dates[ev.t]
ev["sym"] = np.array(syms)[ev.j]
for c in ("r30", "e30", "r60", "e60", "rclose", "eclose"):
    ev[c] = ev[c] * ev.side                               # side-adjusted: positive = the trade made money
ev.to_pickle(CACHE / "intraday_events.pkl")
print(len(ev), ev.side.value_counts().to_dict())
