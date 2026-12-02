"""Peer-relative reversal, both directions, with the quiet (no news-like day) filter.

James's idea: compare a stock with similar stocks rather than the sector ETF.
  sector   every universe stock in the same sector (equal weight)
  size     the 10 same-sector stocks closest in size (60-day median dollar volume as the size proxy:
           no point-in-time share counts in the free data)
  similar  the 10 same-sector stocks whose daily returns matched it best over the last year
Signal: 5-day return minus the peers' 5-day return, in standard deviations of that gap (60 days ending
before the 5-day window). Buy below -N, short above +N; close inside 0.5 or after 10 days.
Quiet = no day in the window that moved 3+ sd against peers on 2x+ usual volume.
Edge = side-adjusted return minus the average universe stock over the same days.
"""
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, SIZES, TAG, Data, cost, score, tstat

D = Data()
T = len(D.dates)
st = D.stocks
R = D.ret[st].to_numpy()
ok = ~np.isnan(R)
R0 = np.nan_to_num(R)
DV = (D.c[st] * D.v[st]).rolling(60).median().to_numpy()
U = D.univ.to_numpy()


def peer_returns(kind: str, k: int = 10) -> np.ndarray:
    P = np.full_like(R, np.nan)
    for t0 in range(252, T, 21):
        sec = D.sector_map(t0)
        idx = np.array([st.index(s) for s in sec.index if U[t0, st.index(s)]])
        if len(idx) == 0:
            continue
        secs = sec.reindex([st[i] for i in idx]).to_numpy()
        W = np.zeros((len(st), len(st)))
        win = R0[t0 - 251: t0 + 1][:, idx]
        zc = (win - win.mean(0)) / (win.std(0) + 1e-12)
        corr = zc.T @ zc / len(win)
        lsz = np.log(DV[t0, idx])
        for a, i in enumerate(idx):
            same = (secs == secs[a])
            same[a] = False
            cand = np.flatnonzero(same)
            if len(cand) < 3:
                continue
            if kind == "size":
                cand = cand[np.argsort(np.abs(lsz[cand] - lsz[a]))[:k]]
            elif kind == "similar":
                cand = cand[np.argsort(-corr[a, cand])[:k]]
            W[i, idx[cand]] = 1.0
        rows = slice(t0 + 1, min(t0 + 22, T))
        num = R0[rows] @ W.T
        den = ok[rows].astype(float) @ W.T
        with np.errstate(invalid="ignore", divide="ignore"):
            P[rows] = np.where(den > 0, num / den, np.nan)
    return P


def trades(sig: np.ndarray, enter: float, maxhold: int = 10) -> list:
    out = []
    for j in range(sig.shape[1]):
        v = sig[:, j]
        pos, t_in = False, None
        for t in np.flatnonzero(~np.isnan(v)):
            if not pos and v[t] < -enter and U[t, j] and t < T - 1:
                pos, t_in = True, t
            elif pos and (v[t] > -0.5 or t - t_in >= maxhold):
                out.append((st[j], t_in, t))
                pos = False
    return out


Cf = pd.DataFrame(D.C).ffill().to_numpy()
sc = np.array([D.col[x] for x in st])
VR = (D.v[st] / D.v[st].rolling(60).median().shift(1)).to_numpy()


def signals(kind: str):
    """5-day gap to peers in sd, and the loud-day flag, for one peer definition."""
    rel = pd.DataFrame(R - peer_returns(kind))
    sd = rel.rolling(60, min_periods=40).std().shift(5)
    z5 = (rel.rolling(5).sum() / (sd * np.sqrt(5))).to_numpy()
    loud = (((rel / rel.rolling(60, min_periods=40).std().shift(1)).abs() > 3).to_numpy() & (VR > 2))
    return z5, pd.DataFrame(loud).rolling(5).max().fillna(0).astype(bool).to_numpy()


if __name__ == "__main__":
    rows, keep = [], {}
    for kind in ["sector", "size", "similar"]:
        rel = pd.DataFrame(R - peer_returns(kind))
        sd = rel.rolling(60, min_periods=40).std().shift(5)
        z5 = (rel.rolling(5).sum() / (sd * np.sqrt(5))).to_numpy()
        loud = (((rel / rel.rolling(60, min_periods=40).std().shift(1)).abs() > 3).to_numpy() & (VR > 2))
        LOUD = pd.DataFrame(loud).rolling(5).max().fillna(0).astype(bool).to_numpy()
        for enter in (2.0, 3.0):
            for side, sgn in (("buy", 1), ("short", -1)):
                tr = pd.DataFrame(trades(sgn * z5, enter), columns=["sym", "t_in", "t_out"])
                s = score(D, tr)
                j = s.sym.map({x: i for i, x in enumerate(st)}).to_numpy()
                s["loud"] = LOUD[s.t_in.to_numpy(), j]
                s["mk"] = [np.nanmean(Cf[b, sc[U[a]]] / D.C[a, sc[U[a]]] - 1) for a, b in zip(s.t_in, s.t_out)]
                s["ret"] = sgn * s.r_long
                s["edge"] = sgn * (s.r_long - s.mk)
                keep[(kind, enter, side)] = s
                for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
                    p = s[(s.date >= lo) & (s.date <= hi)]
                    yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
                    for tag, g in [("all", p), ("quiet", p[~p.loud]), ("loud", p[p.loud])]:
                        if len(g) < 20:
                            continue
                        rows.append(dict(peers=kind, sd=enter, side=side, period=lab, group=tag, trades=len(g),
                                         per_year=round(len(g) / yrs), days=round(g.days.mean(), 1),
                                         win=round((g.ret > 0).mean() * 100, 1), raw=round(g.ret.mean() * 100, 3),
                                         edge=round(g.edge.mean() * 100, 3), t=round(tstat(g.edge, g.date), 2),
                                         **{f"net {k_}": round((g.ret.mean() - cost(2, v)) * 100, 3) for k_, v in SIZES.items()}))
        print(kind, "done", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(OUT / f"peers{TAG}.csv", index=False)
    pickle.dump(keep, open(CACHE / f"peer_trades{TAG}.pkl", "wb"))
    pd.set_option("display.width", 250, "display.max_rows", 500)
    print(df[df.group != "loud"].to_string(index=False))
