"""Smart-money-concepts (ICT) event labeller and trade simulator on 5-minute bars (numba).

One pass per symbol and side. Shorts are run by mirroring prices (p -> -p), so only
the long logic is written: "sweep of a low", "break up", "bullish FVG" and so on.
Everything is intraday: structure resets each morning and every trade is flat by the close.
See README.md for the rules in words.
"""
import numpy as np
from numba import njit

# ---- events (long-side names; the mirrored pass gives the bearish twins) ----
EVENTS = ["sweep prior-day low", "sweep opening-range low", "sweep swing low", "sweep VWAP from above",
          "accepted break of prior-day high", "structure shift up (CHoCH/MSS)", "break of structure up (BOS)",
          "displacement candle up", "bullish FVG formed", "bullish FVG retest (limit)", "bearish FVG inverted up",
          "bullish order-block retest (limit)", "failed bearish structure shift", "sweep then structure shift",
          "opening-range high break", "random bar"]
NEV = len(EVENTS)
HORIZ = np.array([2, 5, 11])          # +3, +6, +12 bars after entry, then the close
NH = 4
# ---- chained setups ----
CHAINS = ["sweep reclaim, market", "sweep + shift, market", "sweep + shift, FVG limit", "sweep + shift, FVG midpoint limit",
          "sweep + shift, order-block limit", "BOS displacement, FVG limit", "BOS displacement, order-block limit",
          "sweep + shift, FVG limit, tight stop", "sweep + shift, order-block limit, tight stop"]
LEVELS = ["prior-day low/high", "opening range", "swing point", "VWAP", "none"]
TARGETS = np.array([1.5, 2.0, 3.0, 1e9])     # R multiples; the last is "hold to the close"
NTC = 34                                     # trade record width
LAST_ENTRY_BAR = 72                          # no new entries after 15:30 New York


@njit(cache=True)
def tbucket(b):
    return 0 if b < 6 else (1 if b < 18 else (2 if b < 48 else 3))


@njit(cache=True)
def sim(j0, entry, stop, tgt, de, limit_fill, o, h, l, c):
    """Walk 5-min bars from the fill bar. Stop wins a tie; a limit fill cannot also hit its target in the fill bar.
    Returns exit index, price, reason (0 stop, 1 target, 2 close)."""
    for j in range(j0, de + 1):
        if j > j0 and o[j] <= stop: return j, o[j], 0
        if l[j] <= stop: return j, stop, 0
        if not (limit_fill and j == j0):
            if j > j0 and o[j] >= tgt: return j, o[j], 1
            if h[j] >= tgt: return j, tgt, 1
    return de, c[de], 2


@njit(cache=True)
def add_event(ev, e, d, tb, w, j, px, de, c):
    """Record forward returns from an entry at price px on bar j (bar j's close is the first one counted)."""
    for q in range(NH):
        jj = de if q == NH - 1 else min(j + HORIZ[q], de)
        r = (c[jj] - px) / abs(px)
        ev[e, d, tb, w, q, 0] += 1.0
        ev[e, d, tb, w, q, 1] += r
        ev[e, d, tb, w, q, 2] += 1.0 if r > 0 else 0.0


@njit(cache=True)
def record(tr, trn, chain, level, dirn, dy, date, bar0, j0, entry, stop, limit_fill, disp, bias, disc, av, liq, w,
           de, o, h, l, c, ds, nbar, elig, rnd_days):
    """Simulate one trade for each target, plus a matched random trade (same stock, side, time of day, stop and targets, random day)."""
    if trn[0] >= len(tr): return de
    risk = entry - stop
    if risk <= 0: return -1
    sp = risk / abs(entry)
    if sp < 0.0010 or sp > 0.05: return -1          # ignore stops tighter than 0.10% (untradeable) or wider than 5%
    q = trn[0]
    tr[q, 0] = chain; tr[q, 1] = level; tr[q, 2] = dirn; tr[q, 3] = date; tr[q, 4] = bar0; tr[q, 5] = sp
    tr[q, 6] = disp; tr[q, 7] = bias; tr[q, 8] = disc; tr[q, 9] = av; tr[q, 10] = liq; tr[q, 11] = abs(entry)
    tr[q, 12] = 1.0 if limit_fill else 0.0; tr[q, 13] = w
    jx2 = de
    for t in range(4):
        jx, px, why = sim(j0, entry, stop, entry + TARGETS[t] * risk, de, limit_fill, o, h, l, c)
        tr[q, 14 + t] = (px - entry) / abs(entry); tr[q, 18 + t] = why
        if t == 1: jx2 = jx
    tr[q, 30] = jx2 - j0 + 1
    # matched random
    tr[q, 22] = np.nan
    for _ in range(20):
        dd = rnd_days[np.random.randint(0, len(rnd_days))]
        if dd == dy or not elig[dd]: continue
        jj = ds[dd] + bar0
        if nbar[dd] <= bar0 + 1: continue
        e2 = o[jj]; s2 = e2 - sp * abs(e2); de2 = ds[dd] + nbar[dd] - 1
        for t in range(4):
            jx, px, why = sim(jj, e2, s2, e2 + TARGETS[t] * (e2 - s2), de2, False, o, h, l, c)
            tr[q, 22 + t] = (px - e2) / abs(e2); tr[q, 26 + t] = why
        break
    trn[0] += 1
    return jx2


@njit(cache=True)
def run(dirn, o, h, l, c, v, bar, ds, nbar, elig, liq, pdh, pdl, bias, week, dates, ev, tr, trn, seed):
    np.random.seed(seed)
    n = len(o); nd = len(ds)
    # average bar range (ATR-like), carried across days
    a = np.empty(n); a[0] = h[0] - l[0]
    for i in range(1, n): a[i] = a[i-1] + ((h[i] - l[i]) - a[i-1]) / 14.0
    rnd_days = np.nonzero(elig)[0]
    if len(rnd_days) < 30: return
    busy = np.full(45, -1)
    for dy in range(nd):
        if not elig[dy] or nbar[dy] < 70 or np.isnan(pdl[dy]): continue
        s = ds[dy]; e = s + nbar[dy] - 1; w = week[dy]; lq = 1.0 if liq[dy] else 0.0; bs = 1.0 if bias[dy] else 0.0
        PDL = pdl[dy]; PDH = pdh[dy]
        busy[:] = -1
        cpv = 0.0; cv = 0.0; vw = c[s]
        dayhi = h[s]; daylo = l[s]
        orl = 1e300; orh = -1e300
        SH = np.nan; SL = np.nan; SLi = -1; trend = 0
        above = 0
        st_pdl = 0; lo_pdl = 0.0; k_pdl = 0
        st_orl = 0; lo_orl = 0.0; k_orl = 0
        st_pdh = 0; k_pdh = 0
        orh_done = False
        # active sweeps per level: low, confirm index, reference high for the shift
        sw_on = np.zeros(4, np.bool_); sw_lo = np.zeros(4); sw_i = np.zeros(4, np.int64); sw_ref = np.zeros(4)
        mssd_on = False; mssd_ref = 0.0; mssd_i = 0
        for i in range(s, e + 1):
            b = i - s
            tp = (h[i] + l[i] + c[i]) / 3.0; cpv += tp * v[i]; cv += v[i]
            if cv > 0: vw = cpv / cv
            if h[i] > dayhi: dayhi = h[i]
            if l[i] < daylo: daylo = l[i]
            if b < 6:
                if l[i] < orl: orl = l[i]
                if h[i] > orh: orh = h[i]
            tb = tbucket(b)
            can = (i + 1 <= e) and (b <= LAST_ENTRY_BAR)
            body = c[i] - o[i]; rg = h[i] - l[i]
            disp_i = body / a[i] if a[i] > 0 else 0.0
            mid = 0.5 * (dayhi + daylo)

            # ---------- sweeps ----------
            swept = np.zeros(4, np.bool_); swlow = np.zeros(4)
            # prior-day low: first breach of the day, reclaimed by a close within 3 bars
            if st_pdl == 0 and l[i] < PDL: st_pdl = 1; lo_pdl = l[i]; k_pdl = 0
            if st_pdl == 1:
                if l[i] < lo_pdl: lo_pdl = l[i]
                k_pdl += 1
                if c[i] > PDL: swept[0] = True; swlow[0] = lo_pdl; st_pdl = 2
                elif k_pdl >= 3: st_pdl = 2
            # opening-range low
            if b >= 6:
                if st_orl == 0 and l[i] < orl: st_orl = 1; lo_orl = l[i]; k_orl = 0
                if st_orl == 1:
                    if l[i] < lo_orl: lo_orl = l[i]
                    k_orl += 1
                    if c[i] > orl: swept[1] = True; swlow[1] = lo_orl; st_orl = 2
                    elif k_orl >= 3: st_orl = 2
            # last confirmed swing low, at least 3 bars old, pierced and reclaimed in one bar
            if not np.isnan(SL) and i - SLi >= 3 and l[i] < SL:
                if c[i] > SL: swept[2] = True; swlow[2] = l[i]; SL = np.nan
            # VWAP after at least 6 closes above it
            if above >= 6 and l[i] < vw and c[i] > vw: swept[3] = True; swlow[3] = l[i]
            above = above + 1 if c[i] > vw else 0

            for L in range(4):
                if swept[L]:
                    if can:
                        add_event(ev, L, dirn, tb, w, i + 1, o[i + 1], e, c)
                        if i > busy[0 * 5 + L]:
                            jx = record(tr, trn, 0, L, dirn, dy, dates[dy], b + 1, i + 1, o[i + 1], swlow[L] - 0.1 * a[i], False,
                                        disp_i, bs, 1.0 if o[i + 1] < mid else 0.0, 1.0 if o[i + 1] > vw else 0.0, lq, w,
                                        e, o, h, l, c, ds, nbar, elig, rnd_days)
                            if jx >= 0: busy[0 * 5 + L] = jx
                    sw_on[L] = True; sw_lo[L] = swlow[L]; sw_i[L] = i
                    ref = SH
                    if np.isnan(ref):
                        ref = h[i]
                        for j in range(max(s, i - 6), i + 1):
                            if h[j] > ref: ref = h[j]
                    sw_ref[L] = ref

            # ---------- accepted break of the prior-day high ----------
            if st_pdh == 0 and c[i] > PDH: st_pdh = 1; k_pdh = 0
            elif st_pdh == 1:
                if c[i] <= PDH: st_pdh = 2
                else:
                    k_pdh += 1
                    if k_pdh >= 2:
                        st_pdh = 2
                        if can: add_event(ev, 4, dirn, tb, w, i + 1, o[i + 1], e, c)
            # ---------- opening-range high break ----------
            if b >= 6 and not orh_done and c[i] > orh:
                orh_done = True
                if can: add_event(ev, 14, dirn, tb, w, i + 1, o[i + 1], e, c)

            # ---------- structure: close through the last confirmed swing high ----------
            broke = (not np.isnan(SH)) and c[i] > SH
            if broke:
                if can: add_event(ev, 5 if trend == -1 else 6, dirn, tb, w, i + 1, o[i + 1], e, c)
            # failed bearish shift: price closes back above the high it broke down from
            if mssd_on:
                if i - mssd_i > 12: mssd_on = False
                elif c[i] > mssd_ref:
                    mssd_on = False
                    if can: add_event(ev, 12, dirn, tb, w, i + 1, o[i + 1], e, c)
            if (not np.isnan(SL)) and c[i] < SL:
                if trend == 1 and not np.isnan(SH): mssd_on = True; mssd_ref = SH; mssd_i = i
                trend = -1; SL = np.nan

            # ---------- displacement, FVG, order block ----------
            is_disp = disp_i >= 1.5 and rg > 0 and (h[i] - c[i]) <= 0.25 * rg
            if is_disp and can: add_event(ev, 7, dirn, tb, w, i + 1, o[i + 1], e, c)
            fvg = b >= 2 and (l[i] - h[i-2]) >= 0.1 * a[i]
            if fvg and can:
                add_event(ev, 8, dirn, tb, w, i + 1, o[i + 1], e, c)
                top = l[i]; bot = h[i-2]
                for j in range(i + 1, min(i + 24, e) + 1):                       # first retest of the gap
                    if l[j] < top:
                        if j - s <= LAST_ENTRY_BAR: add_event(ev, 9, dirn, tbucket(j - s), w, j, min(top, o[j]), e, c)
                        break
                # BOS continuation: displacement middle candle that closed through structure
                dmid = (c[i-1] - o[i-1]) / a[i-1] if a[i-1] > 0 else 0.0
                if dmid >= 1.0 and (broke or ((not np.isnan(SH)) and c[i-1] > SH) or trend == 1):
                    stop = l[i-2] - 0.1 * a[i]
                    if i > busy[5 * 5 + 4]:
                        for j in range(i + 1, min(i + 12, e) + 1):
                            if j - s > LAST_ENTRY_BAR or l[j] <= stop: break
                            if l[j] < top:
                                en = min(top, o[j])
                                jx = record(tr, trn, 5, 4, dirn, dy, dates[dy], j - s, j, en, stop, True, dmid, bs,
                                            1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                                if jx >= 0: busy[5 * 5 + 4] = jx
                                break
                    # order block: last down candle before the displacement
                    ob = -1
                    for j in range(i - 2, max(s, i - 7) - 1, -1):
                        if c[j] < o[j]: ob = j; break
                    if ob >= 0:
                        otop = o[ob]; ostop = l[ob] - 0.1 * a[i]
                        for j in range(i + 1, min(i + 24, e) + 1):
                            if l[j] < otop:
                                if j - s <= LAST_ENTRY_BAR: add_event(ev, 11, dirn, tbucket(j - s), w, j, min(otop, o[j]), e, c)
                                break
                        if i > busy[6 * 5 + 4]:
                            for j in range(i + 1, min(i + 12, e) + 1):
                                if j - s > LAST_ENTRY_BAR: break
                                if l[j] < otop:
                                    en = min(otop, o[j])
                                    jx = record(tr, trn, 6, 4, dirn, dy, dates[dy], j - s, j, en, ostop, True, dmid, bs,
                                                1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                                    if jx >= 0: busy[6 * 5 + 4] = jx
                                    break
            # bearish FVG later inverted upwards
            if b >= 2 and (l[i-2] - h[i]) >= 0.1 * a[i]:
                top = l[i-2]
                for j in range(i + 1, min(i + 24, e)):
                    if c[j] > top:
                        if j - s <= LAST_ENTRY_BAR: add_event(ev, 10, dirn, tbucket(j - s), w, j + 1, o[j + 1], e, c)
                        break

            # ---------- chains: sweep, then a close through the reference high within 12 bars ----------
            for L in range(4):
                if not sw_on[L]: continue
                if i - sw_i[L] > 12 or l[i] < sw_lo[L]: sw_on[L] = False; continue
                if i == sw_i[L] or c[i] <= sw_ref[L]: continue
                sw_on[L] = False
                if not can: continue
                add_event(ev, 13, dirn, tb, w, i + 1, o[i + 1], e, c)
                stop = sw_lo[L] - 0.1 * a[i]
                r0 = sw_i[L]
                if i > busy[1 * 5 + L]:
                    jx = record(tr, trn, 1, L, dirn, dy, dates[dy], b + 1, i + 1, o[i + 1], stop, False, disp_i, bs,
                                1.0 if o[i + 1] < mid else 0.0, 1.0 if o[i + 1] > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                    if jx >= 0: busy[1 * 5 + L] = jx
                # FVG left by the move: needs bar i+1 to complete, so look at gaps ending at r0+1 .. i+1
                k = -1
                for j in range(min(i + 1, e), max(r0, s + 2), -1):
                    if l[j] - h[j-2] >= 0.1 * a[j]: k = j; break
                if k >= 0:
                    top = l[k]; ce = 0.5 * (l[k] + h[k-2])
                    for ch in (2, 3):
                        lim = top if ch == 2 else ce
                        if lim - stop <= 0 or i <= busy[ch * 5 + L]: continue
                        for j in range(max(k, i) + 1, min(i + 13, e) + 1):
                            if j - s > LAST_ENTRY_BAR or l[j] <= stop: break
                            if l[j] < lim:
                                en = min(lim, o[j])
                                jx = record(tr, trn, ch, L, dirn, dy, dates[dy], j - s, j, en, stop, True, disp_i, bs,
                                            1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                                if jx >= 0: busy[ch * 5 + L] = jx
                                break
                    # same FVG entry with the stop tucked under the candle that started the gap
                    tstop = l[k-2] - 0.1 * a[i]
                    if top - tstop > 0 and i > busy[7 * 5 + L]:
                        for j in range(max(k, i) + 1, min(i + 13, e) + 1):
                            if j - s > LAST_ENTRY_BAR or l[j] <= tstop: break
                            if l[j] < top:
                                en = min(top, o[j])
                                jx = record(tr, trn, 7, L, dirn, dy, dates[dy], j - s, j, en, tstop, True, disp_i, bs,
                                            1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                                if jx >= 0: busy[7 * 5 + L] = jx
                                break
                # order block: last down candle between the sweep and the shift
                ob = -1
                for j in range(i - 1, max(s, r0 - 3) - 1, -1):
                    if c[j] < o[j]: ob = j; break
                if ob >= 0 and i > busy[4 * 5 + L]:
                    lim = o[ob]; ostop = min(l[ob], sw_lo[L]) - 0.1 * a[i]
                    for j in range(i + 1, min(i + 13, e) + 1):
                        if j - s > LAST_ENTRY_BAR or l[j] <= ostop: break
                        if l[j] < lim:
                            en = min(lim, o[j])
                            jx = record(tr, trn, 4, L, dirn, dy, dates[dy], j - s, j, en, ostop, True, disp_i, bs,
                                        1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                            if jx >= 0: busy[4 * 5 + L] = jx
                            break
                if ob >= 0 and i > busy[8 * 5 + L]:
                    lim = o[ob]; ostop = l[ob] - 0.1 * a[i]
                    for j in range(i + 1, min(i + 13, e) + 1):
                        if j - s > LAST_ENTRY_BAR or l[j] <= ostop: break
                        if l[j] < lim:
                            en = min(lim, o[j])
                            jx = record(tr, trn, 8, L, dirn, dy, dates[dy], j - s, j, en, ostop, True, disp_i, bs,
                                        1.0 if en < mid else 0.0, 1.0 if en > vw else 0.0, lq, w, e, o, h, l, c, ds, nbar, elig, rnd_days)
                            if jx >= 0: busy[8 * 5 + L] = jx
                            break

            # ---------- random bar control ----------
            if can and np.random.random() < 0.02: add_event(ev, 15, dirn, tb, w, i + 1, o[i + 1], e, c)

            if broke: trend = 1; SH = np.nan
            # ---------- confirm swing points (2 bars either side), known at the close of bar i ----------
            j = i - 2
            if j - 2 >= s:
                if h[j] > h[j-1] and h[j] > h[j-2] and h[j] >= h[j+1] and h[j] >= h[j+2]: SH = h[j]
                if l[j] < l[j-1] and l[j] < l[j-2] and l[j] <= l[j+1] and l[j] <= l[j+2]: SL = l[j]; SLi = j
