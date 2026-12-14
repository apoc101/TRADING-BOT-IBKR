"""Anti-overfitting controls: the referee every idea must get past.

Gates, in order (an idea stops at the first one it fails):
  1. walk-forward: settings are picked on past years only, then judged on the
     next year (2021..2025), with a gap (purge + embargo) so no trade straddles
     the train/test line
  2. size:      300+ out-of-sample trades
  3. pass mark: +0.5% per trade net of IBKR Tiered fees and slippage
  4. steady:    net positive in at least 4 of the 5 test years
  5. random:    beats 95% of random-stock portfolios traded on the same days,
                same side, same exit rule
  5b. matched: also beats 95% of random stocks drawn from the SAME volatility and dollar-volume fifth on the
                same day (audit 11 Dec, James approved; families with their own random model skip it)
  6. luck:      deflated Sharpe >= 0.95, deflated by the number of ideas tried
                project-wide (trial ledger)
  7. account:   a 3-slot ~£1k account trading it makes money, and at 5% stakes (20 slots) its worst fall is
                no deeper than 25% (audit 11 Dec)
  8. holdout:   the locked final year (Dec 2025 on) is opened ONCE for an idea
                that passed 1-7, and must also be net positive
Passing all eight makes an idea a PROPOSAL for James. Nothing is promoted here.
"""
from __future__ import annotations

import json
import math
import os
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
from statistics import NormalDist

from engine import HOLDOUT_START, Market, Rule, account_sim, events, simulate

HERE = Path(__file__).parent
LEDGER = HERE / "ledger"
MIRROR = Path(os.environ.get("AUTOLAB_MIRROR", "/mnt/project-files/autolab/ledger/"))
TEST_YEARS = [2021, 2022, 2023, 2024, 2025]
PASS = {"min_trades": 300, "net_per_trade": 0.005, "good_years": 4, "random_p": 0.05,
        "dsr": 0.95, "worst_fall_5pct": -0.25, "holdout_net": 0.0025, "holdout_min_trades": 30}
N01 = NormalDist()


# ---------- ledger ----------
def _rows(name):
    p = LEDGER / name
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()] if p.exists() else []


def _append(name, row):
    LEDGER.mkdir(exist_ok=True)
    with open(LEDGER / name, "a") as f:
        f.write(json.dumps(row, default=str) + "\n")


def restore_ledger():
    """A fresh clone may be behind the copy kept in project files: take whichever is longer."""
    for name in ("trials.jsonl", "ideas.jsonl", "holdout_opens.jsonl"):
        src, dst = MIRROR / name, LEDGER / name
        try:
            if src.exists() and (not dst.exists() or src.stat().st_size > dst.stat().st_size):
                LEDGER.mkdir(exist_ok=True)
                shutil.copy(src, dst)
        except OSError:
            pass


def mirror_ledger():
    try:
        MIRROR.mkdir(parents=True, exist_ok=True)
        for p in LEDGER.glob("*.json*"):
            shutil.copy(p, MIRROR / p.name)
    except OSError as e:
        print("ledger mirror skipped:", e)


def external_counts(update: bool = True):
    """Ideas and settings in other threads' ledgers that share these gates (see ledger/external.json)."""
    path = LEDGER / "external.json"
    if not path.exists():
        return 0, 0
    cfg = json.loads(path.read_text())
    ideas = variants = 0
    changed = False
    for led in cfg["ledgers"]:
        seen = dict(led.get("last_seen") or {"ideas": 0, "variants": 0})
        try:
            d = Path(led["path"])
            if led.get("format") == "summary":   # one line per study: {"ideas": n, "settings": m, ...}
                rows = [json.loads(x) for x in (d / "trials.jsonl").read_text().splitlines() if x.strip()]
                n_i, n_v = sum(int(r["ideas"]) for r in rows), sum(int(r["settings"]) for r in rows)
            else:                                # autolab format: ideas.jsonl + one trials line per setting
                rows = [json.loads(x) for x in (d / "ideas.jsonl").read_text().splitlines() if x.strip()]
                n_i = len({(r["family"], r["tier"]) for r in rows})
                n_v = sum(1 for x in (d / "trials.jsonl").read_text().splitlines() if x.strip())
            if n_i >= seen["ideas"] and (n_i, n_v) != (seen["ideas"], seen["variants"]):   # counts never go down
                seen = {"ideas": n_i, "variants": max(n_v, seen["variants"]), "date": str(pd.Timestamp.now().date())}
                led["last_seen"] = seen
                changed = True
        except (OSError, ValueError, KeyError):
            pass
        ideas += seen["ideas"]; variants += seen["variants"]
    if changed and update:
        path.write_text(json.dumps(cfg, indent=2) + "\n")
    return ideas, variants


def counts():
    hist = json.loads((LEDGER / "historic.json").read_text())
    ideas, trials = _rows("ideas.jsonl"), _rows("trials.jsonl")
    ext_i, ext_v = external_counts()
    return {"historic_ideas": sum(h["ideas"] for h in hist["studies"]),
            "historic_variants": sum(h["variants"] for h in hist["studies"]),
            "external_ideas": ext_i, "external_variants": ext_v,
            "loop_ideas": len({(r["family"], r["tier"]) for r in ideas}),
            "loop_variants": len(trials)}


def already_run(family, tier):
    return any(r["family"] == family and r["tier"] == tier for r in _rows("ideas.jsonl"))


# ---------- statistics ----------
def buckets(trades: pd.DataFrame, hold: int) -> pd.Series:
    """Average net return per non-overlapping time block (>= the holding period).

    Trades that overlap in time are not independent; blocks are the unit of evidence.
    """
    width = 7 * max(1, math.ceil(hold / 5))
    key = (trades["entry_date"].astype("int64") // 86_400_000_000_000
           if str(trades["entry_date"].dtype).endswith("[ns]")
           else (trades["entry_date"] - pd.Timestamp("1970-01-01")).dt.days) // width
    return trades.groupby(key.to_numpy())["net"].mean()


def tstat(x: pd.Series) -> float:
    if len(x) < 5 or x.std(ddof=1) == 0:
        return 0.0
    return float(x.mean() / x.std(ddof=1) * math.sqrt(len(x)))


def expected_max_z(n: int) -> float:
    """Expected best t-stat among n ideas that are all pure luck."""
    n = max(n, 2)
    g = 0.5772156649
    return (1 - g) * N01.inv_cdf(1 - 1 / n) + g * N01.inv_cdf(1 - 1 / (n * math.e))


def deflated_sharpe(x: pd.Series, n_ideas: int) -> float:
    """Bailey & Lopez de Prado deflated Sharpe: chance the edge is real after n_ideas tries."""
    T = len(x)
    if T < 10 or x.std(ddof=1) == 0:
        return 0.0
    sr = x.mean() / x.std(ddof=1)
    z = (x - x.mean()) / x.std(ddof=1)
    skew, kurt = float((z ** 3).mean()), float((z ** 4).mean())
    sr0 = expected_max_z(n_ideas) / math.sqrt(T)       # null: t-stats ~ N(0,1)
    denom = math.sqrt(max(1 - skew * sr + (kurt - 1) / 4 * sr ** 2, 1e-9))
    return float(N01.cdf((sr - sr0) * math.sqrt(T - 1) / denom))


def random_benchmark(mkt: Market, trades: pd.DataFrame, rule: Rule, mask: np.ndarray,
                     draws: int = 200, seed: int = 7):
    """Same days, same side, same exits, random stocks from the same universe."""
    rng = np.random.default_rng(seed)
    ti = trades["ti"].to_numpy()
    uniq, inv = np.unique(ti, return_inverse=True)
    pools = [np.nonzero(mask[t] & np.isfinite(mkt.o[min(t + 1, mkt.T - 1)]))[0] for t in uniq]
    means = np.empty(draws)
    for d in range(draws):
        ni = np.array([pools[i][rng.integers(len(pools[i]))] if len(pools[i]) else -1 for i in inv])
        ok = ni >= 0
        means[d] = simulate(mkt, ti[ok], ni[ok], rule)["net"].mean()
    return means


_BANDS = {}


def _bands(mkt: Market):
    """Per day, each stock's fifth (0-4) by 20-day volatility and by 20-day median dollar volume."""
    key = id(mkt)
    if key not in _BANDS:
        c = pd.DataFrame(mkt.c)
        vol = c.pct_change(fill_method=None).rolling(20, min_periods=15).std().to_numpy()
        dv = (c * pd.DataFrame(mkt.v)).rolling(20, min_periods=15).median().to_numpy()
        def fifths(a):
            r = pd.DataFrame(a).rank(axis=1, pct=True).to_numpy()
            return np.where(np.isfinite(r), np.minimum(np.floor(r * 5), 4), -1).astype("int8")
        _BANDS.clear()
        fv, fd = fifths(vol), fifths(dv)
        _BANDS[key] = np.where((fv >= 0) & (fd >= 0), fv * 5 + fd, -1).astype("int8")   # 0..24; -1 = unknown
    return _BANDS[key]


def matched_benchmark(mkt: Market, trades: pd.DataFrame, rule: Rule, mask: np.ndarray,
                      draws: int = 200, seed: int = 11):
    """Same days, side and exits; random stocks from the same volatility x dollar-volume fifth on the signal day."""
    rng = np.random.default_rng(seed)
    band = _bands(mkt)
    ti = trades["ti"].to_numpy(); ni0 = trades["ni"].to_numpy()
    keys = list(zip(ti, band[ti, ni0]))
    pools = {}
    for t, b in set(keys):
        ok = mask[t] & np.isfinite(mkt.o[min(t + 1, mkt.T - 1)])
        pools[(t, b)] = np.nonzero(ok & (band[t] == b))[0] if b >= 0 else np.nonzero(ok)[0]
    means = np.empty(draws)
    for d in range(draws):
        ni = np.array([pools[k][rng.integers(len(pools[k]))] if len(pools[k]) else -1 for k in keys])
        ok = ni >= 0
        means[d] = simulate(mkt, ti[ok], ni[ok], rule)["net"].mean()
    return means


SPREAD_MIN_NAMEDAYS = 10
_SPREADS = {}


def _spread_bands():
    """Recorder's spread_bands.json (paper-log server/orderflow_pool/): half-spread by part of day x price band x
    day dollar-volume band. Cached per process; {} when unreadable."""
    if "b" not in _SPREADS:
        try:
            import subprocess
            raw = subprocess.run(["gh", "api", "repos/apoc101/trading-bot-ibkr/contents/server/orderflow_pool/"
                                  "spread_bands.json?ref=paper-log", "-H", "Accept: application/vnd.github.raw"],
                                 capture_output=True, check=True, timeout=60).stdout
            d = json.loads(raw)
            _SPREADS["b"] = {(c["part"], c["price_band"], c["dollar_vol_band"]): c["half_spread_bps_median"] / 1e4
                             for c in d.get("cells", []) if c.get("name_days", 0) >= SPREAD_MIN_NAMEDAYS}
            _SPREADS["days"] = d.get("days")
        except Exception:
            _SPREADS["b"] = {}
    return _SPREADS["b"]


def _price_band(p):
    for lo, hi, name in ((1, 2, "1-2"), (2, 5, "2-5"), (5, 10, "5-10"), (10, 20, "10-20"), (20, 50, "20-50")):
        if lo <= p < hi:
            return name
    return "50+" if p >= 50 else None


def _dv_band(v):
    for hi, name in ((1e6, "under 1m"), (3e6, "1-3m"), (5e6, "3-5m"), (2e7, "5-20m"), (1e8, "20-100m")):
        if v < hi:
            return name
    return "100m+"


def recorded_spread_net(mkt, trades, rule):
    """REPORT ONLY (audit item 6, 11 Dec): net per trade if each side costs the recorder's measured half-spread
    (entry at the open: part "open"; exit: part "mid") for the trade's price and dollar-volume band, where the band
    has 10+ recorded name-days; elsewhere the rule's flat slip. Returns (mean net, share of trades covered)."""
    b = _spread_bands()
    if not b or not len(trades):
        return None, 0.0
    ti, ni = trades["ti"].to_numpy(), trades["ni"].to_numpy()
    px = mkt.rc[ti, ni]
    dv = mkt.c[ti, ni] * mkt.v[ti, ni]
    extra, hit = np.zeros(len(trades)), 0
    for i in range(len(trades)):
        pb, vb = _price_band(px[i]) if np.isfinite(px[i]) else None, _dv_band(dv[i]) if np.isfinite(dv[i]) else None
        e, x = b.get(("open", pb, vb)), b.get(("mid", pb, vb))
        if e is not None or x is not None:
            hit += 1
            extra[i] = (e if e is not None else rule.slip) + (x if x is not None else rule.slip) - 2 * rule.slip
    return float((trades["net"].to_numpy() - extra).mean()), hit / len(trades)


# ---------- the test ----------
def run_family(mkt: Market, fam, tier: str, mask: np.ndarray, today: str) -> dict:
    variants = fam.variants()
    sims = []
    for p in variants:
        rule = fam.rule(tier, p)
        if getattr(fam, "trades", None):          # families with their own simulator (e.g. intraday)
            tr = fam.trades(mkt, tier, p, None, HOLDOUT_START)
        else:
            ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold)
            tr = simulate(mkt, ti, ni, rule)
        sims.append((p, rule, tr))
        b = buckets(tr, rule.hold) if len(tr) else pd.Series(dtype=float)
        _append("trials.jsonl", {"date": today, "family": fam.name, "tier": tier, "params": p,
                                 "trades": len(tr), "net": float(tr["net"].mean()) if len(tr) else None,
                                 "t": tstat(b), "period": "2017..2025-11"})
    # walk-forward: choose on the past, judge on the next year
    oos, picks = [], {}
    for y in TEST_YEARS:
        t0, t1 = pd.Timestamp(f"{y}-01-01"), min(pd.Timestamp(f"{y + 1}-01-01"), HOLDOUT_START)
        best, best_t = None, -1e9
        for i, (p, rule, tr) in enumerate(sims):
            gap_days = int(rule.hold * 1.45) + 7       # purge + embargo
            train = tr[tr["entry_date"] < t0 - pd.Timedelta(days=gap_days)]
            if len(train) < 40:
                continue
            t = tstat(buckets(train, rule.hold))
            if t > best_t:
                best, best_t = i, t
        if best is None:
            continue
        p, rule, tr = sims[best]
        test = tr[(tr["entry_date"] >= t0) & (tr["entry_date"] < t1)].assign(year=y, variant=best)
        oos.append(test); picks[y] = p
    res = {"date": today, "family": fam.name, "tier": tier, "idea": fam.idea, "side": fam.side,
           "variants": len(variants), "picks": picks, "gates": {}, "verdict": "FAIL", "failed_at": None}

    def stop(gate):
        res["failed_at"] = gate
        _append("ideas.jsonl", res)
        return res

    if not oos or sum(len(x) for x in oos) == 0:
        res["oos_trades"] = 0
        return stop("walk-forward (too few trades to choose settings)")
    oos = pd.concat(oos, ignore_index=True)
    by_year = oos.groupby("year")["net"].agg(["size", "mean"])
    hold_max = max(sims[v][1].hold for v in oos["variant"].unique())
    blocks = buckets(oos, hold_max)
    res.update({"oos_trades": len(oos), "oos_net": float(oos["net"].mean()),
                "oos_gross": float(oos["gross"].mean()), "oos_win_rate": float((oos["net"] > 0).mean()),
                "oos_t": tstat(blocks), "trades_per_year": len(oos) / len(TEST_YEARS),
                "by_year": {int(y): [int(r["size"]), float(r["mean"])] for y, r in by_year.iterrows()}})
    acct = account_sim(oos)
    res["account"] = acct
    try:                                   # what works when: results by pre-set scenario bands (reporting only)
        import scenarios
        res["scenarios"] = scenarios.table(mkt, oos)
    except Exception as e:                 # never let reporting break a test
        res["scenarios"] = {"error": str(e)}
    g = res["gates"]
    g["trades"] = len(oos) >= PASS["min_trades"]
    g["pass_mark"] = res["oos_net"] >= PASS["net_per_trade"]
    g["steady"] = int((by_year["mean"] > 0).sum()) >= PASS["good_years"]
    if not g["pass_mark"]:
        return stop("pass mark (+0.5%/trade net)")
    # Past the pass mark every remaining check is computed, so a near miss is fully described.
    rand = np.zeros(200); w = 0
    for v, grp in oos.groupby("variant"):   # exit rules can differ between years
        if getattr(fam, "random", None):
            rand += fam.random(mkt, tier, grp, sims[v][0], 200) * len(grp)
        else:
            rand += random_benchmark(mkt, grp, sims[v][1], mask) * len(grp)
        w += len(grp)
    rand /= w
    res["random_net"] = float(rand.mean())
    res["random_p"] = float((rand >= res["oos_net"]).mean())
    g["random"] = res["random_p"] <= PASS["random_p"]
    if not getattr(fam, "random", None) and {"ti", "ni"} <= set(oos.columns):
        mrand = np.zeros(200)
        for v, grp in oos.groupby("variant"):
            mrand += matched_benchmark(mkt, grp, sims[v][1], mask) * len(grp)
        mrand /= len(oos)
        res["matched_net"] = float(mrand.mean())
        res["matched_p"] = float((mrand >= res["oos_net"]).mean())
        g["matched"] = res["matched_p"] <= PASS["random_p"]
    else:
        g["matched"] = True
    try:                                   # report only until the recorder has ~20 days of spreads
        nets, cov = [], 0.0
        for v, grp in oos.groupby("variant"):
            n, c_ = recorded_spread_net(mkt, grp, sims[v][1])
            if n is not None:
                nets.append(n * len(grp)); cov += c_ * len(grp)
        if nets:
            res["oos_net_recorded_spread"] = float(sum(nets) / len(oos))
            res["recorded_spread_coverage"] = float(cov / len(oos))
    except Exception as e:
        res["recorded_spread_error"] = str(e)
    if getattr(fam, "side", 1) < 0 and {"ti", "ni"} <= set(oos.columns):   # report only (data upgrade, 12 Dec)
        try:
            import refdata
            flag = refdata.ssr(mkt)[oos["ti"].to_numpy() + 1, oos["ni"].to_numpy()]
            res["ssr_entry_share"] = float(flag.mean())
            if (~flag).any():
                res["oos_net_no_ssr"] = float(oos["net"].to_numpy()[~flag].mean())
        except Exception as e:
            res["ssr_error"] = str(e)
    a5 = account_sim(oos, slots=20)
    res["account_5pct"] = a5
    g["worst_fall"] = a5["worst_fall"] >= PASS["worst_fall_5pct"]
    c = counts()
    n_ideas = c["historic_ideas"] + c["external_ideas"] + c["loop_ideas"] + 1
    res["dsr"] = deflated_sharpe(blocks, n_ideas); res["ideas_counted"] = n_ideas
    g["luck"] = res["dsr"] >= PASS["dsr"]
    g["account"] = acct["per_year"] > 0
    for key, why in (("trades", "too few out-of-sample trades"), ("steady", "not steady across years"),
                     ("random", "does not beat random stocks"),
                     ("matched", "does not beat random stocks of the same volatility and liquidity"),
                     ("luck", "could be luck (deflated Sharpe)"),
                     ("account", "small-account simulation loses"),
                     ("worst_fall", "worst fall deeper than 25% at 5% stakes")):
        if not g[key]:
            return stop(why)
    # ---- locked holdout: once per idea, ever ----
    opened = [r for r in _rows("holdout_opens.jsonl") if r["family"] == fam.name and r["tier"] == tier]
    if opened:
        res["holdout"] = opened[0]["result"]
    else:
        best, best_t = 0, -1e9
        for i, (p, rule, tr) in enumerate(sims):
            t = tstat(buckets(tr, rule.hold)) if len(tr) >= 40 else -1e9
            if t > best_t:
                best, best_t = i, t
        p, rule, _ = sims[best]
        if getattr(fam, "trades", None):
            ho = fam.trades(mkt, tier, p, HOLDOUT_START, mkt.dates[-1] + pd.Timedelta(days=1))
        else:
            ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, lo=HOLDOUT_START,
                            hi=mkt.dates[-1] + pd.Timedelta(days=1))
            ho = simulate(mkt, ti, ni, rule)
        res["holdout"] = {"params": p, "trades": len(ho),
                          "net": float(ho["net"].mean()) if len(ho) else None,
                          "from": str(HOLDOUT_START.date()), "to": str(mkt.dates[-1].date())}
        _append("holdout_opens.jsonl", {"date": today, "family": fam.name, "tier": tier, "result": res["holdout"]})
    h = res["holdout"]
    if h["trades"] < PASS["holdout_min_trades"]:
        g["holdout"] = None
        res["verdict"] = "WATCH"      # passed everything testable; too few holdout trades to confirm
        res["failed_at"] = "holdout too small to judge (paper-test candidate)"
    elif h["net"] >= PASS["holdout_net"]:
        g["holdout"] = True
        res["verdict"] = "PROPOSE"
    else:
        g["holdout"] = False
        res["failed_at"] = "failed the locked final year"
    _append("ideas.jsonl", res)
    return res
