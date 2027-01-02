"""Idea library for the research loop.

Each Family is ONE idea (a hypothesis about why a price move should follow an
event) plus a small grid of settings. Rules for adding one:
  - check FAILED_ALREADY.md first: do not re-test an idea that has failed
  - a signal for day t may only use data up to the close of t
  - keep grids small (<= ~24 settings); every setting is logged as a trial
  - aim for large moves per trade (James's goal: 2-5%/week via bigger % per trade)
"""
from __future__ import annotations

from dataclasses import dataclass, field
import weakref
from functools import lru_cache
from itertools import product
from typing import Callable

import numpy as np

np.seterr(divide="ignore", invalid="ignore")
import warnings
warnings.filterwarnings("ignore", message="Mean of empty slice")
import pandas as pd

from engine import DATA_START, Market, Rule

SLIP = {"main": 0.0005, "small": 0.0015}


@dataclass
class Family:
    name: str
    idea: str
    side: int
    grid: dict                      # param -> list of values
    signal: Callable                # (mkt, tier, **signal_params) -> bool array [T, N]
    signal_keys: tuple = ()
    borrow: dict = field(default_factory=lambda: {"main": 0.03, "small": 0.10})
    added: str = ""

    def variants(self):
        keys = list(self.grid)
        return [dict(zip(keys, vals)) for vals in product(*(self.grid[k] for k in keys))]

    def rule(self, tier: str, p: dict) -> Rule:
        return Rule(side=self.side, hold=p["hold"], stop=p.get("stop"), target=p.get("target"),
                    slip=SLIP[tier], borrow=self.borrow[tier])

    def sig(self, mkt: Market, tier: str, p: dict) -> np.ndarray:
        return self.signal(mkt, tier, **{k: p[k] for k in self.signal_keys})


# ---------- shared building blocks (cached per Market) ----------
_cache: dict = {}
_owner: dict = {}           # id(mkt) -> weak reference to the Market those entries were computed for


def _memo(mkt, key, fn):
    # Python reuses an object's id once it is freed, so the id alone can point at arrays computed for an earlier
    # Market (another panel, another length). Entries are only trusted while their own Market is still alive.
    i = id(mkt)
    ref = _owner.get(i)
    if ref is None or ref() is not mkt:
        for k in [k for k in _cache if k[0] == i]:
            del _cache[k]
        _owner[i] = weakref.ref(mkt)
    k = (i, key)
    if k not in _cache:
        _cache[k] = fn()
    return _cache[k]


def clear_cache(keep_borrow: bool = False):
    """Free memoised whole-panel arrays between stages of a round (rounds were OOM-killed at ~14 GB on 5 Dec).
    keep_borrow keeps the borrow model's panel features (~1 GB float32), which take minutes to rebuild."""
    import gc
    _cache.clear()
    _owner.clear()
    try:                                  # refdata keeps its own memo: one [T, N] float matrix (~260 MB) per accounts
        import refdata                    # item. Never cleared before 21 Dec, so the forward log grew past 13 GB
        refdata._MEMO.clear()             # once ~40 accounts ideas existed, and the machine killed it.
    except Exception:
        pass
    if not keep_borrow:
        try:
            import borrow_est
            borrow_est.release()
        except Exception:
            pass
    gc.collect()


def tier_mask(mkt, tier):
    return mkt.main if tier == "main" else mkt.small


def prev_close(mkt):
    return _memo(mkt, "pc", lambda: mkt.df["close"].shift(1).to_numpy("float64"))


def gap(mkt):
    return _memo(mkt, "gap", lambda: mkt.o / prev_close(mkt) - 1)


def day_ret(mkt):
    return _memo(mkt, "ret", lambda: mkt.c / prev_close(mkt) - 1)


def range_pos(mkt):
    """Where the close sits in the day's range: 0 = low, 1 = high."""
    return _memo(mkt, "rp", lambda: (mkt.c - mkt.l) / np.where(mkt.h > mkt.l, mkt.h - mkt.l, np.nan))


def vol_ratio(mkt):
    """Today's volume vs the average of the 20 days BEFORE today."""
    return _memo(mkt, "vr", lambda: mkt.v / mkt.df["volume"].rolling(20, min_periods=15).mean().shift(1).to_numpy("float64"))


def roll(mkt, name, n, how, shift=0):
    def f():
        r = mkt.df[name].rolling(n, min_periods=max(2, n // 2))
        return getattr(r, how)().shift(shift).to_numpy("float64")
    return _memo(mkt, (name, n, how, shift), f)


def split_factor(mkt):
    """>1 = reverse split (raw price jumps, adjusted does not); <1 = forward split."""
    def f():
        raw = mkt.df["rclose"]; adj = mkt.df["close"]
        return ((raw / raw.shift(1)) / (adj / adj.shift(1))).to_numpy("float64")
    return _memo(mkt, "split", f)


def first_bar(mkt):
    """Index of each stock's first bar; -1 if it was already trading when data starts."""
    def f():
        has = np.isfinite(mkt.c)
        fb = has.argmax(axis=0)
        fb[fb < 60] = -1          # listed before the panel starts: listing date unknown
        fb[~has.any(axis=0)] = -1
        return fb
    return _memo(mkt, "fb", f)


def _with(a):
    return np.nan_to_num(a, nan=0.0)


# ---------- signals ----------
def s_gap_fail(mkt, tier, g):
    """Big gap up that sellers reject: closes below the open, near the day's low, on heavy volume."""
    return (tier_mask(mkt, tier) & (_with(gap(mkt)) >= g) & (mkt.c < mkt.o)
            & (_with(range_pos(mkt)) <= 0.3) & (_with(vol_ratio(mkt)) >= 2))


def s_gap_hold(mkt, tier, g):
    """Big gap up that buyers defend: closes above the open, near the high, on very heavy volume."""
    return (tier_mask(mkt, tier) & (_with(gap(mkt)) >= g) & (mkt.c > mkt.o)
            & (np.nan_to_num(range_pos(mkt), nan=0) >= 0.7) & (_with(vol_ratio(mkt)) >= 3))


def s_gap_down_reclaim(mkt, tier, g):
    """Big gap down that buyers absorb the same day: closes above the open and near the high."""
    return (tier_mask(mkt, tier) & (_with(gap(mkt)) <= -g) & (mkt.c > mkt.o)
            & (np.nan_to_num(range_pos(mkt), nan=0) >= 0.7) & (_with(vol_ratio(mkt)) >= 2))


def s_crash_drift(mkt, tier, d):
    """One-day crash on heavy volume: does the selling carry on?"""
    return tier_mask(mkt, tier) & (_with(day_ret(mkt)) <= -d) & (_with(vol_ratio(mkt)) >= 3)


def s_deadcat(mkt, tier, d, bounce):
    """A crash day in the last 5 sessions, and price has since bounced `bounce` off the post-crash low."""
    crash = (_with(day_ret(mkt)) <= -d) & (_with(vol_ratio(mkt)) >= 3)
    recent = pd.DataFrame(crash).rolling(5, min_periods=1).max().shift(1).fillna(0).to_numpy(bool)
    low5 = roll(mkt, "low", 5, "min")
    up = mkt.c / low5 - 1 >= bounce
    first = up & ~np.roll(up, 1, axis=0)
    return tier_mask(mkt, tier) & recent & first


def s_washout(mkt, tier, fall, quiet):
    """Mirror of the squeeze short: a fall of `fall` from the 40-day high, then `quiet` days with no new low."""
    low_before = roll(mkt, "low", 20, "min", shift=quiet)     # low of the 20 days before the quiet spell
    high_before = roll(mkt, "high", 40, "max", shift=quiet)
    low_now = roll(mkt, "low", quiet, "min")                  # low of the last `quiet` days
    sig = (low_before / high_before - 1 <= -fall) & (low_now > low_before)
    first = sig & ~np.roll(sig, 1, axis=0)
    return tier_mask(mkt, tier) & first


def s_reverse_split(mkt, tier, f):
    """Day a reverse split takes effect (companies doing them are usually in trouble and often sell stock next)."""
    liquid = (mkt.df["rclose"] >= 3).to_numpy() & (mkt.dollar_vol.to_numpy() >= 1e6) & mkt.stock
    if tier == "main":
        liquid = liquid & (mkt.dollar_vol.to_numpy() >= 10e6)
    sf = _with(split_factor(mkt))
    return liquid & (sf >= f) & (sf < 200)


def s_forward_split(mkt, tier, f):
    """Day a forward split takes effect (cheaper share price is said to draw retail buyers)."""
    sf = split_factor(mkt)
    return tier_mask(mkt, tier) & (np.nan_to_num(sf, nan=1.0) <= 1 / f) & (np.nan_to_num(sf, nan=1.0) > 0.005)


def s_lockup(mkt, tier, lead, lock):
    """`lead` trading days before a new listing's insider lock-up ends (`lock` trading days after day one)."""
    fb = first_bar(mkt)
    sig = np.zeros((mkt.T, mkt.N), dtype=bool)
    rows = fb + lock - lead
    ok = (fb >= 0) & (rows < mkt.T)
    sig[rows[ok], np.nonzero(ok)[0]] = True
    return tier_mask(mkt, tier) & sig


def s_extension(mkt, tier, jump, run):
    """A +`jump` day on 2x volume when the stock is already up `run` over 20 days (late-stage chase)."""
    c20 = mkt.df["close"].shift(20).to_numpy("float64")
    return (tier_mask(mkt, tier) & (_with(day_ret(mkt)) >= jump) & (_with(vol_ratio(mkt)) >= 2)
            & (_with(mkt.c / c20 - 1) >= run))


def s_coil_breakout(mkt, tier, vr):
    """Volatility coil then breakout: 20-day band width near its 1-year low yesterday, today closes above the
    prior 20-day high on heavy volume."""
    def width():
        c = mkt.df["close"]
        w = (c.rolling(20, min_periods=15).std() / c.rolling(20, min_periods=15).mean())
        lo = w.rolling(250, min_periods=120).min()
        return ((w <= lo * 1.15).shift(1).fillna(False)).to_numpy(bool)
    coiled = _memo(mkt, "coil", width)
    hi20 = roll(mkt, "high", 20, "max", shift=1)
    return tier_mask(mkt, tier) & coiled & (mkt.c > hi20) & (_with(vol_ratio(mkt)) >= vr)


def s_first_new_high(mkt, tier, vr, gap_days):
    """First close at a 1-year high after `gap_days` sessions without one, on heavy volume (anchoring to the old high)."""
    def f(g):
        hi = mkt.df["close"].rolling(252, min_periods=200).max()
        at_high = (mkt.df["close"] >= hi)
        prior = at_high.shift(1).rolling(g, min_periods=g).max()
        return (at_high & (prior == 0)).to_numpy(bool)
    first = _memo(mkt, ("fnh", gap_days), lambda: f(gap_days))
    return tier_mask(mkt, tier) & first & (_with(vol_ratio(mkt)) >= vr)


def s_new_low(mkt, tier, d, vr):
    """Close at a 1-year low after a fall of `d`+ on `vr`x volume (capitulation at the low)."""
    lo252 = roll(mkt, "low", 252, "min")
    return (tier_mask(mkt, tier) & (mkt.l <= lo252 * 1.0001) & (_with(day_ret(mkt)) <= -d)
            & (_with(vol_ratio(mkt)) >= vr) & (mkt.c > mkt.l))


def s_tax_loss(mkt, tier, fall, days_before):
    """`days_before` trading days before the last session of the year: stocks down `fall`+ over the past year
    (tax-loss selling pressure ends with the year)."""
    c252 = mkt.df["close"].shift(250).to_numpy("float64")
    yr = mkt.dates.year
    last = np.array([i for i in range(mkt.T - 1) if yr[i + 1] != yr[i]])     # last session of each year
    rows = last - days_before
    sig = np.zeros((mkt.T, mkt.N), dtype=bool)
    sig[rows[rows >= 0]] = True
    return tier_mask(mkt, tier) & sig & (_with(mkt.c / c252 - 1) <= -fall)


class OvernightLong(Family):
    """Buy at the close, sell at the next open (overnight drift in high-attention stocks)."""

    def _pool(self, mkt, tier, p):
        def build():
            nxt_o = np.vstack([mkt.o[1:], np.full((1, mkt.N), np.nan)])
            cond = (tier_mask(mkt, tier) & (_with(day_ret(mkt)) >= p["up"]) & (_with(range_pos(mkt)) >= 0.8)
                    & (_with(vol_ratio(mkt)) >= p["vr"]) & np.isfinite(nxt_o))
            ti, ni = np.nonzero(cond)
            gross = nxt_o[ti, ni] / mkt.c[ti, ni] - 1
            from engine import fees_pct
            raw = mkt.rc[ti, ni]
            net = gross - fees_pct(np.where(np.isfinite(raw) & (raw > 0), raw, mkt.c[ti, ni])) - 2 * SLIP[tier]
            return pd.DataFrame({"ti": ti, "ni": ni, "entry_date": mkt.dates[ti], "sym": mkt.cols[ni],
                                 "gross": gross, "net": net, "days": 0.5})
        return _memo(mkt, ("overnight", tier, p["up"], p["vr"]), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        lo = lo or DATA_START
        return df[(df["entry_date"] >= lo) & (df["entry_date"] < hi)].reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        """Same days, random stocks from the same tier, same close-to-open hold."""
        nxt_o = np.vstack([mkt.o[1:], np.full((1, mkt.N), np.nan)])
        r = nxt_o / mkt.c - 1
        mask = tier_mask(mkt, tier) & np.isfinite(r)
        need = grp.groupby("ti").size()
        rng = np.random.default_rng(13)
        cost = float((grp["gross"] - grp["net"]).mean())
        out = np.empty(draws)
        for d in range(draws):
            vals = []
            for t, n in need.items():
                pool = np.nonzero(mask[t])[0]
                if len(pool):
                    vals.append(r[t, rng.choice(pool, size=min(n, len(pool)), replace=False)])
            out[d] = np.concatenate(vals).mean() - cost if vals else np.nan
        return out


def _month_ends(mkt):
    m = mkt.dates.month
    return np.array([i for i in range(mkt.T - 1) if m[i + 1] != m[i]])


def _top_k(score, rows, mask, k):
    """Boolean [T, N]: on each row in `rows`, the k highest `score` values among `mask`."""
    sig = np.zeros(score.shape, dtype=bool)
    for t in rows:
        s = np.where(mask[t] & np.isfinite(score[t]), score[t], -np.inf)
        good = np.isfinite(s).sum()
        if good == 0:
            continue
        pick = np.argsort(-s)[:min(k, good)]
        sig[t, pick] = True
    return sig


def s_same_month(mkt, tier, years, k):
    """At each month end, the k stocks with the best average return in the COMING calendar month over the past
    `years` years (Heston & Sadka seasonality), requiring at least 4 years of history."""
    def monthly():
        me = _month_ends(mkt)
        c = mkt.c[me]
        ret = c[1:] / c[:-1] - 1                       # return of the month ending at me[1:]
        return me, ret
    me, ret = _memo(mkt, "monthly", monthly)
    months = mkt.dates[me[1:]].month                  # calendar month of each return row
    score = np.full((mkt.T, mkt.N), np.nan)
    for j in range(len(me) - 1):                      # at month end me[j+1], score the next calendar month
        t = me[j + 1]
        nxt = (mkt.dates[t].month % 12) + 1
        past = np.nonzero((months == nxt) & (np.arange(len(months)) <= j))[0][-years:]
        if len(past) >= 4:
            score[t] = np.nanmean(ret[past], axis=0)
    return _top_k(score, me, tier_mask(mkt, tier), k)


def s_volume_quiet(mkt, tier, vr, absret):
    """Volume `vr`x normal with the price nearly unchanged (high-volume return premium, Gervais et al.)."""
    return tier_mask(mkt, tier) & (_with(vol_ratio(mkt)) >= vr) & (np.abs(np.nan_to_num(day_ret(mkt), nan=9)) <= absret)


def s_lottery(mkt, tier, k):
    """At each month end, the k stocks with the biggest single-day gain over the past month (MAX effect,
    Bali, Cakici & Whitelaw: lottery-like stocks are overpriced)."""
    mx = pd.DataFrame(day_ret(mkt)).rolling(21, min_periods=15).max().to_numpy()
    return _top_k(mx, _month_ends(mkt), tier_mask(mkt, tier), k)


def share_change(mkt):
    """Split-adjusted 1-year change in SEC shares outstanding (point in time, by filing date). NaN where a split
    or reverse split happened in the window (the filing dates and split dates don't line up reliably)."""
    def f():
        import sec_shares
        sh = sec_shares.load(mkt)
        L = 252
        r = mkt.rc / mkt.c                                     # raw/adjusted: changes only on splits (and divs)
        ch = np.full(sh.shape, np.nan)
        rr = r[L:] / r[:-L]
        ch[L:] = sh[L:] / sh[:-L] - 1
        no_split = np.zeros(sh.shape, bool)
        no_split[L:] = (rr > 0.93) & (rr < 1.07)
        ch[~no_split] = np.nan
        # Fix 11 Dec (dilution-short thread): share counts lag their filings by up to ~6 months, so a split more
        # than a year old in prices can still show as a share jump (NFLX 10-for-1, ORLY, TSCO). Blank any stock-day
        # with a split day in the last 252+130 sessions, and drop changes above +200% (filing typos, mergers).
        step = np.zeros(sh.shape, bool)
        with np.errstate(invalid="ignore", divide="ignore"):
            step[1:] = np.abs(r[1:] / r[:-1] - 1) > 0.07
        recent = pd.DataFrame(step).rolling(L + 130, min_periods=1).max().to_numpy() > 0
        ch[recent] = np.nan
        ch[ch > 2.0] = np.nan
        return ch
    return _memo(mkt, "share_change", f)


def s_buyback(mkt, tier, shrink, k):
    """At each month end, the k stocks whose share count fell most over the year, if by at least `shrink`
    (net buybacks; Pontiff & Woodgate net share issuance)."""
    ch = share_change(mkt)
    score = np.where(ch <= -shrink, -ch, np.nan)
    return _top_k(score, _month_ends(mkt), tier_mask(mkt, tier), k)


def s_dilution(mkt, tier, grow, k):
    """At each month end, the k stocks whose share count grew most over the year, if by at least `grow`
    (heavy issuers underperform; Loughran & Ritter, Pontiff & Woodgate)."""
    ch = share_change(mkt)
    score = np.where(ch >= grow, ch, np.nan)
    return _top_k(score, _month_ends(mkt), tier_mask(mkt, tier), k)


def s_inplay_crash(mkt, tier, k):
    """Each day, the k in-play names with the lowest walk-forward direction score (most crash-prone), among $5+
    stocks in the tier (inplay.py; movers lab model refitted walk-forward)."""
    import inplay
    sc = _memo(mkt, "inplay_score", lambda: inplay.score_matrix(mkt))
    elig = (mkt.main if tier == "main" else (mkt.main | mkt.small)) & (np.nan_to_num(mkt.rc) >= 5) & np.isfinite(sc)
    return _top_k(-sc, np.arange(mkt.T), elig, k)


def _age(mkt):
    """Trading days since a stock's first bar (NaN if it was listed before the data starts)."""
    def f():
        fb = first_bar(mkt).astype(float)
        fb[fb < 0] = np.nan
        return np.arange(mkt.T)[:, None] - fb[None, :]
    return _memo(mkt, "age", f)


def s_ipo_breakout(mkt, tier, vr, max_age):
    """New listing (20 to `max_age` sessions old) closes above its highest close since listing on `vr`x volume
    (the 'IPO base' breakout)."""
    age = _age(mkt)
    hi_since = mkt.df["close"].cummax().shift(1).to_numpy("float64")    # highest close before today
    young = (age >= 20) & (age <= max_age)
    return tier_mask(mkt, tier) & young & (mkt.c > hi_since) & (_with(vol_ratio(mkt)) >= vr)


def s_ipo_breakdown(mkt, tier, fall, max_age):
    """New listing (20 to `max_age` sessions old) closes `fall` below its first-day close for the first time."""
    age = _age(mkt)
    fb = first_bar(mkt)
    first_close = np.where(fb >= 0, mkt.c[np.maximum(fb, 0), np.arange(mkt.N)], np.nan)
    below = mkt.c <= first_close[None, :] * (1 - fall)
    first = below & ~np.vstack([below[:1] & False, below[:-1]])
    young = (age >= 20) & (age <= max_age)
    return tier_mask(mkt, tier) & young & first


def s_accumulation(mkt, tier, days, vr):
    """Quiet accumulation: over `days` sessions the price range is tight (high/low within 15%) while volume on up
    days beats volume on down days 1.5:1; today breaks above the range on `vr`x volume."""
    def build(n):
        df = mkt.df
        up = (df["close"] > df["close"].shift(1))
        upv = (df["volume"] * up).rolling(n, min_periods=n).sum()
        dnv = (df["volume"] * (~up)).rolling(n, min_periods=n).sum()
        tight = (df["high"].rolling(n).max() / df["low"].rolling(n).min() - 1) <= 0.15
        return ((upv / dnv.replace(0, np.nan) >= 1.5) & tight).shift(1).fillna(False).to_numpy(bool)
    base = _memo(mkt, ("accum", days), lambda: build(days))
    hi = roll(mkt, "high", days, "max", shift=1)
    return tier_mask(mkt, tier) & base & (mkt.c > hi) & (_with(vol_ratio(mkt)) >= vr)


class IntradayORB(Family):
    """Stocks in Play: 5-minute opening range breakout on the day's highest relative-volume gappers (intraday.py)."""

    def _base(self, mkt, tier, stop_atr):
        import intraday as ix
        def build():
            cands = _memo(mkt, "ix_cands", lambda: ix.candidates(mkt))
            bars = _memo(mkt, "ix_bars", lambda: ix.load_bars(mkt, cands))
            ti, ni = cands["ti"].to_numpy(), cands["ni"].to_numpy()
            prev = np.maximum(ti - 1, 0)
            is_main = mkt.main[prev, ni] | mkt.main[ti, ni]
            slip = np.where(is_main, SLIP["main"], SLIP["small"])
            df = ix.orb(mkt, cands, bars, stop_atr, slip)
            pi = np.maximum(df["ti"].to_numpy() - 1, 0)
            m = mkt.main[pi, df["ni"]] | mkt.main[df["ti"], df["ni"]]
            df["tier"] = np.where(m, "main", "small")
            return df
        return _memo(mkt, ("ix_orb", stop_atr), build)

    def _pool(self, mkt, tier, p):
        df = self._base(mkt, tier, p["stop_atr"])
        df = df[df["tier"] == tier]
        if p["sides"] == "long":
            df = df[df["side"] > 0]
        return df

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        df = df[df["rv"] >= p["rv_min"]]
        df = df.sort_values(["ti", "rv"], ascending=[True, False]).groupby("ti").head(p["top_n"])
        lo = lo or DATA_START
        df = df[(df["entry_date"] >= lo) & (df["entry_date"] < hi)]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        pool = self._pool(mkt, tier, p)
        by_day = {t: g["net"].to_numpy() for t, g in pool.groupby("ti")}
        need = grp.groupby("ti").size()
        rng = np.random.default_rng(11)
        means = np.empty(draws)
        for d in range(draws):
            vals = [rng.choice(by_day[t], size=min(n, len(by_day[t])), replace=False) for t, n in need.items() if t in by_day]
            means[d] = np.concatenate(vals).mean() if vals else np.nan
        return means


PM_SPREAD = {"main": 0.0025, "small": 0.006}     # pre-market cost per side (half-spread + impact), vs 0.05%/0.15% in hours


class ExtHours(Family):
    """Trades decided at 09:00 New York (2 PM UK) from after-hours + pre-market activity (extended.py).

    Params: entry "pm" (buy/short at the 09:00 pre-market price, paying PM_SPREAD) or "open" (regular open);
    exit "open" (pm entry only) or hold N days to the close; ext = min extended volume as a share of a normal
    day (after-hours 17:00-20:00 + pre-market 04:00-09:00; the 16:00 bar is left out because it carries the
    closing auction prints); gap = min pre-market gap in the trade's direction for momentum (mode "go") or
    against it (mode "fade"); max_shares = SEC shares outstanding cap (None = any).
    """
    mode: str = "go"

    def _feat(self, mkt):
        import ext_study
        return ext_study.features(mkt)

    def _pool(self, mkt, tier, p):
        key = ("exth", self.name, tier, p["entry"], p["hold"], p.get("stop"))
        def build():
            F = self._feat(mkt)
            T = mkt.T
            prev_tier = np.vstack([np.zeros((1, mkt.N), bool), tier_mask(mkt, tier)[:-1]])
            ok = prev_tier & np.isfinite(F["ext_ratio"]) & np.isfinite(F["pm_gap"]) & np.isfinite(mkt.o)
            ti, ni = np.nonzero(ok)
            fac = mkt.c[ti, ni] / mkt.rc[ti, ni]                     # raw -> adjusted on day t
            pm_adj = F["pm_px"][ti, ni] * fac
            o = mkt.o[ti, ni]
            good = np.isfinite(pm_adj) & (pm_adj > 0) & (np.abs(pm_adj / o - 1) < 0.5)
            ti, ni, pm_adj, o = ti[good], ni[good], pm_adj[good], o[good]
            entry = pm_adj if p["entry"] == "pm" else o
            side = self.side
            if p["hold"] == "open":
                exit_px = o; days = np.full(len(ti), 0.3)
            else:
                H = int(p["hold"])
                exit_px = np.full(len(ti), np.nan); days = np.zeros(len(ti)); live = np.ones(len(ti), bool)
                last = entry.copy()
                stop = p.get("stop")
                for k in range(H):
                    di = np.minimum(ti + k, T - 1)
                    c = mkt.c[di, ni]; has = (ti + k < T) & np.isfinite(c) & live
                    gone = live & ~has
                    exit_px[gone] = last[gone]; days[gone] = k; live[gone] = False
                    if stop:
                        sp = entry * (1 - side * stop)
                        adv = mkt.l[di, ni] if side > 0 else mkt.h[di, ni]
                        hit = has & live & ((adv <= sp) if side > 0 else (adv >= sp))
                        oo = mkt.o[di, ni]
                        gapped = ((oo <= sp) if side > 0 else (oo >= sp)) & (k > 0 or p["entry"] == "pm")
                        exit_px[hit] = np.where(gapped, oo, sp)[hit]; days[hit] = k + 1; live[hit] = False
                    last = np.where(has, c, last)
                exit_px[live] = last[live]; days[live] = H
            gross = side * (exit_px / entry - 1)
            from engine import fees_pct
            raw = mkt.rc[ti, ni]
            raw = np.where(np.isfinite(raw) & (raw > 0), raw, o)
            pm_side = PM_SPREAD[tier] * (1 if p["entry"] == "pm" else 0)
            reg_side = SLIP[tier] * ((1 if p["entry"] == "open" else 0) + 1)
            borrow = (self.borrow[tier] / 252 * np.maximum(days, 1)) if side < 0 else 0
            net = gross - fees_pct(raw) - pm_side - reg_side - borrow
            df = pd.DataFrame({"ti": ti, "ni": ni, "entry_date": mkt.dates[ti], "sym": mkt.cols[ni],
                               "gross": gross, "net": net, "days": days,
                               "ext": F["ext_ratio"][ti, ni], "gap": F["pm_gap"][ti, ni], "shares": F["shares"][ti, ni]})
            return df[np.isfinite(df["gross"]) & (df["gross"].abs() < 3)].reset_index(drop=True)
        return _memo(mkt, key, build)

    def _cond(self, df, p):
        g = df["gap"] * self.side * (1 if self.mode == "go" else -1)
        m = (df["ext"] >= p["ext"]) & (g >= p["gap"])
        if p.get("gap_max"):
            m &= g < p["gap_max"]
        if p.get("max_shares"):
            m &= df["shares"] <= p["max_shares"]
        return m

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        lo = lo or DATA_START
        df = df[self._cond(df, p) & (df["entry_date"] >= lo)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        if p.get("top_n"):
            df = df.assign(_r=df["ext"]).sort_values(["ti", "_r"], ascending=[True, False]).groupby("ti").head(p["top_n"])
        return df.sort_values("ti").reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        """Same days, random stocks from the same tier with the same entry/exit timing."""
        pool = self._pool(mkt, tier, p)
        by_day = {t: g["net"].to_numpy() for t, g in pool.groupby("ti")}
        need = grp.groupby("ti").size()
        rng = np.random.default_rng(17)
        out = np.empty(draws)
        for d in range(draws):
            vals = [rng.choice(by_day[t], size=min(n, len(by_day[t])), replace=False) for t, n in need.items() if t in by_day]
            out[d] = np.concatenate(vals).mean() if vals else np.nan
        return out


class ExtHoursFade(ExtHours):
    mode: str = "fade"


def follow_through(mkt):
    """Mania gauge known before the open of day t: the average next-day return of stocks that rose 10%+ in a
    day, over the previous 5 sessions (idea W2026-12-04-1 from the weekly pattern study). Positive = big movers
    keep running, which is when fade shorts get hurt."""
    def f():
        liquid = (mkt.main | mkt.small)
        dr = day_ret(mkt)
        mover = np.vstack([np.zeros((1, mkt.N), bool), (liquid & (dr >= 0.10))[:-1]])     # moved yesterday
        nxt = np.where(mover & np.isfinite(dr), dr, np.nan)
        daily = pd.Series(np.nanmean(nxt, axis=1))                                        # today's follow-through
        return daily.rolling(5, min_periods=3).mean().shift(1).to_numpy()                 # known before today
    return _memo(mkt, "follow_through", f)


def follow_oc(mkt):
    """Follow-through gauge known at the close of day t (idea W2026-12-04-1, open-to-close version): the average
    open-to-close return, on the next session, of liquid stocks that rose 10%+ in a day, over the last 5 sessions."""
    def f():
        liquid = (mkt.main | mkt.small)
        dr = day_ret(mkt)
        oc = mkt.c / mkt.o - 1
        prev = np.vstack([np.zeros((1, mkt.N), bool), (liquid & (dr >= 0.10))[:-1]])   # moved 10%+ the day before
        daily = pd.Series(np.nanmean(np.where(prev & np.isfinite(oc), oc, np.nan), axis=1))
        return daily.rolling(5, min_periods=3).mean().to_numpy()                       # includes today's close
    return _memo(mkt, "follow_oc", f)


def s_follow_long(mkt, tier, thr):
    """Today's 10%+ up movers, bought at the next open only while recent movers have been following through."""
    g = follow_oc(mkt)
    on = np.nan_to_num(g, nan=-1.0) > thr
    return tier_mask(mkt, tier) & (np.nan_to_num(day_ret(mkt)) >= 0.10) & on[:, None]


def theme_neighbours(mkt, k=10, look=120):
    """Per month: for each liquid stock, its k most correlated stocks over the last `look` daily returns
    (price-only stand-in for a theme). Built at each month end, used for the next month."""
    def f():
        r = mkt.c[1:] / mkt.c[:-1] - 1
        r = np.vstack([np.full((1, mkt.N), np.nan), r])
        liquid = mkt.main | mkt.small
        ends = np.flatnonzero(np.diff(mkt.dates.month.to_numpy()) != 0)   # last day of each month
        out = {}
        for m in ends:
            if m < look:
                continue
            u = np.flatnonzero(liquid[m])
            R = r[m - look + 1:m + 1][:, u]
            ok = np.isfinite(R).sum(0) >= look * 0.85
            u, R = u[ok], np.nan_to_num(R[:, ok])
            if len(u) < 50:
                continue
            Z = (R - R.mean(0)) / (R.std(0) + 1e-12)
            C = (Z.T @ Z) / look
            np.fill_diagonal(C, -np.inf)
            nb = np.argpartition(-C, k, axis=1)[:, :k]
            out[int(m)] = (u, u[nb])
        return out
    return _memo(mkt, ("theme_nb", k, look), f)


def s_theme_laggard(mkt, tier, hit):
    """Buy a stock that has NOT moved 10% in the last 2 days when `hit`+ of its 10 most correlated stocks have."""
    nbm = theme_neighbours(mkt)
    dr = np.nan_to_num(day_ret(mkt))
    liquid = mkt.main | mkt.small
    mv = liquid & (dr >= 0.10)
    mv2 = mv | np.vstack([np.zeros((1, mkt.N), bool), mv[:-1]])
    sig = np.zeros((mkt.T, mkt.N), bool)
    ends = sorted(nbm)
    for a, b in zip(ends, ends[1:] + [mkt.T - 1]):
        u, nb = nbm[a]
        for t in range(a + 1, b + 1):
            hits = mv2[t][nb].sum(1)
            pick = u[(hits >= hit) & ~mv2[t, u]]
            sig[t, pick] = True
    return sig & tier_mask(mkt, tier)


def short_interest_panel(mkt):
    """FINRA short interest on the day it became public (settlement + 8 business days), as [T, N] arrays:
    si_pct (short interest / SEC shares), dtc (days to cover), chg (si / previous report's si - 1) and
    new (True on the publication day). Data from 2018 (research-data finra/, tradebot.data.shortdata)."""
    def f():
        import borrow_est
        _, cbase = borrow_est._movers()              # also puts the repo's src/ on sys.path
        from tradebot.data import shortdata
        si = shortdata.short_interest(refresh=False)
        col = {c: i for i, c in enumerate(mkt.cols)}
        si = si[si.symbol.isin(col) & si.short_interest.notna()].sort_values(["symbol", "public_date"]).copy()
        si["prev"] = si.groupby("symbol").short_interest.shift(1)
        d = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(d, si.public_date.values.astype("datetime64[D]"))
        ok = ti < mkt.T
        si, ti = si[ok], ti[ok]
        ni = si.symbol.map(col).to_numpy()
        T, N = mkt.T, mkt.N
        raw_si, dtc, chg = (np.full((T, N), np.nan) for _ in range(3))
        new = np.zeros((T, N), bool)
        raw_si[ti, ni] = si.short_interest.to_numpy()
        dtc[ti, ni] = np.where(si.days_to_cover < 900, si.days_to_cover, np.nan)
        chg[ti, ni] = (si.short_interest / si.prev - 1).to_numpy()
        new[ti, ni] = True
        ff = lambda a: pd.DataFrame(a).ffill(limit=25).to_numpy()
        S = cbase.shares_matrix(mkt.dates, np.asarray(mkt.cols))
        si_pct = ff(raw_si) / S
        return {"si_pct": np.where(np.isfinite(si_pct) & (si_pct < 2), si_pct, np.nan), "dtc": ff(dtc),
                "chg": chg, "new": new}
    return _memo(mkt, "short_interest", f)


def s_si_cover_long(mkt, tier, min_si, drop, k):
    """On each stock's short-interest publication day: it was heavily shorted (si/shares >= min_si on the previous
    report) and short interest has fallen by `drop`+ since; buy the k biggest drops that day (shorts are covering)."""
    sp = short_interest_panel(mkt)
    prev_pct = np.vstack([np.full((1, mkt.N), np.nan), sp["si_pct"][:-1]])     # level before today's report
    cand = sp["new"] & (np.nan_to_num(prev_pct) >= min_si) & (np.nan_to_num(sp["chg"], nan=0) <= -drop)
    cand &= tier_mask(mkt, tier)
    rows = np.flatnonzero(cand.any(1))
    return _top_k(-np.nan_to_num(sp["chg"], nan=0), rows, cand, k)


def s_dtc_short(mkt, tier, min_dtc, k):
    """On publication days, short the k stocks with the most days to cover (>= min_dtc): crowded shorts keep
    underperforming (Hong, Li, Ni, Scheinkman, Yan 2015)."""
    sp = short_interest_panel(mkt)
    cand = sp["new"] & (np.nan_to_num(sp["dtc"]) >= min_dtc) & tier_mask(mkt, tier)
    rows = np.flatnonzero(cand.any(1))
    return _top_k(np.nan_to_num(sp["dtc"]), rows, cand, k)


def s_russell_climbers(mkt, tier, k):
    """About 20 sessions before the last Friday of June (Russell reconstitution), buy the k small-tier stocks with
    the biggest 12-month gain (likely index additions that face forced buying)."""
    c = mkt.c
    r12 = np.full_like(c, np.nan); r12[250:] = c[250:] / c[:-250] - 1
    sig = np.zeros((mkt.T, mkt.N), bool)
    dates = mkt.dates
    for y in sorted(set(dates.year)):
        june = np.flatnonzero((dates.year == y) & (dates.month == 6) & (dates.dayofweek == 4))
        if len(june) == 0:
            continue
        t = june[-1] - 20
        if t < 250:
            continue
        m = tier_mask(mkt, tier)[t] & np.isfinite(r12[t])
        sc = np.where(m, r12[t], -np.inf)
        pick = np.argsort(-sc)[:k]
        sig[t, pick[np.isfinite(sc[pick])]] = True
    return sig


def filings_8k(mkt, pattern):
    """[T, N] bool: an 8-K with an item matching `pattern` became known by the close of day t (accepted before
    16:00 New York counts that day, later counts the next session). EDGAR acceptance times are UTC."""
    def f():
        d = _sec_dir()
        k = pd.read_csv(d / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
        k = k[k["items"].astype(str).str.contains(pattern, regex=True)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        k = k[k.ticker.isin(col)]
        ts = pd.to_datetime(k.accepted, errors="coerce").dt.tz_localize("UTC").dt.tz_convert("America/New_York")
        day = ts.dt.normalize().dt.tz_localize(None) + pd.to_timedelta((ts.dt.hour >= 16).astype(int), unit="D")
        ok = day.notna()
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, day[ok].values.astype("datetime64[D]"))
        ni = k.ticker[ok].map(col).to_numpy()
        keep = ti < mkt.T
        out = np.zeros((mkt.T, mkt.N), bool)
        out[ti[keep], ni[keep]] = True
        return out
    return _memo(mkt, ("8k", pattern), f)


def s_spike_raise(mkt, tier, items, runup):
    """Up `runup`+ over the 5 sessions to day t-1 or t, and an 8-K for unregistered sales / an underwriting-type
    agreement known by today's close: short the next open (companies sell stock into spikes)."""
    pat = r"3\.02" if items == "3.02" else r"3\.02|1\.01"
    ev = filings_8k(mkt, pat)
    c = mkt.c
    r5 = np.full_like(c, np.nan); r5[5:] = c[5:] / c[:-5] - 1
    r5p = np.vstack([np.full((1, mkt.N), np.nan), r5[:-1]])
    spike = (np.nan_to_num(r5) >= runup) | (np.nan_to_num(r5p) >= runup)
    return ev & spike & tier_mask(mkt, tier)


def s_earn_gapdown(mkt, tier, gap):
    """Results 8-K (item 2.02) known by today's close and the stock opened `gap`+ below yesterday's close:
    buy the next open (large caps overshoot on earnings disappointments and part of the gap comes back)."""
    ev = filings_8k(mkt, r"2\.02")
    pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
    g = np.nan_to_num(mkt.o / pc - 1)
    return ev & (g <= -gap) & (np.nan_to_num(mkt.c / pc - 1) < 0) & tier_mask(mkt, tier)


def s_restatement(mkt, tier):
    """8-K item 4.02 (earlier financial statements can no longer be relied on) known by today's close: short the
    next open. Restatements are followed by late filings, lawsuits and forced selling."""
    return filings_8k(mkt, r"4\.02") & tier_mask(mkt, tier)


def s_exec_exit(mkt, tier, drop):
    """8-K item 5.02 (officer or director departure/appointment) filed on its own, without exhibits (no 9.01, so
    usually an unplanned exit and not a packaged succession), on a day the stock fell `drop`+: short the next open."""
    ev = filings_8k(mkt, r"^(?!.*9\.01).*5\.02")
    pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
    return ev & (np.nan_to_num(mkt.c / pc - 1) <= -drop) & tier_mask(mkt, tier)


SHORT_VOLUME = {"calls": 0, "through": None}   # the signals file uses these to mark provisional rows (shadow.py)


def short_ratio_panel(mkt):
    """FINRA Reg SHO daily short volume / total volume as [T, N] (2018 on), with 5- and 60-day averages.
    SHORT_VOLUME["through"] is the last session the shared store has rows for: FINRA posts a day's file in the US
    evening, after the nightly run may have read the store, and a 5-day average missing its newest day can sit on
    the other side of a rule's bar (TXG, 21 Dec 2026)."""
    SHORT_VOLUME["calls"] += 1

    def f():
        import borrow_est
        borrow_est._movers()
        from tradebot.data import shortdata
        sv = shortdata.short_volume(2018)
        col = {c: i for i, c in enumerate(mkt.cols)}
        sv = sv[sv.symbol.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(sv.date).values.astype("datetime64[D]"))
        match = (ti < mkt.T)
        ti, sv = ti[match], sv[match]
        match = dd[ti] == pd.to_datetime(sv.date).values.astype("datetime64[D]")
        R = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        R[ti[match], sv.symbol[match].map(col).to_numpy()] = sv.short_ratio[match].to_numpy("float32")
        have = np.flatnonzero(np.isfinite(R).sum(axis=1) >= min(100, max(1, mkt.N // 4)))
        SHORT_VOLUME["through"] = str(mkt.dates[have[-1]].date()) if len(have) else None
        df = pd.DataFrame(R)
        r5 = df.rolling(5, min_periods=3).mean().to_numpy("float32")
        r60 = df.rolling(60, min_periods=40).mean().to_numpy("float32")
        return r5, r60
    return _memo(mkt, "short_ratio", f)


def s_short_ratio_low(mkt, tier, k):
    """Each week's first session: buy the k stocks whose off-exchange short-sale share of volume over the last
    5 days fell furthest below its own 60-day norm (short sellers stepping away)."""
    r5, r60 = short_ratio_panel(mkt)
    ab = (r5 - r60).astype("float64")
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    mask = tier_mask(mkt, tier) & np.isfinite(ab)
    return _top_k(-ab, first, mask, k)


def _no_plan(col):
    """True where no filing in the row is marked as a pre-arranged (Rule 10b5-1) plan trade. Form 4 only has the
    plan box from April 2023: before that the column is empty; after it reads 0/1/true/false, joined by | when a day
    holds several filings. Until 23 Dec 2026 the insider ideas kept only the EMPTY rows, which silently dropped every
    filing after March 2023 (found while reviewing GitHub sweep idea G2026-12-23-1)."""
    return ~col.astype(str).str.contains("1|true", case=False).to_numpy()


def s_insider_cluster(mkt, tier, n, window):
    """n+ open-market insider purchase filings (Form 4, excluding 10b5-1 plans) in `window` sessions; signal the
    session after the filing that completes the cluster (filings land late, so wait a day)."""
    def build():
        d = _sec_dir()
        ins = pd.read_csv(d / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "filings", "plan_10b5_1"])
        ins = ins[(ins.side == "buy") & _no_plan(ins.plan_10b5_1)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        F = np.zeros((mkt.T, mkt.N), dtype="float32")
        np.add.at(F, (ti[keep], ins.ticker[keep].map(col).to_numpy()), ins.filings[keep].to_numpy("float32"))
        return F
    F = _memo(mkt, "insider_buy_filings", build)
    roll = pd.DataFrame(F).rolling(window, min_periods=1).sum().to_numpy()
    prev = np.vstack([np.zeros((1, mkt.N)), roll[:-1]])
    return tier_mask(mkt, tier) & (roll >= n) & (prev < n) & (F > 0)


def s_insider_crowded(mkt, tier, min_si):
    """An insider open-market purchase (Form 4, no 10b5-1 plan) filed in a stock where short interest is
    min_si+ of shares outstanding (latest public FINRA report): buy the next open. Insiders know more than the
    shorts; when they buy into a crowded short, covering adds fuel."""
    sp = short_interest_panel(mkt)
    return s_insider_cluster(mkt, tier, 1, 1) & (np.nan_to_num(sp["si_pct"]) >= min_si)


def s_catalyst_8k_long(mkt, tier, up, vr):
    """Daily-review W2026-12-04-2 rebuilt from SEC 8-Ks back to 2015: a company press-release filing (item 7.01 or
    8.01, no 2.02 earnings) known by today's close, the stock up `up`+ on the day on `vr`x its 20-day average
    volume and closing in the top quarter of its range: buy the next open (company-announced good news such as
    trial data or contracts keeps being priced in)."""
    ev = filings_8k(mkt, r"^(?!.*2\.02).*(7\.01|8\.01)")
    pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
    r = np.nan_to_num(mkt.c / pc - 1)
    v = mkt.df["volume"].to_numpy(dtype="float64")
    av = pd.DataFrame(v).rolling(20, min_periods=15).mean().shift(1).to_numpy()
    rng = np.where(mkt.h > mkt.l, (mkt.c - mkt.l) / (mkt.h - mkt.l), 0.0)
    return ev & (r >= up) & (np.nan_to_num(v / av) >= vr) & (np.nan_to_num(rng) >= 0.75) & tier_mask(mkt, tier)


def s_delisting_notice(mkt, tier):
    """8-K item 3.01 (notice of delisting or failure to meet a listing rule) known by today's close: short the
    next open. Distressed issuers then raise money, reverse split or get dropped by funds."""
    return filings_8k(mkt, r"3\.01") & tier_mask(mkt, tier)


LEV_LONG_ETFS = ("TQQQ", "UPRO", "SPXL", "SOXL", "TECL", "TNA", "FAS", "LABU", "UDOW", "FNGU", "NAIL", "DPST", "CURE",
                 "WEBL", "BULZ", "DFEN", "RETL", "MIDU", "URTY", "DUSL", "HIBL", "TPOR", "UTSL", "PILL", "WANT", "DRN")


def s_lev_etf_panic(mkt, tier, fall, days):
    """A 3x long US-equity ETF (fixed list) has fallen `fall`+ over `days` sessions and closes today off its low
    (close in the top half of the day's range): buy the forced-selling flush. Funds are outside the stock tiers,
    so the tier is rebuilt from price and money traded."""
    dv = mkt.dollar_vol.to_numpy("float64")
    liq = (dv >= 20e6) if tier == "main" else ((dv >= 3e6) & (dv < 20e6))
    is_lev = np.isin(mkt.cols, LEV_LONG_ETFS)
    c = mkt.df["close"]
    r = (c / c.shift(days) - 1).to_numpy("float64")
    return liq & is_lev[None, :] & (mkt.df["rclose"].to_numpy("float64") >= 5) & (_with(r) <= -fall) \
        & (_with(range_pos(mkt)) >= 0.5)


def s_washout_leaders(mkt, tier, dd, k):
    """Market trigger: the S&P 500 ETF closes back above its 20-day average for the first time since a fall of
    `dd`+ from its 1-year high (the low was within the last 40 sessions). That day buy the k tier stocks with the
    best 6-month gain: the leaders of the last advance tend to lead the rebound."""
    spy = mkt.df["close"]["SPY"]
    ma = spy.rolling(20, min_periods=15).mean()
    draw = spy / spy.rolling(252, min_periods=120).max() - 1
    deep = draw.rolling(40, min_periods=1).min() <= -dd
    above = spy > ma
    since = (~above).shift(1).rolling(5, min_periods=5).sum() == 5          # 5 closes below before today
    trig = (above & since & deep).to_numpy(bool)
    c = mkt.df["close"]
    rs = (c / c.shift(126) - 1).to_numpy("float64")
    return _top_k(rs, np.flatnonzero(trig), tier_mask(mkt, tier), k)


def s_si_breakout(mkt, tier, min_si, vr):
    """A crowded short breaks out: published short interest is `min_si`+ of the shares, and the stock closes above
    its prior 60-day high on `vr`x volume. Shorts are under water and have to buy."""
    sp = short_interest_panel(mkt)
    known = np.vstack([np.full((1, mkt.N), np.nan), sp["si_pct"][:-1]])
    hi60 = roll(mkt, "high", 60, "max", shift=1)
    return tier_mask(mkt, tier) & (np.nan_to_num(known) >= min_si) & (mkt.c > hi60) & (_with(vol_ratio(mkt)) >= vr)


def s_washout_leaders_up(mkt, tier, dd, k):
    """washout_leaders with the trigger allowed only while the S&P 500 ETF is above its 200-day average (a pullback
    inside a bull market, not a bear-market rally)."""
    spy = mkt.df["close"]["SPY"]
    up = (spy > spy.rolling(200, min_periods=150).mean()).to_numpy(bool)
    return s_washout_leaders(mkt, tier, dd, k) & up[:, None]


def s_lev_etf_trend_dip(mkt, tier, off, downs):
    """A 3x long US-equity ETF in an uptrend (close above its 200-day average) has closed lower `downs` days running
    and sits `off`+ below its 10-day high: buy the dip in the trend."""
    dv = mkt.dollar_vol.to_numpy("float64")
    liq = (dv >= 20e6) if tier == "main" else ((dv >= 3e6) & (dv < 20e6))
    is_lev = np.isin(mkt.cols, LEV_LONG_ETFS)
    c = mkt.df["close"]
    up = (c > c.rolling(200, min_periods=150).mean()).to_numpy(bool)
    down = (c < c.shift(1)).rolling(downs, min_periods=downs).sum().to_numpy("float64") == downs
    hi10 = roll(mkt, "high", 10, "max")
    return liq & is_lev[None, :] & up & down & (_with(mkt.c / hi10 - 1) <= -off) \
        & (mkt.df["rclose"].to_numpy("float64") >= 5)


def s_leader_pullback(mkt, tier, gain, k):
    """A big winner (up `gain`+ over 6 months, measured 10 days ago) has pulled back 15%+ from its 60-day high and
    today closes back above its rising 50-day average after closing below it yesterday. Buy the k biggest winners."""
    c = mkt.df["close"]
    ma = c.rolling(50, min_periods=40).mean()
    rising = (ma > ma.shift(10)).to_numpy(bool)
    cross = ((c > ma) & (c.shift(1) <= ma.shift(1))).to_numpy(bool)
    g = (c.shift(10) / c.shift(136) - 1).to_numpy("float64")
    hi60 = roll(mkt, "high", 60, "max")
    low10 = roll(mkt, "low", 10, "min")
    cand = tier_mask(mkt, tier) & rising & cross & (_with(g) >= gain) & (_with(low10 / hi60 - 1) <= -0.15)
    return _top_k(g, np.flatnonzero(cand.any(1)), cand, k)


def s_earn_second_leg(mkt, tier, gap, window):
    """A results 8-K (item 2.02) day closed `gap`+ up; 5 to `window` sessions later the stock closes above that
    day's high for the first time since: buy the second leg of the earnings move."""
    ev = filings_8k(mkt, r"2\.02")
    pc = prev_close(mkt)
    big = ev & (np.nan_to_num(mkt.c / pc - 1) >= gap)
    out = np.zeros((mkt.T, mkt.N), bool)
    ts, ns = np.nonzero(big)
    for t, n in zip(ts, ns):
        hi = mkt.h[t, n]
        seg = mkt.c[t + 1:t + 1 + window, n]
        above = np.flatnonzero(seg > hi)
        if len(above) and above[0] >= 4:                 # first close above the high, at least 5 sessions later
            out[t + 1 + above[0], n] = True
    return out & tier_mask(mkt, tier)


def s_bear_rally_fade(mkt, tier, jump):
    """While the S&P 500 ETF is below its 200-day average: a stock jumps `jump`+ on the day on 2x volume but still
    closes below its own falling 200-day average. Short the bear-market rally."""
    spy = mkt.df["close"]["SPY"]
    bear = (spy < spy.rolling(200, min_periods=150).mean()).to_numpy(bool)
    c = mkt.df["close"]
    ma = c.rolling(200, min_periods=150).mean()
    weak = ((c < ma) & (ma < ma.shift(20))).to_numpy(bool)
    return tier_mask(mkt, tier) & bear[:, None] & weak & (_with(day_ret(mkt)) >= jump) & (_with(vol_ratio(mkt)) >= 2)


def s_despac(mkt, tier, wait):
    """A de-SPAC completes (8-K item 5.06, change in shell company status). Short `wait` sessions after the filing
    became known (0 = the next open): redemptions, unlocks and PIPE selling weigh on the new listing."""
    ev = filings_8k(mkt, r"5\.06")
    if wait:
        ev = np.vstack([np.zeros((wait, mkt.N), bool), ev[:-wait]])
    return ev & tier_mask(mkt, tier)


def s_default(mkt, tier, items):
    """A default or distress filing known by today's close: 8-K item 2.04 (an event that accelerates a debt), and
    with items "2.04|1.03" also bankruptcy or receivership. Short the next open."""
    return filings_8k(mkt, items.replace(".", r"\.")) & tier_mask(mkt, tier)


def s_new_boss_turnaround(mkt, tier, fall):
    """An officer or director change filed WITH exhibits (8-K item 5.02 plus 9.01: a packaged appointment, usually
    with a press release) at a stock down `fall`+ over the last 60 sessions: buy the turnaround hire."""
    ev = filings_8k(mkt, r"5\.02.*9\.01")
    c = mkt.df["close"]
    r60 = (c / c.shift(60) - 1).to_numpy("float64")
    return ev & (_with(r60) <= -fall) & tier_mask(mkt, tier)


def s_leader_shock(mkt, tier, d):
    """A stock that closed within 10% of its 1-year high yesterday falls `d`+ today with NO 8-K known today or
    yesterday (a shock without company news): buy the next open."""
    c = mkt.df["close"]
    near = (c >= 0.9 * c.rolling(252, min_periods=200).max()).shift(1).fillna(False).to_numpy(bool)
    ev = filings_8k(mkt, r".")
    ev2 = ev | np.vstack([np.zeros((1, mkt.N), bool), ev[:-1]])
    return tier_mask(mkt, tier) & near & (_with(day_ret(mkt)) <= -d) & ~ev2


def s_restructure_turnaround(mkt, tier, fall):
    """A restructuring filing (8-K item 2.05, costs of an exit or disposal plan: layoffs, closures) at a stock
    down `fall`+ over the last 60 sessions: buy the cost-cutting turn."""
    ev = filings_8k(mkt, r"2\.05")
    c = mkt.df["close"]
    r60 = (c / c.shift(60) - 1).to_numpy("float64")
    return ev & (_with(r60) <= -fall) & tier_mask(mkt, tier)


def s_bear_market_leader(mkt, tier, k):
    """While the S&P 500 ETF is below its 200-day average, a stock closes at a new 1-year high on 1.5x volume:
    buy the k strongest such stocks that day (by 6-month gain). Leaders that make highs in a falling market."""
    spy = mkt.df["close"]["SPY"]
    bear = (spy < spy.rolling(200, min_periods=150).mean()).to_numpy(bool)
    c = mkt.df["close"]
    hi = (c >= c.rolling(252, min_periods=200).max()).to_numpy(bool)
    rs = (c / c.shift(126) - 1).to_numpy("float64")
    cand = tier_mask(mkt, tier) & bear[:, None] & hi & (_with(vol_ratio(mkt)) >= 1.5)
    return _top_k(rs, np.flatnonzero(cand.any(1)), cand, k)


def s_auditor_change(mkt, tier):
    """8-K item 4.01 (change in the company's certifying accountant) known by today's close: short the next open.
    Auditor exits often come before restatements, going-concern doubts or delisting."""
    return filings_8k(mkt, r"4\.01") & tier_mask(mkt, tier)


def s_impairment(mkt, tier):
    """8-K item 2.06 (material impairment: the company writes down an asset) known by today's close: short the
    next open."""
    return filings_8k(mkt, r"2\.06") & tier_mask(mkt, tier)


def s_short_capitulation(mkt, tier, jump, fall):
    """Off-exchange short-sale share of volume over the last 5 days at least `jump` above its own 60-day norm while
    the stock has fallen `fall`+ over 10 sessions: buy the next open (late shorts piling into a washed-out stock)."""
    r5, r60 = short_ratio_panel(mkt)
    c = mkt.df["close"]
    r10 = (c / c.shift(10) - 1).to_numpy("float64")
    ab = (r5 - r60).astype("float64")
    with np.errstate(invalid="ignore"):
        m = (ab >= jump) & (r10 <= -fall)
    return m & tier_mask(mkt, tier)


_HOLDER_NAME = (r"BANK|BANCORP|JPMORGAN|GOLDMAN|MORGAN STANLEY|CITIGROUP|WELLS FARGO|BLACKROCK|VANGUARD|STATE STREET|"
                r"FIDELITY|INVESCO|SCHWAB|BARCLAYS|UBS|CREDIT SUISSE|DEUTSCHE|NOMURA|HSBC|ROYAL BANK|TORONTO-DOMINION|"
                r"CAPITAL MANAGEMENT|ASSET MANAGEMENT|ADVISORS|ADVISERS|PARTNERS|FUND|HOLDINGS L\.?P|INVESTMENT")


def _cik_ticker_obs():
    """Point-in-time (cik, ticker, date) observations from our own SEC store (8-K filings, insider filings, old
    tickers), so filings by companies that later changed ticker or delisted still map to the ticker they had."""
    d = _sec_dir()
    k = pd.read_csv(d / "sec_8k.csv.gz", usecols=["cik", "ticker", "filing_date"]).rename(columns={"filing_date": "date"})
    i = pd.read_csv(d / "insider.csv.gz", usecols=["cik", "ticker", "filing_date"]).rename(columns={"filing_date": "date"})
    o = pd.read_csv(d / "tickers_old.csv.gz").rename(columns={"last_seen": "date"})
    obs = pd.concat([k, i, o], ignore_index=True).dropna()
    obs["cik"] = pd.to_numeric(obs.cik, errors="coerce")
    obs["date"] = pd.to_datetime(obs.date, errors="coerce")
    return obs.dropna().drop_duplicates().sort_values("date")


def sec_forms(mkt, pattern, subject_only=True, drop_holder_names=False):
    """[T, N] bool from the crawler project's SEC form history (news-relay sec-history, 2015 on; one row per filing
    and entity). A filing matching `pattern` counts on the session AFTER its filed_date (the index has no time, so
    a filing made after the close is never used early). Rows map to tickers by cik through our own point-in-time
    observations (nearest within 2 years), falling back to SEC's current ticker; not by current ticker alone, which
    would drop delisted companies."""
    def f():
        import glob, os
        fs = sorted(glob.glob(os.path.expanduser("~/.cache/autolab/sec_forms/forms-*.csv.gz")))
        if not fs:
            raise FileNotFoundError("SEC form history not downloaded (news-relay sec-history)")
        x = pd.concat([pd.read_csv(p, usecols=["filed_date", "form", "cik", "ticker", "company", "n_entities",
                                               "subject_guess"]) for p in fs], ignore_index=True)
        x = x[x.form.astype(str).str.fullmatch(pattern)]
        if subject_only:
            x = x[x.subject_guess == 1]
        if drop_holder_names:
            x = x[~x.company.astype(str).str.upper().str.contains(_HOLDER_NAME, regex=True)]
        x = x.assign(date=pd.to_datetime(x.filed_date), cik=pd.to_numeric(x.cik, errors="coerce")).dropna(subset=["cik"])
        x = x.assign(date=x.date.astype("datetime64[ns]")).sort_values("date")
        obs = _cik_ticker_obs()
        obs = obs.assign(date=obs.date.astype("datetime64[ns]"))
        m = pd.merge_asof(x, obs.rename(columns={"ticker": "pit"}), on="date", by="cik", direction="nearest",
                          tolerance=pd.Timedelta(days=730))
        m["sym"] = m.pit.where(m.pit.notna(), m.ticker)
        col = {c: i for i, c in enumerate(mkt.cols)}
        m = m[m.sym.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, m.date.values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        out = np.zeros((mkt.T, mkt.N), bool)
        out[ti[keep], m.sym[keep].map(col).to_numpy()] = True
        return out
    return _memo(mkt, ("secforms", pattern, subject_only, drop_holder_names), f)


def s_registration_spike(mkt, tier, runup):
    """A share registration or equity prospectus (S-1, S-3, F-1, F-3 originals, 424B3/4/5; not 424B2 bank notes)
    known the session after filing, at a stock up `runup`+ over the 20 sessions to that day: short the next open
    (companies sell stock into spikes and the new supply caps the run)."""
    ev = sec_forms(mkt, r"S-1|S-3|F-1|F-3|424B[345]")
    c = mkt.c
    r20 = np.full_like(c, np.nan); r20[20:] = c[20:] / c[:-20] - 1
    return ev & (np.nan_to_num(r20) >= runup) & tier_mask(mkt, tier)


def s_activist_13d(mkt, tier):
    """A new Schedule 13D (an investor crossing 5% with intent to influence; amendments excluded) on this company,
    known the session after filing: buy the next open."""
    return sec_forms(mkt, r"SC 13D|SCHEDULE 13D", drop_holder_names=True) & tier_mask(mkt, tier)


def s_tender_target(mkt, tier):
    """A third-party tender offer (Schedule TO-T, amendments excluded) for this company, known the session after
    filing: buy the next open (the offer price anchors the stock; bumps and rival bids add upside)."""
    return sec_forms(mkt, r"SC TO-T") & tier_mask(mkt, tier)


def s_despac_close(mkt, tier):
    """A de-SPAC closing (Form 8-K12B or 8-K12G3: a successor company takes over the SPAC's listing), known the
    session after filing, matched by company id: short the next open."""
    return sec_forms(mkt, r"8-K12B|8-K12G3") & tier_mask(mkt, tier)


def s_insider_big_bite(mkt, tier, frac):
    """Open-market insider purchases (Form 4, no 10b5-1 plans) filed on one day worth `frac`+ of the company's
    market value (SEC shares x close): buy the session after filing."""
    def build():
        d = _sec_dir()
        ins = pd.read_csv(d / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "value_usd", "plan_10b5_1"])
        ins = ins[(ins.side == "buy") & _no_plan(ins.plan_10b5_1)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        V = np.zeros((mkt.T, mkt.N), dtype="float64")
        np.add.at(V, (ti[keep], ins.ticker[keep].map(col).to_numpy()), ins.value_usd[keep].fillna(0).to_numpy("float64"))
        nf, se = _newsevents()
        cap = se.shares_matrix(d, mkt.dates, mkt.cols) * mkt.rc
        with np.errstate(invalid="ignore", divide="ignore"):
            return V / cap
    R = _memo(mkt, "insider_buy_frac", build)
    with np.errstate(invalid="ignore"):
        return (np.nan_to_num(R) >= frac) & tier_mask(mkt, tier)


def s_insider_after_offering(mkt, tier, window):
    """Open-market insider purchases (Form 4, no 10b5-1 plans) filed within `window` sessions after a shelf
    takedown prospectus (424B5) at the same company, at least $25k that day: buy the session after the Form 4
    (insiders who buy their own stock right after the firm sold new shares signal the price was too low)."""
    off = sec_forms(mkt, r"424B5")
    recent = pd.DataFrame(off.astype("float32")).rolling(window + 1, min_periods=1).sum().to_numpy() > 0
    def build():
        d = _sec_dir()
        ins = pd.read_csv(d / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "value_usd", "plan_10b5_1"])
        ins = ins[(ins.side == "buy") & _no_plan(ins.plan_10b5_1)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        V = np.zeros((mkt.T, mkt.N), dtype="float64")
        np.add.at(V, (ti[keep], ins.ticker[keep].map(col).to_numpy()), ins.value_usd[keep].fillna(0).to_numpy("float64"))
        return V
    V = _memo(mkt, "insider_buy_usd", build)
    return (V >= 25_000) & recent & tier_mask(mkt, tier)


def s_quiet_catalyst(mkt, tier, quiet):
    """The first non-earnings 8-K in `quiet` sessions, on a day the stock closes up 10%+ on 3x its usual volume:
    buy the next open (news at a stock nobody watched; the first day rarely finishes the re-rating)."""
    ev = filings_8k(mkt, r"^(?!.*2\.02).+")
    prior = pd.DataFrame(ev.astype("float32")).rolling(quiet, min_periods=1).sum().shift(1).fillna(0).to_numpy()
    with np.errstate(invalid="ignore"):
        up = (np.nan_to_num(day_ret(mkt)) >= 0.10) & (np.nan_to_num(vol_ratio(mkt)) >= 3)
    return ev & (prior == 0) & up & tier_mask(mkt, tier)


def s_passive_13g(mkt, tier):
    """A new Schedule 13G (a passive investor crossing 5%; amendments excluded; banks and fund managers named as
    the subject dropped) on this company, known the session after filing: buy the next open."""
    return sec_forms(mkt, r"SC 13G|SCHEDULE 13G", drop_holder_names=True) & tier_mask(mkt, tier)


def s_deregistration(mkt, tier):
    """The company files to stop reporting or to delist voluntarily (Form 15-12G/15-12B, or an issuer Form 25),
    known the session after filing: short the next open (going dark strands holders without filings)."""
    return sec_forms(mkt, r"15-12G|15-12B|25") & tier_mask(mkt, tier)


def s_offering_withdrawn(mkt, tier):
    """The company withdraws a registration (Form RW: a planned share sale called off), known the session after
    filing: buy the next open (expected new supply is removed)."""
    return sec_forms(mkt, r"RW") & tier_mask(mkt, tier)


def s_stock_deal_acquirer(mkt, tier):
    """The company files an S-4 or F-4 (original, not amendments): it is issuing shares to pay for an acquisition.
    Short the next open (merger arbitrage funds short the acquirer, and stock-paid deals tend to disappoint)."""
    return sec_forms(mkt, r"S-4|F-4") & tier_mask(mkt, tier)


def real_fee_panel(mkt):
    """[T, N] IBKR real borrow fee (yearly fraction) per stock-day from the movers lab's FEE_RATE history (Dec 2021
    on, ~1,260 short candidates); NaN where unknown."""
    def f():
        import switchbook as sb
        x = pd.read_csv(sb.REAL_FEES, usecols=["symbol", "date", "fee_close"], parse_dates=["date"])
        col = {c: i for i, c in enumerate(mkt.cols)}
        x = x[x.symbol.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, x.date.values.astype("datetime64[D]"))
        ok = (ti < mkt.T)
        ok[ok] = dd[ti[ok]] == x.date.values.astype("datetime64[D]")[ok]
        F = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        F[ti[ok], x.symbol[ok].map(col).to_numpy()] = x.fee_close[ok].to_numpy("float32")
        return F
    return _memo(mkt, "real_fee_panel", f)


def s_borrow_squeeze(mkt, tier, jump):
    """The stock's real IBKR borrow fee, as of the day before, has risen `jump`x or more over 5 sessions to at least
    50% a year: shorts are crowding in and lenders are running out. Buy the next open (squeeze fuel)."""
    F = real_fee_panel(mkt).astype("float64")
    prev = np.vstack([np.full((1, mkt.N), np.nan), F[:-1]])
    p5 = np.vstack([np.full((6, mkt.N), np.nan), F[:-6]])
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (prev >= 0.5) & (prev >= jump * np.maximum(p5, 0.01))
    return np.nan_to_num(m).astype(bool) & tier_mask(mkt, tier)


def s_fee_collapse(mkt, tier, drop):
    """The stock's real IBKR borrow fee, as of the day before, has fallen to `drop` or less of its level 10 sessions
    earlier, from at least 50% a year: the short squeeze on supply is over (lenders are back or shorts have covered).
    Buy the next open (the selling pressure that kept borrow dear has passed)."""
    F = real_fee_panel(mkt).astype("float64")
    prev = np.vstack([np.full((1, mkt.N), np.nan), F[:-1]])
    p10 = np.vstack([np.full((11, mkt.N), np.nan), F[:-11]])
    with np.errstate(invalid="ignore", divide="ignore"):
        m = (p10 >= 0.5) & (prev <= drop * p10)
    return np.nan_to_num(m).astype(bool) & tier_mask(mkt, tier)


def s_russell_deletion(mkt, tier, cut):
    """Russell reconstitution deletions (proxy): a stock that ranked in the top 3,000 by market value (SEC shares x raw
    close) on last year's rank day (last session of April) but ranks below `cut` on this year's, bought at the close
    of the last Friday of June (reconstitution day, when index funds have finished selling): forced selling reverses."""
    import sec_shares
    sh = sec_shares.load(mkt)
    cap = sh * mkt.rc
    dates = mkt.dates
    sig = np.zeros((mkt.T, mkt.N), bool)
    rank_prev = None
    for y in sorted(set(dates.year)):
        apr = np.flatnonzero((dates.year == y) & (dates.month == 4))
        june = np.flatnonzero((dates.year == y) & (dates.month == 6) & (dates.dayofweek == 4))
        if len(apr) == 0:
            rank_prev = None
            continue
        c = np.where(np.isfinite(cap[apr[-1]]) & (cap[apr[-1]] > 0), cap[apr[-1]], -np.inf)
        order = np.argsort(-c)
        rank = np.empty(mkt.N); rank[order] = np.arange(1, mkt.N + 1)
        rank[~np.isfinite(c)] = np.inf
        if rank_prev is not None and len(june):
            t = june[-1]
            m = (rank_prev <= 3000) & (rank > cut) & np.isfinite(rank) & tier_mask(mkt, tier)[t]
            sig[t] = m
        rank_prev = rank
    return sig


def s_rights_plan(mkt, tier):
    """An 8-K with items 1.01 (material agreement) and 3.03 (material change to holders' rights) and no 5.03 (charter
    or bylaw change, the usual reverse-split filing): in practice a shareholder rights plan ("poison pill"). Buy the
    session after it is known (a pill is adopted when a bidder or activist is circling)."""
    return filings_8k(mkt, r"^(?!.*5\.03)(?=.*1\.01).*3\.03") & tier_mask(mkt, tier)


def s_agreement_termination(mkt, tier):
    """An 8-K reporting the termination of a material agreement (item 1.02) with no new agreement in the same filing
    (no 1.01): short the session after it is known (lost customers, licences or financing are bad news that drifts)."""
    return filings_8k(mkt, r"^(?!.*1\.01).*1\.02") & tier_mask(mkt, tier)


def s_pre_holiday(mkt, tier, k):
    """Buy the k least-traded stocks in the tier at the open of the last session before a US market holiday (the next
    session is more than one business day away). The signal sits on the session before, known at its close, so the
    entry is the pre-holiday session's open (Ariel 1990: pre-holiday returns are several times normal, most in small
    stocks)."""
    d = mkt.dates.values.astype("datetime64[D]")
    nxt = np.r_[d[1:], d[-1] + 7]
    pre = np.busday_count(d, nxt) > 1                 # t is the last session before a holiday
    sig_rows = np.flatnonzero(pre) - 1                # signal the session before, enter the pre-holiday open
    sig_rows = sig_rows[sig_rows >= 0]
    dv = mkt.dollar_vol.to_numpy("float64")
    return _top_k(-dv, sig_rows, tier_mask(mkt, tier) & np.isfinite(dv), k)


def s_ipo_followon(mkt, tier):
    """A new share registration (S-1 or F-1 original) at a company that started trading within the previous 120
    sessions: an early follow-on or resale shelf after the IPO. Short the session after it is known (new supply
    arrives before the float has settled)."""
    ev = sec_forms(mkt, r"S-1|F-1")
    c = mkt.c
    fin = np.isfinite(c)
    first = np.where(fin.any(0), fin.argmax(0), mkt.T)
    t = np.arange(mkt.T)[:, None]
    young = (t - first[None, :] >= 5) & (t - first[None, :] <= 120)
    return ev & young & tier_mask(mkt, tier)


def s_shelf_takedown_absorbed(mkt, tier, min_ret):
    """A shelf takedown prospectus (424B5) at a company that has traded for 120+ sessions, on a filing day the stock
    still closed at or above `min_ret` (the new supply was absorbed): buy the next open (demand that soaks up an
    offering without a price hit tends to keep going)."""
    ev = sec_forms(mkt, r"424B5")
    c = mkt.c
    traded = np.zeros_like(ev)
    traded[121:] = np.isfinite(c[:-121])
    with np.errstate(invalid="ignore", divide="ignore"):
        r1 = np.full_like(c, np.nan)
        r1[1:] = c[1:] / c[:-1] - 1
    fd = np.full_like(c, np.nan)
    fd[1:] = r1[:-1]
    return ev & traded & (fd >= min_ret) & tier_mask(mkt, tier)


def s_ipo_first_results(mkt, tier):
    """The first results 8-K (item 2.02) within 150 sessions of the company's IPO prospectus (first Form 424B4 in
    the crawler project's SEC form history), on a day the stock closes up: buy the next open (newly listed firms'
    first report re-rates them, and analysts start coverage around it)."""
    ipo = sec_forms(mkt, r"424B4")
    seen = np.cumsum(ipo, axis=0) > 0
    first_ipo = np.argmax(ipo, axis=0); has = ipo.any(axis=0)
    t = np.arange(mkt.T)[:, None]
    window = has[None, :] & seen & (t - first_ipo[None, :] <= 150)
    ev = filings_8k(mkt, r"2\.02") & window
    first = ev & (np.cumsum(ev, axis=0) == 1)
    return first & (np.nan_to_num(day_ret(mkt)) > 0) & tier_mask(mkt, tier)


def s_high52_proximity(mkt, tier, k):
    """Each week's first session: buy the k stocks whose close is nearest their 252-session high (close / high,
    highest first), among stocks with a full year of history (George and Hwang's 52-week-high momentum)."""
    c = mkt.df["close"]
    hi = c.rolling(252, min_periods=240).max().to_numpy("float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        score = mkt.c / hi
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    return _top_k(score, first, tier_mask(mkt, tier) & np.isfinite(score), k)


def _week_firsts(mkt):
    wk = mkt.dates.to_period("W").to_numpy()
    return np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])


def s_overnight_momentum(mkt, tier, k):
    """Each week's first session: buy the k stocks with the largest summed overnight returns (prior close to open,
    log) over the last 20 sessions, with 18+ valid nights (Lou, Polk and Skouras 2019: overnight returns persist,
    driven by clienteles who buy at the open)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        on = np.log(mkt.o / prev_close(mkt))
    df = pd.DataFrame(on)
    score = df.rolling(20, min_periods=18).sum().to_numpy("float64")
    ok = tier_mask(mkt, tier) & np.isfinite(score) & (np.abs(np.nan_to_num(score)) < 1.0)
    return _top_k(score, _week_firsts(mkt), ok, k)


def s_smooth_momentum(mkt, tier, k):
    """Each month's first session: among the 100 stocks with the best 12-1 month return (252 to 21 sessions back),
    buy the k whose gain came in the most small steps (highest share of up days over that span) (Da, Gurun and
    Warachka 2014, 'frog in the pan': gradual news is under-reacted to)."""
    c = mkt.df["close"]
    r = c.pct_change()
    mom = (c.shift(21) / c.shift(252) - 1).to_numpy("float64")
    up = (r > 0).astype("float32").where(r.notna())
    pos = up.shift(21).rolling(231, min_periods=200).mean().to_numpy("float64")
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    base = tier_mask(mkt, tier) & np.isfinite(mom) & np.isfinite(pos) & (np.nan_to_num(mom) > 0)
    top = _top_k(mom, first, base, 100)
    return _top_k(pos, first, top, k)


def s_residual_momentum(mkt, tier, k):
    """Each month's first session: buy the k stocks with the best 12-1 month RESIDUAL return (daily return minus
    beta x SPY, beta from the prior 252 sessions), scaled by its residual volatility (Blitz, Huij and Martens 2011:
    momentum in the stock-specific part of returns, with far smaller crashes than plain momentum)."""
    def f():
        c = mkt.df["close"]
        r = c.pct_change(fill_method=None)
        m = r["SPY"] if "SPY" in r else r.median(axis=1)
        mv = m.rolling(252, min_periods=200).var()
        beta = r.rolling(252, min_periods=200).cov(m).div(mv, axis=0).shift(1)
        e = r - beta.mul(m, axis=0)
        es = e.shift(21)
        score = es.rolling(231, min_periods=200).sum() / (es.rolling(231, min_periods=200).std() * np.sqrt(231))
        return score.to_numpy("float32")
    score = _memo(mkt, "residual_mom", f).astype("float64")
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    base = tier_mask(mkt, tier) & np.isfinite(score)
    return _top_k(score, first, base, k)


def s_long_term_reversal(mkt, tier, k):
    """Each month's first session: buy the k stocks with the worst return from 60 to 12 months back (1,260 to 252
    sessions), among stocks with five years of history that are not still falling (last 12 months positive)
    (De Bondt and Thaler 1985: long-horizon losers overshoot and recover)."""
    c = mkt.df["close"]
    lt = (c.shift(252) / c.shift(1260) - 1).to_numpy("float64")
    r12 = (c / c.shift(252) - 1).to_numpy("float64")
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    ok = tier_mask(mkt, tier) & np.isfinite(lt) & (np.nan_to_num(r12) > 0)
    return _top_k(-lt, first, ok, k)


def s_price_cross(mkt, tier, level):
    """The first raw close at or above `level` dollars after 120 sessions all below it, on 2x+ normal volume, with no
    split in those 120 sessions (raw/adjusted ratio steady): buy the next open (crossing $5/$10 makes a stock
    eligible for margin, many funds and screens, so new buyers arrive)."""
    rcl = pd.DataFrame(mkt.rc)
    below = (rcl < level).astype("float32").where(rcl.notna())
    prior_below = below.shift(1).rolling(120, min_periods=115).min().to_numpy("float64") == 1
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = pd.DataFrame(mkt.rc / mkt.c)
    steady = (ratio.rolling(121, min_periods=115).max() / ratio.rolling(121, min_periods=115).min()).to_numpy("float64") < 1.05
    with np.errstate(invalid="ignore"):
        cross = (np.nan_to_num(mkt.rc) >= level) & prior_below & steady & (np.nan_to_num(vol_ratio(mkt)) >= 2)
    return cross & tier_mask(mkt, tier)


def _div_steps(mkt):
    """Boolean [T, N]: an ex-dividend step, the raw/adjusted close ratio falls 0.1-4% from one session to the next
    (splits move it far more; price rounding far less)."""
    def build():
        with np.errstate(invalid="ignore", divide="ignore"):
            r = mkt.rc / mkt.c
            step = np.full_like(r, np.nan)
            step[1:] = r[1:] / r[:-1]
        return (step <= 0.999) & (step >= 0.96)
    return _memo(mkt, "div_steps", build)


def s_dividend_initiation(mkt, tier):
    """A company's first ex-dividend step after 500+ sessions of history with none: buy the next
    open (Michaely, Thaler and Womack 1995: prices drift up for a year after dividend initiations)."""
    d = _div_steps(mkt)
    hist = np.isfinite(mkt.c).cumsum(axis=0) >= 500
    prior = pd.DataFrame(d.astype("float32")).shift(1).rolling(500, min_periods=480).sum().to_numpy("float64")
    return d & hist & (prior == 0) & tier_mask(mkt, tier)


def _bitcoin_ret(mkt):
    """Daily return of a listed bitcoin fund: IBIT from its launch (Jan 2024), BITO before that (Oct 2021 on)."""
    def f():
        c = mkt.df["close"]
        out = np.full(mkt.T, np.nan)
        for sym in ("BITO", "IBIT"):
            if sym in c.columns:
                r = (c[sym] / c[sym].shift(1) - 1).to_numpy("float64")
                ok = np.isfinite(r)
                out[ok] = r[ok]
        return out
    return _memo(mkt, "btc_ret", f)


def s_crypto_laggard(mkt, tier, jump):
    """Bitcoin fund up `jump`+ today; a stock with a 60-session beta of 1+ and correlation 0.5+ to it (measured to
    yesterday) rose less than half of beta x the fund's move: buy the next open (slow diffusion to linked stocks)."""
    b = _bitcoin_ret(mkt)
    r = day_ret(mkt)
    R = pd.DataFrame(r)
    B = pd.Series(b)
    cov = R.rolling(60, min_periods=45).cov(B).shift(1).to_numpy("float64")
    var = B.rolling(60, min_periods=45).var().shift(1).to_numpy("float64")
    corr = R.rolling(60, min_periods=45).corr(B).shift(1).to_numpy("float64")
    beta = cov / var[:, None]
    trig = np.nan_to_num(b) >= jump
    lag = np.nan_to_num(r, nan=9.0) < 0.5 * np.nan_to_num(beta) * np.nan_to_num(b)[:, None]
    return trig[:, None] & (np.nan_to_num(beta) >= 1) & (np.nan_to_num(corr) >= 0.5) & lag & tier_mask(mkt, tier)


def s_dividend_stop(mkt, tier, kind):
    """A regular dividend payer (3+ ex-dividend steps in the year before) either skips: no step for 110 sessions
    (kind "omit"), or cuts: today's ex-dividend amount is under half the previous one (kind "cut"). Short the next
    open (Michaely, Thaler and Womack 1995: prices keep drifting down after omissions and cuts)."""
    d = _div_steps(mkt)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = mkt.rc / mkt.c
        step = np.full_like(r, np.nan); step[1:] = r[1:] / r[:-1]
        prev_raw = np.vstack([np.full((1, mkt.N), np.nan), mkt.rc[:-1]])
        amt = np.where(d, (1 - step) * prev_raw, np.nan)
    T, N = d.shape
    out = np.zeros((T, N), bool)
    last_t = np.full(N, -1); last_amt = np.full(N, np.nan)
    hist = [[] for _ in range(N)]
    for t in range(T):
        if kind == "omit":
            due = (last_t >= 0) & (t - last_t == 110)
            for n in np.flatnonzero(due):
                if sum(1 for x in hist[n] if t - x <= 370) >= 3:
                    out[t, n] = True
        hit = np.flatnonzero(d[t])
        for n in hit:
            if kind == "cut" and last_t[n] >= 0 and t - last_t[n] <= 130 and np.isfinite(last_amt[n]) \
                    and sum(1 for x in hist[n] if t - x <= 370) >= 3 and amt[t, n] < 0.5 * last_amt[n]:
                out[t, n] = True
            last_t[n] = t; last_amt[n] = amt[t, n]; hist[n].append(t)
    return out & tier_mask(mkt, tier)


def s_dividend_month(mkt, tier, lead):
    """A regular quarterly payer (4+ ex-dividend steps in the last 300 sessions, last gap 55-70 sessions): `lead`
    sessions before the next ex-date is expected (last ex-date + the last gap), buy the next open (Hartzmark and
    Solomon 2013: stocks earn a premium in months they are expected to pay, as income buyers crowd in)."""
    d = _div_steps(mkt)
    T, N = d.shape
    out = np.zeros((T, N), bool)
    hist = [[] for _ in range(N)]
    target = np.full(N, -1)
    for t in range(T):
        go = np.flatnonzero(target == t)
        out[t, go] = True
        for n in np.flatnonzero(d[t]):
            hist[n].append(t)
            h = [x for x in hist[n] if t - x <= 300]
            hist[n] = h
            target[n] = -1
            if len(h) >= 4:
                gap = h[-1] - h[-2]
                if 55 <= gap <= 70:
                    target[n] = t + gap - lead
    return out & tier_mask(mkt, tier)


def s_pr_pump_fade(mkt, tier, jump):
    """A small stock closes `jump`+ up on a day its only 8-K news is a press-release item (7.01 Reg FD or 8.01 other
    events; no results, deal, financing or officer items that day): short the next open (promotional releases
    spike thin stocks and fade)."""
    pr = filings_8k(mkt, r"7\.01|8\.01")
    hard = filings_8k(mkt, r"1\.01|2\.0[1-4]|3\.0[1-3]|5\.0[1-3]")
    return pr & ~hard & (np.nan_to_num(day_ret(mkt)) >= jump) & tier_mask(mkt, tier)


def _month_firsts(mkt):
    mo = mkt.dates.to_period("M").to_numpy()
    return np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])


def s_amihud_illiquid(mkt, tier, k):
    """Each month's first session: buy the k stocks in the tier with the highest Amihud illiquidity (average of
    |daily return| / dollar volume over the last 63 sessions, known at the prior close) (Amihud 2002: investors
    demand a premium for holding illiquid stocks)."""
    def f():
        dv = mkt.df["close"] * mkt.df["volume"]
        il = (pd.DataFrame(np.abs(day_ret(mkt))) / dv.where(dv > 0).to_numpy()).rolling(63, min_periods=50).mean()
        return il.shift(1).to_numpy("float32")
    score = _memo(mkt, "amihud", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_price_delay(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest price delay over the last 252 sessions (share
    of their link to the S&P 500 that shows up 1-4 days late: sum of |corr with lagged SPY| over |corr same day| +
    that sum) (Hou and Moskowitz 2005: slow-to-react stocks earn a premium)."""
    def f():
        r = pd.DataFrame(day_ret(mkt))
        spy = pd.Series(mkt.df["close"]["SPY"].pct_change().to_numpy())
        firsts = _month_firsts(mkt)
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        for t in firsts:
            if t < 260:
                continue
            w = r.iloc[t - 252:t]
            m = spy.iloc[t - 252:t].to_numpy()
            ok = w.notna().sum().to_numpy() >= 200
            if not ok.any():
                continue
            W = w.loc[:, ok].to_numpy("float64")
            def corr(x):
                mm = np.where(np.isfinite(x)[:, None] & np.isfinite(W), x[:, None], np.nan)
                ww = np.where(np.isfinite(mm), W, np.nan)
                xm = mm - np.nanmean(mm, 0); wm = ww - np.nanmean(ww, 0)
                with np.errstate(invalid="ignore", divide="ignore"):
                    return np.nansum(xm * wm, 0) / np.sqrt(np.nansum(xm ** 2, 0) * np.nansum(wm ** 2, 0))
            c0 = np.abs(corr(m))
            lag = sum(np.abs(corr(np.r_[np.full(j, np.nan), m[:-j]])) for j in range(1, 5))
            with np.errstate(invalid="ignore", divide="ignore"):
                out[t, ok] = lag / (c0 + lag)
        return out
    score = _memo(mkt, "price_delay", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_post_exdiv_rebound(mkt, tier, yld):
    """Today is an ex-dividend date with a dividend of `yld`+ of the prior raw close (from the raw/adjusted ratio step)
    and the stock closed down on an adjusted basis: buy the next open (dividend-capture holders sell right after the
    ex-date; that selling pressure fades within days)."""
    d = _div_steps(mkt)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = mkt.rc / mkt.c
        step = np.full_like(r, np.nan); step[1:] = r[1:] / r[:-1]
    big = d & (np.nan_to_num(1 - step) >= yld)
    return big & (np.nan_to_num(day_ret(mkt)) < 0) & tier_mask(mkt, tier)


def s_short_into_rally(mkt, tier, run):
    """Up `run`+ over 5 sessions and the off-exchange short-sale share of volume over those 5 days is 15+ points above
    its own 60-day norm: short the next open (Diether, Lee and Werner 2009: short sellers lean against rallies and
    their extra selling predicts the reversal)."""
    r5, r60 = short_ratio_panel(mkt)
    ab = np.nan_to_num((r5 - r60).astype("float64"))
    c = mkt.c
    up = np.full_like(c, np.nan); up[5:] = c[5:] / c[:-5] - 1
    return (np.nan_to_num(up) >= run) & (ab >= 0.15) & tier_mask(mkt, tier)


def _tug_counts(mkt):
    """[T, N] counts over the last 21 sessions (to the prior close) of days with a positive overnight return and a
    negative open-to-close return ("pos"), and the reverse ("neg") (Akbas, Boehmer, Jiang and Koch 2022)."""
    def f():
        pc = np.vstack([np.full((1, mkt.N), np.nan), mkt.c[:-1]])
        with np.errstate(invalid="ignore", divide="ignore"):
            on = mkt.o / pc - 1
            dy = mkt.c / mkt.o - 1
        pos = pd.DataFrame(((on > 0.0005) & (dy < -0.0005)).astype("float32"))
        neg = pd.DataFrame(((on < -0.0005) & (dy > 0.0005)).astype("float32"))
        ok = pd.DataFrame(np.isfinite(on) & np.isfinite(dy)).astype("float32").rolling(21).sum()
        return (pos.rolling(21).sum().where(ok >= 19).shift(1).to_numpy("float32"),
                neg.rolling(21).sum().where(ok >= 19).shift(1).to_numpy("float32"))
    return _memo(mkt, "tug", f)


def s_daytime_reversal(mkt, tier, k):
    """Each month's first session: buy the k stocks with the most days in the past month of a positive overnight
    return reversed during the day (Akbas et al. 2022: frequent positive daytime reversals mark stocks whose
    day traders push against informed overnight buyers, and these earn higher returns the next month)."""
    pos, neg = _tug_counts(mkt)
    score = pos.astype("float64") - neg.astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_daytime_reversal_neg(mkt, tier, k):
    """Each month's first session: short the k stocks with the most days of a negative overnight return reversed
    upward during the day (the other side of Akbas et al. 2022: these earn lower returns the next month)."""
    pos, neg = _tug_counts(mkt)
    score = neg.astype("float64") - pos.astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_gross_profitability(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest gross profit / total assets (latest annual gross
    profit and latest balance sheet, both known before that session) (Novy-Marx 2013: profitable firms earn more)."""
    def f():
        import refdata
        gp = refdata.fact(mkt, "GrossProfit", period="a")
        at = refdata.fact(mkt, "Assets")
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(at > 0, gp / at, np.nan).astype("float32")
    score = _memo(mkt, "gp_assets", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_cash_runway(mkt, tier, q):
    """A new quarterly report (first session after a 10-Q/10-K net income filing) shows a loss and cash covering fewer
    than `q` quarters of that loss: short the next open (firms about to run out of cash raise equity at a discount)."""
    def f():
        import refdata
        ni = refdata.fact(mkt, "NetIncomeLoss", period="q")
        cash = refdata.fact(mkt, "CashAndCashEquivalentsAtCarryingValue")
        new = np.zeros_like(ni, dtype=bool)
        new[1:] = np.isfinite(ni[1:]) & (ni[1:] != ni[:-1])
        with np.errstate(invalid="ignore", divide="ignore"):
            run = np.where(ni < 0, cash / -ni, np.inf)
        return new, run.astype("float32")
    new, run = _memo(mkt, "cash_runway", f)
    return new & (np.nan_to_num(run, nan=np.inf) < q) & tier_mask(mkt, tier)


def s_sp500_deletion(mkt, tier):
    """The first session a stock is no longer in the S&P 500 while it still trades (deleted, not taken over): buy
    the next open (Chen, Noronha and Singal 2004: deletion selling overshoots and the price recovers)."""
    import refdata
    sp = refdata.sp500(mkt)
    gone = np.zeros_like(sp)
    gone[1:] = sp[:-1] & ~sp[1:]
    return gone & np.isfinite(mkt.c) & tier_mask(mkt, tier)


def s_accruals(mkt, tier, k):
    """Each month's first session: buy the k stocks with the lowest accruals, (annual net income - annual operating
    cash flow) / total assets, all from filings public before that session (Sloan 1996: earnings made of accruals
    rather than cash don't last, and the market over-prices them; low-accrual firms earn more)."""
    def f():
        import refdata
        ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
        ocf = refdata.fact(mkt, "NetCashProvidedByUsedInOperatingActivities", period="a")
        at = refdata.fact(mkt, "Assets")
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where(at > 0, (ni - ocf) / at, np.nan).astype("float32")
    acc = _memo(mkt, "accruals", f).astype("float64")
    score = np.where(np.abs(acc) < 1, -acc, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_industry_momentum(mkt, tier, k):
    """Each month's first session: rank SIC two-digit industries (5+ stocks in the tier) by the average 126-session
    return of their stocks to the prior close; buy k stocks from the best industries, best own return first inside an
    industry (Moskowitz and Grinblatt 1999: industry momentum explains much of stock momentum)."""
    import refdata
    sec = refdata.sector(mkt, 2)
    c = mkt.c
    r = np.full_like(c, np.nan, dtype="float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        r[127:] = c[126:-1] / c[:-127] - 1
    mask = tier_mask(mkt, tier)
    score = np.full(c.shape, np.nan)
    for t in _month_firsts(mkt):
        ok = mask[t] & np.isfinite(r[t]) & (sec > 0) & (np.abs(r[t]) < 5)
        if ok.sum() < 50:
            continue
        df = pd.DataFrame({"s": sec[ok], "r": r[t][ok]})
        g = df.groupby("s")["r"].agg(["mean", "size"])
        g = g[g["size"] >= 5]["mean"]
        ind = pd.Series(sec).map(g).to_numpy("float64")
        score[t] = np.where(ok, ind + 1e-4 * np.tanh(r[t]), np.nan)
    return _top_k(score, _month_firsts(mkt), mask & np.isfinite(score), k)


def _sue(mkt):
    """[T, N]: standardised unexpected earnings on the first session a new quarterly diluted EPS is usable, else NaN.
    SUE = (EPS - EPS of the same quarter a year earlier) / std of the last 8 such changes (4+ needed); first-filed
    values only (Foster, Olsen and Shevlin 1984)."""
    def f():
        import refdata
        df = refdata.facts_table("EarningsPerShareDiluted")
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        for tk, g in df.groupby("ticker"):
            g = g.reset_index(drop=True)
            ends, vals = g["end"].to_numpy(), g["val"].to_numpy("float64")
            diffs = []
            for i in range(len(g)):
                lag = ends[i] - np.timedelta64(365, "D")
                j = np.flatnonzero(np.abs((ends[:i] - lag) / np.timedelta64(1, "D")) <= 20)
                if len(j) == 0:
                    continue
                d = vals[i] - vals[j[-1]]
                prev = diffs[-8:]
                if len(prev) >= 4:
                    sd = np.std(prev, ddof=1)
                    if sd > 0:
                        t = refdata._known_from(mkt, pd.Series([g["filed"].iloc[i]]))[0]
                        if t < mkt.T:
                            out[t, col[tk]] = d / sd
                diffs.append(d)
        return out
    return _memo(mkt, "sue", f)


def s_sue(mkt, tier, z):
    """A new quarterly report with SUE of `z` or more: buy the next open (post-earnings announcement drift, Bernard
    and Thomas 1989; measured from reported EPS, not price gaps)."""
    s = _sue(mkt).astype("float64")
    return (np.nan_to_num(s, nan=-np.inf) >= z) & tier_mask(mkt, tier)


def _mcap(mkt):
    """[T, N] market value: latest cover-page shares outstanding x raw close (NaN when either is missing)."""
    def f():
        import refdata
        sh = refdata.fact(mkt, "EntityCommonStockSharesOutstanding")
        rc = getattr(mkt, "rc", mkt.c)
        return np.where(sh > 0, sh * rc, np.nan).astype("float64")
    return _memo(mkt, "mcap_sec", f)


def _year_ago(x, lag=252):
    out = np.full_like(x, np.nan)
    out[lag:] = x[:-lag]
    return out


def s_asset_growth(mkt, tier, k):
    """Each month's first session: buy the k stocks with the lowest growth in total assets over the past year (latest
    balance sheet vs the one known 252 sessions earlier) (Cooper, Gulen and Schill 2008: fast asset growers, often
    after acquisitions or share sales, under-perform; slow growers out-perform)."""
    def f():
        import refdata
        at = refdata.fact(mkt, "Assets")
        prev = _year_ago(at)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where((prev > 0) & (at > 0), at / prev - 1, np.nan).astype("float32")
    g = _memo(mkt, "asset_growth", f).astype("float64")
    score = np.where((g > -0.9) & (g < 10), -g, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def _fscore(mkt):
    """[T, N] Piotroski F-score (0-9) from the latest annual figures vs those known a year earlier, NaN if inputs are
    missing: ROA>0, CFO>0, ROA up, CFO>NI, leverage down, current ratio up, no new shares, gross margin up,
    asset turnover up."""
    def f():
        import refdata
        ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
        cfo = refdata.fact(mkt, "NetCashProvidedByUsedInOperatingActivities", period="a")
        at = refdata.fact(mkt, "Assets")
        ltd = np.nan_to_num(refdata.fact(mkt, "long_debt"), nan=0.0)
        ca = refdata.fact(mkt, "AssetsCurrent")
        cl = refdata.fact(mkt, "LiabilitiesCurrent")
        sh = refdata.fact(mkt, "WeightedAverageNumberOfDilutedSharesOutstanding", period="a")
        gp = refdata.fact(mkt, "GrossProfit", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            roa = ni / at
            lev = ltd / at
            cr = ca / cl
            gm = gp / rev
            turn = rev / at
            Y = _year_ago
            pts = [roa > 0, cfo > 0, roa > Y(roa), cfo > ni, lev <= Y(lev), cr > Y(cr), sh <= Y(sh) * 1.01,
                   gm > Y(gm), turn > Y(turn)]
            ok = np.isfinite(roa) & np.isfinite(Y(roa)) & np.isfinite(cfo) & np.isfinite(Y(turn))
        return np.where(ok, np.sum(pts, axis=0), np.nan).astype("float32")
    return _memo(mkt, "fscore", f)


def s_piotroski(mkt, tier, k):
    """Each month's first session: among the cheapest fifth of the tier by book-to-market (latest equity / market
    value), buy the k with the highest F-score, F-score 7+ only (Piotroski 2000: within value stocks, strong
    accounts separate the winners from the losers)."""
    import refdata
    fs = _fscore(mkt).astype("float64")
    eq = refdata.fact(mkt, "StockholdersEquity")
    mc = _mcap(mkt)
    with np.errstate(invalid="ignore", divide="ignore"):
        bm = np.where((eq > 0) & (mc > 0), eq / mc, np.nan)
    mask = tier_mask(mkt, tier)
    score = np.full(fs.shape, np.nan)
    for t in _month_firsts(mkt):
        ok = mask[t] & np.isfinite(bm[t]) & np.isfinite(fs[t]) & (bm[t] < 20)
        if ok.sum() < 50:
            continue
        cut = np.nanquantile(bm[t][ok], 0.8)
        good = ok & (bm[t] >= cut) & (fs[t] >= 7)
        score[t] = np.where(good, fs[t] + 1e-3 * np.tanh(bm[t]), np.nan)
    return _top_k(score, _month_firsts(mkt), mask & np.isfinite(score), k)


def s_rd_intensity(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest annual R&D spending / market value (R&D is
    expensed, so heavy spenders look unprofitable and are under-priced; Chan, Lakonishok and Sougiannis 2001)."""
    def f():
        import refdata
        rd = refdata.fact(mkt, "ResearchAndDevelopmentExpense", period="a")
        mc = _mcap(mkt)
        with np.errstate(invalid="ignore", divide="ignore"):
            return np.where((rd > 0) & (mc > 0), rd / mc, np.nan).astype("float32")
    r = _memo(mkt, "rd_mcap", f).astype("float64")
    score = np.where(r < 5, r, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_net_net(mkt, tier, k):
    """Each month's first session: buy up to k stocks whose current assets minus ALL liabilities exceed their market
    value (Graham's net-net), most discounted first, with a filing under ~15 months old (Oppenheimer 1986: net-nets
    out-earned the market by a wide margin)."""
    import refdata
    ca = refdata.fact(mkt, "AssetsCurrent")
    li = refdata.fact(mkt, "Liabilities")
    mc = _mcap(mkt)
    with np.errstate(invalid="ignore", divide="ignore"):
        ratio = np.where(mc > 0, (ca - li) / mc, np.nan)
    score = np.where((ratio > 1) & (ratio < 20), ratio, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_earnings_yield(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest earnings yield (latest annual net income /
    market value, profitable firms only, yield under 50% to drop broken data) (Basu 1977: low price-to-earnings
    stocks earn more)."""
    import refdata
    ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
    mc = _mcap(mkt)
    with np.errstate(invalid="ignore", divide="ignore"):
        ey = np.where((mc > 0) & (ni > 0), ni / mc, np.nan)
    score = np.where(ey < 0.5, ey, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def _revenue_surprise(mkt):
    """[T, N]: standardised revenue surprise on the first session a new quarterly revenue figure is usable, else NaN.
    (Revenue - same quarter a year earlier) / std of the last 8 such changes (4+ needed); first-filed values only;
    the preferred revenue tag per company and quarter (Jegadeesh and Livnat 2006)."""
    def f():
        import refdata
        frames = []
        for pri, c in enumerate(refdata.ALIASES["revenue"]):
            try:
                d = refdata.facts_table(c)
            except FileNotFoundError:
                continue
            d["pri"] = pri
            frames.append(d)
        df = pd.concat(frames)
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "pri", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        for tk, g in df.groupby("ticker"):
            g = g.sort_values("end").reset_index(drop=True)
            ends, vals = g["end"].to_numpy(), g["val"].to_numpy("float64")
            diffs = []
            for i in range(len(g)):
                lag = ends[i] - np.timedelta64(365, "D")
                j = np.flatnonzero(np.abs((ends[:i] - lag) / np.timedelta64(1, "D")) <= 20)
                if len(j) == 0:
                    continue
                d = vals[i] - vals[j[-1]]
                prev = diffs[-8:]
                if len(prev) >= 4:
                    sd = np.std(prev, ddof=1)
                    if sd > 0:
                        t = refdata._known_from(mkt, pd.Series([g["filed"].iloc[i]]))[0]
                        if t < mkt.T:
                            out[t, col[tk]] = d / sd
                diffs.append(d)
        return out
    return _memo(mkt, "rev_surprise", f)


def s_revenue_surprise(mkt, tier, z):
    """A new quarterly report whose revenue beats the same quarter a year earlier by `z`+ standard deviations of past
    changes: buy the next open (revenue surprises drift like earnings surprises and are harder to manage)."""
    s = _revenue_surprise(mkt).astype("float64")
    return (np.nan_to_num(s, nan=-np.inf) >= z) & tier_mask(mkt, tier)


def s_shareholder_yield(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest (annual dividends paid + annual buybacks) /
    market value (Boudoukh, Michaely, Richardson and Roberts 2007: total payout yield predicts returns better than
    dividend yield alone)."""
    def f():
        import refdata
        dv = np.nan_to_num(refdata.fact(mkt, "PaymentsOfDividends", period="a"), nan=0.0)
        bb = np.nan_to_num(refdata.fact(mkt, "PaymentsForRepurchaseOfCommonStock", period="a"), nan=0.0)
        mc = _mcap(mkt)
        with np.errstate(invalid="ignore", divide="ignore"):
            y = np.where((mc > 0) & (dv + bb > 0), (dv + bb) / mc, np.nan)
        return np.where(y < 0.5, y, np.nan).astype("float32")
    score = _memo(mkt, "payout_yield", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_industry_leadlag(mkt, tier, k):
    """Every 5th session: in each SIC two-digit industry with 5+ large ($20m+/day) stocks and 5+ stocks in the tier,
    take the large stocks' average 5-session return; in the 3 industries where it is highest (and positive), buy the
    k tier stocks that rose least over the same 5 sessions (Hou 2007: big firms lead small firms in the same
    industry because news reaches the small ones slowly)."""
    import refdata
    sec = refdata.sector(mkt, 2)
    c = mkt.c
    r5 = np.full_like(c, np.nan, dtype="float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        r5[6:] = c[5:-1] / c[:-6] - 1          # to the prior close
    big = mkt.main
    mask = tier_mask(mkt, tier)
    rows = np.arange(260, mkt.T, 5)
    score = np.full(c.shape, np.nan)
    for t in rows:
        okb = big[t] & np.isfinite(r5[t]) & (sec > 0) & (np.abs(r5[t]) < 1)
        okf = mask[t] & np.isfinite(r5[t]) & (sec > 0) & (np.abs(r5[t]) < 1)
        db = pd.DataFrame({"s": sec[okb], "r": r5[t][okb]}).groupby("s")["r"].agg(["mean", "size"])
        nf = pd.Series(sec[okf]).value_counts()
        db = db[(db["size"] >= 5) & (db["mean"] > 0)]
        db = db[db.index.isin(nf[nf >= 5].index)]
        if db.empty:
            continue
        top = db["mean"].nlargest(3).index
        pick = okf & np.isin(sec, top)
        score[t] = np.where(pick, -r5[t], np.nan)
    return _top_k(score, rows, mask & np.isfinite(score), k)


def s_peer_surprise(mkt, tier, digits):
    """The session after a $20m+/day company's quarterly EPS beats a year earlier by 3+ standard deviations (SUE),
    buy the tier stocks in the same SIC industry (`digits` digits) that have not reported in the last 45 sessions,
    up to 10 by dollar volume (Foster 1981; Thomas and Zhang 2008: one firm's good results raise the outlook for
    its peers, and peers' prices catch up slowly)."""
    def f():
        import refdata
        eps = refdata.fact(mkt, "EarningsPerShareDiluted", period="q")
        new = np.zeros(eps.shape, dtype=bool)
        new[1:] = np.isfinite(eps[1:]) & (eps[1:] != eps[:-1])
        idx = np.where(new, np.arange(mkt.T)[:, None], -10 ** 6).astype("int64")
        last = np.maximum.accumulate(idx, axis=0)
        return np.arange(mkt.T)[:, None] - last >= 45
    quiet = _memo(mkt, "eps_quiet45", f)
    import refdata
    sec = refdata.sector(mkt, digits)
    sue = np.nan_to_num(_sue(mkt).astype("float64"), nan=-np.inf)
    lead = (sue >= 3) & mkt.main
    dv = np.nan_to_num(mkt.c * mkt.v)
    mask = tier_mask(mkt, tier)
    sig = np.zeros(mkt.c.shape, dtype=bool)
    for t in np.flatnonzero(lead.any(axis=1)):
        inds = set(sec[lead[t]]) - {0}
        for s in inds:
            peers = np.flatnonzero(mask[t] & quiet[t] & (sec == s) & ~lead[t])
            if len(peers):
                sig[t, peers[np.argsort(-dv[t, peers])[:10]]] = True
    return sig


def s_first_profit(mkt, tier, n):
    """The session a quarterly report shows a profit (net income > 0) after `n`+ straight quarterly losses: buy the
    next open (a first profit moves a company from 'cash burner' to 'earner' and widens the buyer pool; analysts and
    funds that screen on profitability arrive over the following weeks)."""
    def f():
        import refdata
        df = refdata.facts_table("NetIncomeLoss")
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        out = np.zeros((mkt.T, mkt.N), dtype="int16")      # losses before this profit, at its known session
        for tk, g in df.groupby("ticker"):
            vals = g["val"].to_numpy("float64"); filed = g["filed"].to_numpy()
            run = 0
            for i in range(len(g)):
                if vals[i] > 0 and run > 0:
                    t = refdata._known_from(mkt, pd.Series([filed[i]]))[0]
                    if t < mkt.T:
                        out[t, col[tk]] = min(run, 999)
                run = run + 1 if vals[i] < 0 else 0
        return out
    runs = _memo(mkt, "first_profit", f)
    return (runs >= n) & tier_mask(mkt, tier)


def s_zombie(mkt, tier, k):
    """Each month's first session: short the k stocks whose latest annual operating income covers less than their
    annual interest expense (interest cover < 1) and whose debt is at least 30% of assets: 'zombie' firms living on
    refinancing (Banerjee and Hofmann 2018)."""
    def f():
        import refdata
        oi = refdata.fact(mkt, "OperatingIncomeLoss", period="a")
        ie = refdata.fact(mkt, "InterestExpense", period="a")
        ltd = refdata.fact(mkt, "long_debt")
        at = refdata.fact(mkt, "Assets")
        with np.errstate(invalid="ignore", divide="ignore"):
            cover = np.where(ie > 0, oi / ie, np.nan)
            lev = np.where(at > 0, ltd / at, np.nan)
        return np.where((cover < 1) & (lev >= 0.3), -cover, np.nan).astype("float32")
    score = _memo(mkt, "zombie", f).astype("float64")
    score = np.where(np.isfinite(score) & (score < 1e3), score, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_early_filer(mkt, tier, days):
    """The session a quarterly report (10-Q net income) becomes usable, when the company filed it `days`+ days sooner
    after the quarter end than it filed the same quarter a year earlier: buy the next open (Chambers and Penman 1984;
    Givoly and Palmon 1982: good news is released early, bad news late)."""
    def f():
        import refdata
        df = refdata.facts_table("NetIncomeLoss")
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"]); df["filed"] = pd.to_datetime(df["filed"])
        df = df.sort_values(["ticker", "end", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        df["lag"] = (df["filed"] - df["end"]).dt.days
        df = df[(df["lag"] > 0) & (df["lag"] < 120)]
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")     # days sooner than a year earlier
        for tk, g in df.groupby("ticker"):
            ends, lags, filed = g["end"].to_numpy(), g["lag"].to_numpy(), g["filed"]
            for i in range(len(g)):
                j = np.flatnonzero(np.abs((ends[:i] - (ends[i] - np.timedelta64(365, "D"))) / np.timedelta64(1, "D")) <= 20)
                if len(j):
                    t = refdata._known_from(mkt, filed.iloc[[i]])[0]
                    if t < mkt.T:
                        out[t, col[tk]] = lags[j[-1]] - lags[i]
        return out
    sooner = _memo(mkt, "filing_sooner", f).astype("float64")
    return (np.nan_to_num(sooner, nan=-999) >= days) & tier_mask(mkt, tier)


def s_inventory_glut(mkt, tier, k):
    """Each month's first session: short the k stocks whose inventory grew most faster than their sales over the
    past year (inventory growth minus annual revenue growth, 20 points or more; inventory 10%+ of assets) (Thomas
    and Zhang 2002: inventory building up ahead of sales signals weak demand and coming write-downs)."""
    def f():
        import refdata
        inv = refdata.fact(mkt, "InventoryNet")
        rev = refdata.fact(mkt, "revenue", period="a")
        at = refdata.fact(mkt, "Assets")
        Y = _year_ago
        with np.errstate(invalid="ignore", divide="ignore"):
            gi = inv / Y(inv) - 1
            gr = rev / Y(rev) - 1
            gap = gi - gr
            ok = (inv > 0) & (Y(inv) > 0) & (rev > 0) & (Y(rev) > 0) & (inv >= 0.1 * at) & (gap >= 0.2) & (gap < 10)
        return np.where(ok, gap, np.nan).astype("float32")
    score = _memo(mkt, "inventory_glut", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_debt_paydown(mkt, tier, k):
    """Each month's first session: buy the k stocks whose long-term debt fell most over the past year (25%+ cut,
    debt at least 10% of assets a year ago) while annual operating cash flow is positive (deleveraging funded by
    operations, not distress: lower default risk the market prices slowly)."""
    def f():
        import refdata
        d = refdata.fact(mkt, "long_debt")
        at = refdata.fact(mkt, "Assets")
        cfo = refdata.fact(mkt, "NetCashProvidedByUsedInOperatingActivities", period="a")
        Y = _year_ago
        with np.errstate(invalid="ignore", divide="ignore"):
            cut = 1 - d / Y(d)
            ok = (Y(d) >= 0.1 * Y(at)) & (cut >= 0.25) & (cut <= 1) & (cfo > 0)
        return np.where(ok, cut, np.nan).astype("float32")
    score = _memo(mkt, "debt_paydown", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_industry_relative_dip(mkt, tier, drop):
    """A profitable stock (latest annual net income > 0) falls `drop`+ over 10 sessions while its SIC two-digit
    industry (5+ tier stocks) is flat or up over the same span: buy the next open (Da, Liu and Schaumburg 2014:
    reversals come from the stock-specific part of a move; profitable firms make an overreaction more likely)."""
    import refdata
    sec = refdata.sector(mkt, 2)
    ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
    c = mkt.c
    r10 = np.full_like(c, np.nan, dtype="float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        r10[10:] = c[10:] / c[:-10] - 1
    mask = tier_mask(mkt, tier)
    sig = np.zeros(c.shape, dtype=bool)
    codes = np.unique(sec[sec > 0])
    for s in codes:
        cols = np.flatnonzero(sec == s)
        sub = np.where(mask[:, cols] & np.isfinite(r10[:, cols]) & (np.abs(r10[:, cols]) < 1), r10[:, cols], np.nan)
        n = np.isfinite(sub).sum(axis=1)
        with np.errstate(invalid="ignore"):
            ind = np.where(n >= 5, np.nanmean(sub, axis=1), np.nan)
        hit = (np.nan_to_num(r10[:, cols], nan=0) <= -drop) & (np.nan_to_num(ind, nan=-1)[:, None] >= 0) \
              & mask[:, cols] & (np.nan_to_num(ni[:, cols]) > 0)
        sig[:, cols] |= hit
    first = sig.copy()
    first[1:] &= ~sig[:-1]                    # first day of a dip only
    return first


def s_sp500_addition(mkt, tier):
    """The first session a stock is an S&P 500 member after trading as a non-member for 60+ sessions: short that day's
    open (signal set the day before, which is public: additions are announced about a week ahead) (Patel and Welch
    2017; Greenwood and Sammon 2022: the inclusion pop now reverses after the effective date)."""
    import refdata
    sp = refdata.sp500(mkt)
    was_out = pd.DataFrame((~sp & np.isfinite(mkt.c)).astype("int8")).rolling(60).sum().to_numpy() >= 60
    sig = np.zeros_like(sp)
    sig[:-1] = sp[1:] & was_out[:-1]          # day before the first member session
    return sig & tier_mask(mkt, tier)


def s_margin_expansion(mkt, tier, k):
    """Each month's first session: buy the k stocks whose annual gross margin rose most versus the year before (at
    least 3 points, profitable, revenue growing) (Lev and Thiagarajan 1993: gross margin gains signal pricing power
    the market prices late)."""
    def f():
        import refdata
        gp = refdata.fact(mkt, "GrossProfit", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
        Y = _year_ago
        with np.errstate(invalid="ignore", divide="ignore"):
            gm = gp / rev
            d = gm - Y(gm)
            ok = (rev > 0) & (Y(rev) > 0) & (rev > Y(rev)) & (ni > 0) & (d >= 0.03) & (d < 0.5) & (gm < 1)
        return np.where(ok, d, np.nan).astype("float32")
    score = _memo(mkt, "margin_expansion", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_loss_debt_raise(mkt, tier, q):
    """A new direct financial obligation (8-K item 2.03: notes, credit lines, convertibles) filed by a company whose
    latest annual net loss is larger than `q` of its cash: short the next open (loss-makers that borrow against a
    thin cash pile are usually funding losses with convertibles that later convert into stock)."""
    import refdata
    ev = filings_8k(mkt, r"2\.03")
    ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
    cash = refdata.fact(mkt, "CashAndCashEquivalentsAtCarryingValue")
    with np.errstate(invalid="ignore", divide="ignore"):
        burn = np.where((ni < 0) & (cash > 0), -ni / cash, np.nan)
    return ev & (np.nan_to_num(burn) >= q) & tier_mask(mkt, tier)


def s_cash_rich_low(mkt, tier, cover):
    """A profitable stock (latest annual net income > 0) closes at a new 1-year low while its cash covers `cover`+ of
    its market value: buy the next open (a cash cushion limits the downside of a capitulation low; Graham-style
    margin of safety timed to the selling climax)."""
    import refdata
    cash = refdata.fact(mkt, "CashAndCashEquivalentsAtCarryingValue")
    li = refdata.fact(mkt, "Liabilities")
    ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
    mc = _mcap(mkt)
    c = mkt.df["close"]
    low = (c <= c.rolling(252, min_periods=200).min()).to_numpy(bool)
    first = low.copy()
    first[1:] &= ~low[:-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        cov = np.where((mc > 0) & (cash > 0), (cash - 0.5 * np.nan_to_num(li)) / mc, np.nan)
    return first & (np.nan_to_num(cov) >= cover) & (np.nan_to_num(ni) > 0) & tier_mask(mkt, tier)


def s_growth_dip(mkt, tier, k):
    """Each month's first session: among stocks whose latest quarterly revenue is 30%+ above the quarter known a year
    earlier, with positive quarterly gross profit, that close 40%+ under their 1-year high, buy the k fastest growers
    (growth at a discount: the price fall is often a re-rating of the whole group, while the business keeps growing)."""
    def f():
        import refdata
        rev = refdata.fact(mkt, "revenue", period="q")
        gp = refdata.fact(mkt, "GrossProfit", period="q")
        prev = _year_ago(rev)
        with np.errstate(invalid="ignore", divide="ignore"):
            g = np.where((prev > 0) & (rev > 0) & (np.nan_to_num(gp) > 0), rev / prev - 1, np.nan)
        return g.astype("float32")
    g = _memo(mkt, "rev_growth_gp", f).astype("float64")
    c = mkt.df["close"]
    dd = (c / c.rolling(252, min_periods=200).max() - 1).to_numpy("float64")
    score = np.where((g >= 0.3) & (g < 20) & (dd <= -0.4), g, np.nan)
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_dividend_capture(mkt, tier, rate):
    """Two sessions before an ex-dividend date (ex-dates are announced weeks ahead), flag stocks with 4+ earlier
    ex-dates whose raw price got back to the pre-ex close within 5 sessions at least `rate` of the time; the trade buys
    the next open (the last day with the dividend) and holds through the ex-date (dividend capture, filtered to names
    whose price has made up the dividend before)."""
    d = _div_steps(mkt)
    rc = mkt.rc
    sig = np.zeros(d.shape, bool)
    for j in np.flatnonzero(d.sum(axis=0) >= 5):
        ev = np.flatnonzero(d[:, j])
        rec = []
        for t in ev:
            w = rc[t:t + 5, j]
            base = rc[t - 1, j] if t >= 1 else np.nan
            rec.append(bool(np.isfinite(base) and np.isfinite(w).any() and np.nanmax(w) >= base))
        for i, t in enumerate(ev):
            st = t - 2
            if st < 0:
                continue
            past = [r for te, r in zip(ev[:i], rec[:i]) if te + 5 <= st]
            if len(past) >= 4 and np.mean(past) >= rate:
                sig[st, j] = True
    return sig & tier_mask(mkt, tier)


def s_sp500_candidate(mkt, tier, k):
    """First session of February, May, August and November (about a month before each quarterly S&P 500 change is
    announced): buy the k biggest stocks by market value that are not in the index and meet its profit test (latest
    annual and latest quarterly net income both positive; quarterly filers only, so foreign 20-F filers drop out).
    The committee draws additions from this list, and index funds must buy them."""
    import refdata
    sp = refdata.sp500(mkt)
    ni_a = refdata.fact(mkt, "NetIncomeLoss", period="a")
    ni_q = refdata.fact(mkt, "NetIncomeLoss", period="q")
    mc = _mcap(mkt)
    score = np.where(~sp & (np.nan_to_num(ni_a) > 0) & (np.nan_to_num(ni_q) > 0) & (mc > 0), mc, np.nan)
    firsts = _month_firsts(mkt)
    rows = firsts[np.isin(mkt.dates[firsts].month, (2, 5, 8, 11))]
    return _top_k(score, rows, tier_mask(mkt, tier) & np.isfinite(score), k)


def s_dividend_raise(mkt, tier, k):
    """Each month's first session: among profitable companies whose annual dividends paid are 10%+ above the figure
    known a year earlier and take 60% or less of annual net income, buy the k with the biggest increase (a raise the
    company can afford signals management's confidence in future earnings; Lintner 1956, Benartzi, Michaely and
    Thaler 1997 on dividend changes)."""
    def f():
        import refdata
        dv = refdata.fact(mkt, "PaymentsOfDividends", period="a")
        ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
        prev = _year_ago(dv)
        with np.errstate(invalid="ignore", divide="ignore"):
            g = dv / prev - 1
            pay = dv / ni
        ok = (prev > 0) & (dv > 0) & (ni > 0) & (pay <= 0.6) & (g >= 0.10) & (g <= 2.0)
        return np.where(ok, g, np.nan).astype("float32")
    score = _memo(mkt, "dividend_raise", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_book_to_market(mkt, tier, k):
    """Each month's first session: buy the k stocks with the highest book-to-market ratio (latest stockholders' equity
    / market value, equity positive, ratio under 5) (Fama and French 1992: high book-to-market stocks earn more)."""
    def f():
        import refdata
        be = refdata.fact(mkt, "StockholdersEquity")
        mc = _mcap(mkt)
        with np.errstate(invalid="ignore", divide="ignore"):
            bm = np.where((be > 0) & (mc > 0), be / mc, np.nan)
        return np.where(bm < 5, bm, np.nan).astype("float32")
    score = _memo(mkt, "book_to_market", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def _eps_streak(mkt):
    """[T, N] int16 at the session a quarterly diluted EPS becomes usable: +s when it is the s-th straight quarter above
    the same quarter a year earlier, -s when it falls short after s straight rises, 0 elsewhere. First-filed values
    only; fourth quarters are not reported separately, so a streak counts the quarters that are."""
    def f():
        import refdata
        df = refdata.facts_table("EarningsPerShareDiluted")
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        out = np.zeros((mkt.T, mkt.N), dtype="int16")
        for tk, g in df.groupby("ticker"):
            g = g.reset_index(drop=True)
            ends, vals, filed = g["end"].to_numpy(), g["val"].to_numpy("float64"), g["filed"]
            run = 0
            for i in range(len(g)):
                lag = ends[i] - np.timedelta64(365, "D")
                j = np.flatnonzero(np.abs((ends[:i] - lag) / np.timedelta64(1, "D")) <= 20)
                if len(j) == 0:
                    run = 0
                    continue
                up = vals[i] > vals[j[-1]]
                mark = run + 1 if up else -run
                if mark:
                    t = refdata._known_from(mkt, pd.Series([filed.iloc[i]]))[0]
                    if t < mkt.T:
                        out[t, col[tk]] = max(min(mark, 999), -999)
                run = run + 1 if up else 0
        return out
    return _memo(mkt, "eps_streak", f)


def s_eps_streak(mkt, tier, n):
    """The session a quarterly report makes it exactly `n` straight quarters of diluted EPS above the same quarter a
    year earlier: buy the next open (Barth, Elliott and Finn 1999: strings of rising earnings earn a growing
    premium while they last)."""
    return (_eps_streak(mkt) == n) & tier_mask(mkt, tier)


def s_eps_streak_break(mkt, tier, n):
    """The session a quarterly report shows diluted EPS below the same quarter a year earlier after `n`+ straight
    rises: short the next open (the premium for an earnings string is lost when it breaks, and the re-rating takes
    weeks)."""
    return (_eps_streak(mkt) <= -n) & tier_mask(mkt, tier)


def s_low_noa(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks with the lowest net operating assets, ((total assets
    - cash) - (total liabilities - long-term debt)) / total assets known a year earlier (Hirshleifer, Hou, Teoh and
    Zhang 2004: a bloated balance sheet means past earnings ran ahead of cash, and investors over-price it; lean
    balance sheets earn more)."""
    def f():
        import refdata
        at = refdata.fact(mkt, "Assets")
        cash = np.nan_to_num(refdata.fact(mkt, "CashAndCashEquivalentsAtCarryingValue"), nan=0.0)
        li = refdata.fact(mkt, "Liabilities")
        debt = np.nan_to_num(refdata.fact(mkt, "long_debt"), nan=0.0)
        prev = _year_ago(at)
        with np.errstate(invalid="ignore", divide="ignore"):
            noa = ((at - cash) - (li - debt)) / prev
        fin = (refdata.sector(mkt, 2) >= 60) & (refdata.sector(mkt, 2) <= 69)
        ok = (prev > 0) & (at > 0) & np.isfinite(li) & (noa > -1) & (noa < 5) & ~fin[None, :] & (refdata.sector(mkt, 2) > 0)[None, :]
        return np.where(ok, -noa, np.nan).astype("float32")
    score = _memo(mkt, "low_noa", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_margin_trough(mkt, tier, k):
    """Each month's first session: among companies whose annual operating margin is 5+ points below the average of
    the margins known one, two and three years earlier (that average above 5%), with revenue no more than 10% down
    on the year, buy the k with the biggest shortfall (margins revert to a company's own norm: a temporary cost
    squeeze on a business whose sales have held up tends to unwind, and the price recovers with it)."""
    def f():
        import refdata
        oi = refdata.fact(mkt, "OperatingIncomeLoss", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            m = np.where(rev > 0, oi / rev, np.nan)
            norm = (_year_ago(m, 252) + _year_ago(m, 504) + _year_ago(m, 756)) / 3
            gap = norm - m
            ok = (norm > 0.05) & (norm < 0.6) & (gap >= 0.05) & (m > -0.5) & (rev >= 0.9 * _year_ago(rev))
        return np.where(ok, gap, np.nan).astype("float32")
    score = _memo(mkt, "margin_trough", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def _eps_accel(mkt):
    """[T, N] float32 at the session a quarterly diluted EPS becomes usable: (this quarter's change on the same quarter
    a year earlier) minus (the previous quarter's change on its year-earlier quarter), in dollars a share; NaN
    elsewhere or when either change is missing. A second array holds this quarter's change itself. First-filed
    values only; fourth quarters are not reported separately, so the report after a year-end has no value."""
    def f():
        import refdata
        df = refdata.facts_table("EarningsPerShareDiluted")
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed"]).drop_duplicates(["ticker", "end"], keep="first")
        acc = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        chg = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        day = np.timedelta64(1, "D")
        for tk, g in df.groupby("ticker"):
            g = g.reset_index(drop=True)
            ends, vals, filed = g["end"].to_numpy(), g["val"].to_numpy("float64"), g["filed"]
            d = np.full(len(g), np.nan)
            for i in range(len(g)):
                j = np.flatnonzero(np.abs((ends[:i] - (ends[i] - 365 * day)) / day) <= 20)
                if len(j):
                    d[i] = vals[i] - vals[j[-1]]
            for i in range(1, len(g)):
                near = abs((ends[i] - ends[i - 1]) / day - 91) <= 20
                if near and np.isfinite(d[i]) and np.isfinite(d[i - 1]):
                    t = refdata._known_from(mkt, pd.Series([filed.iloc[i]]))[0]
                    if t < mkt.T:
                        acc[t, col[tk]] = d[i] - d[i - 1]
                        chg[t, col[tk]] = d[i]
        return acc, chg
    return _memo(mkt, "eps_accel", f)


def s_eps_accel(mkt, tier, thr):
    """A new quarterly report where diluted EPS is up on the same quarter a year earlier AND that year-on-year gain is
    bigger than the previous quarter's gain by `thr`+ of the share price (raw close of the session before): buy the
    next open (He and Narayanamoorthy 2020, 'Earnings acceleration and stock returns': investors price the level of
    growth but are slow to price a pick-up in it). Jumps above 20% of the price are dropped as split or data
    artefacts."""
    acc, chg = _eps_accel(mkt)
    rc = getattr(mkt, "rc", mkt.c)
    px = np.full_like(rc, np.nan, dtype="float64")
    px[1:] = rc[:-1]
    with np.errstate(invalid="ignore", divide="ignore"):
        a = acc.astype("float64") / px
        m = (a >= thr) & (a <= 0.20) & (chg.astype("float64") > 0)
    return m & tier_mask(mkt, tier)


def s_holder_selldown(mkt, tier):
    """A resale prospectus for shares sold by existing holders (SEC form 424B7) known the session after filing, at a
    company that had already traded for 120+ sessions: short the next open (large holders such as buyout sponsors
    and founders choose when to sell, and pure secondary sales are followed by weak returns: Clarke, Dunbar and
    Kahle 2004). The first such filing in 20 sessions only, so one deal's supplements count once."""
    ev = sec_forms(mkt, r"424B7")
    c = mkt.c
    traded = np.zeros_like(ev)
    traded[120:] = np.isfinite(c[:-120])
    cs = np.cumsum(ev, axis=0)
    prior = np.zeros_like(cs)
    prior[1:] = cs[:-1]
    back = np.zeros_like(cs)
    back[21:] = cs[:-21]
    return ev & traded & ((prior - back) == 0) & tier_mask(mkt, tier)


def s_receivables_bloat(mkt, tier, k):
    """Each month's first session: short the k non-financial stocks whose trade receivables grew most faster than
    their sales over the past year (receivables growth minus annual revenue growth, 20 points or more; receivables
    10%+ of assets) (Abarbanell and Bushee 1997, 1998: receivables running ahead of sales point to sales booked
    early or customers paying late, and earnings disappoint later)."""
    def f():
        import refdata
        rec = refdata.fact(mkt, "AccountsReceivableNetCurrent")
        rev = refdata.fact(mkt, "revenue", period="a")
        at = refdata.fact(mkt, "Assets")
        Y = _year_ago
        sec = refdata.sector(mkt, 2)
        fin = (sec >= 60) & (sec <= 69)
        with np.errstate(invalid="ignore", divide="ignore"):
            gap = (rec / Y(rec) - 1) - (rev / Y(rev) - 1)
            ok = ((rec > 0) & (Y(rec) > 0) & (rev > 0) & (Y(rev) > 0) & (rec >= 0.1 * at) & (gap >= 0.2) & (gap < 10)
                  & ~fin[None, :] & (sec > 0)[None, :])
        return np.where(ok, gap, np.nan).astype("float32")
    score = _memo(mkt, "receivables_bloat", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_revenue_inflection(mkt, tier, n):
    """The session a quarterly report shows revenue 2%+ above the same quarter a year earlier after `n`+ straight
    quarters below it: buy the next open (a business that has stopped shrinking gets re-rated from 'in decline' to
    'recovering', and estimates built on the old trend are too low). First-filed values only; fourth quarters are
    not reported separately, so the run counts the quarters that are. Changes beyond +/-100% are ignored as deals
    or tag changes."""
    def f():
        import refdata
        df = pd.concat([refdata.facts_table(c).assign(pri=i) for i, c in enumerate(refdata.ALIASES["revenue"])])
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed", "pri"]).drop_duplicates(["ticker", "end"], keep="first")
        out = np.zeros((mkt.T, mkt.N), dtype="int16")      # straight declines before this rise, at its known session
        day = np.timedelta64(1, "D")
        for tk, g in df.groupby("ticker"):
            g = g.reset_index(drop=True)
            ends, vals, filed = g["end"].to_numpy(), g["val"].to_numpy("float64"), g["filed"]
            run = 0
            for i in range(len(g)):
                j = np.flatnonzero(np.abs((ends[:i] - (ends[i] - 365 * day)) / day) <= 20)
                if len(j) == 0 or not vals[j[-1]] > 0:
                    run = 0
                    continue
                ch = vals[i] / vals[j[-1]] - 1
                if abs(ch) > 1:
                    run = 0
                    continue
                if ch >= 0.02 and run > 0:
                    t = refdata._known_from(mkt, pd.Series([filed.iloc[i]]))[0]
                    if t < mkt.T:
                        out[t, col[tk]] = min(run, 999)
                run = run + 1 if ch < 0 else 0
        return out
    runs = _memo(mkt, "revenue_inflection", f)
    return (runs >= n) & tier_mask(mkt, tier)


def _q_yoy_change(mkt, concept):
    """[T, N] float32 at the session a quarterly value of `concept` (a facts tag or a refdata ALIASES group) becomes
    usable: that quarter's value minus the same quarter a year earlier; NaN elsewhere. A second array holds the
    quarter's own value. First-filed values only; fourth quarters are not reported separately."""
    def f():
        import refdata
        names = refdata.ALIASES.get(concept, [concept])
        df = pd.concat([refdata.facts_table(c).assign(pri=i) for i, c in enumerate(names)])
        span = (pd.to_datetime(df["end"]) - pd.to_datetime(df["start"])).dt.days
        df = df[(span >= 75) & (span <= 105)].copy()
        col = {c: i for i, c in enumerate(mkt.cols)}
        df = df[df["ticker"].isin(col)]
        df["end"] = pd.to_datetime(df["end"])
        df = df.sort_values(["ticker", "end", "filed", "pri"]).drop_duplicates(["ticker", "end"], keep="first")
        chg = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        lvl = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        day = np.timedelta64(1, "D")
        for tk, g in df.groupby("ticker"):
            g = g.reset_index(drop=True)
            ends, vals, filed = g["end"].to_numpy(), g["val"].to_numpy("float64"), g["filed"]
            for i in range(len(g)):
                j = np.flatnonzero(np.abs((ends[:i] - (ends[i] - 365 * day)) / day) <= 20)
                if len(j) == 0:
                    continue
                t = refdata._known_from(mkt, pd.Series([filed.iloc[i]]))[0]
                if t < mkt.T:
                    chg[t, col[tk]] = vals[i] - vals[j[-1]]
                    lvl[t, col[tk]] = vals[i]
        return chg, lvl
    return _memo(mkt, ("q_yoy_change", concept), f)


def s_tax_momentum(mkt, tier, thr):
    """A new quarterly report where income tax expense is positive and up on the same quarter a year earlier by `thr`+
    of total assets: buy the next open (Thomas and Zhang 2011, 'Tax expense momentum': a rise in tax expense signals
    a rise in the profit the company itself treats as real and lasting, and prices are slow to take it in, beyond
    the earnings surprise). Changes above 10% of assets are dropped as data artefacts."""
    import refdata
    chg, lvl = _q_yoy_change(mkt, "IncomeTaxExpenseBenefit")
    at = refdata.fact(mkt, "Assets")
    with np.errstate(invalid="ignore", divide="ignore"):
        x = np.where(at > 0, chg.astype("float64") / at, np.nan)
        m = (x >= thr) & (x <= 0.10) & (lvl.astype("float64") > 0)
    return m & tier_mask(mkt, tier)


def s_deferred_revenue_growth(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks whose deferred revenue (cash already collected from
    customers for goods or services not yet delivered) grew most over the past year relative to total assets a year
    earlier, where it is 2%+ of assets (Prakash and Sinha 2013: a growing deferred revenue balance is revenue
    already in the bag for coming quarters, while its costs are expensed now, so current profits understate the
    business and the market under-reacts). Growth above 50% of assets is dropped as a deal or tag change."""
    def f():
        import refdata
        dr = refdata.fact(mkt, "deferred_revenue")
        at = refdata.fact(mkt, "Assets")
        Y = _year_ago
        sec = refdata.sector(mkt, 2)
        fin = (sec >= 60) & (sec <= 69)
        with np.errstate(invalid="ignore", divide="ignore"):
            g = (dr - Y(dr)) / Y(at)
            ok = ((dr > 0) & (Y(dr) > 0) & (Y(at) > 0) & (dr >= 0.02 * at) & (g > 0) & (g < 0.5)
                  & ~fin[None, :] & (sec > 0)[None, :])
        return np.where(ok, g, np.nan).astype("float32")
    score = _memo(mkt, "deferred_revenue_growth", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_order_book_growth(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks whose remaining performance obligation (signed
    customer contracts not yet delivered or billed, disclosed since 2018) grew most over the past year relative to
    annual revenue, where it is 10%+ of revenue (a growing order book is future revenue already contracted; it is
    a footnote number that screens and headline results leave out). Growth above 2x revenue is dropped as a deal
    or a change in what is disclosed."""
    def f():
        import refdata
        rpo = refdata.fact(mkt, "RevenueRemainingPerformanceObligation")
        rev = refdata.fact(mkt, "revenue", period="a")
        Y = _year_ago
        sec = refdata.sector(mkt, 2)
        fin = (sec >= 60) & (sec <= 69)
        with np.errstate(invalid="ignore", divide="ignore"):
            g = (rpo - Y(rpo)) / rev
            ok = ((rpo > 0) & (Y(rpo) > 0) & (rev > 0) & (rpo >= 0.1 * rev) & (g > 0) & (g < 2)
                  & ~fin[None, :] & (sec > 0)[None, :])
        return np.where(ok, g, np.nan).astype("float32")
    score = _memo(mkt, "order_book_growth", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_organisation_capital(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks with the most organisation capital for their size,
    measured against their own industry: the last five years of selling, general and administrative spending, each
    year written down 15% a year, over total assets, minus the median of the same 2-digit SIC industry (Eisfeldt and
    Papanikolaou 2013: spending on people, systems and brand builds an asset the balance sheet leaves out, and
    companies rich in it have earned more). Needs 3+ years of annual figures."""
    def f():
        import refdata
        sga = refdata.fact(mkt, "SellingGeneralAndAdministrativeExpense", period="a")
        at = refdata.fact(mkt, "Assets")
        stock = np.zeros_like(sga)
        n = np.zeros_like(sga)
        for j in range(5):
            x = sga if j == 0 else _year_ago(sga, 252 * j)
            good = np.isfinite(x) & (x > 0)
            stock += np.where(good, x * 0.85 ** j, 0.0)
            n += good
        sec = refdata.sector(mkt, 2)
        fin = (sec >= 60) & (sec <= 69)
        with np.errstate(invalid="ignore", divide="ignore"):
            oc = np.where((n >= 3) & (at > 0) & ~fin[None, :] & (sec > 0)[None, :], stock / at, np.nan)
        oc = np.where(oc < 20, oc, np.nan)
        out = np.full(oc.shape, np.nan, dtype="float32")
        for t in _month_firsts(mkt):
            row = pd.Series(oc[t])
            med = row.groupby(sec).transform("median")
            cnt = row.groupby(sec).transform("count")
            out[t] = np.where(cnt >= 5, row - med, np.nan)
        return out
    score = _memo(mkt, "organisation_capital", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_goodwill_bloat(mkt, tier, k):
    """Each month's first session: short the k non-financial stocks with the most goodwill relative to total assets
    (20%+) whose annual operating income is under 3% of assets (Li and Sloan 2017: goodwill from past deals that no
    longer earns its keep is written down late, and the shares lag until it is)."""
    def f():
        import refdata
        gw = refdata.fact(mkt, "Goodwill")
        at = refdata.fact(mkt, "Assets")
        oi = refdata.fact(mkt, "OperatingIncomeLoss", period="a")
        sec = refdata.sector(mkt, 2)
        fin = (sec >= 60) & (sec <= 69)
        with np.errstate(invalid="ignore", divide="ignore"):
            share = gw / at
            ok = (gw > 0) & (at > 0) & (share >= 0.2) & (share <= 1) & (oi / at < 0.03) & ~fin[None, :] & (sec > 0)[None, :]
        return np.where(ok, share, np.nan).astype("float32")
    score = _memo(mkt, "goodwill_bloat", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def extra_forms(mkt, pattern):
    """[T, N] bool from our own extra SEC form history (research-data sec/forms_extra.csv.gz, 2015 on; built by
    research/news_history/fundamentals_backfill.py part `forms`: spin-off registrations, late-filing notices, staff
    share plans, going-private, new listings, merger proxies, proxy fights). A filing whose form matches `pattern`
    counts on the session AFTER its filing date. Rows map to tickers by cik through our point-in-time observations
    (nearest within 2 years), falling back to the ticker stored with the row, as sec_forms does."""
    def f():
        import io
        import refdata
        x = pd.read_csv(io.BytesIO(refdata._rd_file("sec/forms_extra.csv.gz")), compression="gzip", dtype={"ticker": str})
        x = x[x.form.astype(str).str.fullmatch(pattern)]
        x = x.assign(date=pd.to_datetime(x.filing_date).astype("datetime64[ns]"),
                     cik=pd.to_numeric(x.cik, errors="coerce")).dropna(subset=["cik"]).sort_values("date")
        obs = _cik_ticker_obs()
        obs = obs.assign(date=obs.date.astype("datetime64[ns]"))
        m = pd.merge_asof(x, obs.rename(columns={"ticker": "pit"}), on="date", by="cik", direction="nearest",
                          tolerance=pd.Timedelta(days=730))
        m["sym"] = m.pit.where(m.pit.notna(), m.ticker)
        col = {c: i for i, c in enumerate(mkt.cols)}
        m = m[m.sym.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, m.date.values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        out = np.zeros((mkt.T, mkt.N), bool)
        out[ti[keep], m.sym[keep].map(col).to_numpy()] = True
        return out
    return _memo(mkt, ("extraforms", pattern), f)


def _first_in(ev, quiet):
    """Keep an event only when the stock had none in the `quiet` sessions before it."""
    cs = np.cumsum(ev, axis=0)
    prior = np.zeros_like(cs)
    prior[1:] = cs[:-1]
    back = np.zeros_like(cs)
    back[quiet + 1:] = cs[:-(quiet + 1)]
    return ev & ((prior - back) == 0)


def s_spinoff_child(mkt, tier, lag):
    """A company that filed a Form 10 share registration (10-12B, how a spin-off's new shares are registered) in the
    400 sessions before its first trading day, or within 5 after: buy `lag` sessions after that first day (B148.
    Cusatis, Miles and Woolridge 1993; McConnell and Ovtchinnikov 2004: spun-off companies are sold at first by
    holders who never chose them, then outperform once that selling is done)."""
    ev = extra_forms(mkt, r"10-12B(/A)?")
    first = _first_day(mkt)
    sig = np.zeros((mkt.T, mkt.N), bool)
    for n in np.flatnonzero(first < mkt.T):
        f0 = int(first[n])
        if ev[max(0, f0 - 400):f0 + 6, n].any() and f0 + lag < mkt.T:
            sig[f0 + lag, n] = True
    return sig & tier_mask(mkt, tier)


def s_late_notice(mkt, tier):
    """A notice that the annual or quarterly report will be late (NT 10-K or NT 10-Q), the first in 250 sessions,
    known the session after filing: short the next open (B149. Bartov, DeFond and Konchitchki 2017: late-filing
    notices are followed by weeks of weak returns, more so when the reason is an accounting problem)."""
    return _first_in(extra_forms(mkt, r"NT 10-[KQ]"), 250) & tier_mask(mkt, tier)


def s_proxy_fight(mkt, tier):
    """The first contested-proxy filing in 250 sessions (DEFC14A, PREC14A or DFAN14A: a shareholder asks holders to
    vote against the board), known the session after filing: buy the next open (B150. Mulherin and Poulsen 1998;
    Fos 2017: proxy contests lift value through the changes they force, and part of the gain comes after the
    first filing)."""
    return _first_in(extra_forms(mkt, r"DEFC14A|PREC14A|DFAN14A"), 250) & tier_mask(mkt, tier)


def s_s8_young_listing(mkt, tier):
    """Same rule as the untestable s8_young_short of 10 Dec, now with a form history that holds S-8s: a Form S-8
    at a company that started trading 20-250 sessions ago, known the session after filing: short the next open
    (B151)."""
    ev = extra_forms(mkt, r"S-8")
    first = _first_day(mkt)
    age = np.arange(mkt.T)[:, None] - first[None, :]
    return ev & (age >= 20) & (age <= 250) & tier_mask(mkt, tier)


def s_offering_gapdown(mkt, tier):
    """A priced share offering (424B4 or 424B5 prospectus, known the session after filing) or an unregistered share
    sale (8-K item 3.02, known by that day's close) where the stock closed 10%+ down on the day it became known or
    the session before (the pricing day), at a stock that had traded 120+ sessions: short the next open (B152, weekly
    pattern study W2026-12-11-1: new supply and discounted holders sell into bounces, so the gap down continues)."""
    c = mkt.c
    ret = day_ret(mkt)
    prev = np.full_like(ret, np.nan)
    prev[1:] = ret[:-1]
    with np.errstate(invalid="ignore"):
        fell_two = (np.fmin(ret, prev) <= -0.10)
        fell_one = ret <= -0.10
    ev = (sec_forms(mkt, r"424B[45]") & fell_two) | (filings_8k(mkt, r"3\.02") & fell_one)
    traded = np.zeros_like(ev)
    traded[120:] = np.isfinite(c[:-120])
    return ev & traded & (c >= 5) & tier_mask(mkt, tier)


def s_gap_hold_follow(mkt, tier, g):
    """gap_hold_long's signal, taken only when the follow-through gauge known before the entry day's open (average
    next-day return of the last 5 sessions' 10%+ movers) is positive (B154, weekly pattern study W2026-12-18-1: big
    movers keep running in some weeks and reverse in others, and a defended gap should only be bought in the
    former). One pre-set condition."""
    ft = follow_through(mkt)
    nxt = np.r_[ft[1:], np.nan]                       # the gauge for day t+1 uses moves up to day t's close
    with np.errstate(invalid="ignore"):
        on = np.nan_to_num(nxt, nan=-1.0) > 0
    return s_gap_hold(mkt, tier, g) & on[:, None]


def _run_length(on):
    """Sessions in a row that `on` has been true, counted at each session (0 when it is false)."""
    out = np.zeros(on.shape, np.int32)
    out[0] = on[0]
    for t in range(1, on.shape[0]):
        out[t] = np.where(on[t], out[t - 1] + 1, 0)
    return out


def s_threshold_entry(mkt, tier):
    """A stock appears on an exchange Regulation SHO threshold list (10,000+ shares and 0.5% of the share count
    undelivered for 5 settlement days) after 60 sessions off it. The list comes out that evening: short the next open
    (B162. Autore, Boulton and Braga-Alves 2015: stocks with persistent delivery failures are hard to short,
    overvalued, and lag afterwards). NOT registered until research-data fails/threshold.csv.gz exists."""
    import refdata
    return _first_in(refdata.threshold_list(mkt), 60) & tier_mask(mkt, tier)


def s_threshold_closeout(mkt, tier, days):
    """A stock has been on a threshold list `days` sessions in a row: buy the next open (B163. Rule 203(b)(3) forces
    a failure in a threshold stock that lasts 13 settlement days to be closed out by buying the shares, so the days
    after session 8-10 on the list carry forced buying). NOT registered until fails/threshold.csv.gz exists."""
    import refdata
    return (_run_length(refdata.threshold_list(mkt)) == days) & tier_mask(mkt, tier)


def s_ftd_heavy(mkt, tier, thr):
    """The newest public SEC fails-to-deliver file shows a peak balance of at least `thr` of the share count, and the
    one before it did not (nor any in the last 40 sessions): short the next open (B164. Stratmann and Welborn 2016:
    heavy failures come before weak returns). The files are public two to five weeks late; refdata.ftd_peak uses a
    cautious public date. NOT registered until research-data fails/ftd_<year>.csv.gz exists."""
    import refdata
    import sec_shares
    with np.errstate(invalid="ignore", divide="ignore"):
        frac = refdata.ftd_peak(mkt) / sec_shares.load(mkt)
    heavy = np.nan_to_num(frac) >= thr
    heavy &= np.nan_to_num(frac) <= 0.5                        # above half the share count is a split or data error
    edge = heavy.copy()
    edge[1:] &= ~heavy[:-1]
    edge[0] = False
    return _first_in(edge, 40) & tier_mask(mkt, tier)


def s_trend_factor(mkt, tier, k):
    """Han, Zhou and Zhu (2016) trend factor, price only. At each month end, the stock's moving averages of the close
    over 3, 5, 10, 20, 50, 100 and 200 sessions, each divided by today's close, are the features. Every month the
    cross-section of the month's return is regressed on last month-end's features (tier stocks only); the forecast
    is today's features times the average of the last 12 monthly slopes (at least 6). Buy the k highest forecasts.
    Only data up to the month-end close is used: the newest slope pairs last month's features with this month's
    return, which is known at today's close."""
    lags = (3, 5, 10, 20, 50, 100, 200)
    me = _month_ends(mkt)
    mask = tier_mask(mkt, tier)

    def feats():
        c = mkt.df["close"]
        out = []
        for L in lags:
            ma = c.rolling(L, min_periods=L).mean().to_numpy("float64")[me]
            out.append(ma / mkt.c[me])
        return np.stack(out, axis=-1)                   # [M, N, F]
    X = _memo(mkt, ("trend_feats", tuple(lags)), feats)
    cme = mkt.c[me]
    score = np.full((mkt.T, mkt.N), np.nan)
    betas = []
    for j in range(1, len(me)):
        r = cme[j] / cme[j - 1] - 1
        x = X[j - 1]
        ok = mask[me[j - 1]] & np.isfinite(r) & np.isfinite(x).all(axis=1) & (np.abs(r) < 3)
        if ok.sum() >= 100:
            A = np.c_[np.ones(ok.sum()), x[ok]]
            b, *_ = np.linalg.lstsq(A, r[ok], rcond=None)
            betas.append(b[1:])
        else:
            betas.append(None)
        recent = [b for b in betas[-12:] if b is not None]
        if len(recent) >= 6:
            bavg = np.mean(recent, axis=0)
            xj = X[j]
            good = np.isfinite(xj).all(axis=1)
            s = np.full(mkt.N, np.nan)
            s[good] = xj[good] @ bavg
            score[me[j]] = s
    return _top_k(score, me, mask, k)


def _industry_gap(mkt, x, min_names=5):
    """[T, N] float32, filled on each month's first session only: x minus the median of the same 2-digit SIC industry
    (5+ names with a value), financials (SIC 60-69) and stocks with no industry code left out."""
    import refdata
    sec = refdata.sector(mkt, 2)
    ok = ~((sec >= 60) & (sec <= 69)) & (sec > 0)
    x = np.where(ok[None, :], x, np.nan)
    out = np.full(x.shape, np.nan, dtype="float32")
    for t in _month_firsts(mkt):
        row = pd.Series(x[t])
        med = row.groupby(sec).transform("median")
        cnt = row.groupby(sec).transform("count")
        out[t] = np.where(cnt >= min_names, row - med, np.nan)
    return out


def s_cash_conversion_cycle(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks with the shortest cash conversion cycle against
    their own industry: days of stock held plus days customers take to pay, minus days the company takes to pay its
    suppliers (inventory and payables over annual cost of sales, receivables over annual revenue, times 365). Wang
    2019, 'The cash conversion cycle spread': companies that turn stock and bills into cash fastest have earned
    about 7% a year more than the slowest, within industries too. A missing inventory figure counts as none (service
    companies); cycles outside -365 to +730 days are dropped as data artefacts."""
    def f():
        import refdata
        inv = np.nan_to_num(refdata.fact(mkt, "InventoryNet"), nan=0.0)
        ar = refdata.fact(mkt, "AccountsReceivableNetCurrent")
        ap = refdata.fact(mkt, "AccountsPayableCurrent")
        cogs = refdata.fact(mkt, "cost_of_sales", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            ccc = 365.0 * (inv / cogs + ar / rev - ap / cogs)
        good = (cogs > 0) & (rev > 0) & (ar >= 0) & (ap >= 0) & (inv >= 0) & (ccc > -365) & (ccc < 730)
        return _industry_gap(mkt, np.where(good, ccc, np.nan))
    score = -_memo(mkt, "cash_conversion_cycle", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_operating_leverage(mkt, tier, k):
    """Each month's first session: buy the k non-financial stocks with the highest operating leverage against their
    own industry: annual running costs (cost of sales plus selling, general and administrative expense) over total
    assets (Novy-Marx 2011, 'Operating leverage': companies that push the most cost through each dollar of assets
    have earned more, and the measure is not the same as cheapness). Needs both cost lines; ratios above 20 are
    dropped as data artefacts."""
    def f():
        import refdata
        cogs = refdata.fact(mkt, "cost_of_sales", period="a")
        sga = refdata.fact(mkt, "SellingGeneralAndAdministrativeExpense", period="a")
        at = refdata.fact(mkt, "Assets")
        with np.errstate(invalid="ignore", divide="ignore"):
            ol = (cogs + sga) / at
        good = (cogs > 0) & (sga > 0) & (at > 0) & (ol < 20)
        return _industry_gap(mkt, np.where(good, ol, np.nan))
    score = _memo(mkt, "operating_leverage", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_cash_tax_gap(mkt, tier, k):
    """Each month's first session: short the k non-financial stocks whose reported profit is least backed by tax
    actually paid: annual pre-tax profit of 2%+ of assets, with cash taxes paid under 10% of it, ranked by the unpaid
    part (21% of pre-tax profit minus cash taxes paid) over total assets (Lev and Nissim 2004, 'Taxable income,
    future earnings, and equity values'; Hanlon 2005: profit that the tax return does not show tends not to last).
    Gaps above 10% of assets are dropped as data artefacts."""
    def f():
        import refdata
        pti = refdata.fact(mkt, "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                           period="a")
        paid = refdata.fact(mkt, "IncomeTaxesPaidNet", period="a")
        at = refdata.fact(mkt, "Assets")
        sec = refdata.sector(mkt, 2)
        ok = ~((sec >= 60) & (sec <= 69)) & (sec > 0)
        with np.errstate(invalid="ignore", divide="ignore"):
            gap = (0.21 * pti - paid) / at
            good = ok[None, :] & (at > 0) & (pti / at >= 0.02) & np.isfinite(paid) & (paid < 0.10 * pti) & (gap < 0.10)
        return np.where(good, gap, np.nan).astype("float32")
    score = _memo(mkt, "cash_tax_gap", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_newsy_month_industry(mkt, tier, k):
    """Each month's first session: buy k stocks from the three 2-digit SIC industries (10+ stocks at $3m+/day) that
    the earnings calendar favours for the coming month, at most a third of k from each, most liquid first. An
    industry's reading is its average return over the whole market's in the last four 'newsy' months (January,
    April, July, October: the first month of a quarter, when the first results of the season arrive; 3+ needed).
    If the coming month is itself newsy, the industries with the LOWEST reading are bought; otherwise the highest
    (Guo 2025, 'Earnings extrapolation and predictable stock market returns'; Guo and Wachter 2026: investors treat
    the later results in a season as fresh news although they repeat the first month's, so first-month returns carry
    on through the quarter and reverse when the next season opens; present across industries)."""
    def f():
        import refdata
        sec = refdata.sector(mkt, 2)
        c = mkt.c
        firsts = _month_firsts(mkt)
        liquid = mkt.main | mkt.small
        cal = mkt.dates.month.to_numpy()
        exc = {}                                                  # month number j -> Series(industry -> excess return)
        for j in range(1, len(firsts) - 1):
            a, b = firsts[j], firsts[j + 1]
            if cal[a] not in (1, 4, 7, 10):
                continue
            with np.errstate(invalid="ignore", divide="ignore"):
                r = c[b - 1] / c[a - 1] - 1
            ok = liquid[a] & np.isfinite(r) & (sec > 0) & (np.abs(r) < 5)
            if ok.sum() < 200:
                continue
            g = pd.DataFrame({"s": sec[ok], "r": r[ok]}).groupby("s")["r"].agg(["mean", "size"])
            exc[j] = g[g["size"] >= 10]["mean"] - r[ok].mean()
        out = np.full(c.shape, np.nan, dtype="float32")
        dv = (mkt.df["close"] * mkt.df["volume"]).rolling(20, min_periods=10).mean().shift(1).to_numpy("float64")
        for j in range(1, len(firsts)):
            t = firsts[j]
            past = [exc[i] for i in sorted(exc) if i < j][-4:]
            if len(past) < 4:
                continue
            tab = pd.concat(past, axis=1)
            x = tab.mean(axis=1)[tab.notna().sum(axis=1) >= 3]
            if cal[t] in (1, 4, 7, 10):
                x = -x
            ind = pd.Series(sec).map(x).to_numpy("float64")
            liq = pd.Series(dv[t]).rank(pct=True).to_numpy("float64")
            out[t] = ind + 1e-6 * np.nan_to_num(liq)              # industry reading, most liquid first inside it
        return out
    score = _memo(mkt, "newsy_month_industry", f).astype("float64")
    import refdata
    sec = refdata.sector(mkt, 2)
    mask = tier_mask(mkt, tier)
    sig = np.zeros(score.shape, dtype=bool)
    per = -(-k // 3)
    for t in _month_firsts(mkt):
        ok = mask[t] & np.isfinite(score[t])
        if not ok.any():
            continue
        order = np.flatnonzero(ok)[np.argsort(-score[t][ok])]
        took, n = {}, 0
        best = list(dict.fromkeys(sec[order]))[:3]                # the three best industries with a tier stock
        for i in order:
            if sec[i] in best and took.get(sec[i], 0) < per and n < k:
                sig[t, i] = True
                took[sec[i]] = took.get(sec[i], 0) + 1
                n += 1
    return sig


def s_sbc_heavy(mkt, tier, k):
    """Each month's first session: short the k non-financial stocks paying the most in shares for their size against
    their own industry: annual stock-based compensation over annual revenue, minus the industry median (Mohanram,
    White and Zhao 2020, 'Stock-based compensation, financial analysts, and equity overvaluation': analysts leave
    share pay out of the profit they value, so heavy payers are priced too high and returned about 5% a year less).
    Needs revenue; ratios above 2 (next to no revenue) are dropped."""
    def f():
        import refdata
        sbc = refdata.fact(mkt, "ShareBasedCompensation", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            x = sbc / rev
        good = (sbc > 0) & (rev > 0) & (x <= 2)
        return _industry_gap(mkt, np.where(good, x, np.nan))
    score = _memo(mkt, "sbc_heavy", f).astype("float64")
    return _top_k(score, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(score), k)


def s_offering_after_fall(mkt, tier):
    """A priced share offering (424B4 or 424B5 prospectus, known the session after filing) or an unregistered share
    sale (8-K item 3.02, known by that day's close) at a stock already down 15%+ over the 20 sessions to the prior
    close, traded 120+ sessions: short the next open (news tracker inbox N-offering-run_up_20d-down_15%plus-x_d1:
    a company that sells shares into a falling price is selling because it must, and the fall continues). The
    tracker enters at the close of the reaction day; filing dates carry no time, so this enters one to two sessions
    later."""
    c = mkt.c
    r20 = np.full(c.shape, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        r20[21:] = c[20:-1] / c[:-21] - 1
        fell = r20 <= -0.15
    ev = sec_forms(mkt, r"424B[45]") | filings_8k(mkt, r"3\.02")
    traded = np.zeros_like(ev)
    traded[120:] = np.isfinite(c[:-120])
    return ev & fell & traded & tier_mask(mkt, tier)


def s_results_volume(mkt, tier, m):
    """A results 8-K (item 2.02) became known by the close and that session's volume was `m`+ times the stock's
    average over the prior 60 sessions (40+ needed), whichever way the price went: buy the next open (Garfinkel and
    Sokobin 2006, 'Volume, opinion divergence, and returns': returns after results rise steadily with the part of
    results-day volume that normal trading does not explain; heavy volume marks disagreement that settles upward
    as the doubters are priced out)."""
    ev = filings_8k(mkt, r"2\.02")
    vol = mkt.df["volume"]
    norm = _memo(mkt, "vol60_prior", lambda: vol.rolling(60, min_periods=40).mean().shift(1).to_numpy("float64"))
    with np.errstate(invalid="ignore", divide="ignore"):
        heavy = np.nan_to_num(vol.to_numpy("float64") / norm) >= m
    return ev & heavy & tier_mask(mkt, tier)


def s_convert_issue(mkt, tier):
    """An 8-K known by the close that reports a new agreement (item 1.01), a new debt obligation (2.03) and an
    unregistered sale of equity (3.02) together, with no deal closing or change of control (2.01, 5.01) in it: the
    usual filing when a privately placed convertible note closes, a few days after pricing. Stock traded 120+
    sessions: buy the next open (de Jong, Dutordoir, van Genuchten and Verwijmeren 2012, 'Convertible arbitrage
    price pressure and short-sale constraints': much of the fall around a convertible issue is hedge funds shorting
    the shares against the notes they bought, selling that says nothing about the company; the test is whether the
    price comes back once that selling is done)."""
    ev = filings_8k(mkt, r"^(?=.*1\.01)(?=.*2\.03)(?=.*3\.02)(?!.*2\.01)(?!.*5\.01)")
    traded = np.zeros_like(ev)
    traded[120:] = np.isfinite(mkt.c[:-120])
    return ev & traded & tier_mask(mkt, tier)


def s_insider_sell_silence(mkt, tier, years):
    """Each month's first session: buy stocks whose insiders filed open-market SALES in the calendar month just
    ended in each of the previous `years` years but filed none in it this year (Hong and Li 2019, 'The information
    content of sudden insider silence': insiders who sell on a routine go quiet when they know good news is coming,
    and investors under-react to a trade that did not happen). The paper follows each insider; the store has no
    person ids, so the routine is judged for the company as a whole. Months after the store's last filing are never
    read as silence."""
    def build():
        ins = pd.read_csv(_sec_dir() / "insider.csv.gz", usecols=["ticker", "filing_date", "side"])
        ins = ins[ins.side == "sell"]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        when = pd.to_datetime(ins.filing_date)
        last = when.max().to_period("M")
        if when.max() < last.to_timestamp(how="end").normalize():
            last -= 1                                        # the store's final month is not complete
        ym = when.dt.to_period("M")
        sold = set(zip(ins.ticker.map(col).to_numpy(), ym.astype(str)))
        by_month = {}
        for n, m in sold:
            by_month.setdefault(m, set()).add(n)
        return by_month, last
    by_month, last = _memo(mkt, "insider_sell_months", build)
    sig = np.zeros((mkt.T, mkt.N), dtype=bool)
    mask = tier_mask(mkt, tier)
    for t in _month_firsts(mkt):
        prev = mkt.dates[t].to_period("M") - 1
        if prev > last:
            continue
        need = [by_month.get(str(prev - 12 * j), set()) for j in range(1, years + 1)]
        routine = set.intersection(*need) - by_month.get(str(prev), set())
        if routine:
            idx = np.fromiter(routine, dtype=int)
            sig[t, idx] = mask[t, idx]
    return sig


def s_opportunistic_insider(mkt, tier, floor):
    """GitHub sweep G2026-12-23-1 (bagoldbe/form4lab is_routine flag; Cohen, Malloy and Pomorski 2012). First
    open-market insider purchase filing (Form 4, not a 10b5-1 plan trade, value >= floor) in 60 sessions at a company
    whose insiders did NOT file buys in that calendar month in each of the last 3 years (not a routine,
    calendar-driven buyer). Signal the session after the filing (filings land after the close). The store has no
    person ids, so routine is judged for the company as a whole. Handed-over code changed in one place: its plan
    filter kept only empty rows, which dropped every filing after March 2023 (see _no_plan)."""
    def build():
        d = _sec_dir()
        ins = pd.read_csv(d / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "value_usd", "plan_10b5_1"])
        ins = ins[(ins.side == "buy") & _no_plan(ins.plan_10b5_1)].copy()
        fd = pd.to_datetime(ins.filing_date)
        ins["y"], ins["m"] = fd.dt.year, fd.dt.month
        seen = set(zip(ins.ticker, ins.y, ins.m))
        ins["routine"] = [all((t, y - k, m) in seen for k in (1, 2, 3)) for t, y, m in zip(ins.ticker, ins.y, ins.m)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        ins, ti = ins[keep], ti[keep]
        j = ins.ticker.map(col).to_numpy()
        ANY = np.zeros((mkt.T, mkt.N), dtype="float32")          # any buy filing (for the 60-session quiet rule)
        np.add.at(ANY, (ti, j), 1)
        V = np.zeros((mkt.T, mkt.N), dtype="float64")            # value of opportunistic buys that session
        opp = ~ins.routine.to_numpy()
        np.add.at(V, (ti[opp], j[opp]), ins.value_usd.fillna(0).to_numpy("float64")[opp])
        prior = pd.DataFrame(ANY).rolling(60, min_periods=1).sum().shift(1).fillna(0).to_numpy()
        return V, prior
    V, prior = _memo(mkt, "insider_opportunistic", build)
    return tier_mask(mkt, tier) & (V > 0) & (V >= floor) & (prior == 0)


def _atypicality(mkt):
    """[T, N] float, filled on each month's first session: how badly a firm's profile fits the usual pattern
    (Weibels 2026, 'Hard to process: atypical firms and the cross-section of expected stock returns', CFR working
    paper 26-05). The paper fits an autoencoder to 117 characteristics and scores each firm by its reconstruction
    error. Here, fixed before any result: twelve characteristics we hold (size by traded value, leverage, return on
    assets, gross profit to assets, asset growth, sales growth, cash to assets, accruals, asset turnover, 12-1 month
    momentum, 60-day volatility, distance from the 52-week high), each ranked across the $3m+/day universe that day
    (missing = middle, at least nine present); a 4-component linear fit (the linear form of an autoencoder) learned
    on the 36 earlier months only; score = root mean squared error of the firm's own profile under that fit."""
    def f():
        import refdata
        c = mkt.df["close"]
        at = refdata.fact(mkt, "Assets")
        ni = refdata.fact(mkt, "NetIncomeLoss", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            pos = at > 0
            feats = [
                np.log(mkt.dollar_vol.to_numpy("float64")),
                np.where(pos, refdata.fact(mkt, "Liabilities") / at, np.nan),
                np.where(pos, ni / at, np.nan),
                np.where(pos, refdata.fact(mkt, "GrossProfit", period="a") / at, np.nan),
                np.where(pos & (_year_ago(at) > 0), at / _year_ago(at) - 1, np.nan),
                np.where((rev > 0) & (_year_ago(rev) > 0), rev / _year_ago(rev) - 1, np.nan),
                np.where(pos, refdata.fact(mkt, "CashAndCashEquivalentsAtCarryingValue") / at, np.nan),
                np.where(pos, (ni - refdata.fact(mkt, "NetCashProvidedByUsedInOperatingActivities", period="a")) / at, np.nan),
                np.where(pos, rev / at, np.nan),
                (c.shift(21) / c.shift(252) - 1).to_numpy("float64"),
                pd.DataFrame(day_ret(mkt)).rolling(60, min_periods=40).std().to_numpy("float64"),
                (c / c.rolling(252, min_periods=120).max()).to_numpy("float64"),
            ]
        univ = mkt.main | mkt.small
        rows, X = _month_firsts(mkt), {}
        for t in rows:
            F = np.stack([a[t] for a in feats], axis=1)
            F[~np.isfinite(F)] = np.nan
            idx = np.flatnonzero(univ[t] & (np.isfinite(F).sum(axis=1) >= 9))
            if len(idx) < 200:
                continue
            R = pd.DataFrame(F[idx]).rank(pct=True).to_numpy() - 0.5      # each characteristic to (-0.5, 0.5]
            X[t] = (idx, np.nan_to_num(R, nan=0.0))
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        keys = sorted(X)
        for i, t in enumerate(keys):
            past = keys[max(0, i - 36):i]                                   # earlier months only
            if len(past) < 12:
                continue
            P = np.vstack([X[q][1] for q in past])
            mu = P.mean(axis=0)
            V = np.linalg.svd(P - mu, full_matrices=False)[2][:4].T
            idx, R = X[t]
            Z = R - mu
            err = Z - Z @ V @ V.T
            out[t, idx] = np.sqrt((err ** 2).mean(axis=1))
        return out
    return _memo(mkt, "atypicality", f).astype("float64")


def s_atypical_firm(mkt, tier, k, side):
    """Each month's first session: the k most atypical firms in the tier (side -1, to short) or the k most typical
    (side +1, to buy). See _atypicality."""
    a = _atypicality(mkt)
    return _top_k(-side * a, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(a), k)


def _daily_return_info(mkt):
    """[T, N] float, filled on each month's last session: next month's expected return read from the shape of the
    last 21 daily returns (Cakici, Fieberg, Neszveda, Bianchi and Zaremba, January 2026, 'A unified framework for
    anomalies based on daily returns'). As in the paper: two views of the same 21 returns, in time order (when in
    the month the moves came) and sorted by size (how extreme they were), mapped to the next month's return by an
    elastic net re-fitted once a year on everything earlier. Fixed before any result: $3m+/day stocks at $5 or
    more with all 21 returns present; every input and the target taken relative to that day's other stocks after
    clipping at the 1st and 99th percentile; target = the next 21 sessions (next open to the 21st close); elastic
    net half lasso, half ridge, penalty picked by 5-fold cross-validation over blocks of training months; a year's
    fit uses only months whose 21-session outcome was complete before that year's first scored month; at least 24
    training months; a fit that keeps no input scores nothing that year."""
    def f():
        from sklearn.linear_model import ElasticNetCV
        r = day_ret(mkt)
        univ = mkt.main | mkt.small                                    # both tiers already need a $5 share price

        def rel(a):
            lo, hi = np.nanpercentile(a, [1, 99], axis=0)
            a = np.clip(a, lo, hi)
            return a - a.mean(axis=0)

        rows = {}
        for t in _month_ends(mkt):
            if t < 21:
                continue
            w = r[t - 20:t + 1]
            idx = np.flatnonzero(univ[t] & np.isfinite(w).all(axis=0))
            if len(idx) < 200:
                continue
            x = w[:, idx].T                                              # [stocks, 21], oldest day first
            X = np.hstack([rel(x), rel(np.sort(x, axis=1))])
            y = None
            if t + 21 < mkt.T:
                with np.errstate(invalid="ignore", divide="ignore"):
                    y = mkt.c[t + 21, idx] / mkt.o[t + 1, idx] - 1
            rows[t] = (idx, X, y)
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        keys = sorted(rows)
        for year in sorted({mkt.dates[t].year for t in keys}):
            score = [t for t in keys if mkt.dates[t].year == year]
            train = [t for t in keys if t + 21 < score[0] and rows[t][2] is not None]
            if len(train) < 24:
                continue
            Xs, ys = [], []
            for t in train:
                _, X, y = rows[t]
                ok = np.isfinite(y)
                if ok.sum() < 200:
                    continue
                Xs.append(X[ok]); ys.append(rel(y[ok][:, None])[:, 0])
            X, y = np.vstack(Xs), np.concatenate(ys)
            sd = X.std(axis=0)
            sd[sd == 0] = 1.0
            Z = X / sd
            top = np.abs(Z.T @ (y - y.mean())).max() / (len(y) * 0.5)      # smallest penalty that keeps no input
            fit = ElasticNetCV(l1_ratio=0.5, cv=5, alphas=top * np.logspace(0, -3, 20), max_iter=5000).fit(Z, y)
            if not np.any(fit.coef_):
                continue
            for t in score:
                idx, Xt, _ = rows[t]
                out[t, idx] = fit.predict(Xt / sd)
        return out
    return _memo(mkt, "daily_return_info", f).astype("float64")


def s_daily_return_info(mkt, tier, k, side):
    """Each month's last session: the k stocks in the tier with the highest expected return from the shape of their
    last 21 daily returns (side +1, to buy) or the lowest (side -1, to short). See _daily_return_info."""
    a = _daily_return_info(mkt)
    return _top_k(side * a, _month_ends(mkt), tier_mask(mkt, tier) & np.isfinite(a), k)


def s_meeting_runup(mkt, tier, worst):
    """The 40 sessions before a company's annual meeting, for the year's poor performers (Dimitrov and Jain 2011,
    'It's showtime: do managers report better news before annual shareholder meetings?': the worst tenth by past
    return earned about 3.4% above normal over the 40 days before the meeting). The meeting is expected a year
    (252 sessions) after last year's vote-results filing (8-K item 5.07), so the signal day is 212 sessions after
    that filing became known; the stock's 252-session return must be in the worst `worst` share of its tier that
    day. Item 5.07 also follows special meetings; those are not told apart."""
    ev = filings_8k(mkt, r"5\.07")
    due = np.zeros_like(ev)
    due[212:] = ev[:-212]
    c = mkt.c
    r12 = np.full_like(c, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        r12[252:] = c[252:] / c[:-252] - 1
    m = tier_mask(mkt, tier)
    rk = pd.DataFrame(np.where(m, r12, np.nan)).rank(axis=1, pct=True).to_numpy()
    return due & m & (np.nan_to_num(rk, nan=1.0) <= worst)


def _friday_evening_8k(mkt, pattern):
    """[T, N] bool on a Friday's row: an 8-K with an item matching `pattern` was accepted after 16:00 New York that
    Friday or over the weekend. It is public before Monday's open, which is where a trade taken from this row
    enters. Fridays the market was shut are skipped."""
    def f():
        k = pd.read_csv(_sec_dir() / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
        k = k[k["items"].astype(str).str.contains(pattern, regex=True)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        k = k[k.ticker.isin(col)]
        ts = pd.to_datetime(k.accepted, errors="coerce").dt.tz_localize("UTC").dt.tz_convert("America/New_York")
        dow = ts.dt.dayofweek
        late = ((dow == 4) & (ts.dt.hour >= 16)) | (dow >= 5)
        k, ts, dow = k[late], ts[late], dow[late]
        fri = (ts.dt.normalize().dt.tz_localize(None) - pd.to_timedelta(dow - 4, unit="D")).values.astype("datetime64[D]")
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, fri)
        ok = (ti < mkt.T - 1) & (dd[np.minimum(ti, mkt.T - 1)] == fri)
        out = np.zeros((mkt.T, mkt.N), bool)
        out[ti[ok], k.ticker.map(col).to_numpy()[ok]] = True
        return out
    return _memo(mkt, ("8k_fri_eve", pattern), f)


def s_friday_evening_8k(mkt, tier, items):
    """A company that files an 8-K after Friday's close or over the weekend (items "2.02" = results only, "any" =
    every 8-K): short Monday's open. Michaely, Rubin and Vedrashko 2016 ('Further evidence on the strategic timing
    of earnings news'): Friday-evening announcements carry the worst news and are followed by the most negative
    drift."""
    return _friday_evening_8k(mkt, r"2\.02" if items == "2.02" else r".") & tier_mask(mkt, tier)


def s_cfo_buy(mkt, tier, floor):
    """An open-market share purchase by the company's finance chief (Form 4 filer with the CFO role, not a 10b5-1
    plan trade, filings that day worth `floor` dollars or more). Wang, Shin and Francis 2012 ('Are CFOs' trades
    more informative than CEOs' trades?'): CFO purchases are followed by higher returns than CEO purchases, the
    finance chief knowing the numbers best. Signal the session after the filing date (filings land after the
    close). First idea to use the filer's role."""
    def build():
        ins = pd.read_csv(_sec_dir() / "insider.csv.gz",
                          usecols=["ticker", "filing_date", "side", "value_usd", "roles", "plan_10b5_1"])
        ins = ins[(ins.side == "buy") & _no_plan(ins.plan_10b5_1)
                  & ins.roles.fillna("").astype(str).str.contains(r"(?:^|\|)cfo(?:\||$)", regex=True)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        V = np.zeros((mkt.T, mkt.N), dtype="float64")
        np.add.at(V, (ti[keep], ins.ticker.map(col).to_numpy()[keep]), ins.value_usd.fillna(0).to_numpy("float64")[keep])
        return V
    V = _memo(mkt, "insider_cfo_buy", build)
    return tier_mask(mkt, tier) & (V > 0) & (V >= floor)


def _cashflow_swings(mkt):
    """[T, N] float: how much a company's yearly operating cash flow swings, as the standard deviation of annual
    operating cash flow over total assets across the five latest fiscal years known that day (the yearly figure
    known today and those known 252, 504, 756 and 1,008 sessions ago; all five needed). Only companies with sales
    and a positive five-year average cash flow, so cash shells do not count as steady. Huang 2009 ('The cash flow
    volatility anomaly'): steady cash generators earn more than erratic ones."""
    def f():
        import refdata
        at = refdata.fact(mkt, "Assets")
        cf = refdata.fact(mkt, "NetCashProvidedByUsedInOperatingActivities", period="a")
        rev = refdata.fact(mkt, "revenue", period="a")
        with np.errstate(invalid="ignore", divide="ignore"):
            x = np.where(at > 0, cf / at, np.nan)
        ys = np.stack([x] + [_year_ago(x, 252 * k) for k in (1, 2, 3, 4)])
        full = np.isfinite(ys).all(axis=0)
        ys0 = np.where(full, ys, 0.0)
        sd, mean = ys0.std(axis=0), ys0.mean(axis=0)
        return np.where(full & (mean > 0) & (np.nan_to_num(rev) > 0), sd, np.nan).astype("float32")
    return _memo(mkt, "cashflow_swings", f).astype("float64")


def s_cashflow_swings(mkt, tier, k, side):
    """Each month's first session: the k companies in the tier with the steadiest yearly cash flow (side +1, to
    buy) or the most erratic (side -1, to short). See _cashflow_swings."""
    a = _cashflow_swings(mkt)
    return _top_k(-side * a, _month_firsts(mkt), tier_mask(mkt, tier) & np.isfinite(a), k)


def _earnings_season(mkt):
    """[T, N] float, filled 6 sessions before a quarterly report is due: how big that quarter usually is within the
    company's year (Chang, Hartzmark, Solomon and Soltes 2017, 'Being surprised by the unsurprising: earnings
    seasonality and stock returns': companies reporting their seasonally biggest quarter earn more around the
    report, investors under-weighting a pattern they could have looked up). Fixed before any result: quarterly net
    income from the company-accounts store (first-filed figures; the fourth quarter is the year's figure less the
    three reported quarters); each quarter ranked 1-4 within its own fiscal year (4 = biggest); score = the average
    rank of the same quarter over the five latest fiscal years whose annual report was already filed (at least
    four needed). The report is expected a year (252 sessions) after last year's report of the same quarter (its
    results 8-K, else the filing itself). The paper ranks over 20 quarters; ranking inside each year is used here
    so that plain growth does not look like a season."""
    def f():
        import refdata
        d = refdata.facts_table("NetIncomeLoss")
        col = {c: i for i, c in enumerate(mkt.cols)}
        d = d[d.ticker.isin(col)].copy()
        d["start"], d["end"] = pd.to_datetime(d["start"]), pd.to_datetime(d["end"])
        span = (d["end"] - d["start"]).dt.days
        first = lambda x: x.sort_values("filed").drop_duplicates(["ticker", "end"], keep="first")
        q = first(d[(span >= 75) & (span <= 105)])[["ticker", "start", "end", "filed", "val"]]
        fy = first(d[(span >= 340) & (span <= 380)])[["ticker", "start", "end", "filed", "val"]]
        ev = filings_8k(mkt, r"2\.02")
        dd = mkt.dates.values.astype("datetime64[D]")
        day = lambda x: np.searchsorted(dd, np.asarray(x, dtype="datetime64[D]"), side="left")
        out = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        qs = {k: g.sort_values("end") for k, g in q.groupby("ticker")}
        for tk, years in fy.groupby("ticker"):
            if tk not in qs:
                continue
            qq, n = qs[tk], col[tk]
            hits = np.flatnonzero(ev[:, n])
            ranks, known, rows = [], [], []                     # per fiscal year, oldest first
            for y in years.sort_values("end").itertuples():
                three = qq[(qq.start >= y.start - pd.Timedelta(days=7)) & (qq.end <= y.end - pd.Timedelta(days=60))]
                if len(three) != 3 or not np.isfinite(three.val).all() or not np.isfinite(y.val):
                    continue
                vals = np.append(three.val.to_numpy("float64"), y.val - three.val.sum())
                ranks.append(pd.Series(vals).rank().to_numpy())
                known.append(int(refdata._known_from(mkt, pd.Series([y.filed]))[0]))
                ends = list(three.end) + [y.end]
                filed = list(three.filed) + [y.filed]
                for pos in range(4):
                    lo, hi = int(day(ends[pos])), int(refdata._known_from(mkt, pd.Series([filed[pos]]))[0])
                    h = hits[(hits > lo) & (hits <= hi)]         # results 8-K between the quarter's end and its filing
                    rows.append((pos, int(h[-1]) if len(h) else hi - 1))
            if len(ranks) < 4:
                continue
            ranks, known = np.array(ranks), np.array(known)
            for pos, ann in rows:
                t = ann + 252 - 6
                if t >= mkt.T or t < 0:
                    continue
                use = np.flatnonzero(known < t)[-5:]
                if len(use) >= 4:
                    out[t, n] = ranks[use, pos].mean()
        return out
    return _memo(mkt, "earnings_season", f).astype("float64")


def s_earnings_season(mkt, tier, thr):
    """Six sessions before a quarterly report is due, when that quarter has on average ranked `thr` or higher (4 =
    always the biggest of the company's four) over the last five fiscal years: buy the next open. See
    _earnings_season."""
    return (np.nan_to_num(_earnings_season(mkt), nan=0.0) >= thr) & tier_mask(mkt, tier)


def _holiday_tape(mkt):
    """[T] bool: the session lies in holiday tape, meaning within 2 sessions before or after a US market holiday (a
    weekday with no session) or an early close (3 July ahead of a weekday holiday, the Friday after Thanksgiving,
    24 December), the early-close day included. Weekly study inbox W2026-12-25-1. Worked out here from the panel's
    own dates; the exchange publishes the calendar years ahead, so nothing in it is hindsight. The last sessions
    of the panel only see holidays the panel already spans (plus the fixed 24 December rule)."""
    d = mkt.dates.values.astype("datetime64[D]")
    T = len(d)
    band = np.zeros(T, bool)
    gap = np.r_[np.busday_count(d[:-1], d[1:]) > 1, False]           # a holiday sits between session i and i+1
    for i in np.flatnonzero(gap):
        band[max(0, i - 1):i + 3] = True                             # two sessions before, two after
    for i, ts in enumerate(mkt.dates):
        early = ((ts.month == 12 and ts.day == 24) or (ts.month == 7 and ts.day == 3 and gap[i])
                 or (ts.month == 11 and ts.dayofweek == 4 and 23 <= ts.day <= 29 and i > 0 and gap[i - 1]))
        if early:
            band[max(0, i - 2):i + 3] = True
    return band


def _outside_holiday_tape(mkt, sig):
    """Drop signals whose entry (the next session's open) falls in holiday tape."""
    entry = np.r_[_holiday_tape(mkt)[1:], False]
    return sig & ~entry[:, None]


def s_follow_long_noholiday(mkt, tier, thr):
    return _outside_holiday_tape(mkt, s_follow_long(mkt, tier, thr))


def s_gap_hold_noholiday(mkt, tier, g):
    return _outside_holiday_tape(mkt, s_gap_hold(mkt, tier, g))


def s_gap_hold_follow_noholiday(mkt, tier, g):
    return _outside_holiday_tape(mkt, s_gap_hold_follow(mkt, tier, g))


def s_rsplit_cheap_borrow(mkt, tier, f):
    """Weekly study W2027-01-01-1 (pre-stated conditional trial): a reverse split takes effect AND IBKR's real borrow
    fee at that day's close is known and under 100% a year (a cheap borrow = the short is not crowded). Short the
    next open. The idea's second leg, lendable shares of at least 10x the stake, cannot be tested on history: the
    fee history (Dec 2021 on, ~1,260 names) has no shares column, and the nightly files with one start Dec 2026."""
    with np.errstate(invalid="ignore"):
        cheap = real_fee_panel(mkt) < 1.0                 # NaN (fee unknown) compares False: no trade
    return s_reverse_split(mkt, tier, f) & cheap


def s_breadth_thrust(mkt, tier, k):
    """Zweig breadth thrust on the panel: the 10-session average share of advancing stocks (main tier) rises from
    under 40% to over 61.5% within 10 sessions. On the first such day in 60 sessions buy the k main-tier stocks with
    the best 60-session return (leaders of a broad new upswing)."""
    up = day_ret(mkt) > 0
    m = mkt.main & np.isfinite(day_ret(mkt))
    share = (up & m).sum(axis=1) / np.maximum(m.sum(axis=1), 1)
    ema = pd.Series(share).rolling(10).mean()
    low10 = ema.rolling(10).min()
    thrust = ((ema > 0.615) & (low10 < 0.40)).to_numpy()
    rows, last = [], -999
    for t in np.flatnonzero(thrust):
        if t - last > 60:
            rows.append(t)
            last = t
    c = mkt.df["close"]
    mom = (c / c.shift(60) - 1).to_numpy("float64")
    return _top_k(mom, np.array(rows, dtype=int), tier_mask(mkt, tier) & np.isfinite(mom), k)


def s_up_streak(mkt, tier, n):
    """A stock closes higher `n`+ sessions running (first day the streak reaches n), with today's volume above its
    20-day average: buy the next open (streaks of steady buying signal persistent demand; tests whether it
    continues)."""
    def build():
        up = day_ret(mkt) > 0
        st = np.zeros(up.shape, dtype="int32")
        for t in range(1, up.shape[0]):
            st[t] = np.where(up[t], st[t - 1] + 1, 0)
        return st
    streak = _memo(mkt, "up_streak", build)
    with np.errstate(invalid="ignore"):
        vol_ok = np.nan_to_num(vol_ratio(mkt)) >= 1.0
    return (streak == n) & vol_ok & tier_mask(mkt, tier)


def s_crash_reclaim(mkt, tier, fall):
    """A stock that fell `fall`+ from its 252-session high closes above its 200-day average for the first time in
    120 sessions, on 1.5x volume: buy the next open (a broken stock's first reclaim of its long trend line marks the
    end of forced selling)."""
    c = mkt.df["close"]
    ma = c.rolling(200, min_periods=180).mean()
    hi = c.rolling(252, min_periods=240).max()
    deep = (c.rolling(60, min_periods=40).min() / hi.shift(0)) <= (1 - fall)
    above = (c > ma)
    prior_below = (above.astype("float32").where(ma.notna()).shift(1).rolling(120, min_periods=110).max() == 0)
    with np.errstate(invalid="ignore"):
        vol_ok = np.nan_to_num(vol_ratio(mkt)) >= 1.5
    ev = (above & prior_below & deep).to_numpy() & vol_ok
    return ev & tier_mask(mkt, tier)


def _first_day(mkt):
    fin = np.isfinite(mkt.c)
    first = np.where(fin.any(0), fin.argmax(0), mkt.T)
    first = np.where(first < 300, mkt.T, first)          # listed before the panel's first year: age unknown
    return first


def s_quiet_period(mkt, tier, day):
    """Session `day` after a stock's first trading day (IPO), ahead of the 25-day research quiet period's end, when
    the underwriters' analysts start coverage, nearly always with buy ratings: buy the next open (Bradley, Jordan
    and Ritter 2003)."""
    first = _first_day(mkt)
    t = np.arange(mkt.T)[:, None]
    return (t - first[None, :] == day) & tier_mask(mkt, tier)


def s_s8_young(mkt, tier):
    """A Form S-8 (registration of employee plan shares) at a company that started trading 20-250 sessions ago,
    known the session after filing: short the next open (staff and early holders gain freely saleable stock)."""
    ev = sec_forms(mkt, r"^S-8$")
    first = _first_day(mkt)
    t = np.arange(mkt.T)[:, None]
    age = t - first[None, :]
    return ev & (age >= 20) & (age <= 250) & tier_mask(mkt, tier)


def s_rs_crash_day(mkt, tier, spy_drop):
    """On a day the S&P 500 ETF falls `spy_drop`+, a stock closes up 3%+ on 1.5x its usual volume: buy the next open
    (buyers who step in against a market rout reveal strong private demand)."""
    spy = mkt.df["close"]["SPY"]
    down = (spy.pct_change() <= -spy_drop).to_numpy(bool)[:, None]
    with np.errstate(invalid="ignore"):
        up = (np.nan_to_num(day_ret(mkt)) >= 0.03) & (np.nan_to_num(vol_ratio(mkt)) >= 1.5)
    return down & up & tier_mask(mkt, tier)


def s_down_resilience(mkt, tier, k):
    """Each month's first session: buy the k stocks with the best average return on the S&P 500 ETF's down days over
    the last 120 sessions (40+ such days), i.e. the lowest downside sensitivity (defensive demand persists)."""
    spy = mkt.df["close"]["SPY"].pct_change()
    r = mkt.df["close"].pct_change()
    dn = (spy < 0)
    rd = r.where(dn.to_numpy()[:, None].repeat(r.shape[1], axis=1))
    score = rd.rolling(120, min_periods=40).mean().to_numpy("float64")
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    return _top_k(score, first, tier_mask(mkt, tier) & np.isfinite(score), k)


def s_month_end_losers(mkt, tier, k):
    """Each month's second-to-last session: buy the k worst performers of the month so far (from the previous month's
    last close) among liquid stocks (month-end fund selling and window dressing push losers down, and they bounce
    once the new month's money arrives)."""
    c = mkt.df["close"]
    mo = mkt.dates.to_period("M").to_numpy()
    last = np.flatnonzero(np.r_[mo[1:] != mo[:-1], True])          # last session of each month
    rows = last[last >= 1] - 1                                        # the session before it
    prev_last = np.r_[-1, last[:-1]]
    score = np.full(mkt.c.shape, np.nan)
    for r, p in zip(rows, prev_last[last >= 1]):
        if p >= 0:
            with np.errstate(invalid="ignore", divide="ignore"):
                score[r] = -(mkt.c[r] / mkt.c[p] - 1)
    return _top_k(score, rows, tier_mask(mkt, tier) & np.isfinite(score), k)


def s_momentum_acceleration(mkt, tier, k):
    """Each month's first session: buy the k stocks with the largest rise in momentum, last 126-session return minus
    the 126 sessions before that, among stocks up over the last 126 sessions (Chen and Yu: accelerating winners
    keep going)."""
    c = mkt.df["close"]
    r1 = (c / c.shift(126) - 1).to_numpy("float64")
    r0 = (c.shift(126) / c.shift(252) - 1).to_numpy("float64")
    score = r1 - r0
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    ok = tier_mask(mkt, tier) & np.isfinite(score) & (np.nan_to_num(r1) > 0) & (np.abs(np.nan_to_num(score)) < 5)
    return _top_k(score, first, ok, k)


def s_earn_gapup_from_low(mkt, tier, gap_min):
    """A results 8-K (item 2.02) day on which the stock gaps up `gap_min`+ at the open while its prior close was within
    10% of its 252-session low, and closes above the open: buy the next open (a first good report from the lows
    starts a turnaround that analysts are slow to price)."""
    ev = filings_8k(mkt, r"2\.02")
    ev_prev = np.zeros_like(ev); ev_prev[1:] = ev[:-1]
    c = mkt.df["close"]
    lo = c.rolling(252, min_periods=240).min().shift(1).to_numpy("float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        near_low = prev_close(mkt) / lo <= 1.10
        g = np.nan_to_num(gap(mkt)) >= gap_min
        held = mkt.c > mkt.o
    return (ev | ev_prev) & near_low & g & held & tier_mask(mkt, tier)


def s_close_spike_nonews(mkt, tier, jump):
    """A stock jumps `jump`+ on 5x its usual volume and closes within 3% of the day's high, with no 8-K that day or the
    day before and not already up 50% over 20 sessions: short the next open (a news-less closing ramp in a thin
    stock is usually promotion or a squeeze that reverses)."""
    news = filings_8k(mkt, r".+")
    news_prev = np.zeros_like(news); news_prev[1:] = news[:-1]
    c20 = mkt.df["close"].shift(20).to_numpy("float64")
    with np.errstate(invalid="ignore", divide="ignore"):
        big = (np.nan_to_num(day_ret(mkt)) >= jump) & (np.nan_to_num(vol_ratio(mkt)) >= 5)
        at_high = mkt.c >= 0.97 * mkt.h
        not_run = np.nan_to_num(prev_close(mkt) / c20, nan=9) < 1.5
    return big & at_high & not_run & ~news & ~news_prev & tier_mask(mkt, tier)


def s_low_turnover_momentum(mkt, tier, k):
    """Each month's first session: among the 100 best 12-1 month performers, buy the k with the lowest share turnover
    proxy (60-session average dollar volume relative to its own 252-session average): winners nobody is chasing yet
    (Lee and Swaminathan 2000: low-volume winners keep winning longer)."""
    c = mkt.df["close"]
    mom = (c.shift(21) / c.shift(252) - 1).to_numpy("float64")
    dv = pd.DataFrame(mkt.c * mkt.v)
    rel = (dv.rolling(60, min_periods=50).mean() / dv.rolling(252, min_periods=200).mean()).to_numpy("float64")
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    base = tier_mask(mkt, tier) & np.isfinite(mom) & np.isfinite(rel) & (np.nan_to_num(mom) > 0)
    top = _top_k(mom, first, base, 100)
    return _top_k(-rel, first, top, k)


def s_intraday_reversal(mkt, tier, k):
    """Each week's first session: buy the k stocks with the most negative summed open-to-close (intraday) log
    returns over the last 20 sessions whose overnight returns over the same span were positive (Lou, Polk and
    Skouras 2019: the intraday leg of the tug of war mean-reverts)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        intra = pd.DataFrame(np.log(mkt.c / mkt.o))
        on = pd.DataFrame(np.log(mkt.o / prev_close(mkt)))
    si = intra.rolling(20, min_periods=18).sum().to_numpy("float64")
    so = on.rolling(20, min_periods=18).sum().to_numpy("float64")
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    ok = tier_mask(mkt, tier) & np.isfinite(si) & (np.nan_to_num(so) > 0) & (np.abs(np.nan_to_num(si)) < 1.0)
    return _top_k(-si, first, ok, k)


def s_low_skew(mkt, tier, k):
    """Each month's first session: buy the k stocks with the most negative skewness of daily returns over the last
    120 sessions (100+ valid), among stocks up over that span (Boyer, Mitton and Vorkink 2010: investors overpay for
    right-skewed stocks, so left-skewed ones are cheap)."""
    r = mkt.df["close"].pct_change()
    sk = r.rolling(120, min_periods=100).skew().to_numpy("float64")
    c = mkt.df["close"]
    up = (c / c.shift(120) - 1).to_numpy("float64") > 0
    mo = mkt.dates.to_period("M").to_numpy()
    first = np.flatnonzero(np.r_[True, mo[1:] != mo[:-1]])
    return _top_k(-sk, first, tier_mask(mkt, tier) & np.isfinite(sk) & up, k)


def s_close_location(mkt, tier, k):
    """Each week's first session: buy the k stocks whose closes sat highest in their daily ranges over the last 20
    sessions (average of (close - low) / (high - low), ranges of 1%+ only), among stocks up over those 20 sessions
    (persistent buying into the close)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        rng = mkt.h - mkt.l
        clv = np.where(rng / mkt.c >= 0.01, (mkt.c - mkt.l) / rng, np.nan)
    score = pd.DataFrame(clv).rolling(20, min_periods=15).mean().to_numpy("float64")
    c = mkt.df["close"]
    up = (c / c.shift(20) - 1).to_numpy("float64") > 0
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    return _top_k(score, first, tier_mask(mkt, tier) & np.isfinite(score) & up, k)


def s_low_vol(mkt, tier, k):
    """Each week's first session: buy the k stocks with the lowest 60-session volatility of daily returns, among
    stocks with 60 sessions of history (the low-volatility anomaly: Ang et al. 2006, Baker et al. 2011)."""
    c = mkt.df["close"]
    vol = c.pct_change().rolling(60, min_periods=55).std().to_numpy("float64")
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    return _top_k(-vol, first, tier_mask(mkt, tier) & np.isfinite(vol) & (vol > 0), k)


def s_followon_discount(mkt, tier, drop):
    """A priced follow-on offering (424B4 final prospectus) at a company that has traded for 120+ sessions, on a
    filing day when the stock closed down `drop`+ (the offer discount): buy the next open (prices tend to recover
    the discount once the deal is placed; Corwin 2003)."""
    ev = sec_forms(mkt, r"424B4")
    c = mkt.c
    traded = np.zeros_like(ev)
    traded[121:] = np.isfinite(c[:-121])
    with np.errstate(invalid="ignore", divide="ignore"):
        r1 = np.full_like(c, np.nan)
        r1[1:] = c[1:] / c[:-1] - 1
    # the event row is the session after filing; the filing-day move is the previous row's return
    fd = np.full_like(c, np.nan)
    fd[1:] = r1[:-1]
    return ev & traded & (fd <= -drop) & tier_mask(mkt, tier)


def _shift_rows(a, k):
    out = np.zeros_like(a)
    out[k:] = a[:-k]
    return out


def s_upsized_ipo(mkt, tier, lag):
    """An IPO upsized at pricing (S-1MEF: a short form that adds shares to an IPO registration, a sign of strong
    demand), at a company with no trading history 20 sessions before the filing: buy `lag` sessions after the filing
    is known, once the stock has a trading record (strong-demand IPOs keep drifting up as coverage starts)."""
    ev = sec_forms(mkt, r"S-1MEF|F-1MEF")
    c = mkt.c
    fresh = np.zeros_like(ev)
    fresh[20:] = ~np.isfinite(c[:-20])
    fresh[:20] = True
    return _shift_rows(ev & fresh, lag) & tier_mask(mkt, tier)


def s_foreign_ipo(mkt, tier, lag):
    """A foreign issuer's IPO (final prospectus 424B4 at a company that filed an F-1 in the 250 sessions before, with
    no trading history 20 sessions before the 424B4): short `lag` sessions after the prospectus is known (small foreign
    IPOs are often thinly floated and fade once early buyers and insiders sell)."""
    p = sec_forms(mkt, r"424B4")
    f1 = sec_forms(mkt, r"F-1")
    c = mkt.c
    cs = np.cumsum(f1, axis=0)
    rec = cs.copy()
    rec[250:] = cs[250:] - cs[:-250]
    fresh = np.zeros_like(p)
    fresh[20:] = ~np.isfinite(c[:-20])
    fresh[:20] = True
    return _shift_rows(p & (rec > 0) & fresh, lag) & tier_mask(mkt, tier)


def s_newsless_reversal(mkt, tier, k):
    """Each week's first session: buy the k worst 5-session performers that filed no 8-K in those 5 sessions (moves
    without news tend to reverse; moves with news tend to drift)."""
    c = mkt.df["close"]
    r5 = (c / c.shift(5) - 1).to_numpy("float64")
    any8k = filings_8k(mkt, r".+")
    news5 = pd.DataFrame(any8k.astype("float32")).rolling(5, min_periods=1).sum().to_numpy() > 0
    wk = mkt.dates.to_period("W").to_numpy()
    first = np.flatnonzero(np.r_[True, wk[1:] != wk[:-1]])
    mask = tier_mask(mkt, tier) & np.isfinite(r5) & ~news5
    return _top_k(-r5, first, mask, k)


def _since_last_results(mkt):
    """[T, N] sessions since the latest results 8-K (item 2.02) known by each close, and how many such filings so
    far (np.inf / 0 before the first)."""
    def f():
        ev = filings_8k(mkt, r"2\.02")
        T, N = ev.shape
        since = np.full((T, N), np.inf, dtype="float32"); cnt = np.zeros((T, N), dtype="int16")
        last = np.full(N, -1); c = np.zeros(N, dtype="int16")
        for t in range(T):
            hit = ev[t]
            last[hit] = t; c[hit] += 1
            ok = last >= 0
            since[t, ok] = t - last[ok]; cnt[t] = c
        return since, cnt
    return _memo(mkt, "since_2_02", f)


def s_earnings_premium(mkt, tier, lead):
    """About `lead` sessions before the next quarterly results are due (58 - lead sessions after the latest results
    8-K, for companies with 4+ results filings): buy the next open; hold through the expected report (Frazzini and
    Lamont's earnings announcement premium)."""
    since, cnt = _since_last_results(mkt)
    return (since == 58 - lead) & (cnt >= 4) & tier_mask(mkt, tier)


def s_late_results(mkt, tier, late):
    """A company with 4+ results filings that has filed none for `late` sessions since its last (a regular quarter
    is about 63): short the next open (late reports often hide trouble)."""
    since, cnt = _since_last_results(mkt)
    return (since == late) & (cnt >= 4) & tier_mask(mkt, tier)


def s_friday_results_drift(mkt, tier, gap):
    """A results 8-K (item 2.02) known by a Friday close (Thursday after-hours or Friday filings) and the stock closed
    `gap`+ up on that Friday: buy Monday's open (DellaVigna and Pollet 2009: Friday news gets less attention, so a
    smaller first reaction and more drift)."""
    ev = filings_8k(mkt, r"2\.02")
    fri = (mkt.dates.dayofweek == 4)
    return ev & fri[:, None] & (np.nan_to_num(day_ret(mkt)) >= gap) & tier_mask(mkt, tier)


def s_preannounce_drop(mkt, tier, drop):
    """An out-of-cycle results 8-K (item 2.02 filed 15-45 sessions after the previous one, for companies with 4+
    results filings: a pre-announcement or mid-quarter update) and the stock closed `drop`+ down that day: short
    the next open (negative pre-announcements drift down; Soffer, Thiagarajan and Walther 2000)."""
    ev = filings_8k(mkt, r"2\.02")
    since, cnt = _since_last_results(mkt)
    prev = np.vstack([np.full((1, mkt.N), np.inf, dtype="float32"), since[:-1]])
    early = (prev >= 15) & (prev <= 45) & (cnt >= 5)
    return ev & early & (np.nan_to_num(day_ret(mkt)) <= -drop) & tier_mask(mkt, tier)


def s_issuer_tender(mkt, tier):
    """An issuer tender offer for its own shares (Schedule TO-I original, amendments excluded; fund and bank names
    dropped so closed-end fund repurchases don't count), known the session after filing: buy the next open
    (a company buying back stock at a premium signals it thinks the shares are cheap)."""
    return sec_forms(mkt, r"SC TO-I", drop_holder_names=True) & tier_mask(mkt, tier)


def s_resale_effective(mkt, tier, lookback):
    """A registration goes effective (SEC EFFECT notice) at a company that filed an S-1 in the `lookback` sessions
    before and had traded for 120+ sessions before that S-1 (so it is a resale or follow-on, not an IPO): short the
    next open (PIPE and warrant shares become free to sell)."""
    eff = sec_forms(mkt, r"EFFECT")
    s1 = sec_forms(mkt, r"S-1")
    c = mkt.c
    traded = np.zeros_like(s1)
    traded[120:] = np.isfinite(c[:-120])
    s1_old = s1 & traded
    cs = np.cumsum(s1_old, axis=0)
    recent = cs.copy()
    recent[lookback:] = cs[lookback:] - cs[:-lookback]
    prior = np.zeros_like(recent)
    prior[1:] = recent[:-1]
    return eff & (prior > 0) & tier_mask(mkt, tier)


def s_insider_sell_cluster(mkt, tier, n, window):
    """n+ open-market insider SALE filings (Form 4, excluding 10b5-1 plans) in `window` sessions at a stock that has
    risen 30%+ over 60 sessions; signal the session after the filing that completes the cluster."""
    def build():
        d = _sec_dir()
        ins = pd.read_csv(d / "insider.csv.gz", usecols=["ticker", "filing_date", "side", "filings", "plan_10b5_1"])
        ins = ins[(ins.side == "sell") & _no_plan(ins.plan_10b5_1)]
        col = {c: i for i, c in enumerate(mkt.cols)}
        ins = ins[ins.ticker.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, pd.to_datetime(ins.filing_date).values.astype("datetime64[D]"), side="right")
        keep = ti < mkt.T
        F = np.zeros((mkt.T, mkt.N), dtype="float32")
        np.add.at(F, (ti[keep], ins.ticker[keep].map(col).to_numpy()), ins.filings[keep].to_numpy("float32"))
        return F
    F = _memo(mkt, "insider_sell_filings", build)
    roll = pd.DataFrame(F).rolling(window, min_periods=1).sum().to_numpy()
    prev = np.vstack([np.zeros((1, mkt.N)), roll[:-1]])
    c = mkt.df["close"]
    r60 = (c / c.shift(60) - 1).to_numpy("float64")
    return tier_mask(mkt, tier) & (roll >= n) & (prev < n) & (F > 0) & (_with(r60) >= 0.3)


def s_turn_of_month_momentum(mkt, tier, k):
    """On the second-to-last trading day of each month, buy the k tier stocks with the best 6-month gain that also
    closed within 5% of their 20-day high (fresh inflows at the turn of the month go to the leaders)."""
    d = pd.Series(mkt.dates)
    last = (d.dt.month != d.shift(-1).dt.month).to_numpy()
    rows = np.flatnonzero(np.roll(last, -1) & ~last)
    c = mkt.df["close"]
    rs = (c / c.shift(126) - 1).to_numpy("float64")
    near = (c >= 0.95 * c.rolling(20, min_periods=15).max()).to_numpy(bool)
    return _top_k(rs, rows, tier_mask(mkt, tier) & near, k)


def s_rsplit_weak_mkt(mkt, tier, f):
    """News tracker idea N-reverse_split-spy_trend: a reverse split takes effect while SPY closes below its
    20-day average (weak tape: distressed issuers get no bid)."""
    j = int(np.flatnonzero(np.asarray(mkt.cols) == "SPY")[0])
    spy = pd.Series(mkt.c[:, j])
    weak = (spy < spy.rolling(20).mean()).to_numpy()
    return s_reverse_split(mkt, tier, f) & weak[:, None]


class IntradayGapEntry(Family):
    """James 6 Dec 22:07: enter during the day when the opportunity shows, instead of waiting for the next open
    (especially longs). Tested where 5-minute history exists: each day's 60 biggest opening gappers (intraday.py,
    2017 on). A gap-up long is entered at the close of the 5-minute bar ending at a fixed time (12:00, 14:00 or
    15:30 New York) if by then it is above its open, in the top 30% of the day's range so far, and has traded 3x
    its normal daily volume pro rata to the time of day (bars elapsed / 78). Exit at the close of the hold-th
    session counting the entry day. Costs: IBKR Tiered at the raw price plus the tier's spread on both sides."""
    TIMES = {"12:00": 29, "14:00": 53, "15:30": 71}

    def rule(self, tier, p):
        return Rule(side=1, hold=int(p["hold"]), stop=None, target=None, slip=SLIP[tier], borrow=0.0)

    def _pool(self, mkt, tier, p):
        def build():
            import intraday
            from engine import fees_pct
            cands = intraday.candidates(mkt)
            bars = intraday.load_bars(mkt, cands)
            t = cands["ti"].to_numpy(); n = cands["ni"].to_numpy()
            pc = mkt.df["rclose"].shift(1).to_numpy("float64")[t, n]          # raw prior close
            o_raw = bars[:, 0, 0]
            g = o_raw / pc - 1
            k = self.TIMES[p["at"]]
            hi = np.nanmax(bars[:, :k + 1, 1], axis=1); lo = np.nanmin(bars[:, :k + 1, 2], axis=1)
            last = bars[:, k, 3]
            vol = np.nansum(bars[:, :k + 1, 4], axis=1)
            adv = intraday._avg_raw_volume(mkt)[t, n]
            prev_tier = tier_mask(mkt, tier)[np.maximum(t - 1, 0), n]
            ok = (prev_tier & (g >= p["g"]) & (last > o_raw) & (hi > lo)
                  & ((last - lo) / np.where(hi > lo, hi - lo, np.nan) >= 0.7)
                  & (vol >= 3.0 * adv * (k + 1) / 78) & np.isfinite(last))
            t, n, last = t[ok], n[ok], last[ok]
            H = int(p["hold"])
            x = np.minimum(t + H - 1, mkt.T - 1)
            days = (x - t + 1).astype(float)
            fac = mkt.c[t, n] / mkt.rc[t, n]                                   # raw -> adjusted on day t
            entry = last * fac
            exit_px = mkt.c[x, n]
            # if the stock stops trading, exit at its last close
            for j in np.flatnonzero(~np.isfinite(exit_px)):
                col = mkt.c[t[j]:x[j] + 1, n[j]]; f = np.flatnonzero(np.isfinite(col))
                exit_px[j] = col[f[-1]] if len(f) else np.nan; days[j] = f[-1] + 1 if len(f) else 1
            gross = exit_px / entry - 1
            net = gross - fees_pct(last) - 2 * SLIP[tier]
            df = pd.DataFrame({"ti": t - 1, "ni": n, "entry_date": mkt.dates[t], "sym": mkt.cols[n],
                               "gross": gross, "net": net, "days": days})
            return df[np.isfinite(df["net"]) & (df["gross"].abs() < 3)].sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, ("intraday_gap_entry", tier, p["g"], p["at"], p["hold"]), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        return random_benchmark(mkt, grp, self.rule(tier, p), tier_mask(mkt, tier), draws)


class IntradayGapFade(Family):
    """From James's Alphanume repo (7 Dec, Premarket Trading): short the morning's gappers into the open and cover
    the same afternoon, so there is no overnight borrow. Rebuilt on our 5-minute history of each day's 60 biggest
    opening gappers (intraday.py, 2017 on) with a fixed rule instead of their paid model: the stock opens `g`+
    above the prior close and was in the tier the day before; short at the open of the first 5-minute bar, cover
    at the close of the bar ending at `cover` New York time. No stop (as in their bot). Costs: IBKR Tiered at the
    raw price, the tier's spread on both sides, and a 1% locate fee per trade (their bot skips locates above 5%)."""
    TIMES = {"12:00": 29, "14:00": 53}
    LOCATE = 0.01

    def rule(self, tier, p):
        return Rule(side=-1, hold=1, stop=None, target=None, slip=SLIP[tier], borrow=0.0)

    def _pool(self, mkt, tier, p):
        def build():
            import intraday
            from engine import fees_pct
            cands = intraday.candidates(mkt)
            bars = intraday.load_bars(mkt, cands)
            t = cands["ti"].to_numpy(); n = cands["ni"].to_numpy()
            pc = mkt.df["rclose"].shift(1).to_numpy("float64")[t, n]
            o_raw = bars[:, 0, 0]
            g = o_raw / pc - 1
            k = self.TIMES[p["cover"]]
            last = bars[:, k, 3]
            for j in np.flatnonzero(~np.isfinite(last)):                    # no print in that bar: last earlier close
                col = bars[j, :k + 1, 3]; ok = np.flatnonzero(np.isfinite(col))
                last[j] = col[ok[-1]] if len(ok) else np.nan
            prev_tier = tier_mask(mkt, tier)[np.maximum(t - 1, 0), n]
            ok = prev_tier & (g >= p["g"]) & np.isfinite(last) & np.isfinite(o_raw) & (o_raw >= 2)
            t, n, last, o_raw = t[ok], n[ok], last[ok], o_raw[ok]
            gross = -(last / o_raw - 1)
            net = gross - fees_pct(o_raw) - 2 * SLIP[tier] - self.LOCATE
            df = pd.DataFrame({"ti": t - 1, "ni": n, "entry_date": mkt.dates[t], "sym": mkt.cols[n],
                               "gross": gross, "net": net, "days": 1.0})
            return df[np.isfinite(df["net"])].sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, ("intraday_gap_fade", tier, p["g"], p["cover"]), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        return random_benchmark(mkt, grp, self.rule(tier, p), tier_mask(mkt, tier), draws)


class IntradayModelEntry(Family):
    """James 6 Dec 22:39: intraday entry triggered by conditions, not the clock (intraday_model.py). Long-only."""

    def rule(self, tier, p):
        return Rule(side=1, hold=int(p["hold"]), stop=None, target=None, slip=SLIP[tier], borrow=0.0)

    def trades(self, mkt, tier, p, lo, hi):
        import intraday_model as im
        e = im.entries(mkt, int(p["hold"]), float(p["thr"]))
        want_small = tier == "small"
        e = e[(e["small"] > 0) == want_small]
        df = pd.DataFrame({"ti": e["t"].to_numpy() - 1, "ni": e["n"].to_numpy(), "entry_date": mkt.dates[e["t"].to_numpy()],
                           "sym": mkt.cols[e["n"].to_numpy()], "gross": e["gross"].to_numpy(), "net": e["net"].to_numpy(),
                           "days": float(p["hold"])})
        df = df[np.isfinite(df["net"]) & (df["gross"].abs() < 3)]
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.sort_values("entry_date").reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        return random_benchmark(mkt, grp, self.rule(tier, p), tier_mask(mkt, tier), draws)


class SwitchBook(Family):
    """Strategy switcher book (switchbook.py): 24 already-gated long and short parts, each switched on only in the
    market bands where it paid on EARLIER years (shrunk band averages), max trades a day, one idea."""

    def rule(self, tier, p):
        return Rule(side=1, hold=10, stop=None, target=None, slip=SLIP[tier], borrow=0.0)

    def trades(self, mkt, tier, p, lo, hi):
        import switchbook
        df = switchbook.book(mkt, p["thr"], tuple(p["layers"].split("+")), p["max_day"],
                             score=p.get("score", "mean"), gate=p.get("gate", False), refit=p.get("refit", "year"),
                             mom_days=p.get("mom_days", 0), n_min=p.get("n_min", 0),
                             hold_block=p.get("hold_block", False), exit_off=p.get("exit_off", "none"),
                             open_chk=p.get("open_chk", "none"), open_x=p.get("open_x", 0.05),
                             open_rank=p.get("open_rank", "none"), open_w=p.get("open_w", 1.0),
                             take=p.get("take", "none"), take_m=p.get("take_m", 2.0),
                             short_stop=p.get("short_stop", 0.0), max_fee=p.get("max_fee", 0.0),
                             extra=p.get("extra", "none"))
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        import switchbook
        return switchbook.random_for(mkt, grp, draws)


class RareLongBook(Family):
    """One pooled book of rare-event longs, counted as ONE idea. Parts chosen by a rule stated before the run:
    every long family in the ledger that cleared the +0.5% pass mark and stopped ONLY at "too few trades". Each
    part trades on its own walk-forward settings for the year (switchbook.pool with these parts), so nothing is
    re-tuned here. No switching, no cap on trades a day."""
    PARTS = (("gap_hold_long", "main"), ("forward_split_long", "main"), ("russell_climbers_long", "main"),
             ("lev_etf_panic_long", "main"), ("washout_leaders_bull_long", "main"),
             ("lev_etf_trend_dip_long", "main"), ("lev_etf_trend_dip_long", "small"),
             ("new_boss_turnaround_long", "main"), ("new_boss_turnaround_long", "small"))

    def rule(self, tier, p):
        return Rule(side=1, hold=20, stop=None, target=None, slip=SLIP[tier], borrow=0.0)

    def trades(self, mkt, tier, p, lo, hi):
        import switchbook
        df = switchbook.pool(mkt, parts=self.PARTS, tag="rare_long_pool")
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        import switchbook
        return switchbook.random_for(mkt, grp, draws)


class FadeBook(Family):
    """One pooled book of small-cap fade shorts, counted as ONE idea: reverse-split day, dead-cat bounce and the
    extended-hours volume gap fade, each at the settings its own walk-forward chose. Optional mania guard:
    no new shorts while big movers are following through (follow_through > guard). Starts 2017 (extended-hours
    data). The 3-slot account test caps the number of open shorts."""
    PARTS = (("reverse_split_short", {"f": 2, "hold": 5, "stop": None}),
             ("deadcat_short", {"d": 0.2, "bounce": 0.2, "hold": 10, "stop": None}))

    def _pool(self, mkt, tier, ext):
        def build():
            from engine import events, simulate
            out = []
            for name, p in self.PARTS:
                fam = BY_NAME[name]
                rule = fam.rule(tier, p)
                ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, "2017-01-03", "2100-01-01")
                tr = simulate(mkt, ti, ni, rule); tr["part"] = name
                out.append(tr)
            fam = BY_NAME["ext_volume_gap_fade_short"]
            tr = fam.trades(mkt, tier, {"entry": "open", "ext": ext, "gap": 0.10, "max_shares": None, "hold": 3,
                                        "stop": None}, "2017-01-03", None)[["entry_date", "sym", "ti", "ni", "gross", "net", "days"]].copy()
            tr["ti"] = tr["ti"] - 1; tr["part"] = "ext_volume_gap_fade_short"     # ti = day before entry, like the others
            out.append(tr)
            df = pd.concat(out, ignore_index=True)
            df["ft"] = follow_through(mkt)[np.minimum(df["ti"].to_numpy() + 1, mkt.T - 1)]
            return df.sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, ("fadebook", tier, ext), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p["ext"])
        lo = lo or DATA_START
        df = df[df["entry_date"] >= lo]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        if p["guard"] is not None:
            df = df[~(df["ft"] > p["guard"])]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        return random_benchmark(mkt, grp, self.rule(tier, p), tier_mask(mkt, tier), draws)


# ---------- 5 Dec evening: books and re-referees (audit recommendations James approved) ----------
def _sec_dir():
    """SEC data from the pipeline thread's research-data branch (sec/*.csv.gz), extracted once into the cache."""
    from data import CACHE
    d = CACHE / "sec"
    names = ("insider", "sec_8k", "shares", "tickers", "tickers_old")
    if not all((d / f"{n}.csv.gz").exists() for n in names):
        d.mkdir(parents=True, exist_ok=True)
        import datasrc
        for n in names:
            raw = datasrc.show("research-data", f"sec/{n}.csv.gz")
            if raw is None:
                raise FileNotFoundError(f"research-data:sec/{n}.csv.gz could not be read")
            (d / f"{n}.csv.gz").write_bytes(raw)
    return d


def _newsevents():
    import sys
    from pathlib import Path
    p = str(Path(__file__).resolve().parents[1] / "newsevents")
    if p not in sys.path:
        sys.path.insert(0, p)
    import news_families as nf
    import sec_events as se
    return nf, se


def _picks_by_year(ledger_path, family, tier):
    import json
    rows = [json.loads(l) for l in open(ledger_path) if l.strip()]
    rows = [r for r in rows if r["family"] == family and r["tier"] == tier and r.get("picks")]
    return {int(y): p for y, p in rows[-1]["picks"].items()}


class InsiderBuybackBook(Family):
    """One long-only book: insiders buying their own stock ($1bn+ companies), insiders buying after a 20-day fall
    ($1bn+), and companies shrinking their share count by 3%+ a year (buybacks, $3-20m/day stocks). Counted as
    ONE idea. Each part uses the settings its own walk-forward chose FOR THAT YEAR (chosen on earlier years only;
    2021's choice is used before 2021, 2025's in the holdout), so the book's test years stay out of sample."""
    NEWS_LEDGER = "/mnt/project-files/backtesting-data/2026-12-04 news history/ledger/ideas.jsonl"

    def _parts(self):
        from controls import HERE
        own = HERE / "ledger" / "ideas.jsonl"
        return (("news_insider_buy_long", "cap1bn", _picks_by_year(self.NEWS_LEDGER, "news_insider_buy_long", "main")),
                ("news_insider_buy_dip_long", "cap1bn", _picks_by_year(self.NEWS_LEDGER, "news_insider_buy_dip_long", "main")),
                ("buyback_shrink_long", "small", _picks_by_year(own, "buyback_shrink_long", "small")))

    def _masks(self, mkt):
        def f():
            nf, se = _newsevents()
            sec = _sec_dir()
            if "k8" not in nf.CTX:
                nf.CTX.update(k8=se.load_8k(sec, mkt.dates, mkt.cols), ins=se.load_insider(sec, mkt.dates, mkt.cols))
            mcap = se.shares_matrix(sec, mkt.dates, mkt.cols) * mkt.rc
            with np.errstate(invalid="ignore"):
                return {"cap1bn": mkt.main & (mcap >= 1e9), "small": mkt.small}
        return _memo(mkt, "insider_book_masks", f)

    def _pool(self, mkt):
        def build():
            from engine import events, simulate
            nf, _ = _newsevents()
            masks = self._masks(mkt)
            fams = {f.name: f for f in nf.FAMILIES}
            fams.update(BY_NAME)
            out = []
            for name, tmask, picks in self._parts():
                fam = fams[name]
                for y in range(2017, mkt.dates[-1].year + 1):
                    p = picks[min(max(y, min(picks)), max(picks))]
                    lo = pd.Timestamp(f"{y}-01-01"); hi = pd.Timestamp(f"{y + 1}-01-01")
                    if y == 2025:
                        hi = pd.Timestamp("2025-12-01")
                    if y >= 2026 or (y == 2025 and False):
                        pass
                    saved = mkt.main
                    try:
                        if tmask == "cap1bn":
                            mkt.main = masks["cap1bn"]
                        tier = "main" if tmask == "cap1bn" else "small"
                        rule = fam.rule(tier, p)
                        sig = fam.sig(mkt, tier, p)
                    finally:
                        mkt.main = saved
                    ti, ni = events(mkt, sig, rule.hold, lo.strftime("%Y-%m-%d"), hi.strftime("%Y-%m-%d"))
                    tr = simulate(mkt, ti, ni, rule)
                    tr["part"] = name; tr["pkey"] = f"{name}|{y}"; tr["hold"] = rule.hold
                    out.append(tr)
                # holdout: the latest choice
                p = picks[max(picks)]
                saved = mkt.main
                try:
                    if tmask == "cap1bn":
                        mkt.main = masks["cap1bn"]
                    tier = "main" if tmask == "cap1bn" else "small"
                    rule = fam.rule(tier, p); sig = fam.sig(mkt, tier, p)
                finally:
                    mkt.main = saved
                ti, ni = events(mkt, sig, rule.hold, "2025-12-01", "2100-01-01")
                tr = simulate(mkt, ti, ni, rule)
                tr["part"] = name; tr["pkey"] = f"{name}|holdout"; tr["hold"] = rule.hold
                out.append(tr)
            df = pd.concat(out, ignore_index=True)
            df = df.drop_duplicates(["entry_date", "sym"])        # one position per stock per day across parts
            return df.sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, "insider_book_pool", build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt)
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        from engine import Rule
        masks = self._masks(mkt)
        total = np.zeros(draws); w = 0
        for (part, hold), g in grp.groupby(["part", "hold"]):
            m = masks["small"] if part == "buyback_shrink_long" else masks["cap1bn"]
            rule = Rule(side=1, hold=int(hold), stop=None, target=None,
                        slip=SLIP["small" if part == "buyback_shrink_long" else "main"], borrow=0.0)
            total += random_benchmark(mkt, g, rule, m, draws) * len(g); w += len(g)
        return total / w


class FundamentalLongBook(Family):
    """B147: one long-only book of the four accounts-based longs that beat random on their own (14-15 Dec):
    industry momentum k=30, lowest asset growth k=30, lowest accruals k=30 (all hold 40) and SUE 3+ events (hold
    60). Settings fixed before the run (no grid, no walk-forward choice); one position per stock per day."""
    PARTS = (("industry_momentum_long", {"k": 30, "hold": 40, "stop": None}),
             ("asset_growth_long", {"k": 30, "hold": 40, "stop": None}),
             ("accruals_long", {"k": 30, "hold": 40, "stop": None}),
             ("sue_drift_long", {"z": 3, "hold": 60, "stop": None}))

    def _pool(self, mkt, tier):
        def build():
            from engine import events, simulate
            out = []
            for name, p in self.PARTS:
                fam = BY_NAME[name]
                rule = fam.rule(tier, p)
                sig = fam.sig(mkt, tier, p)
                ti, ni = events(mkt, sig, rule.hold, DATA_START, "2100-01-01")
                tr = simulate(mkt, ti, ni, rule)
                tr["part"] = name; tr["hold"] = rule.hold
                out.append(tr)
            df = pd.concat(out, ignore_index=True).drop_duplicates(["entry_date", "sym"])
            return df.sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, (getattr(self, "KEY", "fund_book_pool"), tier), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier)
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        from engine import Rule
        total = np.zeros(draws); w = 0
        for hold, g in grp.groupby("hold"):
            rule = Rule(side=1, hold=int(hold), stop=None, target=None, slip=SLIP[tier], borrow=0.0)
            total += random_benchmark(mkt, g, rule, tier_mask(mkt, tier), draws) * len(g); w += len(g)
        return total / w


class AccountsEventBook(FundamentalLongBook):
    """One long-only book of the three filing-day 'accounts are improving' events that came close on 18 Dec: tax
    expense jump (0.5% of assets, hold 60), sales turning up after 4+ falling quarters (hold 60) and earnings
    acceleration (1% of price, hold 40). Settings fixed before the run by one rule, the strictest trigger and the
    longest hold of each part's grid (no grid, no walk-forward choice); one position per stock per day."""
    KEY = "accounts_event_book_pool"
    PARTS = (("tax_momentum_long", {"thr": 0.005, "hold": 60, "stop": None}),
             ("revenue_inflection_long", {"n": 4, "hold": 60, "stop": None}),
             ("earnings_acceleration_long", {"thr": 0.01, "hold": 40, "stop": None}))


class SqueezeShortLive(Family):
    """The live paper squeeze-short rule, unchanged, re-refereed through the loop's gates with 2021 in the test
    years (audit recommendation 3). Uses src/tradebot/squeeze/rules.py and config/squeeze.yaml directly.
    Tier "small" = the rule's own universe ($3+, $5m+ traded on the event day, any size); "main" = only signals
    on stocks in the $20m+/day tier the day before entry."""

    def _cfg(self):
        import sys
        from pathlib import Path
        import yaml
        root = Path(__file__).resolve().parents[2]
        if str(root / "src") not in sys.path:
            sys.path.insert(0, str(root / "src"))
        from tradebot.squeeze import rules as R
        return R, yaml.safe_load((root / "config" / "squeeze.yaml").read_text())

    def _pool(self, mkt):
        def build():
            from engine import fees_pct
            R, cfg = self._cfg()
            f, s, trd = cfg["find"], cfg["stall"], cfg["trade"]
            c, h, o, v = mkt.c, mkt.h, mkt.o, mkt.v if hasattr(mkt, "v") else mkt.df["volume"].to_numpy("float64")
            L = f["lookback_days"]
            base = pd.DataFrame(c).rolling(L, min_periods=L).min().shift(1).to_numpy()
            with np.errstate(invalid="ignore", divide="ignore"):
                run = c / base - 1
                cand = (run >= f["event_run"]) & (c * v >= f["min_dollar_volume"]) & mkt.stock
            rows = []
            H = trd["hold_days"]
            for n in np.nonzero(cand.any(0))[0]:
                last = -10**9
                for t in np.nonzero(cand[:, n])[0]:
                    if t - last <= f["event_gap_days"]:
                        continue
                    last = t
                    if run[t, n] < f["min_run"]:
                        continue
                    ok = np.isfinite(c[:, n])
                    end = min(mkt.T, t + s["max_wait_days"] + 1)
                    cc, hh = np.nan_to_num(c[:end, n]), np.nan_to_num(h[:end, n])
                    st = R.stall_state(hh, cc, t, float(base[t, n]), float(run[t, n]), s["days_without_new_high"], s)
                    if st["status"] not in ("entered", "signal"):
                        continue
                    e = st["entry"]
                    if e >= mkt.T or not np.isfinite(o[e, n]) or o[e, n] <= 0:
                        continue
                    if not (np.isfinite(mkt.rc[e - 1, n]) and mkt.rc[e - 1, n] >= f["min_price"]):
                        continue
                    entry = float(o[e, n])
                    stop = R.stop_price(entry, st["peak"], trd)
                    exit_px, days = np.nan, 0
                    for k in range(H):
                        d = e + k
                        if d >= mkt.T or not np.isfinite(c[d, n]):
                            exit_px = float(c[d - 1, n]) if d - 1 >= e else entry; days = k; break
                        if k > 0 and o[d, n] >= stop:
                            exit_px, days = float(o[d, n]), k + 1; break
                        if h[d, n] >= stop:
                            exit_px, days = stop, k + 1; break
                        exit_px, days = float(c[d, n]), k + 1
                    if days < H and d < mkt.T and exit_px == float(c[min(d, mkt.T - 1), n]) and False:
                        pass
                    rows.append((e - 1, n, entry, exit_px, max(days, 1), stop / entry - 1))
            df = pd.DataFrame(rows, columns=["ti", "ni", "entry", "exit", "days", "stop_pct"])
            ei = df["ti"].to_numpy() + 1
            df["entry_date"] = mkt.dates[ei]; df["sym"] = mkt.cols[df["ni"].to_numpy()]
            df["gross"] = -(df["exit"] / df["entry"] - 1)
            raw = mkt.rc[df["ti"].to_numpy(), df["ni"].to_numpy()]
            raw = np.where(np.isfinite(raw) & (raw > 0), raw, df["entry"])
            borrow = trd["borrow_rate_pct_year"] / 100 * df["days"] * 1.45 / 360
            df["net"] = df["gross"] - fees_pct(raw) - 2 * SLIP["small"] - borrow
            df["main"] = mkt.main[df["ti"].to_numpy(), df["ni"].to_numpy()]
            return df.sort_values("entry_date").reset_index(drop=True)
        return _memo(mkt, "squeeze_live_pool", build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt)
        if tier == "main":
            df = df[df["main"]]
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        """Random stocks shorted the same mornings ($3+, $5m+ traded the day before), same stop % and 10-day
        cover, like the live squeeze_random sleeve."""
        from engine import fees_pct
        R, cfg = self._cfg()
        H = cfg["trade"]["hold_days"]
        dv = mkt.c * mkt.df["volume"].to_numpy("float64")
        pool_mask = mkt.stock & (np.nan_to_num(mkt.rc) >= 3) & (np.nan_to_num(dv) >= 5e6)
        if tier == "main":
            pool_mask = pool_mask & mkt.main
        rng = np.random.default_rng(23)
        ti = grp["ti"].to_numpy(); sp = grp["stop_pct"].to_numpy()
        out = np.empty(draws)
        pools = {t: np.nonzero(pool_mask[t] & np.isfinite(mkt.o[min(t + 1, mkt.T - 1)]))[0] for t in np.unique(ti)}
        for d in range(draws):
            vals = []
            for t, stp in zip(ti, sp):
                pl = pools[t]
                if not len(pl):
                    continue
                n = pl[rng.integers(len(pl))]; e = t + 1
                entry = mkt.o[e, n]; stop = entry * (1 + stp); px = entry; days = 1
                for k in range(H):
                    dd = e + k
                    if dd >= mkt.T or not np.isfinite(mkt.c[dd, n]):
                        break
                    if k > 0 and mkt.o[dd, n] >= stop:
                        px, days = mkt.o[dd, n], k + 1; break
                    if mkt.h[dd, n] >= stop:
                        px, days = stop, k + 1; break
                    px, days = mkt.c[dd, n], k + 1
                raw = mkt.rc[t, n] if np.isfinite(mkt.rc[t, n]) and mkt.rc[t, n] > 0 else entry
                vals.append(-(px / entry - 1) - fees_pct(np.array([raw]))[0] - 2 * SLIP["small"]
                            - cfg["trade"]["borrow_rate_pct_year"] / 100 * days * 1.45 / 360)
            out[d] = np.mean(vals) if vals else np.nan
        return out


class CrashOddsShort(Family):
    """Movers lab crash-odds short (B029 / B032): each day short the single in-play name ($5+) with the highest
    walk-forward crash odds P(next day -15%) (inplay.py refits the movers lab's crash tree on earlier years only),
    if the odds clear `min_odds`. Never re-short a stock while a short in it is open. Borrow per trade = the dearer
    of the flat tier rate and the per-stock estimate (borrow_est.py). v2 adds: skip days to cover > 5, no entry on
    the last session before a market holiday, 100% catastrophe stop with gap fills; odds-scaled sizing (1% at 3%
    odds to 3% at 20%+) is reported alongside, since the gates use equal $500 trades."""
    v2: bool = False

    def _odds(self, mkt):
        import inplay
        return _memo(mkt, "inplay_pdown", lambda: inplay.score_matrix(mkt, "pdown"))

    def _pool(self, mkt, tier, p):
        def build():
            from engine import Rule, events, simulate
            import borrow_est
            pdn = self._odds(mkt)
            if p.get("floor"):                    # B033: explicit $/day floor instead of the tier
                liq = (mkt.dollar_vol >= p["floor"] * 1e6).to_numpy() & mkt.stock[None, :]
            else:
                liq = mkt.main if tier == "main" else (mkt.main | mkt.small)
            elig = liq & (np.nan_to_num(mkt.rc) >= 5) & np.isfinite(pdn)
            elig &= np.nan_to_num(pdn) >= p["min_odds"]
            sig = _top_k(pdn, np.arange(mkt.T), elig, p.get("k", 1))
            if self.v2:
                ti0, ni0 = np.nonzero(sig)
                dtc = borrow_est.days_to_cover(mkt, ti0, ni0)
                e = np.minimum(ti0 + 1, mkt.T - 1)
                nxt = np.minimum(ti0 + 2, mkt.T - 1)
                d_e = mkt.dates[e].values.astype("datetime64[D]"); d_n = mkt.dates[nxt].values.astype("datetime64[D]")
                before_holiday = (ti0 + 2 < mkt.T) & (np.busday_count(d_e, d_n) > 1)
                drop = (np.nan_to_num(dtc, nan=0.0) > 5) | before_holiday
                sig[ti0[drop], ni0[drop]] = False
            if p.get("max_fee"):                    # B042: skip names whose estimated borrow fee is above the cap
                ti0, ni0 = np.nonzero(sig)
                fee0 = borrow_est.estimate(mkt, ti0, ni0)
                dear = np.nan_to_num(fee0, nan=0.0) > p["max_fee"]
                sig[ti0[dear], ni0[dear]] = False
            cls = "small" if (p.get("floor") or 20) < 20 else tier   # cheaper names: small-cap spread and borrow
            rule = Rule(side=-1, hold=p["hold"], stop=p.get("stop"), target=None, slip=SLIP[cls], borrow=0.0)
            ti, ni = events(mkt, sig, rule.hold, DATA_START, "2100-01-01")
            tr = simulate(mkt, ti, ni, rule)
            fee = borrow_est.estimate(mkt, tr["ti"].to_numpy(), tr["ni"].to_numpy())
            flat = self.borrow[cls] * 100
            rate = np.fmax(np.nan_to_num(fee, nan=flat), flat) / 100
            cost = rate * np.maximum(tr["days"].to_numpy(), 1) * 1.45 / 365.0
            tr["fee_est"] = fee; tr["net_flat"] = tr["net"] - flat / 100 * np.maximum(tr["days"], 1) * 1.45 / 365.0
            tr["net"] = tr["net"] - cost
            tr["odds"] = pdn[tr["ti"].to_numpy(), tr["ni"].to_numpy()]
            tr["size"] = np.clip(1 + 2 * (tr["odds"] - 0.03) / 0.17, 1, 3)
            return tr.reset_index(drop=True)
        return _memo(mkt, ("crash_odds", self.name, tier, p["min_odds"], p["hold"], p.get("stop"), p.get("k", 1),
                           p.get("floor"), p.get("max_fee")), build)

    def trades(self, mkt, tier, p, lo, hi):
        df = self._pool(mkt, tier, p)
        df = df[df["entry_date"] >= (lo or DATA_START)]
        if hi is not None:
            df = df[df["entry_date"] < hi]
        return df.reset_index(drop=True)

    def random(self, mkt, tier, grp, p, draws):
        from controls import random_benchmark
        from engine import Rule
        rule = Rule(side=-1, hold=p["hold"], stop=p.get("stop"), target=None, slip=SLIP[tier], borrow=self.borrow[tier])
        return random_benchmark(mkt, grp, rule, tier_mask(mkt, tier), draws)


class CrashOddsRealFee(CrashOddsShort):
    """B103 (movers lab lead, 8 Dec, pre-stated as one trial): the crash-odds base rule with REAL IBKR borrow. Each
    trade pays the mean real fee over its hold where the movers lab's fee history covers the stock (Dec 2021 on);
    otherwise the dearer of the flat rate and the estimate, as before. The day is skipped (no substitute) when the
    pick's real fee on the signal day, the last value known at that close, is above `fee_cap` a year."""

    def trades(self, mkt, tier, p, lo, hi):
        df = super().trades(mkt, tier, {k: v for k, v in p.items() if k != "fee_cap"}, lo, hi)
        if not len(df):
            return df
        import switchbook as sb
        g = _memo(mkt, "real_fee_series", lambda: {s: d.set_index("date").fee_close.sort_index() for s, d in
                  pd.read_csv(sb.REAL_FEES, usecols=["symbol", "date", "fee_close"], parse_dates=["date"]).groupby("symbol")})
        sig_day = pd.DatetimeIndex(mkt.dates[np.maximum(df["ti"].to_numpy().astype(int), 0)])
        net = df["net"].to_numpy().copy(); keep = np.ones(len(df), bool)
        days = np.maximum(df["days"].to_numpy().astype(float), 1)
        for i, (sym, d0, e0) in enumerate(zip(df["sym"], sig_day, pd.to_datetime(df["entry_date"]))):
            s = g.get(sym)
            if s is None or s.index[0] > d0:
                continue
            known = s.loc[:d0]
            if len(known) and float(known.iloc[-1]) > p["fee_cap"]:
                keep[i] = False; continue
            w = s.loc[e0 - pd.Timedelta(days=5): e0 + pd.Timedelta(days=int(days[i] * 1.45) + 1)]
            if len(w):
                # net_flat = trade net after the flat borrow rate; swap that rate for the real mean fee
                m = days[i] * 1.45 / 365.0
                net[i] = df["net_flat"].iat[i] + self.borrow[tier] * m - float(w.mean()) * m
        out = df.assign(net=net)[keep]
        return out.reset_index(drop=True)


class CrashOddsShortV2(CrashOddsShort):
    v2: bool = True


FAMILIES = [
    Family("gap_fail_short", "Short a big gap up that closes weak on heavy volume (failed breakout, trapped buyers).",
           -1, {"g": [0.05, 0.10, 0.20], "hold": [3, 5, 10], "stop": [None, 0.15]},
           s_gap_fail, ("g",), added="2026-12-04"),
    Family("gap_hold_long", "Buy a big gap up that closes strong on 3x volume (news drift after a defended gap).",
           1, {"g": [0.05, 0.10, 0.20], "hold": [5, 10, 20], "stop": [None, 0.10]},
           s_gap_hold, ("g",), added="2026-12-04"),
    Family("gap_down_reclaim_long", "Buy a big gap down that is bought back the same day (overreaction absorbed).",
           1, {"g": [0.05, 0.10, 0.15], "hold": [3, 5, 10], "stop": [None, 0.10]},
           s_gap_down_reclaim, ("g",), added="2026-12-04"),
    Family("crash_drift_short", "Short the day after a one-day crash on 3x volume (bad news keeps being digested).",
           -1, {"d": [0.15, 0.25, 0.35], "hold": [5, 10, 20], "stop": [None, 0.20]},
           s_crash_drift, ("d",), added="2026-12-04"),
    Family("deadcat_short", "Short the first bounce after a crash day (relief rally fades).",
           -1, {"d": [0.20, 0.30], "bounce": [0.10, 0.20], "hold": [5, 10], "stop": [None, 0.20]},
           s_deadcat, ("d", "bounce"), added="2026-12-04"),
    Family("washout_long", "Mirror of the squeeze short: buy after a deep fall once it stops making new lows.",
           1, {"fall": [0.30, 0.45, 0.60], "quiet": [3, 5], "hold": [5, 10, 20], "stop": [None, 0.15]},
           s_washout, ("fall", "quiet"), added="2026-12-04"),
    Family("reverse_split_short", "Short on the day a reverse split takes effect (distressed issuers, dilution follows).",
           -1, {"f": [2, 5], "hold": [5, 10, 20], "stop": [None, 0.30]},
           s_reverse_split, ("f",), borrow={"main": 0.25, "small": 0.60}, added="2026-12-04"),
    Family("forward_split_long", "Buy on the day a forward split takes effect (retail demand at the lower price).",
           1, {"f": [1.5, 3], "hold": [5, 10, 20], "stop": [None]},
           s_forward_split, ("f",), added="2026-12-04"),
    Family("lockup_short", "Short a new listing just before its insider lock-up ends (known supply shock).",
           -1, {"lead": [2, 5, 10], "lock": [124, 126], "hold": [5, 10, 15], "stop": [None, 0.20]},
           s_lockup, ("lead", "lock"), borrow={"main": 0.10, "small": 0.25}, added="2026-12-04"),
    Family("extension_short", "Short the next open after a +15%+ day on 2x volume when already up 50%+ in 20 days "
           "(movers-lab lead B015; fires earlier than the squeeze short). Needs a margin account.",
           -1, {"jump": [0.15, 0.25], "run": [0.5, 1.0], "hold": [1, 3, 5], "stop": [None, 0.25]},
           s_extension, ("jump", "run"), borrow={"main": 0.10, "small": 0.30}, added="2026-12-05"),
    Family("coil_breakout_long", "Buy a breakout above the 20-day high on heavy volume after volatility shrank to a "
           "1-year low (NR7 / compression / Bollinger squeeze, James's list B009). Long-only.",
           1, {"vr": [1.5, 2.5], "hold": [10, 20, 40], "stop": [None, 0.08], "target": [None, 0.25]},
           s_coil_breakout, ("vr",), added="2026-12-05"),
    Family("first_new_high_long", "Buy the first close at a 1-year high after 6-12 months without one, on heavy volume "
           "(52-week-high anchoring, George & Hwang; B005). Long-only.",
           1, {"vr": [1.5, 2.5], "gap_days": [126, 252], "hold": [20, 40, 60], "stop": [None, 0.10]},
           s_first_new_high, ("vr", "gap_days"), added="2026-12-05"),
    IntradayORB("stocks_in_play_orb", "Stocks in Play (Zarattini, Barbon & Aziz; James's link B008): 5-minute opening "
                "range breakout on the day's top gappers by first-bar relative volume, flat by the close, no leverage. "
                "sides=long is tradeable in a cash account; sides=both needs margin for the shorts.",
                1, {"sides": ["long", "both"], "top_n": [5, 20], "rv_min": [0.05, 0.10], "stop_atr": [0.10, 0.25],
                    "hold": [1]},
                None, (), added="2026-12-05"),
    Family("new_low_capitulation_long", "Buy the next open after a stock closes at a 1-year low on a 5-10%+ drop with "
           "2-4x volume (capitulation; James's list #76, B012). Long-only.",
           1, {"d": [0.05, 0.10], "vr": [2, 4], "hold": [5, 10, 20], "stop": [None, 0.15]},
           s_new_low, ("d", "vr"), added="2026-12-05"),
    Family("tax_loss_rebound_long", "Buy the year's big losers in the last days of December, when tax-loss selling "
           "ends; hold into January (B003). Long-only.",
           1, {"fall": [0.4, 0.6], "days_before": [1, 5], "hold": [5, 10, 15]},
           s_tax_loss, ("fall", "days_before"), added="2026-12-05"),
    OvernightLong("overnight_attention_long", "Buy at the close a stock that rose 5-10%+ on 3x volume and closed near its "
                  "high, sell at the next open (overnight drift in high-attention stocks; Lou, Polk & Skouras). Long-only. "
                  "Assumes a market-on-close order placed from near-close prices.",
                  1, {"up": [0.05, 0.10, 0.20], "vr": [3, 5], "hold": [1]}, None, (), added="2026-12-05"),
    Family("same_month_seasonality_long", "Each month buy the stocks that have done best in that calendar month in "
           "past years (Heston & Sadka seasonality). Long-only.",
           1, {"years": [5, 10], "k": [10, 30], "hold": [10, 20], "stop": [None, 0.15]},
           s_same_month, ("years", "k"), added="2026-12-05"),
    Family("volume_quiet_long", "Buy after a day with 3-5x normal volume but almost no price change (high-volume "
           "return premium: attention without news-driven overreaction). Long-only.",
           1, {"vr": [3, 5], "absret": [0.01, 0.02], "hold": [10, 20], "stop": [None, 0.10]},
           s_volume_quiet, ("vr", "absret"), added="2026-12-05"),
    Family("lottery_short", "Each month short the stocks with the biggest one-day jump in the past month (MAX effect: "
           "lottery-like stocks are overpriced). Needs a margin account.",
           -1, {"k": [10, 30], "hold": [10, 20], "stop": [None, 0.25]},
           s_lottery, ("k",), borrow={"main": 0.05, "small": 0.20}, added="2026-12-05"),
    Family("ipo_base_breakout_long", "Buy a new listing (1 month to 1 year old) the day it closes above its highest "
           "close since listing on heavy volume (the 'IPO base' breakout). Long-only.",
           1, {"vr": [1.5, 3], "max_age": [125, 250], "hold": [10, 20, 40], "stop": [None, 0.12]},
           s_ipo_breakout, ("vr", "max_age"), added="2026-12-05"),
    Family("accumulation_breakout_long", "Buy a breakout from a tight 20-40 day range in which up-day volume beat "
           "down-day volume 1.5:1 (quiet accumulation). Long-only.",
           1, {"days": [20, 40], "vr": [1.5, 2.5], "hold": [10, 20, 40], "stop": [None, 0.08]},
           s_accumulation, ("days", "vr"), added="2026-12-05"),
    Family("ipo_breakdown_short", "Short a new listing (1 month to 1 year old) the first day it closes 30-50% below "
           "its first-day close (broken deals keep falling as early holders exit). Needs a margin account.",
           -1, {"fall": [0.3, 0.5], "max_age": [125, 250], "hold": [10, 20], "stop": [None, 0.25]},
           s_ipo_breakdown, ("fall", "max_age"), borrow={"main": 0.15, "small": 0.40}, added="2026-12-05"),
    Family("follow_through_long", "Daily-review idea W2026-12-04-1: buying the day after a 10%+ up day usually loses, but "
           "momentum regimes cluster. Buy today's 10%+ movers at the next open only when the last 5 sessions' movers made "
           "money open-to-close the day after (gauge > 0 or > 0.5%); sell at that day's close or after 3 days. Long-only.",
           1, {"thr": [0.0, 0.005], "hold": [1, 3], "stop": [None]},
           s_follow_long, ("thr",), added="2026-12-05"),
    CrashOddsShort("crash_odds_more_short", "B033 (James 5 Dec: refine the crash-odds near miss, which failed only on trade "
                   "count). Pre-stated as one idea: short the top 1 or 2 names a day by walk-forward crash odds P(next day "
                   "-15%) if 5%+, $5+, liquidity floor $20m or $10m a day, hold 7 or 10, no stop, per-stock borrow (dearer "
                   "of model and flat). Needs a margin account.",
                   -1, {"min_odds": [0.05], "k": [1, 2], "floor": [20, 10], "hold": [7, 10], "stop": [None]},
                   None, (), borrow={"main": 0.15, "small": 0.50}, added="2026-12-06"),
    Family("theme_laggard_long", "Daily-review idea W2026-12-04-4: when 3-4+ of a stock's 10 most correlated stocks "
           "(120-day returns, a price-only theme) rose 10%+ in the last 2 days and it has not, buy it at the next open "
           "and hold 3 or 5 days (retail rotates through a theme; laggards catch up). Long-only.",
           1, {"hit": [3, 4], "hold": [3, 5], "stop": [None]},
           s_theme_laggard, ("hit",), added="2026-12-06"),
    Family("si_cover_long", "Backlog B010, new data (FINRA short interest, known only from its publication date): buy a "
           "heavily shorted stock (5% or 10%+ of shares) whose short interest just fell by a third or a half, the "
           "biggest 10 or 30 drops that day; hold 10 or 20 days. Shorts covering removes the overhang. Long-only.",
           1, {"min_si": [0.05, 0.10], "drop": [0.33, 0.5], "k": [10, 30], "hold": [10, 20], "stop": [None]},
           s_si_cover_long, ("min_si", "drop", "k"), added="2026-12-06"),
    Family("dtc_short", "Backlog B010, new data: on short-interest publication days, short the 10 or 30 stocks with the "
           "most days to cover (5 or 10+); hold 10 or 20 days. Crowded shorts tend to be right. Needs a margin account.",
           -1, {"min_dtc": [5, 10], "k": [10, 30], "hold": [10, 20], "stop": [None]},
           s_dtc_short, ("min_dtc", "k"), borrow={"main": 0.05, "small": 0.20}, added="2026-12-06"),
    Family("russell_climbers_long", "Backlog B002: about 4 weeks before the June Russell reconstitution, buy the 30 or 60 "
           "small stocks with the biggest 12-month gain (likely index additions facing forced buying); sell on the "
           "day (20 sessions). Long-only.",
           1, {"k": [30, 60], "hold": [20], "stop": [None, 0.15]},
           s_russell_climbers, ("k",), added="2026-12-06"),
    Family("spike_raise_short", "Daily-review W2026-12-04-3 / news tracker N-offering, rebuilt from SEC 8-Ks back to 2015: "
           "a stock up 50% or 100%+ in 5 sessions files an 8-K for unregistered share sales (3.02), or 3.02 or a "
           "material agreement (1.01, often the underwriting deal); short the next open, hold 5 or 10. Companies sell "
           "stock into spikes. Needs a margin account.",
           -1, {"items": ["3.02", "3.02|1.01"], "runup": [0.5, 1.0], "hold": [5, 10], "stop": [None]},
           s_spike_raise, ("items", "runup"), borrow={"main": 0.15, "small": 0.50}, added="2026-12-06"),
    Family("short_ratio_low_long", "New data (FINRA Reg SHO daily short volume, 2018 on): each week buy the 10 or 30 "
           "stocks whose short-sale share of volume over 5 days fell furthest below their own 60-day norm (short "
           "sellers, often informed, stepping away); hold 5 or 10 days. Long-only.",
           1, {"k": [10, 30], "hold": [5, 10], "stop": [None]},
           s_short_ratio_low, ("k",), added="2026-12-06"),
    Family("insider_cluster_long", "Insider CLUSTER buying (SEC Form 4, open-market buys, no 10b5-1 plans): 3 or 5+ buy "
           "filings within 10 or 20 sessions, buy the session after the cluster completes, hold 20 or 40. Several "
           "insiders buying together is a stronger signal than one (Alldredge & Blank 2019). Long-only.",
           1, {"n": [3, 5], "window": [10, 20], "hold": [20, 40], "stop": [None]},
           s_insider_cluster, ("n", "window"), added="2026-12-06"),
    Family("rsplit_weak_mkt_short", "News tracker N-reverse_split-spy_trend (pre-stated conditional trial): short on the "
           "day a reverse split takes effect only while SPY is below its 20-day average; hold 5 or 10. "
           "Needs a margin account.",
           -1, {"f": [2], "hold": [5, 10], "stop": [None]},
           s_rsplit_weak_mkt, ("f",), borrow={"main": 0.25, "small": 0.60}, added="2026-12-06"),
    SwitchBook("strategy_switch_book", "James 6 Dec: a bot that picks the strategy that suits the market now. 24 "
               "already-tested long and short strategies; each is switched on only in the market conditions (VIX band, "
               "S&P trend, small-cap movers temperature) where it paid in EARLIER years (band averages shrunk toward "
               "the strategy's own average), at most 3 trades a day, best expected first. One idea; shorts need margin.",
               1, {"thr": [0.005, 0.01], "layers": ["vix+movers", "vix+spy_trend+movers"], "max_day": [3]},
               None, (), added="2026-12-06"),
    SwitchBook("strategy_switch_v2", "James 6 Dec: optimise the switcher. Same 24-strategy pool; changes, each for a "
               "stated reason: (1) confidence, a strategy is on in a market condition only if a cautious estimate "
               "(shrunk average minus one standard error) is positive, and trades are ranked by it; (2) optional "
               "stock-level condition (the stock's own volatility vs normal); (3) a strategy with a losing record on "
               "earlier years is off everywhere. Max 3 trades a day. One idea; shorts need margin.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers", "vix+spy_trend+movers+stock_vol"],
                   "score": ["mean", "lcb"], "gate": [True], "max_day": [3]},
               None, (), added="2026-12-06"),
    SwitchBook("strategy_switch_v3", "James 6 Dec: optimise the switcher, step 2. Reason: in v1/v2 low-return 20-40 day "
               "trades (insider and buyback longs) tie up slots that 5-10 day shorts would use better. v3 ranks and "
               "gates by expected net PER DAY HELD (shrunk band average / holding days must clear 0.1% or 0.2% a day), "
               "losing-record strategies off, max 3 trades a day. One idea; shorts need margin.",
               1, {"thr": [0.001, 0.002], "layers": ["vix+spy_trend+movers"], "score": ["perday"], "gate": [True],
                   "max_day": [3]},
               None, (), added="2026-12-06"),
    CrashOddsShort("crash_odds_capped_short", "B042: the crash-odds near miss with a borrow cap stated before the run: "
                   "short the top name a day by walk-forward crash odds if 5%+, $5+, $20m+ a day, but only if its "
                   "estimated borrow fee (borrow_est, known that day) is 30%/yr or less; hold 7 or 10, no stop, borrow "
                   "charged at the dearer of model and flat. Reason: the edge sits in hard-to-borrow names; this asks "
                   "whether any survives in names a broker would actually lend. Needs a margin account.",
                   -1, {"min_odds": [0.05], "k": [1], "floor": [20], "max_fee": [30], "hold": [7, 10], "stop": [None]},
                   None, (), borrow={"main": 0.15, "small": 0.50}, added="2026-12-06"),
    Family("insider_crowded_long", "New: an insider open-market buy (SEC Form 4, no 10b5-1 plan) in a stock with short "
           "interest 10% or 20%+ of shares (FINRA, as published): buy the next open, hold 10 or 20 days. Reason: the "
           "people with the most information take the other side of a crowded short; covering adds fuel. Data from "
           "2018. Long-only.",
           1, {"min_si": [0.10, 0.20], "hold": [10, 20], "stop": [None]},
           s_insider_crowded, ("min_si",), added="2026-12-06"),
    Family("catalyst_8k_long", "Daily-review W2026-12-04-2 (FDA/trial continuation, e.g. SMMT) rebuilt from SEC 8-Ks to "
           "2015: a non-earnings press-release 8-K (item 7.01 or 8.01) filed by the close, the stock up 15% or 30%+ on "
           "3x its usual volume and closing near the high: buy the next open, hold 3, 5 or 10 days. Reason: "
           "company-announced good news keeps being priced in for days. Long-only.",
           1, {"up": [0.15, 0.30], "vr": [3.0], "hold": [3, 5, 10], "stop": [None]},
           s_catalyst_8k_long, ("up", "vr"), added="2026-12-06"),
    Family("delisting_notice_short", "New, SEC 8-K item 3.01 (delisting notice or failure to meet a listing rule): short "
           "the next open, hold 10 or 20 days. Reason: distressed issuers follow with offerings, reverse splits and "
           "fund selling. Needs margin.",
           -1, {"hold": [10, 20], "stop": [None]},
           s_delisting_notice, (), borrow={"main": 0.25, "small": 0.60}, added="2026-12-06"),
    IntradayGapEntry("intraday_gap_entry_long", "James 6 Dec 22:07: enter mid-day when an opportunity shows rather "
                     "than at the next open, especially longs. The intraday version of gap_hold_long (a defended gap up "
                     "on heavy volume): among each day's 60 biggest gappers (5-minute bars, 2017 on), buy at 12:00, "
                     "14:00 or 15:30 New York if the stock gapped up 5% or 10%+, is above its open, in the top 30% of "
                     "the day's range and on 3x normal volume pro rata; hold 5, 10 or 20 sessions. Long-only.",
                     1, {"g": [0.05, 0.10], "at": ["12:00", "14:00", "15:30"], "hold": [5, 10, 20]},
                     None, (), added="2026-12-06"),
    IntradayModelEntry("intraday_condition_entry_long", "James 6 Dec 22:39: enter during the day when the conditions "
                       "line up, not at a fixed time. On each day's 60 biggest gap-ups (5-minute bars, 2017 on), every "
                       "15 minutes from 10:00 to 15:30 New York a model scores the stock on gap, move since the open, "
                       "distance from VWAP, place in the day's range, volume pace, time of day, prior 20-day trend and "
                       "volatility, size tier, estimated borrow fee and the market backdrop; refit each year on earlier "
                       "years only. Buy at the first check whose predicted net (after costs) is 1% or 2%+, at most 3 a "
                       "day; hold 5 or 10 sessions. Long-only.",
                       1, {"thr": [0.01, 0.02], "hold": [5, 10]}, None, (), added="2026-12-06"),
    RareLongBook("rare_events_long_book", "Told to James 7 Dec 22:25: today's best results were rare, event-timed longs, "
                 "each too thin to pass alone; pool them as one book, as the fade shorts were. Parts by a rule fixed "
                 "before the run: every long idea in the ledger that cleared the pass mark and failed only on trade "
                 "count (20% gap-and-hold, forward split, Russell climbers, 3x ETF panic dip, 3x ETF trend dip, "
                 "rebound leaders in an uptrend, turnaround hire), each on its own walk-forward settings. Risk: the "
                 "parts were picked knowing their test results, so the pooled average flatters; long-only, no borrow.",
                 1, {"parts": ["all"]}, None, (), added="2026-12-08"),
    IntradayGapFade("premarket_gap_fade_intraday_short", "From James's Alphanume repo (7 Dec, Premarket Trading), rebuilt "
                    "on our 5-minute gapper history with a fixed rule: short a stock that opens 20% or 40%+ above the "
                    "prior close at the open, cover at 12:00 or 14:00 New York the same day. Reason: pre-market spikes "
                    "in small caps are sold once the regular session opens; risk: no stop, one runaway day can cost "
                    "most of an account (their own backtest has a +1,369% day); day trades are limited on a margin "
                    "account under $25k. 1% locate fee assumed.",
                    -1, {"g": [0.2, 0.4], "cover": ["12:00", "14:00"], "hold": [1]}, None, (), added="2026-12-07"),
    Family("leader_shock_long", "Fresh idea for the 2%/week gap. A stock within 10% of its 1-year high falls 10% or 15%+ "
           "in a day with no 8-K filed that day or the day before: buy the next open, hold 5 or 10 days. Reason: a "
           "shock without company news in a strong stock is usually flow or sympathy selling and part comes back; "
           "risk: the news arrives later. Long-only.",
           1, {"d": [0.10, 0.15], "hold": [5, 10], "stop": [None]},
           s_leader_shock, ("d",), added="2026-12-07"),
    Family("despac_short", "From James's Alphanume repo (7 Dec, Event-Driven: De-SPACs), rebuilt on our SEC 8-K store. "
           "Short a stock when its de-SPAC completes (8-K item 5.06), at the next open or 5 sessions later; hold 5, 20 "
           "or 60 days. Reason: redemptions, PIPE and lock-up selling reprice an adversely selected listing; risk: "
           "tiny floats after redemptions squeeze, and borrow is scarce. Needs a margin account.",
           -1, {"wait": [0, 5], "hold": [5, 20, 60], "stop": [None]},
           s_despac, ("wait",), borrow={"main": 0.10, "small": 0.30}, added="2026-12-07"),
    Family("default_short", "From James's Alphanume repo (7 Dec, Event-Driven: corporate defaults), rebuilt on our SEC "
           "8-K store. Short the next open after a debt-acceleration filing (8-K item 2.04), or that plus bankruptcy "
           "filings (1.03); hold 5 or 20 days. Reason: distress keeps repricing; risk: dead-cat squeezes, halts and "
           "scarce borrow. Needs a margin account.",
           -1, {"items": ["2.04", "2.04|1.03"], "hold": [5, 20], "stop": [None]},
           s_default, ("items",), borrow={"main": 0.10, "small": 0.30}, added="2026-12-07"),
    Family("new_boss_turnaround_long", "Fresh idea for the 2%/week gap. A packaged officer appointment (8-K item 5.02 "
           "with exhibits) at a stock down 30% or 50%+ over 60 sessions: buy and hold 20 or 40 days. Reason: boards "
           "replace management at the low and a credible hire resets expectations; risk: the change confirms deeper "
           "trouble. Long-only.",
           1, {"fall": [0.30, 0.50], "hold": [20, 40], "stop": [None]},
           s_new_boss_turnaround, ("fall",), added="2026-12-07"),
    Family("earn_second_leg_long", "Fresh idea for the 2%/week gap (post-earnings drift, entered on confirmation). A "
           "stock closed 8% or 15%+ up on its results day (8-K item 2.02); when it first closes above that day's high, "
           "5 to 20 or 40 sessions later, buy and hold 20 or 40 days. Reason: good-news drift resumes once the "
           "post-earnings pause breaks upward; risk: the breakout is late and crowded. Long-only.",
           1, {"gap": [0.08, 0.15], "window": [20, 40], "hold": [20, 40], "stop": [None]},
           s_earn_second_leg, ("gap", "window"), added="2026-12-07"),
    Family("bear_rally_fade_short", "Fresh idea, a conditional short stated before the run: only while the S&P is below "
           "its 200-day average, short a stock that jumps 8% or 15%+ on 2x volume yet closes below its own falling "
           "200-day average; hold 5 or 10 days. Reason: bear-market rallies in broken stocks are sold; risk: short "
           "squeezes at market lows. Needs a margin account.",
           -1, {"jump": [0.08, 0.15], "hold": [5, 10], "stop": [None]},
           s_bear_rally_fade, ("jump",), borrow={"main": 0.03, "small": 0.10}, added="2026-12-07"),
    Family("washout_leaders_bull_long", "Conditional version of washout_leaders_long, stated before the run and counted "
           "as a new trial (told to James 7 Dec 10:15): the same rebound trigger (S&P back above its 20-day average "
           "after a 7% or 10%+ fall) but ONLY while the S&P is above its 200-day average; buy the 20 or 50 best 6-month "
           "gainers, hold 20 or 40 days. Reason: the idea lost only on bear-market false restarts in 2022. Long-only.",
           1, {"dd": [0.07, 0.10], "k": [20, 50], "hold": [20, 40], "stop": [None]},
           s_washout_leaders_up, ("dd", "k"), added="2026-12-07"),
    Family("lev_etf_trend_dip_long", "Fresh idea for the 2%/week gap. A 3x long US-equity ETF above its 200-day average "
           "closes lower 2 or 3 days running and is 8% or 15%+ below its 10-day high: buy, hold 3 or 5 days. Reason: "
           "dips inside an uptrend are bought, and 3x funds triple the bounce; risk: the dip is the start of a trend "
           "break. Long-only, no borrow, cash account.",
           1, {"off": [0.08, 0.15], "downs": [2, 3], "hold": [3, 5], "stop": [None]},
           s_lev_etf_trend_dip, ("off", "downs"), added="2026-12-07"),
    Family("leader_pullback_long", "Fresh idea for the 2%/week gap. A big winner (up 50% or 100%+ in 6 months) pulls back "
           "15%+ from its high and closes back above its rising 50-day average: buy the top 3 or 10 that day, hold 10 "
           "or 20 days. Reason: institutions add to leaders at the 50-day line; risk: failed leaders fall hard. Long-only.",
           1, {"gain": [0.5, 1.0], "k": [3, 10], "hold": [10, 20], "stop": [None]},
           s_leader_pullback, ("gain", "k"), added="2026-12-07"),
    Family("lev_etf_panic_long", "Fresh idea for the 2%/week gap (James 6 Dec 23:54: more high-% longs; rulebook allows "
           "3x ETFs). Buy a 3x long US-equity ETF (fixed list of 26) after it has fallen 15% or 25%+ in 3 or 5 sessions "
           "and closes off its low; hold 3 or 5 days. Reason: forced de-leveraging flushes rebound; risk: 3x funds keep "
           "falling in a real bear market. Long-only, no borrow, cash account.",
           1, {"fall": [0.15, 0.25], "days": [3, 5], "hold": [3, 5], "stop": [None]},
           s_lev_etf_panic, ("fall", "days"), added="2026-12-07"),
    Family("washout_leaders_long", "Fresh idea for the 2%/week gap. When the S&P 500 closes back above its 20-day "
           "average for the first time after a 7% or 10%+ fall from its high, buy the 20 or 50 stocks with the best "
           "6-month gain; hold 20 or 40 days. Reason: leaders lead rebounds (momentum works best after the panic ends); "
           "risk: few trigger days, false restarts in bear markets. Long-only.",
           1, {"dd": [0.07, 0.10], "k": [20, 50], "hold": [20, 40], "stop": [None]},
           s_washout_leaders, ("dd", "k"), added="2026-12-07"),
    Family("si_breakout_long", "Fresh idea for the 2%/week gap, using the short-interest data. A crowded short (10% or "
           "20%+ of shares short, as last published) closes above its prior 60-day high on 2x or 3x volume: buy and "
           "hold 5 or 10 days. Reason: shorts under water are forced to cover; risk: breakouts in heavily shorted "
           "stocks are often faded. Long-only.",
           1, {"min_si": [0.10, 0.20], "vr": [2.0, 3.0], "hold": [5, 10], "stop": [None]},
           s_si_breakout, ("min_si", "vr"), added="2026-12-07"),
    Family("turn_of_month_momentum_long", "Fresh idea for the 2%/week gap. On the second-to-last trading day of each "
           "month, buy the 10 or 30 stocks with the best 6-month gain that sit within 5% of their 20-day high; hold "
           "5 or 20 days. Reason: month-start inflows go to the leaders; risk: momentum crashes. Long-only, cash "
           "account.",
           1, {"k": [10, 30], "hold": [5, 20], "stop": [None]},
           s_turn_of_month_momentum, ("k",), added="2026-12-08"),
    Family("insider_sell_cluster_short", "Fresh idea, mirror of insider_cluster_long (which failed): 3 or 5 open-market "
           "insider sale filings (not 10b5-1 plans) within 10 sessions at a stock up 30%+ over 60 sessions; short the "
           "next session, hold 10 or 20 days. Reason: insiders cashing in after a run; risk: routine diversification "
           "selling. Insider data ends 31 Mar 2026. Needs a margin account.",
           -1, {"n": [3, 5], "window": [10], "hold": [10, 20], "stop": [None]},
           s_insider_sell_cluster, ("n", "window"), borrow={"main": 0.03, "small": 0.10}, added="2026-12-08"),
    Family("bear_market_leader_long", "Fresh idea for the 2%/week gap (the market is in a downtrend now). While the S&P "
           "is below its 200-day average, buy the 5 or 20 strongest stocks that close at a new 1-year high on 1.5x "
           "volume; hold 20 or 40 days. Reason: stocks that make highs while the market falls are the next "
           "leaders; risk: they fall hard when the market breaks again. Long-only.",
           1, {"k": [5, 20], "hold": [20, 40], "stop": [None]},
           s_bear_market_leader, ("k",), added="2026-12-08"),
    SwitchBook("strategy_switch_v14", "Real borrow, stated before the run and counted as a new trial: v14 = v1 with "
               "every short trade charged IBKR's real daily borrow fee (FEE_RATE history from Dec 2021 for about 1,260 "
               "short candidates; mean fee over the hold) instead of its part's flat rate, so the switch table learns "
               "which parts and conditions still pay after real costs. Shorts without fee history keep the flat rate "
               "(mostly 2017-21). Reason: on real fees v1's shorts fall from +4.8% to +1.4% a trade; risk: fee "
               "history covers only the movers lab's candidate list.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "extra": ["realfee"]},
               None, (), added="2026-12-08"),
    CrashOddsRealFee("crash_odds_realfee_cap_short", "B103, movers lab lead pre-stated as one trial: the crash-odds "
                     "base rule (top in-play name, $5+, odds 3%+, no re-short of an open name) charged IBKR's REAL "
                     "daily borrow fee over the hold where history exists (Dec 2021 on), and skipping the day when the "
                     "pick's real fee at the signal close is over 300% a year (no substitute); hold 5 or 10. The lead "
                     "came from an 18-version grid on the same years, so the test years have been looked at. Needs a "
                     "margin account.",
                     -1, {"min_odds": [0.03], "fee_cap": [3.0], "hold": [5, 10], "stop": [None]}, None, (),
                     borrow={"main": 0.15, "small": 0.50}, added="2026-12-09"),
    Family("earnings_premium_long", "Literature (Frazzini and Lamont 2007): stocks earn a premium in the days before "
           "scheduled results. Buy the next open about 5 or 10 sessions before the next quarterly report is due "
           "(estimated from the last results 8-K, companies with 4+ of them); hold 5 or 10 days. Reason: attention "
           "and buying build into reports; risk: the date estimate is rough. Long-only.",
           1, {"lead": [5, 10], "hold": [5, 10], "stop": [None]},
           s_earnings_premium, ("lead",), added="2026-12-09"),
    Family("friday_results_drift_long", "Web research (DellaVigna and Pollet 2009, 'Investor Inattention and Friday "
           "Earnings Announcements'). Results 8-K (item 2.02) known by a Friday close and the stock closed 5% or 10%+ up "
           "that Friday: buy Monday's open, hold 20 or 40 days. Reason: Friday news gets less attention, so the first "
           "reaction is smaller and more of the move comes later. Differs from the failed earnings-drift tests by "
           "using only low-attention days. Long-only.",
           1, {"gap": [0.05, 0.10], "hold": [20, 40], "stop": [None]},
           s_friday_results_drift, ("gap",), added="2026-12-12"),
    Family("preannounce_drop_short", "Academic research (Soffer, Thiagarajan and Walther 2000; Kasznik and Lev 1995 on "
           "pre-announcements). An out-of-cycle results 8-K (item 2.02 filed 15-45 sessions after the previous one, 5+ "
           "results filings so far) and the stock closed 5% or 10%+ down that day: short the next open, hold 10 or 20 "
           "days. Reason: companies warn early only when the news is bad and lasting, and the market under-reacts. "
           "Needs a margin account.",
           -1, {"drop": [0.05, 0.10], "hold": [10, 20], "stop": [None]},
           s_preannounce_drop, ("drop",), added="2026-12-12"),
    Family("crypto_laggard_long", "Lead-lag research (Hou 2007; Cohen and Frazzini 2008: news spreads slowly to "
           "linked stocks). On a day a listed bitcoin fund (BITO, then IBIT) rises 6% or 10%+, buy the next open in "
           "stocks with a 60-session beta of 1+ and correlation 0.5+ to it that rose less than half of beta x the "
           "fund's move; hold 3 or 5 days. Reason: crypto-linked stocks (miners, treasuries, exchanges) catch up with "
           "bitcoin; risk: few trigger days since late 2021. Long-only.",
           1, {"jump": [0.06, 0.10], "hold": [3, 5], "stop": [None]},
           s_crypto_laggard, ("jump",), added="2026-12-12"),
    Family("dividend_stop_short", "Web research (Michaely, Thaler and Womack 1995, dividend omissions; the project's "
           "initiation test failed, this is the opposite event with a much bigger published drift). A payer with 3+ "
           "ex-dividend dates in the year before skips one (none for 110 sessions) or halves it (ex-dividend amount under "
           "half the last): short the next open, hold 20 or 60 days. Reason: stopping a dividend reveals cash trouble "
           "the market prices in slowly. Needs a margin account.",
           -1, {"kind": ["omit", "cut"], "hold": [20, 60], "stop": [None]},
           s_dividend_stop, ("kind",), added="2026-12-12"),
    Family("dividend_month_long", "Web research (Hartzmark and Solomon 2013, 'The Dividend Month Premium'). A regular "
           "quarterly payer (4+ ex-dividend dates in 300 sessions, last gap 55-70): buy 5 or 15 sessions before the next "
           "ex-date is expected, hold 10 or 20 days. Reason: dividend-seeking buyers crowd in before predictable "
           "payouts (price pressure). Different event from the failed dividend initiation and omission tests. Long-only.",
           1, {"lead": [5, 15], "hold": [10, 20], "stop": [None]},
           s_dividend_month, ("lead",), added="2026-12-12"),
    Family("pr_pump_fade_short", "Market-structure idea (promotional press releases in thin stocks). A stock closes 30% "
           "or 60%+ up on a day its only 8-K is a press-release item (7.01 or 8.01; no results, deal, financing or "
           "officer change): short the next open, hold 3 or 10 days. Reason: soft-news spikes have no lasting value; "
           "risk: squeezes and borrow. Needs a margin account.",
           -1, {"jump": [0.30, 0.60], "hold": [3, 10], "stop": [None]},
           s_pr_pump_fade, ("jump",), added="2026-12-12"),
    Family("amihud_illiquid_long", "Web research (Amihud 2002, 'Illiquidity and stock returns'). Each month buy the 10 "
           "or 30 stocks in the tier with the highest illiquidity (average |daily return| per dollar traded over 3 "
           "months); hold 20 or 40 days. Reason: holders of hard-to-trade stocks are paid a premium; the tier floor "
           "keeps them tradeable at $500. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_amihud_illiquid, ("k",), added="2026-12-13"),
    Family("price_delay_long", "Web research (Hou and Moskowitz 2005, 'Market Frictions, Price Delay, and the Cross-"
           "Section of Expected Stock Returns'). Each month buy the 10 or 30 stocks whose link to the S&P 500 shows up "
           "most with a 1-4 day lag (least attention); hold 20 or 40 days. Reason: neglected stocks absorb news slowly "
           "and earn a premium. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_price_delay, ("k",), added="2026-12-13"),
    Family("post_exdiv_rebound_long", "Market-structure research (dividend-capture selling after the ex-date; Hartzmark "
           "and Solomon 2013 on dividend-driven price pressure). On an ex-dividend date with a dividend of 1% or 2%+ of the "
           "price where the stock still closed down after adjusting for the dividend, buy the next open, hold 3 or 5 "
           "days. Reason: capture traders dump the shares once the dividend is locked in and the price recovers. "
           "Different event window from the failed pre-dividend test. Long-only.",
           1, {"yld": [0.01, 0.02], "hold": [3, 5], "stop": [None]},
           s_post_exdiv_rebound, ("yld",), added="2026-12-13"),
    Family("short_into_rally_short", "Web research (Diether, Lee and Werner 2009, 'Short-Sale Strategies and Return "
           "Predictability'). A stock up 20% or 40%+ in 5 sessions while the short-sale share of its volume runs 15+ "
           "points above its 60-day norm: short the next open, hold 5 or 10 days. Reason: informed short sellers lean "
           "against rallies they judge overdone. Uses FINRA daily short volume. Needs a margin account.",
           -1, {"run": [0.20, 0.40], "hold": [5, 10], "stop": [None]},
           s_short_into_rally, ("run",), added="2026-12-13"),
    Family("daytime_reversal_long", "Web research (Akbas, Boehmer, Jiang and Koch 2022, 'The Intraday Reversal "
           "Effect: Overnight Returns, Daytime Reversals'). Each month buy the 10 or 30 stocks with the most days in the "
           "past month where an overnight gain was reversed during the day (minus the opposite days); hold 20 or 40 "
           "days. Reason: day traders lean against informed overnight buying and lose. Different measure from the "
           "failed overnight momentum test (counts of reversal days, not return sums). Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_daytime_reversal, ("k",), added="2026-12-13"),
    Family("daytime_reversal_short", "Same paper, other side, stated before the run and counted as its own trial: each "
           "month short the 10 or 30 stocks with the most days where an overnight loss was reversed upward during the "
           "day; hold 20 or 40 days. Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_daytime_reversal_neg, ("k",), added="2026-12-13"),
    Family("gross_profitability_long", "New data (SEC XBRL fundamentals). Web research (Novy-Marx 2013, 'The Other Side "
           "of Value'). Each month buy the 10 or 30 stocks with the highest gross profit / total assets, using only "
           "filings already public; hold 20 or 40 days. Reason: profitable firms are under-priced relative to their "
           "future earnings. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_gross_profitability, ("k",), added="2026-12-14"),
    Family("cash_runway_short", "New data (SEC XBRL fundamentals). When a quarterly report shows a loss and cash "
           "covering under 1 or 2 quarters of it, short the next open, hold 20 or 40 days. Reason: firms about to run out "
           "of cash must sell stock at a discount soon (McLean, Pontiff and Watanabe 2009 on financing need; the "
           "project's dilution shorts reacted to the filing, this front-runs it). Needs a margin account.",
           -1, {"q": [1, 2], "hold": [20, 40], "stop": [None]},
           s_cash_runway, ("q",), added="2026-12-14"),
    Family("sp500_deletion_long", "New data (S&P 500 membership history). Buy the next open after a stock leaves the "
           "S&P 500 but keeps trading; hold 20 or 60 days. Reason: index funds must sell on the deletion date whatever "
           "the price, and the overshoot reverses (Chen, Noronha and Singal 2004). Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_sp500_deletion, (), added="2026-12-14"),
    Family("accruals_long", "New data (SEC XBRL fundamentals). Web research (Sloan 1996, 'Do Stock Prices Fully "
           "Reflect Information in Accruals and Cash Flows'). Each month buy the 10 or 30 stocks with the lowest "
           "(annual net income - annual operating cash flow) / total assets, filings already public; hold 20 or 40 "
           "days. Reason: profits backed by cash last, profits made of accruals fade, and the market prices both "
           "alike. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_accruals, ("k",), added="2026-12-14"),
    Family("industry_momentum_long", "New data (SEC SIC codes). Web research (Moskowitz and Grinblatt 1999, 'Do "
           "Industries Explain Momentum?'). Each month rank two-digit SIC industries by their stocks' average 6-month "
           "return and buy 10 or 30 stocks from the top industries (own 6-month return breaks ties); hold 20 or 40 "
           "days. Reason: news spreads slowly across an industry. Different from the failed stock momentum tests "
           "(ranks industries, not stocks). Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_industry_momentum, ("k",), added="2026-12-14"),
    Family("sue_drift_long", "New data (SEC XBRL quarterly EPS). Web research (Bernard and Thomas 1989; Foster, Olsen "
           "and Shevlin 1984). Buy the next open after a quarterly report whose diluted EPS beats the same quarter a "
           "year earlier by 2 or 3 standard deviations of past changes (SUE); hold 20 or 60 days. Reason: the market "
           "under-reacts to earnings surprises and the price keeps drifting. Different from the failed earnings-gap "
           "tests (uses reported EPS, not the price gap). Long-only.",
           1, {"z": [2, 3], "hold": [20, 60], "stop": [None]},
           s_sue, ("z",), added="2026-12-14"),
    Family("asset_growth_long", "New data (SEC XBRL fundamentals). Web research (Cooper, Gulen and Schill 2008, "
           "'Asset Growth and the Cross-Section of Stock Returns'). Each month buy the 10 or 30 stocks whose total "
           "assets grew least over the past year (filings already public); hold 20 or 40 days. Reason: investors "
           "over-extrapolate fast growth (acquisitions, share sales) and under-price slow growers. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_asset_growth, ("k",), added="2026-12-15"),
    Family("piotroski_long", "New data (SEC XBRL fundamentals). Web research (Piotroski 2000, 'Value Investing: The "
           "Use of Historical Financial Statement Information'). Each month, among the cheapest fifth by book-to-"
           "market, buy the 10 or 30 with the highest F-score (7+ of 9 accounting tests vs a year earlier); hold 20 or "
           "40 days. Reason: in cheap stocks, improving accounts mark the ones that recover. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_piotroski, ("k",), added="2026-12-15"),
    Family("rd_intensity_long", "New data (SEC XBRL fundamentals). Web research (Chan, Lakonishok and Sougiannis "
           "2001, 'The Stock Market Valuation of Research and Development Expenditures'). Each month buy the 10 or 30 "
           "stocks with the highest annual R&D / market value; hold 20 or 40 days. Reason: R&D is expensed, so heavy "
           "spenders look unprofitable and the market under-prices their future. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_rd_intensity, ("k",), added="2026-12-15"),
    Family("net_net_long", "New data (SEC XBRL fundamentals). Web research (Graham's net-net; Oppenheimer 1986, "
           "'Ben Graham's Net Current Asset Values: A Performance Update'). Each month buy up to 10 or 30 stocks whose "
           "current assets minus all liabilities exceed their market value, most discounted first; hold 20 or 40 "
           "days. Reason: the market prices them below liquidation value. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_net_net, ("k",), added="2026-12-15"),
    Family("earnings_yield_long", "New data (SEC XBRL fundamentals). Web research (Basu 1977, low P/E). Each month "
           "buy the 10 or 30 profitable stocks with the highest annual net income / market value; hold 20 or 40 days. "
           "Reason: cheap earnings are under-priced because investors over-extrapolate weak growth. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_earnings_yield, ("k",), added="2026-12-15"),
    Family("revenue_surprise_long", "New data (SEC XBRL quarterly revenue). Web research (Jegadeesh and Livnat 2006, "
           "'Revenue Surprises and Stock Returns'). Buy the next open after a quarterly report whose revenue beats the "
           "same quarter a year earlier by 2 or 3 standard deviations of past changes; hold 20 or 60 days. Reason: "
           "sales are harder to manage than earnings, and the market under-reacts to real demand surprises. Different "
           "data from the failed EPS surprise test. Long-only.",
           1, {"z": [2, 3], "hold": [20, 60], "stop": [None]},
           s_revenue_surprise, ("z",), added="2026-12-15"),
    Family("shareholder_yield_long", "New data (SEC XBRL cash-flow statement). Web research (Boudoukh, Michaely, "
           "Richardson and Roberts 2007, 'On the Importance of Measuring Payout Yield'). Each month buy the 10 or 30 "
           "stocks with the highest (dividends + buybacks paid last year) / market value; hold 20 or 40 days. Reason: "
           "cash returned is a credible signal of value. Different from the failed share-count test (uses cash paid). "
           "Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_shareholder_yield, ("k",), added="2026-12-15"),
    Family("industry_leadlag_long", "New data (SEC SIC codes). Web research (Hou 2007, 'Industry Information "
           "Diffusion and the Lead-lag Effect in Stock Returns'). Every week find the 3 industries whose large stocks "
           "rose most over 5 sessions and buy the 10 or 30 stocks of the tier in them that rose least; hold 5 or 10 "
           "days. Reason: industry news reaches big firms first and smaller ones later. Long-only.",
           1, {"k": [10, 30], "hold": [5, 10], "stop": [None]},
           s_industry_leadlag, ("k",), added="2026-12-15"),
    Family("peer_surprise_long", "New data (SEC XBRL EPS + SIC codes). Web research (Foster 1981; Thomas and Zhang "
           "2008, 'Overreaction to Intra-industry Information Transfers?'). The session after a large company "
           "reports a big earnings beat (SUE 3+), buy up to 10 same-industry peers (3- or 4-digit SIC) that have not "
           "reported yet; hold 10 or 20 days. Reason: one firm's results carry news about its peers, priced in "
           "slowly. Long-only.",
           1, {"digits": [3, 4], "hold": [10, 20], "stop": [None]},
           s_peer_surprise, ("digits",), added="2026-12-15"),
    Family("first_profit_long", "New data (SEC XBRL quarterly net income). Buy the next open after a quarterly "
           "report shows a profit following 4 or 8+ straight quarterly losses; hold 20 or 60 days. Reason: crossing "
           "into profit opens the stock to funds and screens that require earnings, and that buying arrives slowly. "
           "Different from the failed earnings-gap and turnaround-hire tests (uses the accounts, not a price gap or "
           "a filing type). Long-only.",
           1, {"n": [4, 8], "hold": [20, 60], "stop": [None]},
           s_first_profit, ("n",), added="2026-12-16"),
    Family("zombie_short", "New data (SEC XBRL fundamentals). Web research (Banerjee and Hofmann 2018, 'The Rise of "
           "Zombie Firms'). Each month short the 10 or 30 stocks whose annual operating income is below their interest "
           "bill and whose debt is 30%+ of assets, worst cover first; hold 20 or 40 days. Reason: firms that cannot "
           "pay interest from operations depend on refinancing, which gets dearer while rates stay high. Different "
           "from the failed cash-runway short (debt cover, not cash). Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_zombie, ("k",), added="2026-12-16"),
    Family("early_filer_long", "New data (SEC XBRL filing dates). Web research (Chambers and Penman 1984, 'Timeliness "
           "of Reporting and the Stock Price Reaction to Earnings Announcements'). Buy the next open after a company "
           "files its quarterly report 7 or 14+ days sooner after quarter end than it did a year earlier; hold 20 or "
           "40 days. Reason: managers release good news early and hold bad news back. Different from the failed "
           "late-results short (8-K results timing, short side). Long-only.",
           1, {"days": [7, 14], "hold": [20, 40], "stop": [None]},
           s_early_filer, ("days",), added="2026-12-16"),
    Family("inventory_glut_short", "New data (SEC XBRL fundamentals). Web research (Thomas and Zhang 2002, 'Inventory "
           "Changes and Future Returns'). Each month short the 10 or 30 stocks whose inventory grew 20+ points faster "
           "than sales over the year (inventory 10%+ of assets); hold 20 or 40 days. Reason: unsold stock piling up "
           "means demand is weaker than reported profits show. Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_inventory_glut, ("k",), added="2026-12-16"),
    Family("debt_paydown_long", "New data (SEC XBRL fundamentals). Each month buy the 10 or 30 stocks that cut "
           "long-term debt most (25%+ in a year, debt 10%+ of assets before) while operating cash flow stays positive; "
           "hold 20 or 40 days. Reason: deleveraging from operations lowers default risk and frees cash for owners, "
           "which the market prices slowly. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_debt_paydown, ("k",), added="2026-12-16"),
    Family("industry_relative_dip_long", "New data (SEC SIC codes + accounts). Web research (Da, Liu and Schaumburg 2014, "
           "'A Closer Look at the Short-Term Return Reversal'). Buy the next open when a profitable stock falls 10% or "
           "15%+ over 10 sessions while its industry is flat or up; hold 5 or 10 days. Reason: a drop that is not the "
           "industry's is more likely an overreaction to stock-specific noise. Different from the failed plain dip "
           "and reversal tests (needs the industry to hold up and the firm to be profitable). Long-only.",
           1, {"drop": [0.10, 0.15], "hold": [5, 10], "stop": [None]},
           s_industry_relative_dip, ("drop",), added="2026-12-16"),
    Family("sp500_addition_short", "New data (S&P 500 membership history). Web research (Greenwood and Sammon 2022, "
           "'The Disappearing Index Effect'). Short at the open of the first day a stock is in the S&P 500 (the "
           "addition is public a week before); hold 20 or 40 days. Reason: index funds buy at the close before, and the "
           "pre-inclusion run-up has reversed after the effective date in recent years. Needs a margin account.",
           -1, {"hold": [20, 40], "stop": [None]},
           s_sp500_addition, (), added="2026-12-16"),
    Family("margin_expansion_long", "New data (SEC XBRL fundamentals). Web research (Lev and Thiagarajan 1993, "
           "'Fundamental Information Analysis'). Each month buy the 10 or 30 profitable, growing stocks whose annual "
           "gross margin rose most (3+ points) versus the year before; hold 20 or 40 days. Reason: widening margins "
           "show pricing power that analysts and prices catch up with slowly. Different from the failed gross "
           "profitability level test (uses the change). Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_margin_expansion, ("k",), added="2026-12-16"),
    Family("loss_debt_raise_short", "SEC 8-K store (item 2.03, not tested before) + XBRL accounts. Short the next "
           "open after a company files a new debt obligation while its yearly net loss is 50% or 100%+ of its cash; "
           "hold 10 or 20 days. Reason: loss-makers borrowing on a thin cash pile usually issue convertibles that "
           "turn into stock sold into the market. Different from the failed cash-runway short (needs the financing "
           "event). Needs a margin account.",
           -1, {"q": [0.5, 1.0], "hold": [10, 20], "stop": [None]},
           s_loss_debt_raise, ("q",), added="2026-12-17"),
    Family("cash_rich_low_long", "New data (SEC XBRL cash, liabilities, net income). Buy the next open after a "
           "profitable stock first closes at a 1-year low while cash minus half its liabilities is 30% or 50%+ of its "
           "market value; hold 20 or 40 days. Reason: a big cash cushion caps the downside of a selling climax. "
           "Different from the failed net-net and 52-week-low tests (needs both the cash cover and the fresh low). "
           "Long-only.",
           1, {"cover": [0.3, 0.5], "hold": [20, 40], "stop": [None]},
           s_cash_rich_low, ("cover",), added="2026-12-17"),
    Family("growth_dip_long", "New data (SEC XBRL quarterly revenue and gross profit). Each month buy the 10 or 20 "
           "stocks with the fastest revenue growth (30%+ vs a year earlier, gross profit positive) among those 40%+ "
           "below their 1-year high; hold 20 or 40 days. Reason: growth stocks get sold as a group in de-ratings while "
           "the business keeps growing. Different from the failed revenue-surprise (no price fall needed) and cash-rich "
           "low (cash cover, fresh low) tests. Long-only.",
           1, {"k": [10, 20], "hold": [20, 40], "stop": [None]},
           s_growth_dip, ("k",), added="2026-12-17"),
    Family("dividend_capture_long", "Backlog B075 (James 7 Dec, Alphanume Strategy Lab). Buy the open of the last "
           "day before an ex-dividend date in stocks whose price recovered the dividend within 5 sessions at 60% or "
           "80%+ of their 4+ earlier ex-dates; hold 3 or 5 days (prices adjusted for the dividend, so the payout counts). "
           "Reason: names that reliably make up the ex-date drop pay the dividend nearly free. Different from the failed "
           "dividend-month (weeks before, no recovery filter) and post-ex rebound tests. Ignores US withholding tax. "
           "Long-only.",
           1, {"rate": [0.6, 0.8], "hold": [3, 5], "stop": [None]},
           s_dividend_capture, ("rate",), added="2026-12-17"),
    Family("sp500_candidate_long", "New data (S&P 500 membership history, SEC shares and net income). About a month "
           "before each quarterly index change, buy the 10 or 20 biggest profitable stocks not yet in the S&P 500; hold "
           "30 or 45 days. Reason: additions are drawn from this short list and index funds must buy them. Different "
           "from the failed addition short and deletion long (those trade after the change). Membership list ends "
           "18 Aug 2026. Long-only.",
           1, {"k": [10, 20], "hold": [30, 45], "stop": [None]},
           s_sp500_candidate, ("k",), added="2026-12-17"),
    Family("dividend_raise_long", "New data (SEC XBRL dividends paid and net income). Each month buy the 20 or 40 "
           "profitable stocks with the biggest affordable dividend increase (annual dividends up 10%+ on a year "
           "earlier, payout 60% or less of profit); hold 20 or 40 days. Reason: a raise the company can afford signals "
           "confidence in earnings. Different from the failed initiation, dividend-month, capture and payout-yield "
           "tests (this is the change in the dividend). Long-only.",
           1, {"k": [20, 40], "hold": [20, 40], "stop": [None]},
           s_dividend_raise, ("k",), added="2026-12-17"),
    Family("book_to_market_long", "New data (SEC XBRL stockholders' equity, shares). Web research (Fama and French "
           "1992). Each month buy the 20 or 40 stocks with the highest book value to market value; hold 20 or 40 days. "
           "Reason: the classic value premium. Different from the failed earnings-yield and net-net tests (book value, "
           "not profit or liquidation value). Long-only.",
           1, {"k": [20, 40], "hold": [20, 40], "stop": [None]},
           s_book_to_market, ("k",), added="2026-12-17"),
    Family("eps_streak_long", "New data (SEC XBRL quarterly EPS). Web research (Barth, Elliott and Finn 1999). Buy the "
           "next open after a report makes it exactly 4 or 6 straight quarters of EPS above the year-ago quarter; hold "
           "20 or 40 days. Reason: strings of rising earnings earn a growing premium. Different from the failed "
           "earnings-surprise drift (size of one surprise) and first-profit tests. Long-only.",
           1, {"n": [4, 6], "hold": [20, 40], "stop": [None]},
           s_eps_streak, ("n",), added="2026-12-17"),
    Family("eps_streak_break_short", "New data (SEC XBRL quarterly EPS). Short the next open after a report shows EPS "
           "below the year-ago quarter following 4 or 6+ straight rises; hold 20 or 40 days. Reason: the premium for an "
           "earnings string is lost when it breaks and the re-rating takes weeks. Needs a margin account.",
           -1, {"n": [4, 6], "hold": [20, 40], "stop": [None]},
           s_eps_streak_break, ("n",), borrow={"main": 0.03, "small": 0.10}, added="2026-12-17"),
    Family("low_noa_long", "New data (SEC XBRL balance sheet, SIC codes). Web research (Hirshleifer, Hou, Teoh and "
           "Zhang 2004, 'Do investors overvalue firms with bloated balance sheets?'). Each month buy the 20 or 40 "
           "non-financial stocks with the lowest net operating assets relative to last year's total assets; hold 20 or "
           "40 days. Reason: lean balance sheets mean earnings were backed by cash. Different from the failed accruals "
           "(one year's flow) and asset-growth (change in size) tests: this is the level built up over time. Long-only.",
           1, {"k": [20, 40], "hold": [20, 40], "stop": [None]},
           s_low_noa, ("k",), added="2026-12-18"),
    Family("margin_trough_long", "New data (SEC XBRL operating income and revenue). Each month buy the 20 or 40 stocks "
           "whose annual operating margin is furthest (5+ points) below their own 3-year norm while revenue has held "
           "up; hold 20 or 40 days. Reason: a cost squeeze on a business with steady sales tends to unwind. Different "
           "from the failed margin-expansion test (that bought margins already rising). Long-only.",
           1, {"k": [20, 40], "hold": [20, 40], "stop": [None]},
           s_margin_trough, ("k",), added="2026-12-18"),
    Family("earnings_acceleration_long", "New data (SEC XBRL quarterly EPS). Web research (He and Narayanamoorthy 2020, "
           "'Earnings acceleration and stock returns'). Buy the next open after a quarterly report where EPS is up on "
           "the year and the year-on-year gain has grown since the previous quarter by 0.5% or 1% of the share price; "
           "hold 20 or 40 days. Reason: investors price growth but are slow to price a pick-up in growth. Different "
           "from the failed SUE drift (size of one surprise) and EPS streak (count of rises) tests: this is the change "
           "in the growth rate. Long-only.",
           1, {"thr": [0.005, 0.01], "hold": [20, 40], "stop": [None]},
           s_eps_accel, ("thr",), added="2026-12-18"),
    Family("holder_selldown_short", "Crawler project's SEC form history, a form not used before (424B7). Short the next "
           "open after a resale prospectus for shares sold by existing holders at a seasoned company; hold 20 or 40 "
           "days. Reason: buyout sponsors and founders pick their moment to sell, and pure secondary sales are followed "
           "by weak returns (Clarke, Dunbar and Kahle 2004). Different from the failed registration and follow-on "
           "tests (those were new shares sold by the company). Needs a margin account.",
           -1, {"hold": [20, 40], "stop": [None]},
           s_holder_selldown, (), borrow={"main": 0.03, "small": 0.10}, added="2026-12-18"),
    Family("revenue_inflection_long", "New data (SEC XBRL quarterly revenue). Buy the next open after a quarterly "
           "report where revenue is 2%+ above the same quarter a year earlier after 3 or 4 straight quarters below it; "
           "hold 20 or 60 days. Reason: a business that has stopped shrinking gets re-rated, and forecasts built on the "
           "old trend are too low. Different from the failed first-profit (earnings turning positive) and revenue "
           "surprise (size of one beat) tests: this is the turn in the sales trend. Long-only.",
           1, {"n": [3, 4], "hold": [20, 60], "stop": [None]},
           s_revenue_inflection, ("n",), added="2026-12-18"),
    Family("receivables_bloat_short", "New data (SEC XBRL receivables, not used before). Web research (Abarbanell and "
           "Bushee 1997, 1998). Each month short the 10 or 30 non-financial stocks whose receivables grew 20+ points "
           "faster than sales over the year (receivables 10%+ of assets); hold 20 or 40 days. Reason: receivables "
           "running ahead of sales point to sales booked early or customers paying late. Same shape as the failed "
           "inventory test but a different account and cause. Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_receivables_bloat, ("k",), added="2026-12-18"),
    Family("tax_momentum_long", "New data (SEC XBRL income tax expense, added 18 Dec). Web research (Thomas and Zhang "
           "2011, 'Tax expense momentum'). Buy the next open after a quarterly report where tax expense is positive and "
           "up on the same quarter a year earlier by 0.25% or 0.5% of total assets; hold 20 or 60 days. Reason: a rise "
           "in tax expense signals a rise in lasting taxable profit, and prices are slow to take it in. Different from "
           "the failed SUE drift and earnings acceleration tests (those used EPS). Long-only.",
           1, {"thr": [0.0025, 0.005], "hold": [20, 60], "stop": [None]},
           s_tax_momentum, ("thr",), added="2026-12-18"),
    Family("deferred_revenue_growth_long", "New data (SEC XBRL deferred revenue, added 18 Dec). Web research (Prakash "
           "and Sinha 2013, 'Deferred revenues and the matching of revenues and expenses'). Each month buy the 10 or 30 "
           "non-financial stocks whose deferred revenue grew most over the year relative to assets; hold 20 or 40 "
           "days. Reason: cash collected for work not yet delivered is revenue already secured for coming quarters, "
           "and current profits understate it. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_deferred_revenue_growth, ("k",), added="2026-12-18"),
    Family("order_book_growth_long", "New data (SEC XBRL remaining performance obligation, added 18 Dec). Each month "
           "buy the 10 or 30 non-financial stocks whose contracted order book grew most over the year relative to "
           "revenue (order book 10%+ of revenue); hold 20 or 40 days. Reason: signed contracts not yet delivered are "
           "future revenue, and the number sits in a footnote that screens leave out. Related to the failed deferred "
           "revenue test but a wider measure (includes work not yet billed). Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_order_book_growth, ("k",), added="2026-12-19"),
    Family("organisation_capital_long", "New data (SEC XBRL selling, general and administrative expense, added 18 Dec). "
           "Web research (Eisfeldt and Papanikolaou 2013, 'Organization capital and the cross-section of expected "
           "returns'). Each month buy the 10 or 30 non-financial stocks with the most built-up SG&A spending relative "
           "to assets, measured against their own industry; hold 20 or 40 days. Reason: spending on people, systems "
           "and brand is an asset the balance sheet leaves out. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_organisation_capital, ("k",), added="2026-12-19"),
    Family("goodwill_bloat_short", "New data (SEC XBRL goodwill, added 18 Dec). Web research (Li and Sloan 2017, 'Has "
           "goodwill accounting gone bad?'). Each month short the 10 or 30 non-financial stocks with the most goodwill "
           "relative to assets (20%+) and operating income under 3% of assets; hold 20 or 40 days. Reason: goodwill "
           "that no longer earns its keep is written down late and the shares lag until it is. Different from the "
           "failed impairment test (that waited for the write-down filing). Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_goodwill_bloat, ("k",), added="2026-12-19"),
    Family("offering_gapdown_short", "B152, weekly pattern study W2026-12-11-1. Short the next open after a priced "
           "share offering (424B4/424B5) or unregistered share sale (8-K 3.02) on which the stock closed 10%+ down, "
           "$5+; hold 1, 3 or 5 days. Reason: new supply and discounted holders sell into bounces. Different from the "
           "failed registration-spike short (that needed a run-up first) and dilution short (no price condition). "
           "Needs a margin account.",
           -1, {"hold": [1, 3, 5], "stop": [None]},
           s_offering_gapdown, (), borrow={"main": 0.05, "small": 0.20}, added="2026-12-19"),
    Family("gap_hold_follow_long", "B154, weekly pattern study W2026-12-18-1. gap_hold_long (big gap up that closes "
           "strong on 3x volume) taken only when the follow-through gauge is positive (last 5 sessions' 10%+ movers "
           "gained the day after). One pre-set condition, counted as its own idea. Reason: mover continuation flips "
           "week to week with market breadth. Long-only.",
           1, {"g": [0.05, 0.10, 0.20], "hold": [5, 10, 20], "stop": [None, 0.10]},
           s_gap_hold_follow, ("g",), added="2026-12-19"),
    Family("trend_factor_long", "GitHub sweep G2026-12-21-1 (OpenSourceAP/CrossSection signal TrendFactor; Han, "
           "Zhou and Zhu 2016, 'A trend factor'). Each month end, regress the cross-section of monthly returns on "
           "moving averages of the close (3 to 200 sessions, over today's close), average the last 12 monthly slopes and "
           "buy the 10 or 30 stocks with the highest forecast; hold 20 or 40 days. Reason: it blends short-term "
           "reversal, momentum and long-term trend into one signal that published tests found far stronger than "
           "each alone (1.6%/month long-short); risk: the slopes chase whatever worked last year. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_trend_factor, ("k",), added="2026-12-21"),
    Family("cash_conversion_cycle_long", "Company accounts (SEC XBRL payables, inventory, receivables, cost of sales; "
           "payables and cost of sales not used by any earlier test). Web research (Wang 2019, 'The cash conversion "
           "cycle spread'). Each month buy the 10 or 30 non-financial stocks that turn stock and customer bills into "
           "cash fastest relative to how slowly they pay suppliers, against their own industry; hold 20 or 40 days. "
           "Reason: a short cycle means the business funds itself and needs less outside money; the published spread "
           "is about 7% a year. Different from the failed inventory-glut and receivables-bloat shorts (those traded "
           "a one-year jump in one line; this ranks the level of the whole cycle). Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_cash_conversion_cycle, ("k",), added="2026-12-22"),
    Family("operating_leverage_long", "Company accounts (SEC XBRL cost of sales, not used by any earlier test, plus "
           "SG&A and assets). Web research (Novy-Marx 2011, 'Operating leverage'). Each month buy the 10 or 30 "
           "non-financial stocks with the highest annual running costs over total assets, against their own "
           "industry; hold 20 or 40 days. Reason: companies that push the most cost through each dollar of assets "
           "are riskier in a downturn and have been paid for it. Shares the SG&A line with the failed "
           "organisation-capital test, but that one built a five-year stock of spending; this ranks one year of all "
           "running costs. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_operating_leverage, ("k",), added="2026-12-22"),
    Family("cash_tax_gap_short", "Company accounts (SEC XBRL cash taxes paid and pre-tax profit, neither used by any "
           "earlier test). Web research (Lev and Nissim 2004, 'Taxable income, future earnings, and equity values'; "
           "Hanlon 2005). Each month short the 10 or 30 non-financial stocks reporting a pre-tax profit of 2%+ of "
           "assets while paying under 10% of it in cash tax, ranked by the unpaid part over assets; hold 20 or 40 "
           "days. Reason: profit that the tax return does not show tends not to last. Different from the failed "
           "tax-momentum test (that bought a rise in the tax charge at results). Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_cash_tax_gap, ("k",), added="2026-12-22"),
    Family("newsy_month_industry_long", "SIC industries. Web research (Guo 2025, 'Earnings extrapolation and "
           "predictable stock market returns', Review of Financial Studies; Guo and Wachter 2026, 'Correlation neglect "
           "in asset prices', NBER 35753). Each month buy 10 or 30 stocks from the three industries the earnings "
           "calendar favours: going into the first month of a quarter (January, April, July, October), the "
           "industries that did WORST against the market in the last four such months; going into any other "
           "month, the ones that did best in them. Hold 20 days. Reason: investors read the later results in a "
           "season as fresh news although they repeat the first month's, so first-month moves carry on and then "
           "reverse when the next season opens. Different from the failed industry-momentum test (that ranked "
           "on the last six months of every kind and never reversed). Long-only.",
           1, {"k": [10, 30], "hold": [20], "stop": [None]},
           s_newsy_month_industry, ("k",), added="2026-12-22"),
    Family("sbc_heavy_short", "Company accounts (SEC XBRL stock-based compensation, not used by any earlier test). "
           "Web research (Mohanram, White and Zhao 2020, 'Stock-based compensation, financial analysts, and equity "
           "overvaluation', Review of Accounting Studies). Each month short the 10 or 30 non-financial stocks whose "
           "share pay is highest relative to revenue against their own industry; hold 20 or 40 days. Reason: "
           "analysts leave share pay out of the profit they value, so heavy payers are priced too high. Risk: these "
           "are growth names that ran hard in 2023-25. Needs a margin account.",
           -1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_sbc_heavy, ("k",), added="2026-12-22"),
    Family("offering_after_fall_short", "B173, news tracker inbox N-offering-run_up_20d-down_15%plus-x_d1 (830 "
           "offering headlines since 29 Apr 2026 at stocks already down 15%+ in 20 days: -2.3% against the market the "
           "next day, same direction in 7 of 9 months; that history sits inside the locked final year, so it is tested "
           "here on SEC filings 2021-25). Short the next open after a priced share offering (424B4/424B5) or "
           "unregistered share sale (8-K 3.02) at a stock down 15%+ over the prior 20 sessions; hold 1 or 3 days. "
           "Reason: a company selling shares into a falling price is selling because it must. Filing dates carry no "
           "time, so entry is one to two sessions later than the tracker's. Different from the offering gap-down "
           "test (that needed a 10%+ fall on the offering day itself and $5+). Needs a margin account.",
           -1, {"hold": [1, 3], "stop": [None]},
           s_offering_after_fall, (), added="2026-12-22"),
    Family("results_volume_long", "SEC 8-K store. Web research (Garfinkel and Sokobin 2006, 'Volume, opinion "
           "divergence, and returns: a study of post-earnings announcement drift', Journal of Accounting Research). "
           "On a results day (8-K item 2.02) with volume 3 or 5 times the stock's 60-day average, whichever way the "
           "price moved, buy the next open; hold 20 or 40 days. Reason: unusually heavy results-day volume marks "
           "disagreement, and published tests found later returns rise steadily with it. Different from the "
           "failed results tests, which all conditioned on the size or direction of the price move or the "
           "surprise, and from the quiet high-volume day test (any day, no price change). Long-only.",
           1, {"m": [3.0, 5.0], "hold": [20, 40], "stop": [None]},
           s_results_volume, ("m",), added="2026-12-23"),
    Family("convert_issue_rebound_long", "SEC 8-K store. Web research (de Jong, Dutordoir, van Genuchten and "
           "Verwijmeren 2012, 'Convertible arbitrage price pressure and short-sale constraints', Financial Analysts "
           "Journal). Buy the next open after an 8-K that reports a new agreement, a new debt obligation and an "
           "unregistered equity sale together (items 1.01, 2.03 and 3.02, no deal closing), the usual filing when "
           "a convertible note placement closes; hold 10 or 20 days. Reason: much of the fall around a convertible "
           "issue is hedge funds shorting the shares against the notes, and that selling ends once the deal is "
           "placed; risk: the filing pattern also catches other financings, and the company did just add debt. "
           "Different from the failed dilution and debt-raise shorts (those shorted single items; this buys the "
           "three together). Long-only.",
           1, {"hold": [10, 20], "stop": [None]},
           s_convert_issue, (), added="2026-12-23"),
    Family("insider_sell_silence_long", "SEC insider store. Web research (Hong and Li 2019, 'The information content "
           "of sudden insider silence', Journal of Financial and Quantitative Analysis). Each month buy stocks whose "
           "insiders sold in the same calendar month in each of the last 2 or 3 years but did not sell in it this "
           "year; hold 20 or 40 days. Reason: insiders who sell on a routine go quiet when they expect good news, "
           "and investors under-react to a trade that did not happen (the paper's long-short return is 6-10% a "
           "year). The store has no person ids, so the routine is the company's, not each insider's. Different "
           "from every earlier insider test, which all traded on filings that were made. Long-only.",
           1, {"years": [2, 3], "hold": [20, 40], "stop": [None]},
           s_insider_sell_silence, ("years",), added="2026-12-23"),
    Family("opportunistic_insider_buy_long", "GitHub sweep G2026-12-23-1 (bagoldbe/form4lab is_routine flag; Cohen, "
           "Malloy and Pomorski 2012). Buy the session after a company's first open-market insider purchase filing in "
           "60 sessions (no 10b5-1 plan, value $0+ or $100k+) when its insiders are NOT routine buyers (no buy filings "
           "in that calendar month in each of the last 3 years); hold 5, 10 or 20 days. Reason: routine, calendar-driven "
           "insider buying carries no information; the published return is all in the opportunistic trades, which our "
           "earlier insider families mixed in. Company-level proxy for the per-insider rule. Long-only.",
           1, {"floor": [0.0, 100000.0], "hold": [5, 10, 20], "stop": [None]},
           s_opportunistic_insider, ("floor",), added="2026-12-23"),
    Family("insider_cluster_allyears_long", "CORRECTED RE-TEST (23 Dec 2026) of insider_cluster_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). "
           "Rule: 3 or 5+ open-market insider buy filings in 10 or 20 sessions; buy the session after the filing that "
           "completes the cluster; hold 20 or 40 days. Long-only.",
           1, {"n": [3, 5], "window": [10, 20], "hold": [20, 40], "stop": [None]},
           s_insider_cluster, ("n", "window"), added="2026-12-23"),
    Family("insider_crowded_allyears_long", "CORRECTED RE-TEST (23 Dec 2026) of insider_crowded_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). "
           "Rule: an open-market insider buy in a stock with short interest of 10%+ or 20%+ of its shares; hold 10 or "
           "20 days. Long-only.",
           1, {"min_si": [0.10, 0.20], "hold": [10, 20], "stop": [None]},
           s_insider_crowded, ("min_si",), added="2026-12-23"),
    Family("insider_big_bite_allyears_long", "CORRECTED RE-TEST (23 Dec 2026) of insider_big_bite_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). "
           "Rule: buy the session after open-market insider buying worth 0.1%+ or 0.5%+ of the company's market value; "
           "hold 20 or 40 days. Long-only.",
           1, {"frac": [0.001, 0.005], "hold": [20, 40], "stop": [None]},
           s_insider_big_bite, ("frac",), added="2026-12-23"),
    Family("insider_after_offering_allyears_long", "CORRECTED RE-TEST (23 Dec 2026) of insider_after_offering_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). "
           "Rule: buy the session after an open-market insider buy that follows the company's own share offering "
           "(424B5) by 10 or 20 sessions; hold 20 or 40 days. Long-only.",
           1, {"window": [10, 20], "hold": [20, 40], "stop": [None]},
           s_insider_after_offering, ("window",), added="2026-12-23"),
    Family("insider_sell_cluster_allyears_short", "CORRECTED RE-TEST (23 Dec 2026) of insider_sell_cluster_short. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). "
           "Rule: 3 or 5 open-market insider sale filings (no plan trades) in 10 sessions at a stock up 30%+ in 60 "
           "sessions; short the next session; hold 10 or 20 days.",
           -1, {"n": [3, 5], "window": [10], "hold": [10, 20], "stop": [None]},
           s_insider_sell_cluster, ("n", "window"), borrow={"main": 0.03, "small": 0.10}, added="2026-12-23"),
    Family("atypical_firm_short", "Web research (Weibels 2026, CFR working paper 26-05, 'Hard to process: atypical "
           "firms'). Each month short the 10 or 30 stocks whose mix of twelve characteristics (size, leverage, "
           "profitability, growth, cash, accruals, turnover, momentum, volatility, distance from the high) fits the "
           "usual pattern worst, the usual pattern being learned from the 36 earlier months only; hold 20 days. "
           "Reason given: firms that are hard to compare with others are hard to value, attract optimists and earn "
           "less afterwards. Simple linear stand-in for the paper's 117-characteristic autoencoder. Needs margin.",
           -1, {"k": [10, 30], "side": [-1], "hold": [20], "stop": [None]},
           s_atypical_firm, ("k", "side"), borrow={"main": 0.03, "small": 0.10}, added="2026-12-24"),
    Family("typical_firm_long", "Web research (Weibels 2026, same measure as atypical_firm_short, other end). Each "
           "month buy the 10 or 30 stocks whose mix of twelve characteristics fits the usual pattern best; hold 20 "
           "days. Reason: the paper's most typical firms earn the most. Long-only.",
           1, {"k": [10, 30], "side": [1], "hold": [20], "stop": [None]},
           s_atypical_firm, ("k", "side"), added="2026-12-24"),
    Family("daily_return_info_long", "Web research (Cakici, Fieberg, Neszveda, Bianchi and Zaremba, January 2026, "
           "'A unified framework for anomalies based on daily returns'). Each month end buy the 10 or 30 stocks with "
           "the highest expected return read from the shape of their last 21 daily returns: when in the month the "
           "moves came and how extreme they were, mapped to the next month by an elastic net re-fitted once a year "
           "on earlier months only; hold 20 days. Reason given: the order of recent moves carries short-term price "
           "pressure, their extremes carry lottery demand, and one model of both beats each known rule. Long-only.",
           1, {"k": [10, 30], "side": [1], "hold": [20], "stop": [None]},
           s_daily_return_info, ("k", "side"), added="2026-12-25"),
    Family("daily_return_info_short", "Web research (same paper and model as daily_return_info_long, other end). "
           "Each month end short the 10 or 30 stocks with the lowest expected return from the shape of their last "
           "21 daily returns; hold 20 days. Needs margin.",
           -1, {"k": [10, 30], "side": [-1], "hold": [20], "stop": [None]},
           s_daily_return_info, ("k", "side"), borrow={"main": 0.03, "small": 0.10}, added="2026-12-25"),
    Family("meeting_runup_long", "SEC 8-K store plus web research (Dimitrov and Jain 2011, 'It's showtime: do "
           "managers report better news before annual shareholder meetings?'). Buy a poor performer (12-month "
           "return in the worst 10% or 20% of its tier) 40 sessions before its annual meeting is due, the meeting "
           "being expected a year after last year's vote-results filing (8-K item 5.07); hold 20 or 40 days. "
           "Reason given: managers facing unhappy holders time good news ahead of the meeting. Long-only.",
           1, {"worst": [0.1, 0.2], "hold": [20, 40], "stop": [None]},
           s_meeting_runup, ("worst",), added="2026-12-25"),
    Family("friday_evening_8k_short", "SEC 8-K store plus web research (Michaely, Rubin and Vedrashko 2016, "
           "'Further evidence on the strategic timing of earnings news'). Short at Monday's open a company that "
           "filed an 8-K after Friday's close or over the weekend (results filings only, or any 8-K); hold 5 or 20 "
           "days. Reason given: the worst news is released when fewest are watching and prices keep drifting "
           "down. Uses the filing's time of day, which no earlier idea did. Needs margin.",
           -1, {"items": ["2.02", "any"], "hold": [5, 20], "stop": [None]},
           s_friday_evening_8k, ("items",), borrow={"main": 0.03, "small": 0.10}, added="2026-12-25"),
    Family("cfo_buy_long", "SEC insider store plus web research (Wang, Shin and Francis 2012, 'Are CFOs' trades "
           "more informative than CEOs' trades?'). Buy the session after the finance chief files an open-market "
           "purchase of the company's shares (no plan trades; any size, or $50,000 and up); hold 20 or 40 days. "
           "Reason given: the finance chief knows the numbers best and buys less for show. First idea to use the "
           "filer's role. Long-only.",
           1, {"floor": [0.0, 50000.0], "hold": [20, 40], "stop": [None]},
           s_cfo_buy, ("floor",), added="2026-12-26"),
    Family("steady_cashflow_long", "SEC company accounts plus web research (Huang 2009, 'The cash flow volatility "
           "anomaly'). Each month buy the 10 or 30 companies whose yearly operating cash flow (over total assets) "
           "has swung least across the five latest fiscal years, among companies with sales and positive average "
           "cash flow; hold 20 days. Reason given: steady cash generators are dull and under-priced. Long-only.",
           1, {"k": [10, 30], "side": [1], "hold": [20], "stop": [None]},
           s_cashflow_swings, ("k", "side"), added="2026-12-26"),
    Family("erratic_cashflow_short", "SEC company accounts plus web research (Huang 2009, same measure, other "
           "end). Each month short the 10 or 30 companies whose yearly operating cash flow has swung most across "
           "the five latest fiscal years; hold 20 days. Reason given: most of the paper's gap comes from erratic "
           "companies doing badly. Needs margin.",
           -1, {"k": [10, 30], "side": [-1], "hold": [20], "stop": [None]},
           s_cashflow_swings, ("k", "side"), borrow={"main": 0.03, "small": 0.10}, added="2026-12-26"),
    Family("earnings_season_long", "SEC company accounts and 8-K store plus web research (Chang, Hartzmark, Solomon "
           "and Soltes 2017, 'Being surprised by the unsurprising: earnings seasonality and stock returns'). Buy 5 "
           "sessions before a company is due to report the quarter that is usually its biggest of the year (average "
           "rank within the fiscal year 3.6+ or exactly 4 over the last five years); hold 10 or 20 days, through "
           "the report. Reason given: investors under-weight a seasonal pattern that is in plain sight, so the "
           "big quarter still surprises them. Long-only.",
           1, {"thr": [3.6, 4.0], "hold": [10, 20], "stop": [None]},
           s_earnings_season, ("thr",), added="2026-12-26"),
    Family("follow_through_noholiday_long", "Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The follow_through_long rule with one pre-set "
           "condition: no entry in holiday tape. Reason given: thin holiday volume leaves movers without follow-on "
           "buyers. Counts as new trials. Long-only.",
           1, {"thr": [0.0, 0.005], "hold": [1, 3], "stop": [None]},
           s_follow_long_noholiday, ("thr",), added="2026-12-26"),
    Family("gap_hold_noholiday_long", "Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_long rule with one pre-set condition: no entry in "
           "holiday tape. Counts as new trials. Long-only.",
           1, {"g": [0.05, 0.10, 0.20], "hold": [5, 10, 20], "stop": [None, 0.10]},
           s_gap_hold_noholiday, ("g",), added="2026-12-26"),
    Family("gap_hold_follow_noholiday_long", "Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_follow_long rule with one pre-set "
           "condition: no entry in holiday tape. Counts as new trials. Long-only.",
           1, {"g": [0.05, 0.10, 0.20], "hold": [5, 10, 20], "stop": [None, 0.10]},
           s_gap_hold_follow_noholiday, ("g",), added="2026-12-26"),
    Family("rsplit_cheap_borrow_short", "Weekly study W2027-01-01-1 (pre-stated conditional trial): short on the day a "
           "reverse split takes effect only when IBKR's real borrow fee that day is under 100% a year; hold 5. The "
           "parent's own setting, one version. Needs a margin account.",
           -1, {"f": [2], "hold": [5], "stop": [None]},
           s_rsplit_cheap_borrow, ("f",), borrow={"main": 0.25, "small": 0.60}, added="2027-01-02"),
    Family("late_results_short", "SEC 8-K store. Short the next open when a company with 4+ results filings has "
           "filed none for 80 or 100 sessions since its last (a normal quarter is about 63); hold 20 or 40 days. "
           "Reason: late results often hide accounting or funding trouble; risk: some companies just stop filing "
           "results as 8-Ks. Needs a margin account.",
           -1, {"late": [80, 100], "hold": [20, 40], "stop": [None]},
           s_late_results, ("late",), borrow={"main": 0.03, "small": 0.10}, added="2026-12-09"),
    Family("issuer_tender_long", "Crawler project's SEC form history. Buy the next open after a company files an "
           "issuer tender offer for its own shares (Schedule TO-I, often a Dutch auction buyback; fund names dropped); "
           "hold 20 or 60 days. Reason: buying back stock at a premium signals management thinks it is cheap and "
           "shrinks supply (Lakonishok and Vermaelen 1990); risk: many are small odd-lot or debt-linked offers. "
           "Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_issuer_tender, (), added="2026-12-09"),
    Family("resale_effective_short", "Crawler project's SEC form history. Short the next open after a registration "
           "goes effective (SEC EFFECT notice) at a seasoned company that filed an S-1 in the 60 or 120 sessions "
           "before; hold 10 or 20 days. Reason: resale registrations free PIPE and warrant shares, and holders sell "
           "as soon as they can; risk: costly borrow on small caps. Needs a margin account.",
           -1, {"lookback": [60, 120], "hold": [10, 20], "stop": [None]},
           s_resale_effective, ("lookback",), borrow={"main": 0.05, "small": 0.20}, added="2026-12-09"),
    Family("low_vol_long", "Mainstream anomaly, not tested yet in the loop. Each week buy the 10 or 30 stocks with "
           "the lowest 60-day volatility; hold 20 or 40 days. Reason: investors overpay for lottery-like volatile "
           "stocks and leave calm ones cheap (Ang et al. 2006, Baker et al. 2011); risk: small per-trade moves that "
           "fees eat. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_low_vol, ("k",), added="2026-12-09"),
    Family("followon_discount_long", "Crawler project's SEC form history. Buy the next open after a priced follow-on "
           "offering (424B4) at a seasoned company whose stock fell 5% or 10%+ on the filing day; hold 5 or 10 days. "
           "Reason: the offer discount is a one-off supply hit that recovers once the deal is placed (Corwin 2003); "
           "risk: weak companies keep raising. Long-only.",
           1, {"drop": [0.05, 0.10], "hold": [5, 10], "stop": [None]},
           s_followon_discount, ("drop",), added="2026-12-09"),
    Family("upsized_ipo_long", "Crawler project's SEC form history. Buy 20 or 40 sessions after an IPO is upsized "
           "at pricing (S-1MEF or F-1MEF on a company with no trading record yet), once it trades enough for the "
           "liquidity tiers; hold 20 or 60 days. Reason: upsizing reveals excess demand, and strong-demand IPOs keep "
           "drifting as analyst coverage starts after the quiet period; risk: hot IPOs also mean-revert. Long-only.",
           1, {"lag": [20, 40], "hold": [20, 60], "stop": [None]},
           s_upsized_ipo, ("lag",), added="2026-12-09"),
    Family("foreign_ipo_short", "Crawler project's SEC form history. Short 20 or 40 sessions after a foreign issuer's "
           "IPO prospectus (424B4 after an F-1, no trading record before); hold 20 or 60 days. Reason: small foreign "
           "IPOs are thinly floated and fade as early holders sell; risk: violent squeezes on tiny floats, costly "
           "borrow. Needs a margin account.",
           -1, {"lag": [20, 40], "hold": [20, 60], "stop": [None]},
           s_foreign_ipo, ("lag",), borrow={"main": 0.05, "small": 0.20}, added="2026-12-09"),
    Family("fee_collapse_long", "IBKR real borrow history (movers lab pull, Dec 2021 on). Buy the next open after "
           "a stock's borrow fee falls to a quarter or a tenth of its level 10 sessions earlier, from 50%+ a year; "
           "hold 5 or 10 days. Reason: the end of a borrow squeeze means lenders are back or shorts have covered, so "
           "the selling pressure behind the dear fee has passed; risk: fees also fall when the stock has already "
           "collapsed. Long-only.",
           1, {"drop": [0.25, 0.10], "hold": [5, 10], "stop": [None]},
           s_fee_collapse, ("drop",), added="2026-12-09"),
    Family("russell_deletion_long", "SEC shares x price ranking as a Russell proxy. Buy at the close of Russell "
           "reconstitution day (last Friday of June) stocks that ranked in the top 3,000 by market value on last "
           "year's rank day (end of April) but below 3,200 or 3,500 on this year's; hold 20 or 40 days. Reason: index "
           "funds dump deletions at the reconstitution close and the forced selling reverses (Madhavan 2003); risk: "
           "the proxy misses Russell's own rules. Long-only.",
           1, {"cut": [3200, 3500], "hold": [20, 40], "stop": [None]},
           s_russell_deletion, ("cut",), added="2026-12-09"),
    Family("rights_plan_long", "SEC 8-K store. Buy the session after an 8-K with items 1.01 + 3.03 and no 5.03 "
           "(a shareholder rights plan, or poison pill, rather than a reverse split); hold 20 or 60 days. Reason: "
           "boards adopt pills when a bidder or activist is circling, so the takeover interest is real; risk: pills "
           "also entrench boards and deter bids. Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_rights_plan, (), added="2026-12-09"),
    Family("agreement_termination_short", "SEC 8-K store. Short the session after an 8-K reporting the termination "
           "of a material agreement (item 1.02) with no new agreement alongside; hold 10 or 20 days. Reason: lost "
           "customers, licences or credit lines are bad news that markets absorb slowly; risk: many terminations are "
           "routine refinancings. Needs a margin account.",
           -1, {"hold": [10, 20], "stop": [None]},
           s_agreement_termination, (), borrow={"main": 0.03, "small": 0.10}, added="2026-12-09"),
    Family("pre_holiday_long", "Calendar anomaly, not tested on stocks in the loop (FOMC/turn-of-month/day-of-week "
           "failed on index ETFs). Buy the 10 or 30 least-traded stocks in the tier at the open of the last session "
           "before a US market holiday; hold 1 or 3 days. Reason: pre-holiday returns run several times normal and "
           "concentrate in small stocks (Ariel 1990, Kim and Park 1994); risk: tiny per-trade edge that fees eat. "
           "Long-only.",
           1, {"k": [10, 30], "hold": [1, 3], "stop": [None]},
           s_pre_holiday, ("k",), added="2026-12-10"),
    Family("ipo_followon_short", "Crawler project's SEC form history. Short the session after a new S-1 or F-1 at a "
           "company that listed within the previous 120 sessions (an early follow-on or resale shelf); hold 20 or "
           "40 days. Reason: fresh supply lands before the float has settled and IPO holders get a way out; risk: "
           "hot young stocks squeeze. Needs a margin account.",
           -1, {"hold": [20, 40], "stop": [None]},
           s_ipo_followon, (), borrow={"main": 0.05, "small": 0.20}, added="2026-12-10"),
    Family("shelf_takedown_absorbed_long", "Crawler project's SEC form history. Buy the next open after a shelf "
           "takedown (424B5) at a seasoned company whose stock closed flat-or-up (0% or +2%) on the filing day; hold 10 "
           "or 20 days. Reason: an offering absorbed without a price hit shows real demand, and the overhang is gone "
           "once it prices; risk: at-the-market programs keep selling. Long-only.",
           1, {"min_ret": [0.0, 0.02], "hold": [10, 20], "stop": [None]},
           s_shelf_takedown_absorbed, ("min_ret",), added="2026-12-10"),
    Family("overnight_momentum_long", "Web research (Lou, Polk and Skouras 2019, 'A tug of war'). Each week buy the "
           "10 or 30 stocks with the biggest summed overnight (close-to-open) gains over the last 20 sessions; hold 5 or "
           "20 days. Reason: overnight returns persist because the same clienteles keep buying at the open; risk: the "
           "intraday leg reverses and eats it. Long-only.",
           1, {"k": [10, 30], "hold": [5, 20], "stop": [None]},
           s_overnight_momentum, ("k",), added="2026-12-10"),
    Family("residual_momentum_long", "Web research (Blitz, Huij and Martens 2011, residual momentum). Each month buy "
           "the 10 or 30 stocks with the best 12-1 month stock-specific return (after removing the part explained by "
           "the S&P 500), scaled by its volatility; hold 20 or 40 days. Reason: investors under-react to firm-specific "
           "news, and stripping out market moves avoids the momentum crashes that hit plain momentum after sharp "
           "rebounds. First test on the panel with delisted stocks. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_residual_momentum, ("k",), added="2026-12-12"),
    Family("smooth_momentum_long", "Web research (Da, Gurun and Warachka 2014, 'frog in the pan'). Each month, among "
           "the 100 best 12-1 month performers, buy the 10 or 30 with the highest share of up days; hold 20 or 40 days. "
           "Reason: gains made in many small steps go unnoticed and keep going, unlike jumpy ones; risk: momentum "
           "crashes in sharp rebounds. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_smooth_momentum, ("k",), added="2026-12-10"),
    Family("long_term_reversal_long", "Web research (De Bondt and Thaler 1985, long-term reversal). Each month buy the "
           "10 or 30 stocks with the worst return from 5 years to 1 year ago that have turned up over the last year; "
           "hold 20 or 60 days. Reason: multi-year losers overshoot and mean-revert once the selling ends; risk: value "
           "traps and delisting. Long-only.",
           1, {"k": [10, 30], "hold": [20, 60], "stop": [None]},
           s_long_term_reversal, ("k",), added="2026-12-10"),
    Family("price_cross_long", "Market-structure idea. Buy the next open after a stock's first close at or above $5 or "
           "$10 in 120 sessions (no split in that span) on 2x+ volume; hold 10 or 20 days. Reason: crossing $5/$10 opens "
           "the stock to margin lending, funds with price floors and screens, bringing new buyers; risk: the move that "
           "got it there fades. Long-only.",
           1, {"level": [5.0, 10.0], "hold": [10, 20], "stop": [None]},
           s_price_cross, ("level",), added="2026-12-10"),
    Family("dividend_initiation_long", "Web research (Michaely, Thaler and Womack 1995). Buy the next open after a "
           "company's first ex-dividend date in 500+ sessions (found from the raw/adjusted price ratio); hold 20 or 60 "
           "days. Reason: starting a dividend signals durable cash flow and the market under-reacts; risk: the ex-date "
           "comes weeks after the announcement. Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_dividend_initiation, (), added="2026-12-10"),
    Family("breadth_thrust_long", "Web research (Zweig breadth thrust), built on the whole panel. On the first breadth "
           "thrust in 60 sessions (10-day share of rising stocks from under 40% to over 61.5% within 10 days) buy the "
           "10 or 30 strongest 60-day performers; hold 20 or 60 days. Reason: thrusts mark the start of broad rallies "
           "and leaders lead; risk: rare (a few a year). Long-only.",
           1, {"k": [10, 30], "hold": [20, 60], "stop": [None]},
           s_breadth_thrust, ("k",), added="2026-12-10"),
    Family("up_streak_long", "Price-pattern idea, not tested yet. Buy the next open after a stock's 7th or 9th "
           "higher close in a row on above-average volume; hold 5 or 20 days. Reason: long streaks show steady "
           "accumulation that tends to persist; risk: exhaustion. Long-only.",
           1, {"n": [7, 9], "hold": [5, 20], "stop": [None]},
           s_up_streak, ("n",), added="2026-12-10"),
    Family("crash_reclaim_long", "Trend-change idea. A stock that fell 50% or 70% from its 1-year high closes above its "
           "200-day average for the first time in 120 sessions on 1.5x volume: buy the next open, hold 20 or 60 days. "
           "Reason: the first reclaim of the long trend line marks the end of forced selling; risk: bear-market rallies. "
           "Long-only.",
           1, {"fall": [0.5, 0.7], "hold": [20, 60], "stop": [None]},
           s_crash_reclaim, ("fall",), added="2026-12-10"),
    Family("quiet_period_long", "Web research (Bradley, Jordan and Ritter 2003, IPO quiet period). Buy a newly listed "
           "stock at its 18th or 21st session, just before the 25-day quiet period ends and the underwriters' analysts "
           "start coverage; hold 5 or 10 days. Reason: initiations are nearly always buy ratings and move the stock; "
           "risk: widely known. Long-only.",
           1, {"day": [18, 21], "hold": [5, 10], "stop": [None]},
           s_quiet_period, ("day",), added="2026-12-10"),
    Family("s8_young_short", "Crawler project's SEC form history. Short the next open after a Form S-8 (employee plan "
           "shares registered) at a company listed 20-250 sessions; hold 10 or 20 days. Reason: staff and early holders "
           "get freely saleable stock; risk: hot young names squeeze. Needs a margin account.",
           -1, {"hold": [10, 20], "stop": [None]},
           s_s8_young, (), borrow={"main": 0.05, "small": 0.20}, added="2026-12-10"),
    Family("rs_crash_day_long", "Relative-strength idea. On a day the S&P 500 ETF falls 2% or 3%+, buy the next open "
           "in stocks that closed up 3%+ on 1.5x volume; hold 10 or 20 days. Reason: buying against a rout shows strong "
           "demand, and those names lead the rebound; risk: one-off news. Long-only.",
           1, {"spy_drop": [0.02, 0.03], "hold": [10, 20], "stop": [None]},
           s_rs_crash_day, ("spy_drop",), added="2026-12-11"),
    Family("down_resilience_long", "Web research (downside beta, Ang, Chen and Xing 2006, tested here in its defensive "
           "form). Each month buy the 10 or 30 stocks that held up best on the market's down days over the last 120 "
           "sessions; hold 20 or 40 days. Reason: steady defensive demand; risk: the opposite (high downside beta earns "
           "more) is the paper's finding. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_down_resilience, ("k",), added="2026-12-11"),
    Family("month_end_losers_long", "Calendar flow idea. On the second-to-last session of each month buy the 10 or 30 "
           "worst performers of the month so far; hold 5 or 10 days. Reason: month-end fund selling and window dressing "
           "push losers down and new-month inflows lift them; risk: losers keep losing. Long-only.",
           1, {"k": [10, 30], "hold": [5, 10], "stop": [None]},
           s_month_end_losers, ("k",), added="2026-12-11"),
    Family("momentum_acceleration_long", "Web research (momentum acceleration). Each month buy the 10 or 30 stocks whose "
           "6-month return beats their previous 6-month return by the most (and is positive); hold 20 or 40 days. "
           "Reason: accelerating trends attract more buyers; risk: blow-off tops. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_momentum_acceleration, ("k",), added="2026-12-11"),
    Family("earn_gapup_from_low_long", "SEC 8-K store. On a results day (item 2.02) a stock trading within 10% of its "
           "1-year low gaps up 5% or 10%+ and closes above the open: buy the next open, hold 20 or 60 days. Reason: a first "
           "good report from the lows starts a turnaround that analysts price slowly; risk: dead-cat bounce. Long-only.",
           1, {"gap_min": [0.05, 0.10], "hold": [20, 60], "stop": [None]},
           s_earn_gapup_from_low, ("gap_min",), added="2026-12-11"),
    Family("close_spike_nonews_short", "SEC 8-K store plus price. A stock jumps 20% or 40%+ on 5x volume and closes near "
           "the high with no 8-K that day or the day before (and not already a 20-day runner): short the next open, hold "
           "3 or 10 days. Reason: news-less closing ramps in thin stocks are promotion or squeezes that give back; risk: "
           "news lands later. Needs a margin account.",
           -1, {"jump": [0.20, 0.40], "hold": [3, 10], "stop": [None]},
           s_close_spike_nonews, ("jump",), borrow={"main": 0.05, "small": 0.20}, added="2026-12-11"),
    Family("low_turnover_momentum_long", "Web research (Lee and Swaminathan 2000, volume and momentum). Each month, "
           "among the 100 best 12-1 month performers, buy the 10 or 30 whose recent trading volume is lowest against "
           "their own norm; hold 20 or 40 days. Reason: winners nobody is chasing yet have further to run; risk: "
           "momentum crashes. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_low_turnover_momentum, ("k",), added="2026-12-11"),
    Family("intraday_reversal_long", "Web research (Lou, Polk and Skouras 2019, the intraday leg). Each week buy the 10 "
           "or 30 stocks with the worst summed open-to-close returns over 20 sessions while their overnight returns "
           "were positive; hold 5 or 20 days. Reason: intraday selling by arbitrageurs reverses; risk: the overnight "
           "leg of this paper already failed here. Long-only.",
           1, {"k": [10, 30], "hold": [5, 20], "stop": [None]},
           s_intraday_reversal, ("k",), added="2026-12-11"),
    Family("low_skew_long", "Web research (Boyer, Mitton and Vorkink 2010, idiosyncratic skewness). Each month buy the "
           "10 or 30 stocks with the most left-skewed daily returns over 120 sessions (and up over that span); hold 20 or "
           "40 days. Reason: investors overpay for lottery-like right skew, so left-skewed stocks are cheap; risk: the "
           "left tail. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_low_skew, ("k",), added="2026-12-11"),
    Family("close_location_long", "Price-pattern idea. Each week buy the 10 or 30 stocks whose closes have sat highest "
           "in their daily ranges over 20 sessions (and are up over that span); hold 5 or 20 days. Reason: persistent "
           "buying into the close marks institutional accumulation; risk: crowded closing auctions. Long-only.",
           1, {"k": [10, 30], "hold": [5, 20], "stop": [None]},
           s_close_location, ("k",), added="2026-12-11"),
    Family("high52_proximity_long", "Mainstream momentum, not tested yet in the loop. Each week buy the 10 or 30 "
           "stocks closest to their 52-week high; hold 20 or 40 days. Reason: investors anchor on the 52-week high "
           "and under-react to news that pushes a stock through it (George and Hwang 2004); risk: crowded, and it "
           "crashes in sharp rebounds. Long-only.",
           1, {"k": [10, 30], "hold": [20, 40], "stop": [None]},
           s_high52_proximity, ("k",), added="2026-12-09"),
    Family("newsless_reversal_long", "Each week buy the 10 or 30 worst 5-day performers that filed no 8-K in those "
           "5 days; hold 5 or 10 days. Reason: drops without company news are liquidity-driven and tend to reverse "
           "(news-driven drops drift); risk: news outside SEC filings (analyst, sector) is not seen. Long-only.",
           1, {"k": [10, 30], "hold": [5, 10], "stop": [None]},
           s_newsless_reversal, ("k",), added="2026-12-09"),
    Family("borrow_squeeze_long", "Real IBKR borrow history (movers lab, Dec 2021 on). Buy the next open after a "
           "stock's borrow fee, known the day before, jumps 3x or 5x within 5 sessions to 50%+ a year; hold 5 or 10 "
           "days. Reason: crowded shorts and vanishing lendable shares fuel squeezes; risk: fees jump because bad news "
           "is coming. Long-only. No signals before Dec 2021, so 2021 has no trades.",
           1, {"jump": [3.0, 5.0], "hold": [5, 10], "stop": [None]},
           s_borrow_squeeze, ("jump",), added="2026-12-09"),
    Family("ipo_first_results_long", "Crawler project's SEC form history plus the 8-K store. Buy the next open after "
           "a newly listed company's first results 8-K (within 150 sessions of its IPO prospectus, Form 424B4) when "
           "the stock closes up that day; hold 10 or 20 days. Reason: the first report re-rates new issues and "
           "brings analyst coverage; risk: lock-up expiries fall in the same window. Long-only.",
           1, {"hold": [10, 20], "stop": [None]},
           s_ipo_first_results, (), added="2026-12-09"),
    Family("offering_withdrawn_long", "Crawler project's SEC form history. Buy the next open after the company "
           "withdraws a share registration (Form RW: a planned offering called off); hold 10 or 20 days. Reason: the "
           "new supply that hung over the stock is gone; risk: withdrawals also follow failed deals and weak demand. "
           "Long-only.",
           1, {"hold": [10, 20], "stop": [None]},
           s_offering_withdrawn, (), added="2026-12-08"),
    Family("stock_deal_acquirer_short", "Crawler project's SEC form history. Short the next open after the company "
           "files an S-4/F-4 to issue shares for an acquisition; hold 20 or 60 days. Reason: merger-arbitrage funds "
           "short the acquirer and stock-paid deals tend to lag; risk: most acquirers are large and steady. Needs a "
           "margin account.",
           -1, {"hold": [20, 60], "stop": [None]},
           s_stock_deal_acquirer, (), borrow={"main": 0.03, "small": 0.10}, added="2026-12-08"),
    Family("passive_13g_long", "Crawler project's SEC form history. Buy the next open after a new Schedule 13G (a "
           "passive investor crossing 5%; amendments excluded; banks and fund managers named as the subject dropped); "
           "hold 20 or 60 days. Reason: a new large holder has done the homework and keeps buying; risk: 13Gs are "
           "routine index and fund filings. Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_passive_13g, (), added="2026-12-08"),
    Family("deregistration_short", "Crawler project's SEC form history. Short the next open after the company files "
           "to stop SEC reporting or to delist voluntarily (Form 15-12G/15-12B, issuer Form 25); hold 10 or 20 days. "
           "Reason: going dark strands holders and forces selling; risk: most are mergers closing (price pinned) and "
           "borrow is scarce. Needs a margin account.",
           -1, {"hold": [10, 20], "stop": [None]},
           s_deregistration, (), borrow={"main": 0.05, "small": 0.20}, added="2026-12-08"),
    Family("tender_target_long", "Crawler project's SEC form history. Buy the next open after a third-party tender "
           "offer (Schedule TO-T) for the company; hold 10 or 20 days. Reason: the offer price anchors the stock and "
           "bumps or rival bids add upside; risk: deals break and the spread is thin after costs. Long-only.",
           1, {"hold": [10, 20], "stop": [None]},
           s_tender_target, (), added="2026-12-08"),
    Family("despac_close_short", "Crawler project's SEC form history, a new test of the de-SPAC idea that was "
           "untestable on tickers (8 trades on 7 Dec): short the next open after a de-SPAC closing filing (8-K12B or "
           "8-K12G3), matched by company id; hold 20 or 60 days. Reason: sponsor and PIPE shares unlock and "
           "redemptions leave a thin float; risk: squeezes on tiny floats, costly borrow. Needs a margin account.",
           -1, {"hold": [20, 60], "stop": [None]},
           s_despac_close, (), borrow={"main": 0.05, "small": 0.20}, added="2026-12-08"),
    Family("insider_after_offering_long", "Crawler insider + SEC form fields combined. Buy the session after an "
           "open-market insider purchase ($25k+, no 10b5-1 plan) filed within 10 or 20 sessions after the company's "
           "shelf takedown (424B5); hold 20 or 40 days. Reason: insiders buying straight after the firm sold new "
           "shares say the offering price was too low and the overhang is temporary; risk: token buys to support a "
           "deal. Long-only. Insider data ends 31 Mar 2026.",
           1, {"window": [10, 20], "hold": [20, 40], "stop": [None]},
           s_insider_after_offering, ("window",), added="2026-12-10"),
    Family("insider_big_bite_long", "Crawler insider field, rebuilt from SEC Form 4s. Buy the session after "
           "open-market insider buying worth 0.1% or 0.5% of the company's market value in one day; hold 20 or 40 "
           "days. Reason: a purchase that large is a costly signal; risk: tiny caps make it cheap. Long-only. Insider "
           "data ends 31 Mar 2026.",
           1, {"frac": [0.001, 0.005], "hold": [20, 40], "stop": [None]},
           s_insider_big_bite, ("frac",), added="2026-12-08"),
    Family("quiet_catalyst_long", "Crawler 'first headline in 7 days' flag, rebuilt from the SEC 8-K store. Buy the "
           "next open after the first non-earnings 8-K in 60 or 120 sessions lands on a day the stock closes up 10%+ "
           "on 3x volume; hold 10 or 20 days. Reason: news at an unwatched stock is re-rated over days; risk: pumps. "
           "Long-only.",
           1, {"quiet": [60, 120], "hold": [10, 20], "stop": [None]},
           s_quiet_catalyst, ("quiet",), added="2026-12-08"),
    Family("registration_spike_short", "First test on the crawler project's SEC form history (2015 on, matched by "
           "company id). Short the next open after a share registration or equity prospectus (S-1, S-3, F-1, F-3, "
           "424B3/4/5; bank-note 424B2 excluded) at a stock up 50% or 100% over 20 sessions; hold 10 or 20 days. "
           "Reason: companies sell new stock into spikes; risk: shelf filings are routine and squeezes run on. Needs "
           "a margin account.",
           -1, {"runup": [0.5, 1.0], "hold": [10, 20], "stop": [None]},
           s_registration_spike, ("runup",), borrow={"main": 0.03, "small": 0.10}, added="2026-12-08"),
    Family("activist_13d_long", "Crawler project's SEC form history. Buy the next open after a new Schedule 13D (an "
           "investor crossing 5% with intent to push for change; amendments excluded; banks and fund managers named "
           "as the subject dropped); hold 20 or 60 days. Reason: activists force buybacks, sales and board changes; "
           "risk: the filing day already prices it. Long-only.",
           1, {"hold": [20, 60], "stop": [None]},
           s_activist_13d, (), added="2026-12-08"),
    Family("impairment_short", "Fresh idea from the SEC 8-K store. Short the next open after a material impairment "
           "filing (8-K item 2.06: the company writes down goodwill or an asset); hold 20 or 60 days. Reason: "
           "write-downs admit a failed deal or business and are often followed by more bad news; risk: the price "
           "already knew. Needs a margin account.",
           -1, {"hold": [20, 60], "stop": [None]},
           s_impairment, (), borrow={"main": 0.03, "small": 0.10}, added="2026-12-08"),
    Family("short_capitulation_long", "Fresh idea from FINRA short volume. Buy a stock that has fallen 15% or 25% in 10 "
           "sessions while its 5-day short-sale share of volume is 10 or 20 points above its 60-day norm; hold 5 or 10 "
           "days. Reason: late short sellers piling into a washed-out stock mark the low and must buy back; risk: "
           "shorts are often right. Long-only.",
           1, {"jump": [0.10, 0.20], "fall": [0.15, 0.25], "hold": [5, 10], "stop": [None]},
           s_short_capitulation, ("jump", "fall"), added="2026-12-08"),
    Family("auditor_change_short", "Fresh idea from the SEC 8-K store. Short the next open after an auditor change (8-K "
           "item 4.01); hold 20 or 60 days. Reason: auditor exits often come before restatements or going-concern "
           "doubts; risk: most changes are routine fee rotations. Needs a margin account.",
           -1, {"hold": [20, 60], "stop": [None]},
           s_auditor_change, (), borrow={"main": 0.03, "small": 0.10}, added="2026-12-08"),
    SwitchBook("strategy_switch_v13", "Follow-up to v12, stated before the run and counted as a new trial: v13 = v1 with "
               "ONLY the turnaround-hire part (new_boss_turnaround_long, main and small) added to the pool. Reason: it "
               "was the one new part that paid inside v12 (+4 to +7% a trade); risk: that choice was made after "
               "seeing v12's results, so the test years flatter it and the holdout has already been used by v12.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "extra": ["new_boss"]},
               None, (), added="2026-12-08"),
    Family("restructure_turnaround_long", "Fresh idea, sibling of the turnaround hire. A restructuring filing (8-K item "
           "2.05: layoffs, closures, exit costs) at a stock down 20% or 40%+ over 60 sessions: buy and hold 20 or 40 "
           "days. Reason: cost cuts at a depressed price reset the earnings path; risk: restructurings often come "
           "before worse news. Long-only.",
           1, {"fall": [0.20, 0.40], "hold": [20, 40], "stop": [None]},
           s_restructure_turnaround, ("fall",), added="2026-12-08"),
    SwitchBook("strategy_switch_v12", "The 'more high-% longs' lever for the 2%/week gap (James 6 Dec 23:54), stated "
               "before the run: v12 = v1 with the 9 rare-event long parts of rare_events_long_book added to its pool "
               "(33 parts), switched on and ranked by the same table, still at most 3 new trades a day. Reason: the "
               "account sits three-quarters idle and the pool is short of longs; risk: thin new parts add noise to the "
               "table, and they were picked knowing their test results. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "extra": ["rare_longs"]},
               None, (), added="2026-12-08"),
    SwitchBook("strategy_switch_v11", "New condition layers for the switch table (plan told to James 6 Dec 23:19; "
               "lesson from v4-v10: add information, not timing rules). v11 = v1 with ONE more layer in each market "
               "condition, stated before the run: the stock's own recent volatility against its normal (calm, normal, "
               "hot), whether big movers are following through (fading, running), or the stock's short interest (low, "
               "mid, high); or the S&P's own volatility in place of the trend. Walk-forward picks one each year. "
               "Reason: a part may pay only in hot stocks or crowded shorts; risk: thinner cells, noisier table. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers+stock_vol", "vix+spy_trend+movers+follow",
                                              "vix+spy_trend+movers+si", "vix+movers+spy_vol"], "max_day": [3]},
               None, (), added="2026-12-07"),
    SwitchBook("strategy_switch_v10", "Real borrow in the switcher (plan told to James 6 Dec 23:19; Monday's first "
               "pick BNAI cannot be borrowed). v10 = v1 with every short dropped if its estimated borrow fee (model on "
               "IBKR fees, data known that day) is above 30% or 100% a year; the next-best candidate takes the slot. "
               "Stated before the run. Asks how much of the switcher survives on shorts a broker would lend. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "max_fee": [30.0, 100.0]},
               None, (), added="2026-12-07"),
    SwitchBook("strategy_switch_v9", "Tail protection for shorts (plan told to James 6 Dec 23:19; stakes can now reach "
               "10%, and the worst shorts on history lost 140-260%). v9 = v1 plus a resting buy-stop on every short at "
               "50% or 100% above the entry price, filled at the stop or at the open if the stock gaps through it. "
               "Stated before the run. Reason: caps the squeeze tail; risk: stops out shorts that would have come back. "
               "One idea; shorts need margin.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "short_stop": [0.5, 1.0]},
               None, (), added="2026-12-07"),
    SwitchBook("strategy_switch_v8", "James 6 Dec 18:04: is there a benefit to cutting a long hold early when it far "
               "exceeds the expected return? v8 = v1 plus a profit-take, stated before the run: close at the first "
               "close where the gain is 2x or 3x the trade's expected net ('fixed'), or once that is reached trail "
               "it and close after giving back a quarter of the best gain ('trail'). Reason: frees slots sooner and "
               "banks outsized moves; risk: it cuts the few big winners that carry the average. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3],
                   "take": ["fixed", "trail"], "take_m": [2.0, 3.0]},
               None, (), added="2026-12-06"),
    SwitchBook("strategy_switch_v7", "James 6 Dec 17:48: compare the signal price with a live price at the open, "
               "work out the opportunity again and let a different stock take the slot. v7 = v1 with every candidate's "
               "expected net adjusted by its move from the signal close to the open (in the trade's direction, times "
               "0.5 or 1), then re-ranked; best 3 that still clear the bar are taken. Both directions stated before "
               "the run: 'minus' (a gap in the trade's favour has used up edge) and 'plus' (it confirms the trade). "
               "History uses the opening print. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3],
                   "open_rank": ["minus", "plus"], "open_w": [0.5, 1.0]},
               None, (), added="2026-12-06"),
    SwitchBook("strategy_switch_v6", "James 6 Dec 17:41: should picks be checked again at the open in case the "
               "pre-market picture has changed? v6 = v1 plus an open check, stated before the run: the day's picks "
               "are fixed before the open; a pick is skipped (not replaced) if the stock opens gapped 5% or 10%+ from "
               "the prior close in the trade's favour (the move has already happened), against it (something "
               "changed overnight), or either way. Borrow and halts cannot be tested on history. One idea.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3],
                   "open_chk": ["favour", "against", "both"], "open_x": [0.05, 0.10]},
               None, (), added="2026-12-06"),
    SwitchBook("strategy_switch_v5", "James 6 Dec 17:00: 'does it take market conditions into account when selling?' "
               "v1 uses conditions only to open trades; each then runs its fixed hold. v5 = v1 plus a condition-aware "
               "exit, stated before the run: close an open trade at the close of the first later day whose market "
               "condition (VIX band, S&P trend, movers) switches its strategy off, either always ('all') or only if "
               "the trade is losing then ('losing'). Reason: a strategy that only pays in some conditions should not "
               "be held through the ones where it loses. Max 3 trades a day. One idea; shorts need margin.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "exit_off": ["all", "losing"]},
               None, (), added="2026-12-06"),
    Family("earn_gapdown_rebound_long", "B039, SEC 8-Ks back to 2015: results filing (item 2.02) and the stock opens "
           "5-10%+ below the prior close and closes down: buy the next open, hold 5-10 days. Reason: the news lab "
           "found $1bn+ stocks rebound after analyst cuts; earnings gap-downs are the same forced, crowded selling. Long-only.",
           1, {"gap": [0.05, 0.10], "hold": [5, 10], "stop": [None]},
           s_earn_gapdown, ("gap",), added="2026-12-06"),
    Family("restatement_short", "B040, SEC 8-K item 4.02 (prior financials can't be relied on): short the next open, "
           "hold 10-20 days. Reason: restatements bring late filings, lawsuits and index or fund selling over the "
           "following weeks. Needs margin.",
           -1, {"hold": [10, 20], "stop": [None]},
           s_restatement, (), borrow={"main": 0.25, "small": 0.60}, added="2026-12-06"),
    Family("exec_exit_short", "B041, SEC 8-K item 5.02 filed on its own (no exhibits, so likely an unplanned officer "
           "exit) on a day the stock falls 3-5%+: short the next open, hold 5-10 days. Reason: abrupt CEO/CFO exits "
           "often come ahead of worse news. Needs margin.",
           -1, {"drop": [0.03, 0.05], "hold": [5, 10], "stop": [None]},
           s_exec_exit, ("drop",), borrow={"main": 0.25, "small": 0.60}, added="2026-12-06"),
    SwitchBook("strategy_switch_v4", "James 6 Dec: optimise the switcher, step 3: make it adapt in real time. Stated "
               "before the run, each for a reason: (1) the switch table is rebuilt every MONTH from trades that had "
               "already closed (v1 rebuilt it once a year, and its 30-day gap let a few 40-60 day trades count before "
               "they had finished); this is how the live table is built each round; (2) strategy momentum, from the "
               "research on factor momentum (recent winners among strategies keep winning): a strategy whose trades "
               "closed in the last 12 months lost money on average is off, or not (grid); (3) a strategy needs 10 "
               "earlier trades in a market condition to be on there, or not (grid); (4) a stock already held is not "
               "entered again, long or short, until it has closed (fixes v1 holding SA long and short at once). "
               "Max 3 trades a day. One idea; shorts need margin.",
               1, {"thr": [0.005], "layers": ["vix+spy_trend+movers"], "max_day": [3], "refit": ["month"],
                   "hold_block": [True], "mom_days": [0, 365], "n_min": [0, 10]},
               None, (), added="2026-12-06"),
    Family("buyback_shrink_long", "Each month buy the stocks whose share count (SEC filings, split-adjusted) fell "
           "most over the past year, by 3-5%+ (net buybacks: firms buy back cheap stock). Long-only.",
           1, {"shrink": [0.03, 0.05], "k": [10, 30], "hold": [20, 40], "stop": [None, 0.15]},
           s_buyback, ("shrink", "k"), added="2026-12-05"),
    Family("dilution_short", "Each month short the stocks whose share count (SEC filings, split-adjusted) grew "
           "most over the past year, by 20-50%+ (heavy issuers underperform). Needs a margin account.",
           -1, {"grow": [0.2, 0.5], "k": [10, 30], "hold": [20, 40], "stop": [None, 0.25]},
           s_dilution, ("grow", "k"), borrow={"main": 0.05, "small": 0.15}, added="2026-12-05"),
    ExtHours("ext_volume_gap_long", "James's idea: buy a stock gapping up 3-10%+ in the pre-market on heavy after-hours + "
             "pre-market volume (10-25%+ of a normal day), at the 2 PM UK pre-market price or at the open, hold 1-5 days; "
             "with and without a 50m shares-outstanding cap. Long-only.",
             1, {"entry": ["pm", "open"], "ext": [0.10, 0.25], "gap": [0.03, 0.10], "max_shares": [None, 50e6],
                 "hold": [1, 3, 5], "stop": [None, 0.10]}, None, (), added="2026-12-05"),
    ExtHoursFade("ext_volume_gap_fade_short", "Short a stock gapping up 10-25%+ in the pre-market on extreme extended-hours "
                 "volume (50-100%+ of a normal day), at the pre-market price or the open, hold 1-5 days (the frenzy "
                 "fades). Needs a margin account and borrow.",
                 -1, {"entry": ["pm", "open"], "ext": [0.5, 1.0], "gap": [0.10, 0.25], "max_shares": [None, 50e6],
                      "hold": [1, 3, 5], "stop": [None, 0.25]}, None, (),
                 borrow={"main": 0.10, "small": 0.50}, added="2026-12-05"),
    ExtHoursFade("ext_volume_gapdown_rebound_long", "Buy a stock gapping down 5-10%+ in the pre-market on heavy extended-hours "
                 "volume (10-25%+ of a normal day), at the pre-market price or the open, hold 1-5 days (overreaction "
                 "to bad news absorbed). Long-only.",
                 1, {"entry": ["pm", "open"], "ext": [0.10, 0.25], "gap": [0.05, 0.10], "max_shares": [None, 50e6],
                     "hold": [1, 3, 5], "stop": [None, 0.10]}, None, (), added="2026-12-05"),
    FadeBook("smallcap_fade_short_book", "One pooled book of fade shorts (reverse-split day, dead-cat bounce, pre-market "
             "volume gap fade), with an optional mania guard that stops new shorts while big movers keep running. "
             "Counted as one idea. Needs a margin account and borrow.",
             -1, {"ext": [0.5, 1.0], "guard": [None, 0.0, 0.02], "hold": [5]}, None, (),
             borrow={"main": 0.15, "small": 0.50}, added="2026-12-05"),
    InsiderBuybackBook("insider_buyback_book_long", "One long-only book of 'insiders and the company are buying': "
                       "insider open-market buys and insider buys after a 20-day fall ($1bn+ companies), plus share "
                       "count down 3%+ in a year (buybacks, $3-20m/day stocks). Counted as one idea; each part uses "
                       "the settings its own walk-forward chose for that year. Long-only.",
                       1, {"hold": [20]}, None, (), added="2026-12-05"),
    FundamentalLongBook("fundamental_long_book", "B147. One long-only book of the four accounts-based longs that "
                        "beat random alone but fell too hard (industry momentum, slow asset growth, low accruals, "
                        "earnings surprise): fixed settings k=30 hold 40 (SUE 3+ hold 60), one position per stock. "
                        "Reason: the parts lost in different years, so pooled they may fall less. Counted as one "
                        "idea. Long-only.",
                        1, {"hold": [40]}, None, (), added="2026-12-15"),
    AccountsEventBook("accounts_event_long_book", "Told to James 18 Dec 23:00. One long-only book of the three "
                      "filing-day 'accounts are improving' events that came close alone: tax expense jump, sales "
                      "turning up after 4+ falling quarters, earnings acceleration. Fixed settings (strictest "
                      "trigger and longest hold of each part's grid), one position per stock. Reason: the parts fire "
                      "on different companies and quarters, so pooled the result may be steadier. Different from the "
                      "failed fundamental_long_book (monthly rankings); these are dated events. Counted as one idea. "
                      "Long-only.",
                      1, {"hold": [60]}, None, (), added="2026-12-19"),
    SqueezeShortLive("squeeze_short_live_rule", "The live paper squeeze short, unchanged (close 3x its 10-day low on "
                     "$5m+, $3+, short after 3 days with no new high, stop just above the peak capped at +50%, cover "
                     "day 10, 100%/yr borrow), re-refereed with 2021 in the test years. Needs a margin account.",
                     -1, {"hold": [10]}, None, (), added="2026-12-05"),
    Family("inplay_crash_short", "Movers lab lead: each day short the 1-3 'in play' names (50%+ below the 52-week high, "
           "recent +15% day, wide ranges, $5+) that its boosted-tree model rates most likely to crash -15%, refitted "
           "walk-forward here; never re-short a stock while a short in it is open. Tier small = all $3m+/day names. "
           "Needs a margin account and borrow.",
           -1, {"k": [1, 3], "hold": [5, 10], "stop": [None]}, s_inplay_crash, ("k",),
           borrow={"main": 0.15, "small": 0.50}, added="2026-12-05"),
    CrashOddsShort("crash_odds_short", "Movers lab B029: each day short the one in-play name ($5+) with the highest "
                   "crash odds P(next day -15%) from its tree model refitted year by year, if the odds clear 0/3/5%; "
                   "hold 5 or 10; no re-shorting an open name; per-stock estimated borrow (or the flat rate if dearer). "
                   "Needs a margin account.",
                   -1, {"min_odds": [0.0, 0.03, 0.05], "hold": [5, 10], "stop": [None]}, None, (),
                   borrow={"main": 0.15, "small": 0.50}, added="2026-12-05"),
    CrashOddsShortV2("crash_odds_short_v2", "Movers lab audit 'version 2', pre-stated as one trial: top crash-odds "
                     "in-play name ($5+, $3m+/day) if odds >= 3%, skip days to cover > 5, no entry before a market "
                     "holiday, 100% catastrophe stop with gap fills, cover at day 5; per-stock estimated borrow. "
                     "Odds-scaled sizing reported separately. Needs a margin account.",
                     -1, {"min_odds": [0.03], "hold": [5], "stop": [1.0]}, None, (),
                     borrow={"main": 0.15, "small": 0.50}, added="2026-12-05"),
]
BY_NAME = {f.name: f for f in FAMILIES}
