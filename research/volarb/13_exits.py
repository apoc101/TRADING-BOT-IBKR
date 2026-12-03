"""Exit rules for the high-volatility stat arb bounce: fixed holds against score-based exits, profit targets,
stop losses and trailing stops. Entry at the next open after the signal. Targets and stops are checked against each
day's high and low; if both are touched on one day the stop is assumed to come first; a gap through a level fills at the open.
Usage: python 13_exits.py <daily_signals.pkl> <yahoo_json_dir>"""
import sys, pickle, numpy as np, pandas as pd
from common import yahoo
d = pickle.load(open(sys.argv[1], "rb"))
O, H, L, C, Z = (d[k].to_numpy() for k in ("o", "h", "l", "c", "z5")); idx = d["c"].index; n = len(idx); VIX = d["vix"].to_numpy()
COST = 0.001; SLIP = 0.0005; START = 1270.0; SLOTS = 3
def exit_trade(t, x, rule):
    """signal at close t; buy at open t+1. Returns (exit day index, gross return)."""
    e = O[t + 1, x]; peak = e
    maxd = rule.get("max", 5)
    for k in range(1, maxd + 1):
        u = t + k
        if u >= n or np.isnan(C[u, x]): return u - 1, (C[u - 1, x] / e - 1 if k > 1 else 0.0)
        o_, h_, l_, c_ = O[u, x], H[u, x], L[u, x], C[u, x]
        stop = e * (1 - rule["stop"]) if "stop" in rule else None
        if "trail" in rule: ts = peak * (1 - rule["trail"]); stop = max(stop, ts) if stop else ts
        if stop and k > 1 and o_ <= stop: return u, o_ / e - 1
        if stop and l_ <= stop: return u, stop / e - 1
        if "target" in rule:
            tg = e * (1 + rule["target"])
            if k > 1 and o_ >= tg: return u, o_ / e - 1
            if h_ >= tg: return u, tg / e - 1
        peak = max(peak, h_)
        if "z_exit" in rule and k >= rule.get("min", 1) and Z[u, x] > rule["z_exit"]: return u, c_ / e - 1     # caught back up with peers
        if "vix_exit" in rule and VIX[u] < rule["vix_exit"]: return u, c_ / e - 1
        if "score_days" in rule:                                   # deeper signals get longer: 3 days at -2 sd up to 5 days at -3 sd or worse
            if k >= int(np.clip(round(3 + 2 * (-Z[t, x] - 2)), 3, 5)): return u, c_ / e - 1
        if k == maxd: return u, c_ / e - 1
RULES = {
    "hold 3 days": dict(max=3), "hold 5 days": dict(max=5), "hold 10 days": dict(max=10),
    "3 to 5 days by score (deeper drop held longer)": dict(score_days=True, max=5),
    "sell when back within 1 sd of peers, max 5 days": dict(z_exit=-1.0, max=5),
    "sell when back within 1 sd of peers, max 10 days": dict(z_exit=-1.0, max=10),
    "sell when level with peers, max 10 days": dict(z_exit=0.0, max=10),
    "sell when VIX back under 25, max 10 days": dict(vix_exit=25, max=10),
    "target +3%, max 5 days": dict(target=.03, max=5), "target +5%, max 5 days": dict(target=.05, max=5), "target +8%, max 5 days": dict(target=.08, max=5),
    "stop -5%, max 5 days": dict(stop=.05, max=5), "stop -8%, max 5 days": dict(stop=.08, max=5),
    "target +5% / stop -5%, max 5 days": dict(target=.05, stop=.05, max=5), "target +8% / stop -5%, max 5 days": dict(target=.08, stop=.05, max=5),
    "target +5% / stop -8%, max 5 days": dict(target=.05, stop=.08, max=5), "target +10% / stop -8%, max 10 days": dict(target=.10, stop=.08, max=10),
    "target +3% / stop -3%, max 3 days": dict(target=.03, stop=.03, max=3), "target +5% / stop -5%, max 3 days": dict(target=.05, stop=.05, max=3),
    "trailing stop 5%, max 10 days": dict(trail=.05, max=10), "trailing stop 8%, max 10 days": dict(trail=.08, max=10),
    "target +8% or back with peers, stop -8%, max 10 days": dict(target=.08, stop=.08, z_exit=-0.5, max=10),
}
PER = {"2016-20": ("2016-06-01", "2020-12-31"), "2021-25": ("2021-01-01", "2025-07-31")}
def account(tr, i0, i1, seed):
    rng = np.random.default_rng(seed); cash = START; pos = []; eq = []; pn = []
    by = tr.groupby("t")
    for t in range(i0, i1):
        keep = []
        for ex, out in pos:
            if t >= ex: cash += out
            else: keep.append((ex, out))
        pos = keep; eq.append(cash + sum(p[2] for p in []) + sum(b for b in [0]))
        eq[-1] = cash + sum(o_ for _, o_ in pos)          # open positions carried at exit value (fine for yearly return; falls are approximate)
        free = SLOTS - len(pos)
        if free > 0 and t in by.groups:
            g = by.get_group(t); pick = g.sample(min(free, len(g)), random_state=int(rng.integers(1 << 31)))
            for _, r in pick.iterrows():
                budget = min((cash + sum(o_ for _, o_ in pos)) / SLOTS, cash)
                if budget < 50: break
                out = (budget - 0.35) * (1 - SLIP) * (1 + r.gross) * (1 - SLIP) - 0.35
                cash -= budget; pos.append((int(r.ex), out)); pn.append(out / budget - 1)
    eq = pd.Series(eq); yrs = len(eq) / 252
    return (eq.iloc[-1] / START) ** (1 / yrs) - 1, len(pn) / yrs, np.mean(pn) if pn else np.nan
rows = []
for sname in [("5-day drop 2 sd behind peers", "VIX over 30"), ("5-day drop 2 sd behind peers", "VIX over 25")]:
    M = d["sig"][sname].to_numpy(); ts, xs = np.nonzero(M)
    ok = (ts + 1 < n); ts, xs = ts[ok], xs[ok]; ok = ~np.isnan(O[ts + 1, xs]); ts, xs = ts[ok], xs[ok]
    for rn, rule in RULES.items():
        res = [exit_trade(t, x, rule) for t, x in zip(ts, xs)]
        tr = pd.DataFrame({"t": ts, "x": xs, "ex": [r[0] for r in res], "gross": [r[1] for r in res]})
        tr["net"] = tr.gross - 2 * COST; tr["days"] = tr.ex - tr.t; tr["date"] = idx[tr.t]
        row = dict(signal=sname[1], exit=rn)
        for pn_, (a, b) in PER.items():
            g = tr[(tr.date >= a) & (tr.date <= b)]; bd = g.groupby("t").net.mean()
            i0, i1 = idx.searchsorted(pd.Timestamp(a)), idx.searchsorted(pd.Timestamp(b)) - 11
            A = np.array([account(g, i0, i1, s) for s in range(40)])
            row.update({f"trades {pn_}": len(g), f"dayavg net {pn_}": round(bd.mean() * 100, 2), f"pooled net {pn_}": round(g.net.mean() * 100, 2), f"win {pn_}": round((g.net > 0).mean() * 100),
                        f"days held {pn_}": round(g.days.mean(), 1), f"worst {pn_}": round(g.net.min() * 100), f"t {pn_}": round(bd.mean() / bd.std() * len(bd) ** .5, 1),
                        f"acct %/yr {pn_}": round(np.median(A[:, 0]) * 100, 1), f"acct trades/yr {pn_}": round(np.median(A[:, 1])), f"acct avg trade {pn_}": round(np.nanmedian(A[:, 2]) * 100, 2)})
        rows.append(row); print(rn, flush=True)
res = pd.DataFrame(rows); res.to_csv("out_exits.csv", index=False)
pd.set_option("display.width", 320); pd.set_option("display.max_colwidth", 55)
for sg in res.signal.unique():
    print("\n", sg); print(res[res.signal == sg].drop(columns=["signal", "trades 2016-20", "trades 2021-25", "worst 2016-20", "worst 2021-25"]).to_string(index=False))
