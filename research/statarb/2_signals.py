"""Build stat arb trade lists (no costs yet). Four families:

  pairs_dist   Gatev distance pairs: closest 20 same-sector pairs over 12 months, traded for 6
  pairs_coint  Cointegrated same-sector pairs (Engle-Granger, Dickey-Fuller t), traded for 6 months
  sscore       Avellaneda-Lee sector-residual s-score, 60-day window
  resid5       5-day sector-relative loser (plain residual reversal)

Each trade has a long leg (the cheap side) and, where it exists, the leg a margin account would short.
"""
import pickle
import sys

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

from common import CACHE, SECTOR_ETFS, Data

D = Data()
T = len(D.dates)
FORM, TRADE = 252, 126


def pairs(method: str, top: int = 20, entry: float = 2.0, stop: float = 4.0, maxhold: int = 60):
    """After a stop the pair is not re-opened until its spread has crossed back through zero."""
    out = []
    lc = np.log(D.c)
    for t0 in range(FORM, T - 1, TRADE):                       # t0 = last formation day
        sec = D.sector_map(t0)
        ok = D.univ.iloc[t0]
        names = [s for s in sec.index if ok.get(s, False)]
        f = lc[names].iloc[t0 - FORM + 1: t0 + 1]
        f = f - f.iloc[0]
        cands = []
        for etf in SECTOR_ETFS:
            g = [s for s in names if sec[s] == etf]
            if len(g) < 2:
                continue
            X = f[g].to_numpy()
            if method == "dist":
                ssd = ((X[:, :, None] - X[:, None, :]) ** 2).sum(0)
                for i in range(len(g)):
                    for j in range(i + 1, len(g)):
                        sp = X[:, i] - X[:, j]
                        cands.append((ssd[i, j], g[i], g[j], 1.0, sp.mean(), sp.std()))
            else:
                for i in range(len(g)):
                    for j in range(i + 1, len(g)):
                        y, x = X[:, i], X[:, j]
                        b = np.cov(y, x)[0, 1] / x.var(ddof=1)
                        if not 0.5 < b < 2.0:
                            continue
                        sp = y - b * x
                        mu = sp.mean()
                        e = sp - mu
                        de, e1 = np.diff(e), e[:-1]
                        g_ = (e1 @ de) / (e1 @ e1)
                        se = np.sqrt(((de - g_ * e1) ** 2).sum() / (len(de) - 1) / (e1 @ e1))
                        cands.append((g_ / se, g[i], g[j], b, mu, e.std()))   # most negative = best
        cands.sort(key=lambda z: z[0])
        used, chosen = set(), []
        for cnd in cands:                                      # each stock in one pair at most
            if cnd[1] in used or cnd[2] in used:
                continue
            if method == "coint" and cnd[0] > -3.4:            # ~5% Engle-Granger critical value
                break
            chosen.append(cnd)
            used |= {cnd[1], cnd[2]}
            if len(chosen) == top:
                break
        end = min(t0 + TRADE, T - 1)
        for _, a, b_, beta, mu, sd in chosen:
            base = lc[[a, b_]].iloc[t0 - FORM + 1]
            sp = ((lc[a] - base[a]) - beta * (lc[b_] - base[b_]) - mu).iloc[t0 + 1: end + 1].to_numpy() / sd
            pos, t_in, armed = 0, None, True
            for k, z in enumerate(sp):
                t = t0 + 1 + k
                if np.isnan(z):
                    if pos:
                        out.append((a if pos > 0 else b_, b_ if pos > 0 else a, t_in, t - 1, method))
                    break
                if pos == 0 and not armed and abs(z) < 0.5:
                    armed = True
                if pos == 0 and armed and abs(z) > entry and abs(z) < stop and t < end - 1:
                    pos, t_in = (1 if z < 0 else -1), t        # spread low: long a, short b
                elif pos and (z * pos >= 0 or abs(z) > stop or t - t_in >= maxhold or t == end):
                    out.append((a if pos > 0 else b_, b_ if pos > 0 else a, t_in, t, method))
                    armed = abs(z) <= stop
                    pos = 0
        print(method, D.dates[t0].date(), len(chosen), len(out), flush=True)
    return pd.DataFrame(out, columns=["sym", "short", "t_in", "t_out", "family"])


def residual_signals(win: int = 60):
    """s-score and 5-day residual z for every stock and day, against its point-in-time sector ETF."""
    S = pd.DataFrame(np.nan, index=D.dates, columns=D.stocks)
    Z = S.copy()
    SEC = pd.DataFrame(None, index=D.dates, columns=D.stocks, dtype=object)
    R = D.ret
    for t0 in range(FORM, T, 21):                              # sector re-read monthly
        sec = D.sector_map(t0)
        SEC.iloc[t0: t0 + 21, [SEC.columns.get_loc(s) for s in sec.index]] = sec.to_numpy()
        lo = t0 - win + 1 - 1
        for etf, g in sec.groupby(sec):
            g = list(g.index)
            F = R[etf].to_numpy()[lo: t0 + 21]
            Y = R[g].to_numpy()[lo: t0 + 21]
            if len(F) < win + 1:
                continue
            Fw = swv(F, win)                                   # (n, win)
            Yw = swv(Y, win, axis=0)                           # (n, stocks, win)
            Fc = Fw - Fw.mean(1, keepdims=True)
            Yc = Yw - Yw.mean(2, keepdims=True)
            beta = (Yc * Fc[:, None, :]).sum(2) / (Fc ** 2).sum(1)[:, None]
            eps = Yc - beta[:, :, None] * Fc[:, None, :]
            X = eps.cumsum(2)
            x0, x1 = X[:, :, :-1], X[:, :, 1:]
            x0c = x0 - x0.mean(2, keepdims=True)
            x1c = x1 - x1.mean(2, keepdims=True)
            b = (x0c * x1c).sum(2) / (x0c ** 2).sum(2)
            a = x1.mean(2) - b * x0.mean(2)
            zeta = x1c - b[:, :, None] * x0c
            with np.errstate(invalid="ignore", divide="ignore"):
                m = a / (1 - b)
                seq = np.sqrt(zeta.var(2) / (1 - b ** 2))
                s = -m / seq
                s[(b <= 0) | (b >= 0.9672)] = np.nan             # must revert within ~30 days
                z5 = eps[:, :, -5:].sum(2) / (eps.std(2) * np.sqrt(5))
            n = s.shape[0]
            rows = slice(t0 + 21 - n, t0 + 21)
            rows = slice(max(rows.start, t0), min(rows.stop, T))
            k = rows.stop - rows.start
            cols = [S.columns.get_loc(x) for x in g]
            S.iloc[rows, cols] = s[-(t0 + 21 - rows.start):][:k]
            Z.iloc[rows, cols] = z5[-(t0 + 21 - rows.start):][:k]
    return S, Z, SEC


def threshold_trades(sig: pd.DataFrame, SEC, enter: float, exit_: float, maxhold: int, family: str):
    """Buy when the signal closes below `enter`; sell when it is back above `exit_` or after maxhold days."""
    out = []
    U = D.univ.to_numpy()
    V = sig.to_numpy()
    for j, s in enumerate(sig.columns):
        v = V[:, j]
        pos, t_in = False, None
        for t in np.flatnonzero(~np.isnan(v)):
            if not pos and v[t] < enter and U[t, j] and t < T - 1:
                pos, t_in = True, t
            elif pos and (v[t] > exit_ or t - t_in >= maxhold):
                out.append((s, SEC.iat[t_in, j], t_in, t, family))
                pos = False
        if pos:
            last = np.flatnonzero(~np.isnan(D.C[:, D.col[s]]))[-1]
            out.append((s, SEC.iat[t_in, j], t_in, min(max(last, t_in + 1), t_in + maxhold, T - 1), family))
    return pd.DataFrame(out, columns=["sym", "short", "t_in", "t_out", "family"])


if __name__ == "__main__":
    res = {}
    S, Z, SEC = residual_signals()
    pickle.dump((S, Z, SEC), open(CACHE / "signals.pkl", "wb"))
    for e in (-1.25, -2.0, -2.5):
        res[f"sscore {e}"] = threshold_trades(S, SEC, e, -0.5, 30, "sscore")
    for e in (-2.0, -3.0):
        res[f"resid5 {e}"] = threshold_trades(Z, SEC, e, -0.5, 10, "resid5")
    res["pairs dist top20"] = pairs("dist", 20)
    res["pairs dist top50"] = pairs("dist", 50)
    res["pairs dist top20 no stop"] = pairs("dist", 20, stop=99, maxhold=126)
    res["pairs coint top20"] = pairs("coint", 20)
    res["pairs coint top50"] = pairs("coint", 50)
    res["pairs coint top20 no stop"] = pairs("coint", 20, stop=99, maxhold=126)
    for k, v in res.items():
        print(k, len(v))
    pickle.dump(res, open(CACHE / "trades.pkl", "wb"))
