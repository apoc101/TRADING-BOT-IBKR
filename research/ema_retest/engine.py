"""EMA retest backtest engine (numba). See README.md for the rules in words.

Signals are worked out on 5-min, 15-min, 1-hour or daily bars; every exit is then
walked forward on 5-minute bars so stops, targets and gaps are resolved in order.
Shorts are run by mirroring prices (p -> -p), so the long logic is reused.
"""
import numpy as np
from numba import njit

EMAS = np.array([9, 20, 21, 50, 100, 200])
NL, NF, NE, NX, ND = 6, 5, 3, 5, 2
# timeframe variants: name, 5-min bars per bar, flat by close?, max hold days, time-exit bars, random sample rate
TFS = [("5m", 1, 1, 0, 12, 0.01), ("15m", 3, 1, 0, 8, 0.03), ("1h_flat", 12, 1, 0, 4, 0.10),
       ("1h_swing", 12, 0, 10, 13, 0.10), ("D", 1000, 0, 20, 5, 0.20)]
NT = len(TFS)
NCFG = NT * NL * NF * ND * NE * NX
FNAMES = ["EMA rising", "stacked EMAs", "above rising 200", "fresh crossover", "daily uptrend"]
ENAMES = ["bounce close", "limit at EMA", "random in trend"]
XNAMES = ["stop under low, 2R", "stop under low, 1R", "1.5 ATR stop, 3 ATR target", "1.5 ATR stop, EMA trail", "hold N bars"]
STACK = np.array([[0, 2, 3], [1, 3, 5], [2, 3, 5], [3, 4, 5], [4, 5, 5], [5, 5, 5]])   # ladder per retest EMA
CROSS = np.array([[0, 2], [1, 3], [2, 3], [3, 5], [4, 5], [3, 5]])                       # fast/slow pair per retest EMA
SIZE_USD = 500.0

def cfg_id(t, li, f, d, e, x):
    return ((((t * NL + li) * NF + f) * ND + d) * NE + e) * NX + x

def cfg_parts(c):
    c, x = divmod(c, NX); c, e = divmod(c, NE); c, d = divmod(c, ND); c, f = divmod(c, NF); t, li = divmod(c, NL)
    return t, li, f, d, e, x

@njit(cache=True)
def ema(x, n):
    out = np.empty_like(x); a = 2.0 / (n + 1.0); out[0] = x[0]
    for i in range(1, len(x)): out[i] = out[i-1] + a * (x[i] - out[i-1])
    return out

@njit(cache=True)
def atr14(h, l, c):
    n = len(c); out = np.empty(n); out[0] = h[0] - l[0]
    for i in range(1, n):
        tr = max(h[i] - l[i], abs(h[i] - c[i-1]), abs(l[i] - c[i-1]))
        out[i] = out[i-1] + (tr - out[i-1]) / 14.0
    return out

@njit(cache=True)
def make_bars(day5, bar5, o, h, l, c, k):
    n = len(o); key = day5.astype(np.int64) * 1000 + bar5 // k
    m = 1
    for i in range(1, n):
        if key[i] != key[i-1]: m += 1
    TO = np.empty(m); TH = np.empty(m); TL = np.empty(m); TC = np.empty(m)
    s5 = np.empty(m, np.int64); e5 = np.empty(m, np.int64); td = np.empty(m, np.int64)
    j = -1
    for i in range(n):
        if i == 0 or key[i] != key[i-1]:
            j += 1; TO[j] = o[i]; TH[j] = h[i]; TL[j] = l[i]; s5[j] = i; td[j] = day5[i]
        else:
            if h[i] > TH[j]: TH[j] = h[i]
            if l[i] < TL[j]: TL[j] = l[i]
        TC[j] = c[i]; e5[j] = i
    return TO, TH, TL, TC, s5, e5, td

@njit(cache=True)
def walk(j0, entry, stop, target, jmax, o, h, l, c, below5, trail, skip_target_first):
    """Walk 5-min bars from j0. Returns exit index, price, reason (0 stop, 1 target, 2 time/close, 3 trail)."""
    for j in range(j0, jmax + 1):
        if j > j0 and o[j] <= stop: return j, o[j], 0
        if l[j] <= stop: return j, stop, 0
        if not (skip_target_first and j == j0):
            if j > j0 and o[j] >= target: return j, o[j], 1
            if h[j] >= target: return j, target, 1
        if trail and below5[j] == 1: return j, c[j], 3
    return jmax, c[jmax], 2

@njit(cache=True)
def run_tf(t, k, flat, maxdays, nbars, prnd, d, o, h, l, c, day5, bar5, dayend5, elig, liq, factor, htf, week,
           out, want, tr, trn, rnd):
    TO, TH, TL, TC, s5, e5, td = make_bars(day5, bar5, o, h, l, c, k)
    m = len(TO); n5 = len(o); nday = len(dayend5)
    if m < 300: return
    E = np.empty((NL, m))
    for li in range(NL): E[li] = ema(TC, EMAS[li])
    A = atr14(TH, TL, TC)
    below5 = np.zeros(n5, np.int8)
    for li in range(NL):
        e = E[li]
        abv = np.zeros(m, np.int64)
        for i in range(1, m): abv[i] = abv[i-1] + 1 if TL[i] > e[i] else 0
        below5[:] = 0
        for i in range(m):
            if TC[i] < e[i]: below5[e5[i]] = 1
        fa = E[CROSS[li, 0]]; sl = E[CROSS[li, 1]]
        since = np.full(m, 10**9)
        for i in range(1, m):
            if fa[i] > sl[i]: since[i] = 0 if fa[i-1] <= sl[i-1] else since[i-1] + 1
        e2 = E[STACK[li, 1]]; e3 = E[STACK[li, 2]]; e200 = E[5]
        for f in range(NF):
            if f == 4 and k >= 1000: continue
            ok = np.zeros(m, np.bool_)
            for i in range(210, m):
                if f == 0: ok[i] = e[i] > e[i-5]
                elif f == 1: ok[i] = (e[i] >= e2[i]) and (e2[i] >= e3[i]) and (e[i] > e[i-5])
                elif f == 2: ok[i] = (TC[i] > e200[i]) and (e200[i] > e200[i-5])
                elif f == 3: ok[i] = since[i] <= 30
                else: ok[i] = htf[td[i]] and (e[i] > e[i-5])
            for en in range(NE):
                for x in range(NX):
                    cid = ((((t * NL + li) * NF + f) * ND + d) * NE + en) * NX + x
                    busy = -1
                    for i in range(211, m - 1):
                        if en == 1:
                            # resting limit at the EMA for the next bar
                            if not (ok[i] and abv[i] >= 3): continue
                            ib = i + 1
                            if flat and td[ib] != td[i]: continue
                            lim = e[i]
                            if TL[ib] >= lim: continue
                            j0 = -1
                            for j in range(s5[ib], e5[ib] + 1):
                                if l[j] < lim: j0 = j; break
                            if j0 < 0: continue
                            entry = min(lim, o[j0]); a = A[i]; lowref = lim - 0.75 * a
                        else:
                            if en == 0:
                                if not (ok[i] and abv[i-1] >= 3 and TL[i] <= e[i] and TC[i] > e[i] and TC[i] > TO[i]): continue
                            else:
                                if not (ok[i] and TC[i] > e[i] and rnd[i] < prnd): continue
                            j0 = e5[i] + 1
                            if j0 >= n5: continue
                            if flat and day5[j0] != td[i]: continue
                            entry = o[j0]; a = A[i]; lowref = TL[i]
                        if j0 <= busy: continue
                        dy = day5[j0]
                        if not elig[dy]: continue
                        if flat and bar5[j0] > 65: continue
                        if a <= 0: continue
                        target = 1e300; trail = False
                        if x <= 1:
                            stop = lowref - 0.25 * a; r = entry - stop
                            if r <= 0: continue
                            target = entry + (2.0 if x == 0 else 1.0) * r
                        elif x == 2: stop = entry - 1.5 * a; target = entry + 3.0 * a
                        elif x == 3: stop = entry - 1.5 * a; trail = True
                        else: stop = entry - 3.0 * a
                        if flat: jmax = dayend5[dy]
                        else: jmax = dayend5[min(dy + maxdays, nday - 1)]
                        if x == 4:
                            ie = min((i + 1 if en == 1 else i) + nbars, m - 1)
                            jmax = min(jmax, e5[ie])
                        if jmax <= j0: continue
                        jx, px, why = walk(j0, entry, stop, target, jmax, o, h, l, c, below5, trail, en == 1)
                        busy = jx
                        gross = (px - entry) / abs(entry)
                        raw = abs(entry) / factor[dy]; sh = SIZE_USD / raw
                        comm = min(max(0.35, 0.0035 * sh), 0.01 * SIZE_USD) + 0.003 * sh
                        s = 0.0005 if liq[dy] else 0.0010
                        cost = 2.0 * comm / SIZE_USD + (0.0 if en == 1 else s) + (0.0 if why == 1 else s)
                        net = gross - cost
                        w = week[dy]
                        out[cid, w, 0] += 1; out[cid, w, 1] += net; out[cid, w, 2] += gross
                        out[cid, w, 3] += 1.0 if net > 0 else 0.0; out[cid, w, 4] += jx - j0 + 1
                        if want[cid] and trn[0] < len(tr):
                            q = trn[0]; tr[q, 0] = cid; tr[q, 1] = j0; tr[q, 2] = jx; tr[q, 3] = net; tr[q, 4] = gross; tr[q, 5] = why
                            trn[0] += 1
