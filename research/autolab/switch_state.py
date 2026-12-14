"""Today's switch table for the strategy switcher (switchbook.py): which strategies are ON in the market
conditions the next session opens in, with their expected net per trade. Written to reports/switch_today.json
(published to paper-log autolab/ each round) for the pipeline's forward-testing step and the dashboard.
Records only: this places no orders."""
from __future__ import annotations
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
LAYERS = ("vix", "spy_trend", "movers")
THR, K, MAX_DAY = 0.005, 30.0, 3          # the gated version (strategy_switch_book, 6 Dec 2026)


def _confidence(e, n, sd) -> dict | None:
    """Confidence fields logged on every pick (James 6 Dec 22:48). Only stake_expected_gain is backed by a test
    (switch_sizing2.py: beat a flat stake of the same average size at every shrinkage setting, luck p 0.005,
    better in 3 of 5 years, deeper falls); the others are logged for later pre-registered tests."""
    import math
    if e is None or not math.isfinite(float(e)):
        return None
    e = float(e); sd = float(sd) if sd is not None and math.isfinite(float(sd)) else None
    lower = None if sd is None else e - sd / math.sqrt(n + K)
    return {"expected_net": round(e, 4), "past_trades": int(n), "spread": None if sd is None else round(sd, 4),
            "lower_bound": None if lower is None else round(lower, 4),
            "stake_expected_gain": round(min(max(0.05 * e / 0.02, 0.025), 0.10), 4),
            "stake_with_evidence_floor": round(min(max(0.05 * e / 0.02, 0.025), 0.10 if n >= 20 else 0.05), 4),
            "stake_rule": "expected gain: 5% x expected_net / 2%, kept 2.5-10% of account value; with evidence floor: "
                          "the same but at most 5% unless 20+ past trades in these conditions (both tested; not adopted)"}


def build(mkt) -> dict:
    import scenarios
    import switchbook as sb
    from families import BY_NAME
    df = sb.pool(mkt)
    df = df.assign(cell=df[list(LAYERS)].astype(str).agg("|".join, axis=1))
    now = scenarios.today(mkt)
    cell = "|".join(str(now[k]) for k in LAYERS)
    train = df[df["entry_date"] < mkt.dates[-1] - pd.Timedelta(days=30)]
    pm = train.groupby("part")["net"].mean()
    psd = train.groupby("part")["net"].std()
    g = train.groupby(["part", "cell"])["net"].agg(["size", "mean"])
    sh = (g["size"] * g["mean"] + K * pm.reindex(g.index.get_level_values(0)).to_numpy()) / (g["size"] + K)
    def signals(name, tier, p):
        """Symbols with a signal at the as_of close (entry next open), after the no-re-entry rule. None = not known
        at the close from this data (pre-market scan, live squeeze bot, or SEC data that is not fresh)."""
        import numpy as np
        from engine import events
        fam = BY_NAME[name]
        try:
            if name == "crash_odds_short":
                pdn = fam._odds(mkt)
                if not np.isfinite(pdn[-1]).any():
                    return None
                liq = mkt.main if tier == "main" else (mkt.main | mkt.small)
                elig = liq & (np.nan_to_num(mkt.rc) >= 5) & np.isfinite(pdn) & (np.nan_to_num(pdn) >= p["min_odds"])
                from families import _top_k
                sig = _top_k(pdn, np.arange(mkt.T - 3 * p["hold"], mkt.T), elig, 1)
            elif getattr(fam, "trades", None):
                return None
            else:
                sig = fam.sig(mkt, tier, p)
            hold = int(p.get("hold", fam.rule(tier, p).hold))
            # events() never returns the last row (no entry bar yet), so apply its no-re-entry rule by hand
            ti, ni = events(mkt, sig, hold, lo=mkt.dates[max(mkt.T - 4 * hold - 5, 0)], hi=mkt.dates[-1] + pd.Timedelta(days=1))
            busy = {int(n) for t, n in zip(ti, ni) if t + hold + 1 > mkt.T - 1}
            return [str(mkt.cols[n]) for n in np.flatnonzero(sig[mkt.T - 1]) if int(n) not in busy]
        except Exception as e:
            return {"error": str(e)[:120]}

    SKIP = {"hold", "stop", "target", "entry", "exit", "min_odds"}

    def near(name, tier, p, real):
        """Watch list for the scanner: symbols that would have signalled at the as_of close if ANY ONE numeric
        threshold of the part's settings were 25% looser (floats x0.75 and x1.25, whole numbers -1 and +1), minus
        the real signals and stocks the part already holds. Not a tested rule. None where signals is None."""
        import numpy as np
        from engine import events
        fam = BY_NAME[name]
        if real is None or isinstance(real, dict) or name == "crash_odds_short" or getattr(fam, "trades", None):
            return None
        keys = [k for k, v in p.items() if k not in SKIP and isinstance(v, (int, float)) and not isinstance(v, bool)]
        if not keys:
            return None
        try:
            hold = int(p.get("hold", fam.rule(tier, p).hold))
            sig0 = fam.sig(mkt, tier, p)
            ti, ni = events(mkt, sig0, hold, lo=mkt.dates[max(mkt.T - 4 * hold - 5, 0)], hi=mkt.dates[-1] + pd.Timedelta(days=1))
            busy = {str(mkt.cols[int(n)]) for t, n in zip(ti, ni) if t + hold + 1 > mkt.T - 1}
            got = set()
            for k in keys:
                v = p[k]
                for w in ((v - 1, v + 1) if isinstance(v, int) else (v * 0.75, v * 1.25)):
                    if isinstance(v, int) and w < 1:
                        continue
                    q = dict(p); q[k] = w
                    try:
                        hit = {str(mkt.cols[n]) for n in np.flatnonzero(fam.sig(mkt, tier, q)[mkt.T - 1])}
                    except Exception:
                        continue
                    if len(hit) <= 50:          # a relaxation that flags 50+ stocks has removed the condition
                        got |= hit
            return sorted(got - set(real) - busy)[:25]
        except Exception as e:
            return {"error": str(e)[:120]}

    rows = []
    for name, tier in sb.PARTS:
        part = f"{name}|{tier}"
        picks = sb._picks(name, tier)
        e = sh.get((part, cell))
        n = int(g["size"].get((part, cell), 0))
        p_now = picks.get(max(picks)) if picks else None
        sigs = signals(name, tier, p_now) if picks else None
        rows.append({"strategy": name, "tier": tier, "side": "short" if BY_NAME[name].side < 0 else "long",
                     "settings": p_now,
                     "signals": sigs,
                     "near": near(name, tier, p_now, sigs) if picks else None,
                     "borrow_flat_per_year": (1.0 if name.startswith("squeeze") else BY_NAME[name].borrow[tier])
                     if BY_NAME[name].side < 0 else 0.0,
                     "on": bool(e is not None and e > THR), "expected_net": None if e is None else round(float(e), 4),
                     "past_trades_in_these_conditions": n, "own_average": round(float(pm.get(part, float("nan"))), 4),
                     "confidence": _confidence(e, n, psd.get(part))})
    rows.sort(key=lambda r: -(r["expected_net"] or -9))
    # James's GBP 36,800 benchmark rule (movers crash short, base rule of the 5 Dec audit), for the bot's forward
    # benchmark account: $5+, $3m+/day, the single highest walk-forward crash odds name if P(down 15%) >= 3%,
    # short the next open, cover at the close of the 5th session, never re-short an open name. Odds come from this
    # loop's yearly refit of the movers crash tree (inplay.py), so a pick can differ from the movers lab's own refit.
    bp = {"min_odds": 0.03, "hold": 5, "k": 1, "stop": None}
    bench = {"strategy": "crash_odds_short", "tier": "small", "settings": bp,
             "signals": signals("crash_odds_short", "small", bp), "borrow_flat_per_year": BY_NAME["crash_odds_short"].borrow["small"],
             "borrow_rule": "per-stock estimate (borrow_est) or the flat rate, whichever is dearer",
             "max_new_trades_a_day": 1, "max_open": 5, "stake": "5% of equity",
             "note": "odds from the research loop's refit of the movers crash model; the movers lab's own refit can pick differently"}
    def ext_signals():
        """The pre-market fade's own list for the latest session with pre-market data, before the open-vs-pre-market
        50% sanity drop (the bot's 09:15 list should match it), plus the list after that drop once the open exists."""
        import numpy as np
        from families import tier_mask
        fam = BY_NAME["ext_volume_gap_fade_short"]
        try:
            F = fam._feat(mkt)
            have = np.flatnonzero(np.isfinite(F["pm_gap"]).any(1))
            t = int(have[-1])
            res = {"entry_date": str(mkt.dates[t].date()), "rule": "before the open check; ext_ratio >= ext and "
                   "pm_gap >= gap at the switch table settings, tier from the previous close"}
            after = {}
            for tier in ("small", "main"):
                pk = sb._picks("ext_volume_gap_fade_short", tier)
                if not pk:
                    res[tier] = None; continue
                p = pk[max(pk)]
                m = tier_mask(mkt, tier)[t - 1] & np.isfinite(F["ext_ratio"][t]) & np.isfinite(F["pm_gap"][t])
                m &= (np.nan_to_num(F["ext_ratio"][t]) >= p["ext"]) & (np.nan_to_num(F["pm_gap"][t]) >= p["gap"])
                if p.get("gap_max"):
                    m &= np.nan_to_num(F["pm_gap"][t]) < p["gap_max"]
                if p.get("max_shares"):
                    m &= np.nan_to_num(F["shares"][t], nan=np.inf) <= p["max_shares"]
                res[tier] = [str(mkt.cols[n]) for n in np.flatnonzero(m)]
                if np.isfinite(mkt.o[t]).any():
                    pm_adj = F["pm_px"][t] * mkt.c[t] / mkt.rc[t]
                    okk = m & (np.abs(np.nan_to_num(pm_adj / mkt.o[t] - 1, nan=9)) < 0.5)
                    after[tier] = [str(mkt.cols[n]) for n in np.flatnonzero(okk)]
            if after:
                res["after_open_check"] = after
            return res
        except Exception as e:
            return {"error": str(e)[:120]}

    out = {"as_of": now["as_of"], "conditions": {k: now[k] for k in LAYERS}, "cell": cell,
           "rule": {"switch_on_above": THR, "shrink_k": K, "max_new_trades_a_day": MAX_DAY,
                    "rank": "expected_net, highest first; one position per stock per day"},
           "strategies": rows, "benchmark": bench, "ext_signals": ext_signals(), "note": "records only; shorts need a margin account and borrow",
           "near_rule": "near = would have signalled at the as_of close if any one numeric threshold were 25% looser "
                        "(whole numbers +/-1), ignoring any loosening that flags 50+ stocks; minus real signals and stocks already held; a watch list, not a tested rule"}
    (HERE / "reports").mkdir(exist_ok=True)
    (HERE / "reports" / "switch_today.json").write_text(json.dumps(out, indent=1, default=str))
    return out


if __name__ == "__main__":
    from data import build_panel, funds
    from engine import Market
    o = build(Market(build_panel(1e9), funds()))
    print(o["cell"])
    for r in o["strategies"]:
        print("ON " if r["on"] else "off", r["strategy"], r["tier"], r["expected_net"], r["past_trades_in_these_conditions"], r["signals"])
