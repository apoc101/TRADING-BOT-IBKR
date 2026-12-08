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


def pool(mkt, parts=None, tag: str = "switch_pool") -> pd.DataFrame:
    """All parts' trades 2017 to date, each year on that year's walk-forward settings (2025's in the holdout).
    parts/tag: another list of (family, tier) parts pooled the same way under its own cache name (rare-events book)."""
    parts = PARTS if parts is None else parts
    key = (id(mkt), tag, mkt.T, mkt.N, str(mkt.dates[-1]))    # id alone can be reused by a later, different panel
    if key in _POOL:
        return _POOL[key]
    from families import BY_NAME, clear_cache
    from data import CACHE
    disk = CACHE / f"{tag}-{mkt.dates[-1].date()}-{len(parts)}-v2.pkl"     # 15 minutes to rebuild otherwise
    if disk.exists():
        _POOL[key] = _norm(mkt, pd.read_pickle(disk))
        return _POOL[key]
    out = []
    for name, tier in parts:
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
                # a book's own trades carry each sub-part's hold (the insider book's buyback leg holds 40, not 20)
                hold = tr["hold"].astype(int).to_numpy() if "hold" in tr else int(p.get("hold", 5))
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


def _short_stop(mkt, test: pd.DataFrame, stop: float) -> pd.DataFrame:
    """Version 9, catastrophe stop for shorts: a buy-stop resting `stop` above the entry price (1.0 = the stock has
    doubled). Filled at the stop price, or at the open if the stock gaps through it. Costs kept as charged."""
    o, h = mkt.o, mkt.h
    test = test.copy()
    net, gross, days = test["net"].to_numpy().copy(), test["gross"].to_numpy().copy(), test["days"].to_numpy().copy()
    ti = test["ti"].to_numpy().astype(int); ni = test["ni"].to_numpy().astype(int); side = test["side"].to_numpy()
    for j in np.flatnonzero(side < 0):
        e = ti[j] + 1; last = e + int(np.ceil(days[j])) - 1
        if e >= mkt.T or not np.isfinite(o[e, ni[j]]) or o[e, ni[j]] <= 0:
            continue
        sp = o[e, ni[j]] * (1 + stop)
        for dd in range(e, min(last, mkt.T - 1) + 1):
            hi = h[dd, ni[j]]
            if not np.isfinite(hi) or hi < sp:
                continue
            px = max(o[dd, ni[j]], sp) if dd > e else sp
            g = -(px / o[e, ni[j]] - 1)
            if g < gross[j]:
                net[j] = g - (gross[j] - net[j]); gross[j] = g; days[j] = dd - e + 1
            break
    test["net"], test["gross"], test["days"] = net, gross, days
    return test


def _take_profit(mkt, test: pd.DataFrame, mode: str, m: float) -> pd.DataFrame:
    """Version 8. "fixed": close at the first close where the open gain is at least m x the trade's expected net.
    "trail": once that level has been reached, close at the first close that has given back a quarter of the best
    gain seen. Checked on closes only; costs kept as charged for the full hold; days shortened so slots free sooner."""
    o, c = mkt.o, mkt.c
    test = test.copy()
    net, gross, days = test["net"].to_numpy().copy(), test["gross"].to_numpy().copy(), test["days"].to_numpy().copy()
    ti = test["ti"].to_numpy().astype(int); ni = test["ni"].to_numpy().astype(int)
    side = test["side"].to_numpy(); target = m * test["expect"].to_numpy()
    for j in range(len(test)):
        e = ti[j] + 1; last = e + int(np.ceil(days[j])) - 1
        if e >= mkt.T or not np.isfinite(o[e, ni[j]]) or o[e, ni[j]] <= 0:
            continue
        best, armed = -np.inf, False
        for dd in range(e, min(last, mkt.T - 1)):                # an exit before the trade's own last day
            px = c[dd, ni[j]]
            if not np.isfinite(px):
                break
            g = side[j] * (px / o[e, ni[j]] - 1)
            best = max(best, g); armed = armed or g >= target[j]
            if (mode == "fixed" and g >= target[j]) or (mode == "trail" and armed and g <= 0.75 * best):
                net[j] = g - (gross[j] - net[j]); gross[j] = g; days[j] = dd - e + 1
                break
    test["net"], test["gross"], test["days"] = net, gross, days
    return test


def _exit_off(mkt, test: pd.DataFrame, on, layers: tuple, mode: str) -> pd.DataFrame:
    import scenarios
    d = scenarios.daily(mkt)
    cells = np.array(["|".join(str(d[k][i]) for k in layers) for i in range(mkt.T)])
    onset = set(on.index) if hasattr(on, "index") else set(on)
    o, c = mkt.o, mkt.c
    test = test.copy()
    net, gross, days = test["net"].to_numpy().copy(), test["gross"].to_numpy().copy(), test["days"].to_numpy().copy()
    ti = test["ti"].to_numpy().astype(int); ni = test["ni"].to_numpy().astype(int)
    side = test["side"].to_numpy(); part = test["part"].to_numpy()
    for j in range(len(test)):
        e = ti[j] + 1; last = e + int(np.ceil(days[j])) - 1
        if e >= mkt.T or not np.isfinite(o[e, ni[j]]) or o[e, ni[j]] <= 0:
            continue
        for dd in range(e + 1, min(last, mkt.T - 1)):            # an exit before the trade's own last day
            if (part[j], cells[dd]) in onset:
                continue
            px = c[dd, ni[j]]
            if not np.isfinite(px):
                break
            g = side[j] * (px / o[e, ni[j]] - 1)
            if mode == "losing" and g >= 0:
                continue
            net[j] = g - (gross[j] - net[j]); gross[j] = g; days[j] = dd - e + 1
            break
    test["net"], test["gross"], test["days"] = net, gross, days
    return test


REAL_FEES = "/mnt/project-files/movers-research/borrow-pull/out/combined_ibkr_fee_history.csv.gz"


def _real_fee(df: pd.DataFrame) -> pd.DataFrame:
    from families import BY_NAME
    f = pd.read_csv(REAL_FEES, usecols=["symbol", "date", "fee_close"])
    f["date"] = pd.to_datetime(f.date)
    g = {s: d.set_index("date").fee_close.sort_index() for s, d in f.groupby("symbol")}
    df = df.copy()
    sh = np.flatnonzero(df["side"].to_numpy() < 0)
    ent = pd.to_datetime(df["entry_date"]).to_numpy()
    days = np.maximum(df["days"].to_numpy().astype(float), 1)
    adj = np.zeros(len(df)); n_real = 0
    for i in sh:
        s = g.get(df["sym"].iat[i])
        if s is None or s.index[0] > ent[i]:
            continue
        e0 = pd.Timestamp(ent[i]); e1 = e0 + pd.Timedelta(days=int(days[i] * 1.45) + 1)
        w = s.loc[e0 - pd.Timedelta(days=5): e1]
        if not len(w):
            continue
        name, tier = df["part"].iat[i].split("|")
        flat = BY_NAME[name].borrow.get(tier, 0.0)
        adj[i] = (flat - float(w.mean())) * days[i] * 1.45 / 365.0
        n_real += 1
    df["net"] = df["net"].to_numpy() + adj
    print(f"real fees: {n_real} of {len(sh)} short trades re-priced, mean change {100 * adj[sh].mean():+.2f}%")
    return df



def book(mkt, thr: float, layers: tuple, max_day: int, k: float = 30.0, score: str = "mean",
         gate: bool = False, refit: str = "year", mom_days: int = 0, mom_min: int = 20, n_min: int = 0,
         hold_block: bool = False, exit_off: str = "none", open_chk: str = "none",
         open_x: float = 0.05, open_rank: str = "none", open_w: float = 1.0,
         take: str = "none", take_m: float = 2.0, short_stop: float = 0.0,
         max_fee: float = 0.0, extra: str = "none") -> pd.DataFrame:
    """score "mean": shrunk band average must clear thr. score "lcb" (version 2): a cautious estimate, the shrunk
    average minus one standard error (part's own trade spread / sqrt(n + k)), must be above zero; trades are ranked
    by it. gate: a part with a losing record on earlier years is off everywhere.
    refit "month" (version 4): the switch table is rebuilt at the start of every month from trades that had already
    CLOSED by then (the way the live table is built each round), instead of once a year. mom_days: a part whose
    trades closed in the last mom_days lost money on average (at least mom_min of them) is off for the month.
    n_min: a part needs at least this many earlier trades in a market condition to be on there.
    exit_off (version 5): "all" closes an open trade at the close of the first later day whose market condition
    switches its strategy off (conditions are known before that day's open); "losing" does so only if the trade is
    under water at that close. Stops and earlier exits still apply; costs are kept as charged for the full hold."""
    df = pool(mkt)
    if extra == "new_boss":
        # version 13: only the turnaround-hire part (main and small) joins the pool
        nb = (("new_boss_turnaround_long", "main"), ("new_boss_turnaround_long", "small"))
        df = pd.concat([df, pool(mkt, parts=nb, tag="new_boss_pool")], ignore_index=True)
        df = df.sort_values("entry_date").reset_index(drop=True)
    if extra == "rare_longs":
        # version 12: the 9 rare-event long parts (families.RareLongBook.PARTS) join the pool, on their own
        # walk-forward settings, and are switched and ranked by the same table as every other part
        from families import RareLongBook
        df = pd.concat([df, pool(mkt, parts=RareLongBook.PARTS, tag="rare_long_pool")], ignore_index=True)
        df = df.sort_values("entry_date").reset_index(drop=True)
    if extra == "realfee":
        # version 14: each short trade is charged IBKR's REAL borrow fee (daily FEE_RATE history from Dec 2021, movers
        # lab pull, ~1,260 short candidates; mean fee from entry to exit, same calendar scaling as engine.py) in place
        # of its part's flat rate; trades without fee history keep the flat rate. The table learns on these nets.
        df = _real_fee(df)
    if "si" in layers and "si" not in df:
        # version 11 layer: the stock's own short interest (FINRA, as published before the signal day's close) as a
        # share of its shares: low under 5%, mid 5-15%, high 15%+, "" when unknown (ETFs, no report, before 2018)
        from families import short_interest_panel
        q = short_interest_panel(mkt)["si_pct"][df["ti"].to_numpy().astype(int), df["ni"].to_numpy().astype(int)]
        df = df.assign(si=np.select([q < 0.05, q < 0.15, q >= 0.15], ["low", "mid", "high"], default=""))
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
        cn = pd.Series(list(zip(test["part"], test["cell"]))).map(g["size"].to_dict()).to_numpy()
        psd = test["part"].map(train.groupby("part")["net"].std()).to_numpy()
        test = test.assign(expect=exp, cell_n=cn, part_sd=psd).dropna(subset=["expect"])
        if score == "perday":     # version 3: capital efficiency, expected net per day the slot is tied up
            test = test.assign(expect=test["expect"] / test["hold"].clip(lower=1))
            test = test[test["expect"] > thr]
        if short_stop and len(test):
            test = _short_stop(mkt, test, short_stop)
        if take != "none" and len(test):
            test = _take_profit(mkt, test, take, take_m)
        if exit_off != "none" and len(test):
            test = _exit_off(mkt, test, on, layers, exit_off)
        chosen.append(test)
    b = pd.concat(chosen, ignore_index=True) if chosen else df.iloc[:0]
    if max_fee and len(b):
        # version 10: a short whose estimated borrow fee (borrow_est, from data known that day) is above max_fee % a
        # year is dropped before ranking, so the next-best candidate can take its place
        import borrow_est
        sh = (b["side"] < 0).to_numpy()
        fee = np.zeros(len(b))
        fee[sh] = np.nan_to_num(borrow_est.estimate(mkt, b["ti"].to_numpy().astype(int)[sh], b["ni"].to_numpy().astype(int)[sh]), nan=0.0)
        borrow_est.release()
        b = b[fee <= max_fee]
    if open_rank != "none" and len(b):
        # version 7, re-rank at the open: every candidate's expected net is adjusted by the move from the signal
        # close to the open, in the trade's direction, times open_w. "minus": a gap in the trade's favour has used
        # up edge, a gap against it leaves more. "plus": a gap in favour confirms the trade. Candidates are then
        # ranked again, must still clear thr, and the best max_day are taken, so a new stock can take a slot.
        ti = b["ti"].to_numpy().astype(int); ni = b["ni"].to_numpy().astype(int)
        e = np.minimum(ti + 1, mkt.T - 1)
        gap = np.clip(np.nan_to_num(mkt.o[e, ni] / mkt.c[ti, ni] - 1) * b["side"].to_numpy(), -0.5, 0.5)
        b = b.assign(expect=b["expect"] + (-1 if open_rank == "minus" else 1) * open_w * gap)
        b = b[b["expect"] > thr]
    b = _take(b, max_day, hold_block).sort_values("entry_date").reset_index(drop=True)
    if open_chk != "none" and len(b):
        # version 6, the open check: the day's picks are fixed before the open; a pick is skipped (not replaced) if
        # the stock opens gapped open_x+ from the prior close in the trade's favour (the move has gone), against it
        # (the picture changed), or either. History uses the opening print; live would use the 09:25-09:30 quote.
        ti = b["ti"].to_numpy().astype(int); ni = b["ni"].to_numpy().astype(int)
        e = np.minimum(ti + 1, mkt.T - 1)
        gap = np.nan_to_num(mkt.o[e, ni] / mkt.c[ti, ni] - 1) * b["side"].to_numpy()
        skip = {"favour": gap >= open_x, "against": gap <= -open_x, "both": np.abs(gap) >= open_x}[open_chk]
        b = b[~skip].reset_index(drop=True)
    return b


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
