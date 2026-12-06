"""Strategy switcher book (James, 6 Dec 2026): a bot that knows which strategy suits the market right now.

Pool: every long and short idea the loop has already gated in both tiers among the event families that showed any
edge in a tier (and their weak twins, so the switch must learn to turn losers off), 24 parts. Each part trades the
settings its own walk-forward chose for that year (chosen on earlier years only).

Switch: every trade is tagged with the market bands known before its entry (scenarios.py: VIX band, S&P trend,
small-cap movers temperature). For each test year Y, using only trades that ENTERED before Y (30-day purge), each
part's average net in each band combination is shrunk toward that part's own average (k = 30 trades). A part is
switched on in a band combination when the shrunk figure clears `thr`. Each day at most `max_day` new trades are
taken, highest expected first; one position per stock per day. Counted as ONE idea.

Caveat: the pool was picked from ideas earlier rounds tested, so it knows which families were interesting on the
test years. The locked holdout is the clean check (the crash-odds parts' holdout has been seen by the movers lab).
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from engine import DATA_START, HOLDOUT_START, Rule, events, simulate

PARTS = (
    ("crash_odds_short", "main"), ("crash_odds_short", "small"),
    ("reverse_split_short", "main"), ("reverse_split_short", "small"),
    ("deadcat_short", "main"), ("deadcat_short", "small"),
    ("ext_volume_gap_fade_short", "main"), ("ext_volume_gap_fade_short", "small"),
    ("lottery_short", "main"), ("lottery_short", "small"),
    ("extension_short", "main"), ("extension_short", "small"),
    ("squeeze_short_live_rule", "small"),
    ("gap_hold_long", "main"), ("gap_hold_long", "small"),
    ("first_new_high_long", "main"), ("first_new_high_long", "small"),
    ("new_low_capitulation_long", "main"), ("new_low_capitulation_long", "small"),
    ("tax_loss_rebound_long", "main"), ("tax_loss_rebound_long", "small"),
    ("buyback_shrink_long", "main"), ("buyback_shrink_long", "small"),
    ("insider_buyback_book_long", "main"),
)
_POOL: dict = {}


def _picks(fam, tier):
    from controls import _rows
    rows = [r for r in _rows("ideas.jsonl") if r["family"] == fam and r["tier"] == tier and r.get("picks")]
    return {int(y): p for y, p in rows[0]["picks"].items()} if rows else {}


def _norm(mkt, df: pd.DataFrame) -> pd.DataFrame:
    """ti is the day BEFORE entry for every part. The extended-hours families report the entry day itself, which
    put their trades one day late in the account simulations and the open-position lists (found 6 Dec)."""
    ti = df["ti"].to_numpy().astype(int)
    same = np.asarray(pd.DatetimeIndex(mkt.dates)[ti] == pd.DatetimeIndex(df["entry_date"]))
    if same.any():
        df = df.copy()
        df.loc[same, "ti"] = ti[same] - 1
    return df


def pool(mkt) -> pd.DataFrame:
    """All parts' trades 2017 to date, each year on that year's walk-forward settings (2025's in the holdout)."""
    key = id(mkt)
    if key in _POOL:
        return _POOL[key]
    from families import BY_NAME, clear_cache
    from data import CACHE
    disk = CACHE / f"switch_pool-{mkt.dates[-1].date()}-{len(PARTS)}.pkl"     # 15 minutes to rebuild otherwise
    if disk.exists():
        _POOL[key] = _norm(mkt, pd.read_pickle(disk))
        return _POOL[key]
    out = []
    for name, tier in PARTS:
        fam, picks = BY_NAME.get(name), _picks(name, tier)
        if fam is None or not picks:
            continue
        for y in range(2017, mkt.dates[-1].year + 1):
            p = picks[min(max(y, min(picks)), max(picks))]
            lo = pd.Timestamp(f"{y}-01-01"); hi = pd.Timestamp(f"{y + 1}-01-01")
            if y == 2025:
                hi = HOLDOUT_START
            if y == 2026:
                lo = HOLDOUT_START
            if getattr(fam, "trades", None):
                tr = fam.trades(mkt, tier, p, lo, hi)
                hold = int(p.get("hold", 5))
            else:
                rule = fam.rule(tier, p)
                ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, lo.strftime("%Y-%m-%d"), hi.strftime("%Y-%m-%d"))
                tr = simulate(mkt, ti, ni, rule)
                hold = rule.hold
            if y == 2025:   # the 2025 slice above stops at the holdout; add the holdout on 2025's settings
                pass
            if len(tr):
                tr = tr[["entry_date", "sym", "ti", "ni", "gross", "net", "days"]].copy()
                tr["part"] = f"{name}|{tier}"; tr["side"] = fam.side; tr["hold"] = hold
                tr["pjson"] = json.dumps(p, sort_keys=True, default=str)
                out.append(tr)
        clear_cache(keep_borrow=True)
    df = _norm(mkt, pd.concat(out, ignore_index=True).sort_values("entry_date").reset_index(drop=True))
    import scenarios
    df = scenarios.tag(mkt, df)
    clear_cache(keep_borrow=True)
    _POOL[key] = df
    try:
        df.to_pickle(disk)
    except Exception:
        pass
    return df


def _take(b: pd.DataFrame, max_day: int, hold_block: bool) -> pd.DataFrame:
    """Best expected first, one per stock per day, at most max_day new trades a day. hold_block (version 4): a stock
    the book still holds, long or short, is skipped until that position has closed."""
    b = b.sort_values(["entry_date", "expect"], ascending=[True, False]).drop_duplicates(["entry_date", "sym"])
    if not hold_block:
        return b.groupby("entry_date", group_keys=False).head(max_day)
    ti = b["ti"].to_numpy().astype(int); xi = np.maximum(ti + b["days"].to_numpy().astype(int), ti + 1)
    sym = b["sym"].to_numpy(); held, keep, day, n = {}, np.zeros(len(b), bool), None, 0
    for i in range(len(b)):
        if ti[i] != day:
            day, n = ti[i], 0
        if n >= max_day or held.get(sym[i], -1) >= ti[i] + 1:     # still open on this trade's entry day
            continue
        keep[i] = True; n += 1; held[sym[i]] = xi[i]
    return b[keep]


def book(mkt, thr: float, layers: tuple, max_day: int, k: float = 30.0, score: str = "mean",
         gate: bool = False, refit: str = "year", mom_days: int = 0, mom_min: int = 20, n_min: int = 0,
         hold_block: bool = False) -> pd.DataFrame:
    """score "mean": shrunk band average must clear thr. score "lcb" (version 2): a cautious estimate, the shrunk
    average minus one standard error (part's own trade spread / sqrt(n + k)), must be above zero; trades are ranked
    by it. gate: a part with a losing record on earlier years is off everywhere.
    refit "month" (version 4): the switch table is rebuilt at the start of every month from trades that had already
    CLOSED by then (the way the live table is built each round), instead of once a year. mom_days: a part whose
    trades closed in the last mom_days lost money on average (at least mom_min of them) is off for the month.
    n_min: a part needs at least this many earlier trades in a market condition to be on there."""
    df = pool(mkt)
    df = df.assign(cell=df[list(layers)].astype(str).agg("|".join, axis=1))
    last = mkt.dates[-1]
    if refit == "month":
        ti = df["ti"].to_numpy().astype(int)
        closed = np.maximum(ti + df["days"].to_numpy().astype(int), ti + 1)
        df = df.assign(exit_date=pd.DatetimeIndex(mkt.dates)[np.minimum(closed, mkt.T - 1)])
        df.loc[closed > mkt.T - 1, "exit_date"] = pd.Timestamp("2100-01-01")
        starts = pd.date_range("2019-01-01", last, freq="MS")
        periods = [(t0, t0 + pd.offsets.MonthBegin(1), None) for t0 in starts]
    else:
        periods = []
        for y in range(2019, last.year + 1):
            t0 = HOLDOUT_START if y == 2026 else pd.Timestamp(f"{y}-01-01")
            t1 = pd.Timestamp("2100-01-01") if y == 2026 else min(pd.Timestamp(f"{y + 1}-01-01"), HOLDOUT_START)
            periods.append((t0, t1, t0 - pd.Timedelta(days=30)))
    chosen = []
    for t0, t1, cut in periods:
        train = df[df["exit_date"] < t0] if cut is None else df[df["entry_date"] < cut]
        part_mean = train.groupby("part")["net"].mean()
        g = train.groupby(["part", "cell"])["net"].agg(["size", "mean"])
        shrunk = (g["size"] * g["mean"] + k * part_mean.reindex(g.index.get_level_values(0)).to_numpy()) / (g["size"] + k)
        if score == "lcb":
            sd = train.groupby("part")["net"].std().reindex(g.index.get_level_values(0)).to_numpy()
            shrunk = shrunk - sd / np.sqrt(g["size"] + k)
            on = shrunk[shrunk > 0]
        elif score == "perday":
            on = shrunk[shrunk > 0]
        else:
            on = shrunk[shrunk > thr]
        if n_min:
            on = on[g["size"].reindex(on.index) >= n_min]
        if gate:
            good = set(part_mean[part_mean > 0].index)
            on = on[[p in good for p in on.index.get_level_values(0)]]
        if mom_days and cut is None:
            rec = train[train["exit_date"] >= t0 - pd.Timedelta(days=mom_days)].groupby("part")["net"].agg(["size", "mean"])
            cold = set(rec[(rec["size"] >= mom_min) & (rec["mean"] <= 0)].index)
            on = on[[p not in cold for p in on.index.get_level_values(0)]]
        test = df[(df["entry_date"] >= t0) & (df["entry_date"] < t1)]
        exp = pd.Series(list(zip(test["part"], test["cell"]))).map(on.to_dict()).to_numpy()
        test = test.assign(expect=exp).dropna(subset=["expect"])
        if score == "perday":     # version 3: capital efficiency, expected net per day the slot is tied up
            test = test.assign(expect=test["expect"] / test["hold"].clip(lower=1))
            test = test[test["expect"] > thr]
        chosen.append(test)
    b = pd.concat(chosen, ignore_index=True) if chosen else df.iloc[:0]
    return _take(b, max_day, hold_block).sort_values("entry_date").reset_index(drop=True)


def random_for(mkt, grp: pd.DataFrame, draws: int):
    """Same days, same parts (side, hold, universe, settings), random stocks."""
    from controls import random_benchmark
    from families import BY_NAME, SLIP, tier_mask
    total = np.zeros(draws); w = 0
    for (part, pj), g in grp.groupby(["part", "pjson"]):
        name, tier = part.split("|")
        fam, p = BY_NAME[name], json.loads(pj)
        rule = Rule(side=fam.side, hold=int(g["hold"].iloc[0]), stop=p.get("stop"), target=p.get("target"),
                    slip=SLIP[tier], borrow=fam.borrow[tier] if fam.side < 0 else 0.0)
        total += random_benchmark(mkt, g, rule, tier_mask(mkt, tier), draws) * len(g); w += len(g)
    return total / max(w, 1)
