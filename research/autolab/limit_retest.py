"""Limit-order execution retest of autolab ideas (thread "Retest cost-killed ideas with limit orders", 21 Dec 2026).

James asked (21 Dec): re-test the ideas that failed mainly on costs, and the ones that passed, assuming limit
orders instead of market orders. Only the EXECUTION changes; signals, grids, walk-forward and gates are the
autolab ones (controls.run_family). Every re-run is a NEW idea name, so it counts in the luck bar.

Execution modes (fixed before any run):

  auction  Entry: limit-on-open (LOO) in the opening auction, limit 10% beyond the signal-day close; a bigger
           overnight gap against us = missed trade. Time exits: market/limit-on-close (MOC/LOC) in the closing
           auction. Targets: resting limit (maker), filled only if the day's high/low trades THROUGH the target
           by 0.1% (+1 cent). Stops: stop-market, cross the spread as before (taker fee + the tier's slip).
           Auction legs pay a cushion of 0.02% (main) / 0.05% (small) per side because the daily bar's open is
           the first consolidated print, not always the primary auction.
  rest     Entry: a resting limit placed right after the open at open x (1 - off) for longs (x (1 + off) for
           shorts), off in {the tier's half-spread proxy ("bid"), 1%}. Filled only if the day's low (high for
           shorts) trades through the limit by 0.1% (+1 cent); otherwise the trade is MISSED (no chasing).
           A day-0 stop is assumed hit if the day's range reaches it (we cannot see the order of the low and the
           fill). Exits as in auction mode.

Fees per side (IBKR Tiered, US$/share, from IBKR's Nasdaq/NYSE fee page 21 Dec 2026): commission
max(0.0035 x shares, 0.35) capped at 1% of value (unchanged); exchange+clearing taker 0.0032 (engine), opening
auction 0.0015 + 0.0002, closing auction 0.0016 + 0.0002, maker (adding liquidity) 0.0002: IBKR passes through
a 0.0013-0.0018 rebate, NOT credited here (conservative). Regulatory fee on the sell side as the engine.

Ledger: rows go to a scratch copy of the loop's ledger (so the luck bar counts the loop, its external ledgers and
this study), then the new rows are copied to /mnt/project-files/limit-retest/ledger/. The locked holdout
(2025-12-01 on) is NOT opened here: an idea that passes gates 1-7 is reported as "PASS 1-7, holdout not opened"
and handed to the research loop, which records holdout openings.

    python research/autolab/limit_retest.py --set A --modes auction,rest
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import os
import shutil
import sys
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
OUT = Path(os.environ.get("LIMIT_RETEST_OUT", "/mnt/project-files/limit-retest/"))
LOOP_LEDGER = Path("/mnt/project-files/autolab/ledger/")

import engine                                         # noqa: E402
from engine import Rule, fees_pct                     # noqa: E402

ORIG_SIMULATE = engine.simulate
TAKER, OPEN_X, CLOSE_X, MAKER = 0.0032, 0.0017, 0.0018, 0.0002
TT_REL, TT_ABS = 0.001, 0.01                          # trade-through needed for a resting fill
LOO_CAP = 0.10
CUSHION = {0.0005: 0.0002, 0.0015: 0.0005}            # tier slip -> auction cushion per side

# Pre-stated selection (21 Dec 2026, before any run), from the loop ledger as of 21 Dec 01:48 UTC:
#  A = cost-killed: FAIL with gates.pass_mark false, oos gross >= +0.5%/trade, 300+ oos trades.
#  B = passed (PROPOSE): the live switcher book v1 (main) and the small-cap fade short book.
#  C = failed ONLY the luck gate (every other computed gate true), 300+ oos trades, switcher variants excluded.
SETS = {
    "A": [("washout_long", "main"), ("extension_short", "small"), ("volume_quiet_long", "main"),
          ("lottery_short", "main"), ("accumulation_breakout_long", "main"), ("dilution_short", "small"),
          ("short_capitulation_long", "small"), ("earnings_premium_long", "main"), ("earnings_premium_long", "small"),
          ("late_results_short", "small"), ("low_vol_long", "small"), ("low_turnover_momentum_long", "small"),
          ("close_location_long", "main"), ("friday_results_drift_long", "main"),
          ("friday_results_drift_long", "small"), ("dividend_month_long", "main"), ("short_into_rally_short", "small"),
          ("daytime_reversal_short", "small"), ("gross_profitability_long", "main"), ("accruals_long", "small"),
          ("industry_leadlag_long", "main"), ("inventory_glut_short", "small"), ("debt_paydown_long", "small"),
          ("margin_trough_long", "small"), ("holder_selldown_short", "main"), ("order_book_growth_long", "small"),
          ("goodwill_bloat_short", "small")],
    "B": [("strategy_switch_book", "main"), ("smallcap_fade_short_book", "small")],
    "C": [("crash_drift_short", "small"), ("new_low_capitulation_long", "small"), ("lottery_short", "small"),
          ("buyback_shrink_long", "small"), ("crash_odds_short", "small"), ("crash_odds_short_v2", "small"),
          ("crash_odds_short_v2", "main"), ("rare_events_long_book", "main"), ("turn_of_month_momentum_long", "small"),
          ("crash_odds_realfee_cap_short", "small"), ("smooth_momentum_long", "main"), ("smooth_momentum_long", "small"),
          ("peer_surprise_long", "main"), ("first_profit_long", "main"), ("revenue_inflection_long", "small"),
          ("tax_momentum_long", "small")],
}


@dataclass(frozen=True)
class LRule(Rule):
    off: float | None = None      # rest mode: limit offset from the open (None = the tier's slip, i.e. "bid")


MODE = {"name": "auction"}        # set by run(); read by simulate_limit


def _leg_cost(raw, shares, x_fee):
    value = shares * raw
    comm = np.minimum(np.maximum(0.0035 * shares, 0.35), 0.01 * value)
    return (comm + x_fee * shares) / value


def simulate_limit(mkt, ti, ni, rule: Rule, mode: str | None = None) -> pd.DataFrame:
    """engine.simulate with limit/auction execution. Same columns; missed trades are dropped."""
    mode = mode or MODE["name"]
    ti = np.asarray(ti); ni = np.asarray(ni)
    ei = ti + 1
    ok = ei < mkt.T
    ti, ni, ei = ti[ok], ni[ok], ei[ok]
    s = rule.side
    o0, h0, l0 = mkt.o[ei, ni], mkt.h[ei, ni], mkt.l[ei, ni]
    ok = np.isfinite(o0) & (o0 > 0)
    raw = mkt.rc[ti, ni]
    raw = np.where(np.isfinite(raw) & (raw > 0), raw, o0)
    adj_to_raw = np.where(np.isfinite(mkt.c[ti, ni]) & (mkt.c[ti, ni] > 0), raw / mkt.c[ti, ni], 1.0)
    if mode == "auction":
        prev = mkt.c[ti, ni]
        cap_ok = (o0 <= prev * (1 + LOO_CAP)) if s > 0 else (o0 >= prev * (1 - LOO_CAP))
        ok &= np.where(np.isfinite(prev), cap_ok, True)
        entry = o0.copy()
    else:
        off = rule.slip if getattr(rule, "off", None) is None else rule.off
        lim = o0 * (1 - s * off)
        tt = np.maximum(TT_REL * lim, TT_ABS / np.maximum(adj_to_raw, 1e-9))
        filled = (l0 <= lim - tt) if s > 0 else (h0 >= lim + tt)
        ok &= filled
        entry = lim
    ti, ni, ei, entry, raw = ti[ok], ni[ok], ei[ok], entry[ok], raw[ok]
    n = len(ei)
    exit_px = np.full(n, np.nan); days = np.zeros(n, dtype=int)
    how = np.zeros(n, dtype="int8")            # 1 time/close, 2 target (maker), 3 stop (taker), 4 data ended (taker)
    live = np.ones(n, dtype=bool)
    last_close = entry.copy()
    stop_px = entry * (1 - s * rule.stop) if rule.stop else None
    tgt_px = entry * (1 + s * rule.target) if rule.target else None
    tgt_tt = (tgt_px * (1 + s * TT_REL)) if rule.target else None
    for k in range(rule.hold):
        di = ei + k
        inb = di < mkt.T
        dic = np.minimum(di, mkt.T - 1)
        o, h, l, c = (a[dic, ni] for a in (mkt.o, mkt.h, mkt.l, mkt.c))
        has = inb & np.isfinite(c) & live
        gone = live & ~has
        exit_px[gone] = last_close[gone]; days[gone] = k; live[gone] = False; how[gone] = 4
        if rule.stop:
            adverse = l if s > 0 else h
            hit = has & live & ((adverse <= stop_px) if s > 0 else (adverse >= stop_px))
            fill = np.where((o <= stop_px) if s > 0 else (o >= stop_px), o, stop_px)
            if k == 0:
                fill = stop_px
            exit_px[hit] = fill[hit]; days[hit] = k + 1; live[hit] = False; how[hit] = 3
        if rule.target and not (k == 0 and mode == "rest"):
            fav = h if s > 0 else l
            gap_thru = (o >= tgt_px) if s > 0 else (o <= tgt_px)
            if k == 0:
                gap_thru = np.zeros_like(gap_thru)
            hit = has & live & (gap_thru | ((fav >= tgt_tt) if s > 0 else (fav <= tgt_tt)))
            fill = np.where(gap_thru, o, tgt_px)
            exit_px[hit] = fill[hit]; days[hit] = k + 1; live[hit] = False; how[hit] = 2
        last_close = np.where(has, c, last_close)
        if k == rule.hold - 1:
            exit_px[live] = last_close[live]; days[live] = k + 1; how[live] = 1; live[live] = False
    gross = s * (exit_px / entry - 1.0)
    shares = np.maximum(np.floor(engine.TRADE_USD / raw), 1.0)
    cush = CUSHION.get(round(rule.slip, 4), rule.slip / 3)
    if mode == "auction":
        c_in = _leg_cost(raw, shares, OPEN_X) + cush
    else:
        c_in = _leg_cost(raw, shares, MAKER)
    x_fee = np.select([how == 1, how == 2], [CLOSE_X, MAKER], TAKER)
    x_slip = np.select([how == 1, how == 2], [cush, 0.0], rule.slip)
    cost = c_in + _leg_cost(raw, shares, x_fee) + x_slip + 0.00003
    if s < 0:
        cost = cost + rule.borrow * np.maximum(days, 1) * 1.45 / 365.0
    return pd.DataFrame({
        "entry_date": mkt.dates[ei], "sym": mkt.cols[ni], "ti": ti, "ni": ni,
        "gross": gross, "net": gross - cost, "days": days})


def _patch_simulate():
    """Point every loaded module's `simulate` at the limit version (families import it inside methods)."""
    engine.simulate = simulate_limit
    for m in list(sys.modules.values()):
        if m is not None and getattr(m, "simulate", None) is ORIG_SIMULATE:
            m.simulate = simulate_limit


def _scratch_ledger(work: Path):
    """Copy of the loop's ledger + this study's own rows, so the luck bar counts everything."""
    led = work / "ledger"
    led.mkdir(parents=True, exist_ok=True)
    for name in ("historic.json", "external.json"):
        shutil.copy(HERE / "ledger" / name, led / name)
    for name in ("ideas.jsonl", "trials.jsonl"):
        own = OUT / "ledger" / name
        loop = (LOOP_LEDGER / name).read_text()
        (led / name).write_text(loop + (own.read_text() if own.exists() else ""))
    (led / "holdout_opens.jsonl").write_text("")
    return led


def _variant_family(fam, mode):
    f = copy.copy(fam)
    f.name = f"{fam.name}__{mode}"
    f.idea = f"[{mode} execution retest of {fam.name}] " + fam.idea
    base_rule = fam.rule
    if mode == "rest" and not getattr(fam, "trades", None):
        f.grid = dict(fam.grid, lim_off=[None, 0.01])
        f.variants = lambda: [dict(p, lim_off=o) for p in fam.variants() for o in (None, 0.01)]

        def rule(tier, p, _b=base_rule):
            r = _b(tier, {k: v for k, v in p.items() if k != "lim_off"})
            return LRule(**asdict(r), off=p.get("lim_off"))
        f.rule = rule
        f.sig = lambda mkt, tier, p, _s=fam.sig: _s(mkt, tier, {k: v for k, v in p.items() if k != "lim_off"})
    return f


def fill_report(mkt, fam, tier, mode, picks):
    """Signals vs fills on the walk-forward picks: fill rate, net of filled trades, and what the MISSED trades
    would have made with the original market-order execution (adverse-selection check). Events are built over the
    whole period and then cut by entry year, exactly as controls.run_family does (one open trade per stock carries
    across year ends; building them per year changes which months a monthly rule trades)."""
    from engine import events, HOLDOUT_START
    from controls import TEST_YEARS
    if getattr(fam, "trades", None):
        return None
    rows = []
    for y in TEST_YEARS:
        p = picks.get(y) or picks.get(str(y))
        if p is None:
            continue
        lo, hi = pd.Timestamp(f"{y}-01-01"), min(pd.Timestamp(f"{y + 1}-01-01"), HOLDOUT_START)
        rule = fam.rule(tier, p)          # the variant family's rule (LRule with the offset in rest mode)
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold)
        base = ORIG_SIMULATE(mkt, ti, ni, rule)
        lim = simulate_limit(mkt, ti, ni, rule, mode)
        base = base[(base.entry_date >= lo) & (base.entry_date < hi)]
        lim = lim[(lim.entry_date >= lo) & (lim.entry_date < hi)]
        key = set(zip(lim["ti"], lim["ni"]))
        inl = np.array([(a, b) in key for a, b in zip(base["ti"], base["ni"])], dtype=bool)
        miss, hit = base[~inl], base[inl]
        rows.append({"year": y, "signals": len(base), "filled": int(inl.sum()), "lim_net": lim.loc[[(a, b) in
                     set(zip(hit["ti"], hit["ni"])) for a, b in zip(lim["ti"], lim["ni"])], "net"].sum(),
                     "base_net_filled": hit["net"].sum(), "base_net_missed": miss["net"].sum(), "missed": len(miss)})
    if not rows:
        return None
    d = pd.DataFrame(rows)
    sig, fil, mis = d["signals"].sum(), d["filled"].sum(), d["missed"].sum()
    return {"signals": int(sig), "fill_rate": float(fil / max(sig, 1)),
            "net_filled_limit": float(d["lim_net"].sum() / max(fil, 1)),
            "net_same_trades_market": float(d["base_net_filled"].sum() / max(fil, 1)),
            "net_all_signals_market": float((d["base_net_filled"].sum() + d["base_net_missed"].sum()) / max(sig, 1)),
            "net_missed_trades_market": float(d["base_net_missed"].sum() / max(mis, 1)) if mis else None,
            "missed": int(mis)}


def run(sets, modes, today=None):
    today = today or dt.date.today().isoformat()
    work = Path(os.environ.get("LIMIT_RETEST_WORK", Path.home() / "limit-retest-work"))
    led = _scratch_ledger(work)
    import controls
    controls.LEDGER = led
    controls.MIRROR = work / "no-mirror"
    real_rows = controls._rows

    def rows(name):                                   # never open the locked holdout here
        if name == "holdout_opens.jsonl":
            return [{"family": f, "tier": t, "result": {"params": None, "trades": 0, "net": None,
                                                        "note": "not opened by the limit retest"}}
                    for f, t in TODO]
        return real_rows(name)
    controls._rows = rows
    from data import load_shared, funds
    from engine import Market
    import families
    from families import BY_NAME, clear_cache, tier_mask
    _patch_simulate()
    import switchbook
    _pool = switchbook.pool
    switchbook.pool = lambda mkt, parts=None, tag="switch_pool": _pool(mkt, parts, f"{tag}-lim-{MODE['name']}")
    _patch_simulate()
    panel = load_shared(1e9)
    mkt = Market(panel, funds())
    print(f"panel {mkt.T} x {mkt.N} to {mkt.dates[-1].date()}", flush=True)
    done = set((r["family"], r["tier"]) for r in real_rows("ideas.jsonl"))
    out_rows = []
    for mode in modes:
        MODE["name"] = mode
        for st in sets:
            for name, tier in SETS[st]:
                fam = BY_NAME[name]
                vf = _variant_family(fam, mode)
                if (vf.name, tier) in done:
                    print("already in ledger:", vf.name, tier); continue
                TODO[:] = [(vf.name, tier)]
                n_ideas0 = sum(1 for _ in real_rows("ideas.jsonl"))
                t0 = dt.datetime.now()
                try:
                    res = controls.run_family(mkt, vf, tier, tier_mask(mkt, tier), today)
                except Exception as e:                # missing data for one family must not stop the run
                    print(f"{st} {mode:7s} {name:30s} {tier:5s} SKIPPED: {type(e).__name__}: {e}", flush=True)
                    _save_results({"set": st, "base": name, "tier": tier, "mode": mode, "verdict": "SKIPPED",
                                   "failed_at": f"{type(e).__name__}: {e}"})
                    clear_cache(keep_borrow=True)
                    continue
                if res.get("verdict") == "WATCH" and str(res.get("failed_at", "")).startswith("holdout too small"):
                    res["failed_at"] = "PASS 1-7, holdout not opened (research loop opens it)"
                    _fix_last(led, vf.name, tier, res)
                try:
                    fr = fill_report(mkt, vf, tier, mode, res.get("picks", {}))
                except Exception as e:
                    fr = {"error": str(e)}
                row = {"set": st, "base": name, "tier": tier, "mode": mode, "verdict": res["verdict"],
                       "failed_at": res["failed_at"], "gates": res.get("gates"), "oos_trades": res.get("oos_trades"),
                       "oos_gross": res.get("oos_gross"), "oos_net": res.get("oos_net"), "dsr": res.get("dsr"),
                       "random_p": res.get("random_p"), "fills": fr,
                       "secs": (dt.datetime.now() - t0).seconds}
                out_rows.append(row)
                _save_results(row)
                print(f"{st} {mode:7s} {name:30s} {tier:5s} {res['verdict']:7s} n {res.get('oos_trades', 0):5d} "
                      f"net {100 * (res.get('oos_net') or float('nan')):+.2f}% fill "
                      f"{(fr or {}).get('fill_rate', float('nan')):.2f} | {res['failed_at']}", flush=True)
                clear_cache(keep_borrow=True)
                _copy_own_rows(led)
    return out_rows


TODO: list = []


def _fix_last(led, fam, tier, res):
    p = led / "ideas.jsonl"
    lines = p.read_text().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        r = json.loads(lines[i])
        if r["family"] == fam and r["tier"] == tier:
            r["failed_at"] = res["failed_at"]; r["holdout"] = None
            lines[i] = json.dumps(r, default=str); break
    p.write_text("\n".join(lines) + "\n")


def _copy_own_rows(led):
    """This study's rows = every scratch-ledger row whose family name carries a __auction/__rest suffix."""
    (OUT / "ledger").mkdir(parents=True, exist_ok=True)
    for name in ("ideas.jsonl", "trials.jsonl"):
        own = [x for x in (led / name).read_text().splitlines()
               if x.strip() and ('__auction"' in x or '__rest"' in x)]
        (OUT / "ledger" / name).write_text("\n".join(own) + ("\n" if own else ""))


def _save_results(row):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "results.jsonl", "a") as f:
        f.write(json.dumps(row, default=str) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="A,B,C")
    ap.add_argument("--modes", default="auction,rest")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    if a.only:
        SETS = {k: [x for x in v if x[0] in a.only.split(",")] for k, v in SETS.items()}
    run(a.set.split(","), a.modes.split(","))
