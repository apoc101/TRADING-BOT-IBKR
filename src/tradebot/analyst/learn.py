"""The learning loop, built to resist chasing noise.

What it does, every night, on the 10-year history plus every shadow signal since paper trading began:

1. Walk-forward test. For each year from 2019, pick the best setting from a small grid using only the
   years before it, then see how that pick did in the year itself. If re-tuning this way has not beaten
   simply keeping the current rule, tuning is fitting noise and nothing is proposed.
2. Challenger with a holdout. Search the grid on everything except the latest 24 months, then check the
   winner on those 24 months. A change is PROPOSED only if every guard rail in config/analyst.yaml passes.
   Nothing here edits the live rules.
3. Drift check. Is the live rule's shadow result since paper trading began in line with its history?
4. Feature check. Does each feature logged at signal time (drop depth, relative volume, the market's
   move...) line up with results? Reported with a confidence range, and only once there are enough signals.
5. A small ridge model on those features, trained month by month and tested on the next month, once there
   are enough shadow signals. Boosted trees and similar were tried on 2 Dec 2026 and shrank on unseen years,
   so the model is deliberately simple and only reported, never traded.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

EXIT_COL = {"ratchet": "r_ratchet", "target": "r_target", "close": "r_close", "t5_s25": "r_5_25"}
FEATURES = ["score", "live_score", "drop_depth_pct", "bars_below", "day_change_pct", "gap_open_pct", "rvol",
            "spy_day_pct", "spy_vs_vwap_pct", "buy_bar", "liq_q"]


# --- data ---------------------------------------------------------------------------
def combine(history: pd.DataFrame, shadow: pd.DataFrame, typical_cost: float) -> pd.DataFrame:
    """History plus the live shadow reclaim signals after it, with a net return column per exit."""
    h = history.copy()
    h["source"], h["cost_pct"] = "history", typical_cost
    s = shadow[shadow["rule"] == "reclaim"].copy() if len(shadow) else pd.DataFrame(columns=h.columns)
    if len(s):
        s = s[pd.to_datetime(s["date"]) > pd.to_datetime(h["date"]).max()]
        s["source"] = "live shadow"
    cols = ["date", "symbol", "score", "buy_bar", *EXIT_COL.values(), "cost_pct", "source"]
    d = pd.concat([h[cols], s[cols]], ignore_index=True)
    d["date"] = pd.to_datetime(d["date"])
    d["year"] = d["date"].dt.year
    for k, c in EXIT_COL.items():
        d[f"net_{k}"] = d[c] - d["cost_pct"]
    return d


def candidates(grid: dict) -> list[dict]:
    keys = ["min_score", "exit", "first_buy_bar", "last_buy_bar"]
    return [dict(zip(keys, v)) for v in itertools.product(*(grid[k] for k in keys))]


def name(c: dict) -> str:
    return f"score {c['min_score']}+, {c['exit']} exit, buy bars {c['first_buy_bar']}-{c['last_buy_bar']}"


def select(d: pd.DataFrame, c: dict) -> pd.Series:
    """Net returns (fractions) of the trades this setting would have taken."""
    m = (d["score"].fillna(-1) >= c["min_score"]) & d["buy_bar"].between(c["first_buy_bar"], c["last_buy_bar"])
    return d.loc[m, f"net_{c['exit']}"]


def lower_bound(r: pd.Series) -> float:
    """Mean minus one standard error: rewards a good average only when it rests on enough trades."""
    if len(r) < 2:
        return -np.inf
    return r.mean() - r.std(ddof=1) / np.sqrt(len(r))


def best(d: pd.DataFrame, cands: list[dict], min_n: int) -> dict | None:
    scored = [(lower_bound(r), c) for c in cands if len(r := select(d, c)) >= min_n]
    return max(scored, key=lambda x: x[0])[1] if scored else None


# --- 1. walk-forward ----------------------------------------------------------------
def walk_forward(d: pd.DataFrame, cands: list[dict], current: dict, wf: dict) -> dict:
    rows, sel_all, cur_all = [], [], []
    for y in range(wf["first_test_year"], int(d["year"].max()) + 1):
        train, test = d[d["year"] < y], d[d["year"] == y]
        pick = best(train, cands, wf["min_train_trades"])
        if pick is None or test.empty:
            continue
        rs, rc = select(test, pick), select(test, current)
        sel_all.append(rs)
        cur_all.append(rc)
        rows.append(dict(year=y, picked=name(pick), picked_trades=len(rs), picked_net_pct=pct(rs.mean()),
                         current_trades=len(rc), current_net_pct=pct(rc.mean())))
    s, c = pd.concat(sel_all) if sel_all else pd.Series(dtype=float), pd.concat(cur_all) if cur_all else pd.Series(dtype=float)
    return dict(years=rows, selector_trades=len(s), selector_net_pct=pct(s.mean()),
                current_trades=len(c), current_net_pct=pct(c.mean()),
                selector_beats_current=bool(len(s) and len(c) and s.mean() > c.mean()))


# --- 2. challenger with guard rails --------------------------------------------------
def bootstrap_beat(a: pd.Series, b: pd.Series, draws: int, seed: int = 7) -> float:
    """Share of bootstrap draws where a's mean beats b's."""
    if len(a) < 2 or len(b) < 2:
        return 0.0
    rng = np.random.default_rng(seed)
    am = rng.choice(a.to_numpy(), (draws, len(a))).mean(1)
    bm = rng.choice(b.to_numpy(), (draws, len(b))).mean(1)
    return float((am > bm).mean())


def challenger(d: pd.DataFrame, cands: list[dict], current: dict, g: dict, wf_result: dict, draws: int) -> dict:
    cut = d["date"].max() - pd.DateOffset(months=g["holdout_months"])
    train, hold = d[d["date"] <= cut], d[d["date"] > cut]
    pick = best(train, [c for c in cands if c != current], g["min_train_trades"])
    if pick is None:
        return dict(proposal=False, note="no setting has enough trades to judge")
    ch, cu = select(hold, pick), select(hold, current)
    ch_tr, cu_tr = select(train, pick), select(train, current)
    last3 = sorted(hold["year"].unique())[-3:] if len(hold) else []
    yrs = d[d["year"] >= (d["year"].max() - 2)]
    won = sum(select(yrs[yrs["year"] == y], pick).mean() > select(yrs[yrs["year"] == y], current).mean()
              for y in sorted(yrs["year"].unique()))
    p = bootstrap_beat(ch, cu, draws)
    checks = [
        ("enough history trades", len(ch_tr) >= g["min_train_trades"], f"{len(ch_tr)} (need {g['min_train_trades']})"),
        ("enough holdout trades", len(ch) >= g["min_holdout_trades"], f"{len(ch)} (need {g['min_holdout_trades']})"),
        ("profitable after costs in holdout", len(ch) > 0 and ch.mean() > 0, f"{pct(ch.mean())}% a trade"),
        ("beats current rule by enough", len(ch) > 0 and len(cu) > 0 and (ch.mean() - cu.mean()) * 100 >= g["min_gain_pct"],
         f"{pct(ch.mean())}% vs {pct(cu.mean())}% (need +{g['min_gain_pct']} pts)"),
        ("probably not luck", p >= g["min_beat_probability"], f"{p:.0%} (need {g['min_beat_probability']:.0%})"),
        ("wins most recent years", won >= g["min_years_won_of_last_3"], f"{won} of last 3 (need {g['min_years_won_of_last_3']})"),
    ]
    if g.get("require_selector_beats_current", True):
        checks.append(("re-tuning has helped before", wf_result["selector_beats_current"],
                       f"walk-forward pick {wf_result['selector_net_pct']}% vs current {wf_result['current_net_pct']}%"))
    passed = all(ok for _, ok, _ in checks)
    return dict(proposal=passed, challenger=pick, challenger_name=name(pick), holdout_from=str(cut.date()),
                holdout_years=[int(y) for y in last3],
                challenger_holdout=dict(trades=len(ch), net_pct=pct(ch.mean()), win_pct=pct((ch > 0).mean())),
                current_holdout=dict(trades=len(cu), net_pct=pct(cu.mean()), win_pct=pct((cu > 0).mean())),
                checks=[dict(check=n, passed=bool(ok), detail=det) for n, ok, det in checks])


# --- 3. drift -----------------------------------------------------------------------
def drift(d: pd.DataFrame, current: dict, m: dict) -> dict:
    hist, live = d[d["source"] == "history"], d[d["source"] == "live shadow"]
    rh, rl = select(hist, current), select(live, current)
    out = dict(history_trades=len(rh), history_net_pct=pct(rh.mean()), live_trades=len(rl),
               live_net_pct=pct(rl.mean()) if len(rl) else None)
    if len(rl) < m["min_live_for_drift"]:
        out.update(status="too few", note=f"{len(rl)} live shadow signals of the current rule; judging needs {m['min_live_for_drift']}")
        return out
    z = (rl.mean() - rh.mean()) / (rh.std(ddof=1) / np.sqrt(len(rl)))
    out.update(z=round(float(z), 2), status="worse than history" if z <= m["drift_z_alert"] else "in line with history",
               note=f"live is {z:+.1f} standard errors from the 10-year average")
    return out


# --- 4. features --------------------------------------------------------------------
def spearman(x: np.ndarray, y: np.ndarray) -> float:
    rx, ry = pd.Series(x).rank().to_numpy(), pd.Series(y).rank().to_numpy()
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def feature_links(df: pd.DataFrame, target: str, feats: list[str], min_n: int, draws: int, source: str) -> list[dict]:
    out = []
    rng = np.random.default_rng(11)
    for f in feats:
        if f not in df:
            continue
        sub = df[[f, target]].dropna()
        n = len(sub)
        row = dict(feature=f, source=source, n=n)
        if n < min_n:
            out.append(row | dict(status="too few", note=f"{n} of {min_n} needed"))
            continue
        x, y = sub[f].to_numpy(float), sub[target].to_numpy(float)
        rho = spearman(x, y)
        idx = rng.integers(0, n, (min(draws, 500), n))
        boots = np.array([spearman(x[i], y[i]) for i in idx])
        lo, hi = np.nanpercentile(boots, [5, 95])
        status = "linked (higher is better)" if lo > 0 else "linked (lower is better)" if hi < 0 else "no clear link"
        out.append(row | dict(rho=round(rho, 3), lo=round(float(lo), 3), hi=round(float(hi), 3), status=status))
    return out


# --- 5. ridge model -----------------------------------------------------------------
def ridge_walk_forward(df: pd.DataFrame, target: str, feats: list[str], min_n: int, alpha: float = 10.0) -> dict:
    """Linear model, heavily shrunk, trained on earlier months and tested on the next month.
    Reports whether the signals it rates in its top third did better than all signals, out of sample."""
    feats = [f for f in feats if f in df and df[f].notna().mean() > 0.8]
    d = df.dropna(subset=feats + [target]).copy()
    if len(d) < min_n:
        return dict(status="too few", n=len(d), note=f"{len(d)} shadow signals with full features; the model starts at {min_n}")
    d["month"] = pd.to_datetime(d["date"]).dt.to_period("M")
    months = sorted(d["month"].unique())
    picked, everything = [], []
    for k in range(3, len(months)):
        tr, te = d[d["month"] < months[k]], d[d["month"] == months[k]]
        if len(tr) < min_n // 2 or te.empty:
            continue
        mu, sd = tr[feats].mean(), tr[feats].std().replace(0, 1)
        X = ((tr[feats] - mu) / sd).to_numpy()
        y = tr[target].to_numpy() - tr[target].mean()
        w = np.linalg.solve(X.T @ X + alpha * np.eye(len(feats)), X.T @ y)
        pred = ((te[feats] - mu) / sd).to_numpy() @ w
        top = te[pred >= np.quantile(pred, 2 / 3)]
        picked.append(top[target])
        everything.append(te[target])
    if not picked:
        return dict(status="too few months", n=len(d))
    p, a = pd.concat(picked), pd.concat(everything)
    return dict(status="tested", n=len(d), months_tested=len(picked), top_third_net_pct=pct(p.mean()),
                all_net_pct=pct(a.mean()), helps=bool(p.mean() > a.mean()),
                weights=dict(zip(feats, np.round(w, 5).tolist())))


def pct(x) -> float | None:
    return None if x is None or not np.isfinite(x) else round(float(x) * 100, 3)


def run(history: pd.DataFrame, shadow: pd.DataFrame, cfg: dict, typical_cost: float) -> dict:
    d = combine(history, shadow, typical_cost)
    cands = candidates(cfg["grid"])
    cur = cfg["current"]
    draws = cfg["monitor"]["bootstrap_draws"]
    wf = walk_forward(d, cands, cur, cfg["walk_forward"])
    ch = challenger(d, cands, cur, cfg["guard_rails"], wf, draws)
    live = shadow[shadow["rule"] == "reclaim"].copy() if len(shadow) else pd.DataFrame()
    if len(live):
        live["net"] = live["r_ratchet"] - live["cost_pct"]
    hist = d[d["source"] == "history"].assign(net=lambda x: x["net_ratchet"])
    feats = feature_links(hist, "net", ["score", "buy_bar"], cfg["monitor"]["min_features_n"], draws, "10-year history")
    if len(live):
        feats += feature_links(live, "net", FEATURES, cfg["monitor"]["min_features_n"], draws, "live shadow")
    model = ridge_walk_forward(live, "net", FEATURES, cfg["monitor"]["min_model_n"]) if len(live) else \
        dict(status="too few", n=0, note=f"no shadow signals yet; the model starts at {cfg['monitor']['min_model_n']}")
    return dict(data=dict(history_signals=int((d["source"] == "history").sum()),
                          live_shadow_signals=int((d["source"] == "live shadow").sum()),
                          first=str(d["date"].min().date()), last=str(d["date"].max().date()),
                          grid_size=len(cands), current=name(cur)),
                walk_forward=wf, challenger=ch, drift=drift(d, cur, cfg["monitor"]), features=feats, model=model)
