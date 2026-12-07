"""Price, volume and chart-pattern reading for one stock, from its 5-minute bars up to a cut-off.

`describe()` is given the bars of the session so far and the window being analysed. It only ever looks at
bars that ended at or before the window's end, so every feature and pattern tag is something that could
have been known at that moment (no look-ahead). What happened afterwards is measured separately by
`outcome()` when the engine revisits the row one hour, two hours and at the close later.

The rules are deliberately simple and fixed. A tag is a description, not a signal: whether any of them
predicts anything is decided by the revisit statistics and then by the research loop's gates.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

BULL = {"breakout_confirmed", "breakout_unconfirmed", "bull_flag", "asc_triangle", "double_bottom",
        "inv_head_shoulders", "higher_highs_lows", "false_breakdown", "vwap_reclaim", "vwap_bounce",
        "accumulation", "continuation_up", "exhaustion_down", "pv_divergence_bull", "decl_vol_decline"}
BEAR = {"breakdown_confirmed", "breakdown_unconfirmed", "bear_flag", "desc_triangle", "double_top",
        "head_shoulders", "lower_highs_lows", "failed_breakout", "vwap_reject", "vwap_loss",
        "distribution", "continuation_down", "exhaustion_up", "pv_divergence_bear", "decl_vol_advance"}
NEUTRAL = {"consolidation", "vol_spike", "rvol_high", "vol_expansion", "vol_contraction"}
ALL_TAGS = sorted(BULL | BEAR | NEUTRAL)

# Share of a normal day's volume that trades in each hour from the open (U-shaped; the last entry is the
# final half hour). A stand-in until the engine's own history can supply per-stock curves.
VOLUME_CURVE = [0.25, 0.13, 0.10, 0.09, 0.10, 0.13, 0.20]


def direction(tag: str) -> int:
    return 1 if tag in BULL else -1 if tag in BEAR else 0


def grid(bars: pd.DataFrame, open_: pd.Timestamp, end: pd.Timestamp, step: int = 5) -> dict | None:
    """One stock's bars on a full 5-minute grid from the open to `end`. Slots with no trade carry the last
    price with zero volume. Returns None when the stock has not traded yet."""
    n = int((end - open_).total_seconds() // (60 * step))
    if n <= 0 or bars.empty:
        return None
    slot = ((bars["t"] - open_).dt.total_seconds() // (60 * step)).astype(int).to_numpy()
    keep = (slot >= 0) & (slot < n)
    if not keep.any():
        return None
    slot = slot[keep]
    g = {k: np.full(n, np.nan) for k in "ohlc"}
    g["v"], g["vw"] = np.zeros(n), np.full(n, np.nan)
    for k in ("o", "h", "l", "c", "v", "vw"):
        g[k][slot] = bars[k].to_numpy(dtype=float)[keep]
    first = slot.min()
    last = g["o"][first]
    for i in range(n):
        if np.isnan(g["c"][i]):
            g["o"][i] = g["h"][i] = g["l"][i] = g["c"][i] = last
        last = g["c"][i]
    g["vw"] = np.where(np.isnan(g["vw"]), g["c"], g["vw"])
    g["real"] = np.zeros(n, bool)
    g["real"][slot] = True
    g["first"] = int(first)
    return g


def zigzag(h: np.ndarray, l: np.ndarray, thr: float) -> list[tuple[int, float, str]]:
    """Swing highs and lows: a turn counts once price has moved `thr` (a fraction) off the last extreme.
    The final entry is the running, unconfirmed extreme."""
    if len(h) < 2:
        return []
    piv: list[tuple[int, float, str]] = []
    hi_i, lo_i, trend = 0, 0, 0
    for i in range(1, len(h)):
        if trend >= 0 and h[i] > h[hi_i]:
            hi_i = i
        if trend <= 0 and l[i] < l[lo_i]:
            lo_i = i
        if trend >= 0 and l[i] < h[hi_i] * (1 - thr) and i > hi_i:
            piv.append((hi_i, float(h[hi_i]), "H"))
            trend, lo_i = -1, i
        elif trend <= 0 and h[i] > l[lo_i] * (1 + thr) and i > lo_i:
            piv.append((lo_i, float(l[lo_i]), "L"))
            trend, hi_i = 1, i
    if trend > 0:
        piv.append((hi_i, float(h[hi_i]), "H"))
    elif trend < 0:
        piv.append((lo_i, float(l[lo_i]), "L"))
    return piv


def _slope(y: np.ndarray) -> float:
    """Least-squares slope per bar, as a fraction of the average price."""
    x = np.arange(len(y)) - (len(y) - 1) / 2
    return float((x * (y - y.mean())).sum() / (x * x).sum() / y.mean())


def describe(g: dict, ws: int, we: int, prev_close: float | None = None, adv: float | None = None,
             window_idx: int = 0) -> tuple[dict, list[str]]:
    """Features and pattern tags for the window [ws, we) of a grid, using bars before `we` only."""
    o, h, l, c, v, vw = (g[k][:we] for k in ("o", "h", "l", "c", "v", "vw"))
    f: dict = {}
    tags: list[str] = []
    W = slice(ws, we)
    px, wo = c[-1], o[ws]
    whi, wlo = h[W].max(), l[W].min()
    rng = whi - wlo
    f["price"] = round(float(px), 4)
    f["win_ret"] = px / wo - 1
    f["up_ext"], f["dn_ext"] = whi / wo - 1, wlo / wo - 1
    f["close_loc"] = (px - wlo) / rng if rng > 0 else 0.5
    f["range_pct"] = rng / wo
    f["day_ret_open"] = px / o[g["first"]] - 1
    if prev_close and prev_close > 0:
        f["gap"], f["day_ret"] = o[g["first"]] / prev_close - 1, px / prev_close - 1
    step = np.abs(c[W][1:] / c[W][:-1] - 1) if we - ws > 1 else np.array([0.0])
    f["max_5m_move"] = float(step.max()) if len(step) else 0.0
    up = f["win_ret"] >= 0
    ext_i = int(np.argmax(h[W]) if up else np.argmin(l[W]))
    f["mins_to_extreme"] = 5 * (ext_i + 1)
    for m in (15, 30, 45):                       # what the move looked like part-way through the window
        k = ws + m // 5
        if k <= we:
            f[f"ret_{m}m"] = c[k - 1] / wo - 1
            f[f"volshare_{m}m"] = v[ws:k].sum() / v[W].sum() if v[W].sum() > 0 else np.nan
    # volume
    wv = v[W].sum()
    f["win_vol"], f["win_dollar_vol"] = float(wv), float((v[W] * vw[W]).sum())
    if adv and adv > 0:
        share = VOLUME_CURVE[min(window_idx, len(VOLUME_CURVE) - 1)] * (we - ws) / (12 if window_idx < 6 else 6)
        f["rvol"] = wv / (adv * share)
    half = ws + (we - ws) // 2
    v1, v2 = v[ws:half].sum(), v[half:we].sum()
    f["vol_half_ratio"] = v2 / v1 if v1 > 0 else np.nan
    traded = v[v > 0]
    med = np.median(traded) if len(traded) else 0.0
    f["vol_spike"] = v[W].max() / med if med > 0 else np.nan
    f["up_vol_share"] = v[W][c[W] > o[W]].sum() / wv if wv > 0 else np.nan
    br = h[W] - l[W]
    clv = np.where(br > 0, ((c[W] - l[W]) - (h[W] - c[W])) / np.where(br > 0, br, 1), 0.0)
    f["flow"] = float((clv * v[W]).sum() / wv) if wv > 0 else 0.0
    cv = np.cumsum(v)
    vwap = np.where(cv > 0, np.cumsum(v * vw) / np.where(cv > 0, cv, 1), c)
    f["vwap_dist"] = px / vwap[-1] - 1
    above = c[W] > vwap[W]
    f["above_vwap_share"] = float(above.mean())
    # compared with earlier in the day
    if ws > 0:
        prior_rng = (h[:ws].max() - l[:ws].min()) / o[g["first"]]
        n_prior = max(ws / (we - ws), 1e-9)
        f["range_vs_prior"] = f["range_pct"] / (prior_rng / max(np.sqrt(n_prior), 1)) if prior_rng > 0 else np.nan
        pv = (v[:ws] * vw[:ws]).sum() / ws
        f["dollar_vol_vs_prior"] = (f["win_dollar_vol"] / (we - ws)) / pv if pv > 0 else np.nan
    f["dist_day_high"] = px / h.max() - 1
    f["dist_day_low"] = px / l.min() - 1
    # how the window's move ended
    led_up = f["up_ext"] >= -f["dn_ext"]            # which way the window's bigger excursion went
    if max(f["up_ext"], -f["dn_ext"]) < 0.03:
        f["move_class"] = "quiet"
    elif (led_up and f["close_loc"] <= 0.3) or (not led_up and f["close_loc"] >= 0.7):
        f["move_class"] = "reversed"
    elif (led_up and f["close_loc"] >= 0.7) or (not led_up and f["close_loc"] <= 0.3):
        f["move_class"] = "sustained"
    else:
        f["move_class"] = "consolidated"

    if g["real"][W].sum() < 6:                   # too few real bars to read a chart
        f["thin"] = True
        return f, tags

    # --- levels: breakouts, breakdowns and failures -------------------------------------------------
    ref = ws if ws > 0 else min(6, we - 1)       # first window: the first 30 minutes are the reference range
    lev_hi, lev_lo = h[:ref].max(), l[:ref].min()
    after = slice(ref, we)
    base_v = v[max(0, ref - 12):ref].mean() if ref > 0 else 0.0
    if px > lev_hi * 1.001:
        broke = c[after] > lev_hi
        conf = base_v > 0 and v[after][broke].mean() >= 1.5 * base_v
        tags.append("breakout_confirmed" if conf else "breakout_unconfirmed")
    elif h[after].max() > lev_hi * 1.003 and px < lev_hi:
        tags.append("failed_breakout")
    if px < lev_lo * 0.999:
        broke = c[after] < lev_lo
        conf = base_v > 0 and v[after][broke].mean() >= 1.5 * base_v
        tags.append("breakdown_confirmed" if conf else "breakdown_unconfirmed")
    elif l[after].min() < lev_lo * 0.997 and px > lev_lo:
        tags.append("false_breakdown")
    f["level_high"], f["level_low"] = round(float(lev_hi), 4), round(float(lev_lo), 4)

    # --- swings: trend structure, double tops/bottoms, head and shoulders ----------------------------
    bar_rng = np.median((h - l) / c)
    thr = max(0.008, 2 * bar_rng)
    piv = zigzag(h, l, thr)
    H = [p for p in piv if p[2] == "H"]
    L = [p for p in piv if p[2] == "L"]
    f["swings"] = len(piv)
    tol = max(0.004, 0.15 * (h.max() - l.min()) / px)
    if len(H) >= 2 and len(L) >= 2:
        if H[-1][1] > H[-2][1] * (1 + tol / 2) and L[-1][1] > L[-2][1] * (1 + tol / 2):
            tags.append("higher_highs_lows")
        if H[-1][1] < H[-2][1] * (1 - tol / 2) and L[-1][1] < L[-2][1] * (1 - tol / 2):
            tags.append("lower_highs_lows")
    if len(H) >= 2 and H[-1][0] >= ws:
        a, b = H[-2], H[-1]
        dip = l[a[0]:b[0] + 1].min()
        if abs(b[1] / a[1] - 1) <= tol and b[0] - a[0] >= 4 and dip < min(a[1], b[1]) * (1 - thr) and px < b[1] * (1 - thr):
            tags.append("double_top")
    if len(L) >= 2 and L[-1][0] >= ws:
        a, b = L[-2], L[-1]
        peak = h[a[0]:b[0] + 1].max()
        if abs(b[1] / a[1] - 1) <= tol and b[0] - a[0] >= 4 and peak > max(a[1], b[1]) * (1 + thr) and px > b[1] * (1 + thr):
            tags.append("double_bottom")
    if len(H) >= 3 and H[-1][0] >= ws:
        s1, hd, s2 = H[-3], H[-2], H[-1]
        neck = min(l[s1[0]:hd[0] + 1].min(), l[hd[0]:s2[0] + 1].min())
        if hd[1] > max(s1[1], s2[1]) * (1 + tol) and abs(s2[1] / s1[1] - 1) <= 2 * tol and px < neck:
            tags.append("head_shoulders")
    if len(L) >= 3 and L[-1][0] >= ws:
        s1, hd, s2 = L[-3], L[-2], L[-1]
        neck = max(h[s1[0]:hd[0] + 1].max(), h[hd[0]:s2[0] + 1].max())
        if hd[1] < min(s1[1], s2[1]) * (1 - tol) and abs(s2[1] / s1[1] - 1) <= 2 * tol and px > neck:
            tags.append("inv_head_shoulders")

    # --- triangles (last 60-90 minutes) and consolidation ---------------------------------------------
    n = min(we, 18)
    if n >= 10:
        hh, ll = h[we - n:we], l[we - n:we]
        sh, sl = _slope(hh), _slope(ll)
        flat, lean = 0.0004, 0.0008
        top_touch = (hh >= hh.max() * 0.997).sum()
        bot_touch = (ll <= ll.min() * 1.003).sum()
        if abs(sh) <= flat and sl >= lean and top_touch >= 2:
            tags.append("asc_triangle")
        if abs(sl) <= flat and sh <= -lean and bot_touch >= 2:
            tags.append("desc_triangle")
    if ws > 0:
        prev_w = slice(max(0, ws - (we - ws)), ws)
        prev_rng = (h[prev_w].max() - l[prev_w].min()) / wo
        if prev_rng > 0.02 and f["range_pct"] <= 0.4 * prev_rng and 0.2 <= f["close_loc"] <= 0.8:
            tags.append("consolidation")
    elif we - ws >= 12:
        r1 = (h[ws:ws + 6].max() - l[ws:ws + 6].min()) / wo
        r2 = (h[we - 6:we].max() - l[we - 6:we].min()) / wo
        if r1 > 0.02 and r2 <= 0.3 * r1:
            tags.append("consolidation")

    # --- flags: a sharp pole, then a shallow drift against it on lighter volume -----------------------
    look = min(we, 24)
    seg_h, seg_l, seg_v, off = h[we - look:we], l[we - look:we], v[we - look:we], we - look
    if look >= 8:
        p = int(np.argmax(seg_h[:look - 3]))                       # bull: pole top at least 3 bars ago
        s = max(0, p - 8) + int(np.argmin(seg_l[max(0, p - 8):p + 1]))
        pole = seg_h[p] / seg_l[s] - 1 if seg_l[s] > 0 else 0
        if p > s and pole >= max(0.04, 4 * thr):
            fl_l, fl_v, pole_v = seg_l[p + 1:], seg_v[p + 1:], seg_v[s:p + 1]
            if (fl_l.min() >= seg_h[p] - 0.5 * (seg_h[p] - seg_l[s]) and px <= seg_h[p]
                    and seg_h[p + 1:].max() <= seg_h[p] and pole_v.mean() > 0 and fl_v.mean() <= 0.7 * pole_v.mean()):
                tags.append("bull_flag")
        p = int(np.argmin(seg_l[:look - 3]))                       # bear: mirror image
        s = max(0, p - 8) + int(np.argmax(seg_h[max(0, p - 8):p + 1]))
        pole = 1 - seg_l[p] / seg_h[s] if seg_h[s] > 0 else 0
        if p > s and pole >= max(0.04, 4 * thr):
            fl_h, fl_v, pole_v = seg_h[p + 1:], seg_v[p + 1:], seg_v[s:p + 1]
            if (fl_h.max() <= seg_l[p] + 0.5 * (seg_h[s] - seg_l[p]) and px >= seg_l[p]
                    and seg_l[p + 1:].min() >= seg_l[p] and pole_v.mean() > 0 and fl_v.mean() <= 0.7 * pole_v.mean()):
                tags.append("bear_flag")

    # --- VWAP behaviour -------------------------------------------------------------------------------
    a = above.astype(int)
    if len(a) >= 5:
        run_below = max((len(r) for r in "".join("b" if x == 0 else " " for x in a[:-2]).split()), default=0)
        run_above = max((len(r) for r in "".join("a" if x == 1 else " " for x in a[:-2]).split()), default=0)
        if run_below >= 3 and a[-2:].sum() == 2:
            tags.append("vwap_reclaim")
        elif run_above >= 3 and a[-2:].sum() == 0:
            tags.append("vwap_loss")
        elif a.sum() == 0 and (h[W] >= vwap[W] * 0.999).any() and px < vwap[-1] * 0.995:
            tags.append("vwap_reject")
        elif a.sum() == len(a) and (l[W] <= vwap[W] * 1.001).any() and px > vwap[-1] * 1.005:
            tags.append("vwap_bounce")

    # --- volume character -----------------------------------------------------------------------------
    if f.get("vol_spike", 0) >= 5:
        tags.append("vol_spike")
    if f.get("rvol", 0) >= 3:
        tags.append("rvol_high")
    vhr = f["vol_half_ratio"]
    if f["win_ret"] >= 0.03 and vhr < 0.6:
        tags.append("decl_vol_advance")
    if f["win_ret"] <= -0.03 and vhr < 0.6:
        tags.append("decl_vol_decline")
    if abs(f["win_ret"]) < 0.02 and f.get("rvol", 0) >= 1.5:
        if f["flow"] >= 0.25:
            tags.append("accumulation")
        elif f["flow"] <= -0.25:
            tags.append("distribution")
    big_v = int(np.argmax(v[W]))
    if f["up_ext"] >= 0.05 and f["close_loc"] <= 0.4 and abs(big_v - int(np.argmax(h[W]))) <= 1:
        tags.append("exhaustion_up")
    if f["dn_ext"] <= -0.05 and f["close_loc"] >= 0.6 and abs(big_v - int(np.argmin(l[W]))) <= 1:
        tags.append("exhaustion_down")
    if f["win_ret"] >= 0.05 and f["close_loc"] >= 0.85 and vhr >= 0.8:
        tags.append("continuation_up")
    if f["win_ret"] <= -0.05 and f["close_loc"] <= 0.15 and vhr >= 0.8:
        tags.append("continuation_down")
    if half > ws and ws > 0:
        if h[half:we].max() > h[:half].max() and vhr < 0.6:
            tags.append("pv_divergence_bear")
        if l[half:we].min() < l[:half].min() and vhr < 0.6:
            tags.append("pv_divergence_bull")
    if f.get("range_vs_prior", 1) >= 2:
        tags.append("vol_expansion")
    elif f.get("range_vs_prior", 1) <= 0.5:
        tags.append("vol_contraction")
    return f, sorted(set(tags))


def outcome(g: dict, at: int, upto: int) -> dict | None:
    """What happened between bar `at` (the row's cut-off) and bar `upto`: return, best and worst point."""
    if g is None or upto <= at or upto > len(g["c"]) or at < 1:
        return None
    ref = g["c"][at - 1]
    if not ref or np.isnan(ref):
        return None
    return {"ret": float(g["c"][upto - 1] / ref - 1), "best": float(g["h"][at:upto].max() / ref - 1),
            "worst": float(g["l"][at:upto].min() / ref - 1)}
