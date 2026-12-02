"""Intraday gap test on small and mid caps, 30-minute bars (run with STATARB_PANEL=smid).

Same idea as 16_intraday_events.py at half-hour marks 10:00 to 15:00: the stock's last 30-minute return
minus its sector's, in units of its usual 30-minute move; event beyond 2.5 sd; first per stock, side, day.
Two entries: at the mark's own close (optimistic: the signal uses that price) and one bar (30 minutes) later.
Edge = side-adjusted return minus the sector's. Splits by one-year beta, 60-day volatility and size rank.
Costs on tiered fees with 0.10% slippage a side: 0.41% a round trip at £300, 0.26% at £1,000.
Universe: the 250 highest-beta, most volatile names from today's list of profitable $1bn+ stocks
(19_download_smid_30min.py), 2019 to Nov 2025; failed companies are missing. Design Jun 2019-2022, check 2023-21 Nov 2025.
"""
import glob
import pickle

import numpy as np
import pandas as pd

from common import CACHE, OUT, PANEL, SECTOR_ETFS, Data

assert PANEL == "smid"
D = Data()
st = D.stocks
T, N = len(D.dates), len(st)
C = np.full((T, 13, N), np.nan, dtype=np.float32)
O = np.full((T, N), np.nan, dtype=np.float32)
IN = np.zeros(N, dtype=bool)                                 # the 250 downloaded high-beta names
for f in sorted(glob.glob(str(CACHE / "smid30" / "*.npz"))):
    j = st.index(f.split("/")[-1][:-4])
    z = np.load(f)
    C[:, :, j] = z["C"]
    O[:, j] = z["O"]
    IN[j] = True
DESIGN, CHECK = ("2019-06-01", "2022-12-31"), ("2023-01-01", "2025-11-21")   # intraday bars start Jan 2019
print("coverage", float(np.isfinite(C).mean()), flush=True)
U = D.univ.to_numpy() & IN
R = D.ret[st]
mkt = R.where(D.univ).mean(axis=1)
SIG = R.sub(mkt, axis=0).rolling(60, min_periods=40).std().shift(1).to_numpy()
spy_r = D.ret["SPY"]
BETA = (R.rolling(252, min_periods=120).cov(spy_r).div(spy_r.rolling(252, min_periods=120).var(), axis=0)).shift(1)
BETAR = BETA.where(D.univ).rank(axis=1, pct=True).to_numpy()
BETA = BETA.to_numpy()
VOLR = R.rolling(60).std().where(D.univ).rank(axis=1, pct=True).shift(1).to_numpy()
SIZER = (D.c[st] * D.v[st]).rolling(60).median().where(D.univ).rank(axis=1, pct=True).shift(1).to_numpy()
sec_idx = np.full((T, N), -1, dtype=np.int16)
for t0 in range(252, T, 21):
    sec = D.sector_map(t0)
    sec_idx[t0 + 1: t0 + 22, [st.index(s) for s in sec.index]] = sec.map({e: i for i, e in enumerate(SECTOR_ETFS)}).to_numpy()
S = len(SECTOR_ETFS)
K = 2.5


def smean(x, M):
    """Sector average among the 250; sectors with under 8 live names use the whole group's average."""
    ok = np.isfinite(x)
    den = ok.astype(np.float32) @ M
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (np.where(ok, x, 0.0) @ M) / den
    return np.where(den >= 8, m, np.nanmean(x))


rows = []
T0 = int(np.searchsorted(D.dates, pd.Timestamp('2019-03-01')))
for t in range(T0, T):
    u = U[t - 1] & (sec_idx[t] >= 0) & np.isfinite(SIG[t]) & np.isfinite(O[t])
    if u.sum() < 60:
        continue
    P = pd.DataFrame(np.asarray(C[t], dtype=np.float64)).ffill().to_numpy()
    if np.isfinite(P[12]).sum() < 60:
        continue
    M = np.zeros((N, S), dtype=np.float32)
    M[np.flatnonzero(u), sec_idx[t][u]] = 1.0
    sx = np.where(u, sec_idx[t], 0)
    s30 = SIG[t] * np.sqrt(1 / 13)
    done = np.zeros((2, N), dtype=bool)
    for b in range(0, 11):                                  # bar closes 10:00 ... 15:00
        r30 = P[b] / (O[t] if b == 0 else P[b - 1]) - 1
        z = (r30 - smean(np.where(u, r30, np.nan), M)[sx]) / s30
        out = u & np.isfinite(z) & (np.abs(z) > K)
        if not out.any():
            continue
        res = {}
        for ename, e in (("now", b), ("late", b + 1)):
            for h, x in (("30", min(e + 1, 12)), ("60", min(e + 2, 12)), ("close", 12)):
                r = P[x] / P[e] - 1
                res[ename, h] = (r, r - smean(np.where(u, r, np.nan), M)[sx])
        for side, sgn in ((0, 1), (1, -1)):
            pick = np.flatnonzero(out & (sgn * z < 0) & ~done[side])
            done[side, pick] = True
            for j in pick:
                rows.append((t, b, j, sgn, z[j], BETA[t, j], BETAR[t, j], VOLR[t, j], SIZER[t, j], SIG[t, j], int(out.sum()))
                            + tuple(sgn * res[e, h][k][j] for e in ("now", "late") for h in ("30", "60", "close") for k in (0, 1)))
cols = ["t", "bar", "j", "side", "z", "beta", "betarank", "volrank", "sizerank", "dailysd", "crowd"] + \
       [f"{k}{h}_{e}" for e in ("now", "late") for h in ("30", "60", "close") for k in ("r", "e")]
ev = pd.DataFrame(rows, columns=cols)
ev["date"] = D.dates[ev.t]
ev.to_pickle(CACHE / "intraday_events_smid.pkl")
ev = ev[(ev.date >= DESIGN[0]) & (ev.date <= CHECK[1])]
ev["period"] = np.where(ev.date <= DESIGN[1], "design", "check")
CUTS = {"all 250 high-beta small and mid caps": ev.z == ev.z, "highest-beta fifth": ev.betarank >= 0.8, "highest-beta 5%": ev.betarank >= 0.95,
        "beta above 1.5": ev.beta > 1.5, "beta above 2": ev.beta > 2, "wildest fifth": ev.volrank >= 0.8,
        "wildest 5%": ev.volrank >= 0.95, "smallest fifth": ev.sizerank < 0.2,
        "smallest fifth and wildest fifth": (ev.sizerank < 0.2) & (ev.volrank >= 0.8),
        "highest-beta fifth, gap beyond 4 sd": (ev.betarank >= 0.8) & (ev.z.abs() > 4),
        "10+ stocks out of line at that mark": ev.crowd >= 10, "gap beyond 4 sd": ev.z.abs() > 4,
        "daily move over 4%": ev.dailysd > 0.04}
out = []
for name, m in CUTS.items():
    for side, sn in ((1, "buy"), (-1, "short")):
        for per in ("design", "check"):
            g = ev[m & (ev.period == per) & (ev.side == side)]
            if len(g) < 50:
                continue
            nd = ev[ev.period == per].date.nunique()
            gd = lambda c: g[c].groupby(g.date.to_numpy()).mean()
            d_ = gd("eclose_late")
            out.append(dict(group=name, side=sn, period=per, per_day=round(len(g) / nd, 1),
                            e30_now=round(g.e30_now.mean() * 100, 3), e60_now=round(g.e60_now.mean() * 100, 3),
                            eclose_now=round(g.eclose_now.mean() * 100, 3), e30_late=round(g.e30_late.mean() * 100, 3),
                            e60_late=round(g.e60_late.mean() * 100, 3), eclose_late=round(g.eclose_late.mean() * 100, 3),
                            t_late=round(d_.mean() / d_.std(ddof=1) * np.sqrt(len(d_)), 1),
                            raw_close_late=round(g.rclose_late.mean() * 100, 3), win=round((g.rclose_late > 0).mean() * 100, 1)))
df = pd.DataFrame(out)
df.to_csv(OUT / "intraday_smid.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 200)
print(df.to_string(index=False))
