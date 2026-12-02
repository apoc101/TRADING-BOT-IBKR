"""Index-level volatility signals traded through ETFs. Signal known at close t, traded at open t+1.
Usage: python 2_index_signals.py <yahoo_json_dir>"""
import sys, numpy as np, pandas as pd
from common import yahoo, stats
D = sys.argv[1]
px = {s: yahoo(f"{D}/{s}.json") for s in ["SPY", "VIXY", "SVXY", "UPRO", "SSO", "BIL", "SVIX", "QQQ", "TQQQ"]}
vix = yahoo(f"{D}/^VIX.json")["c"]; v3 = yahoo(f"{D}/^VIX3M.json")["c"]; v9 = yahoo(f"{D}/^VIX9D.json")["c"]
spy = px["SPY"]
idx = spy.index[(spy.index >= "2011-01-05") & (spy.index <= "2025-11-21")]   # holdout after 21 Nov 2025 untouched
o = pd.DataFrame({s: px[s]["o"] for s in px}).reindex(idx)
c = pd.DataFrame({s: px[s]["c"] for s in px}).reindex(idx)
# open-to-open returns: position chosen at close t is held from open t+1 to open t+2
oo = o.shift(-2) / o.shift(-1) - 1
# synthetic short-vol ETPs from VIXY (the short-term VIX futures index): daily-reset -0.5x and -1x, 1%/yr fee
cc_vixy = c["VIXY"].pct_change()
# approximate open-to-open for synthetics using VIXY open-to-open
oo["SV05"] = -0.5 * oo["VIXY"] - 0.01 / 252
oo["SV10"] = -1.0 * oo["VIXY"] - 0.01 / 252
oo["CASH"] = oo["BIL"].fillna(0)
vix, v3, v9 = vix.reindex(idx).ffill(), v3.reindex(idx).ffill(), v9.reindex(idx).ffill()
rv = np.log(c["SPY"]).diff().rolling(10).std() * 252 ** .5 * 100
rv21 = np.log(c["SPY"]).diff().rolling(21).std() * 252 ** .5 * 100
ts = vix / v3
sig = {
 "contango (VIX<VIX3M)": ts < 1.0,
 "strong contango (VIX/VIX3M<0.92)": ts < 0.92,
 "VRP (VIX > 10d realised)": vix > rv,
 "VRP 5d avg > 0": (vix - rv).rolling(5).mean() > 0,
 "contango AND VRP": (ts < 1.0) & (vix > rv),
 "contango AND VIX<25": (ts < 1.0) & (vix < 25),
 "always": pd.Series(True, index=idx),
}
COST = 0.0010   # per side: commission + half spread + slippage
def run(on, asset, off="CASH", cost=COST):
    on = on.astype(float)
    r = on * oo[asset] + (1 - on) * oo[off]
    trades = on.diff().abs().fillna(0)
    r = r - trades * cost * (2 if off != "CASH" else 1)
    return r, int(trades.sum() / 2)
def pertrade(on, asset, cost=COST):
    """net % return of each on-spell"""
    on = on.astype(bool).values; r = oo[asset].values; out = []; cur = None
    for i in range(len(on)):
        if on[i] and not np.isnan(r[i]):
            cur = (cur or 1.0) * (1 + r[i])
        elif cur is not None:
            out.append(cur * (1 - cost) ** 2 - 1); cur = None
    return np.array(out)
periods = {"design 2011-2018": ("2011-01-05", "2018-12-31"), "check 2019-Nov25": ("2019-01-01", "2025-11-21"), "full": ("2011-01-05", "2025-11-21")}
rows = []
for asset in ["SV05", "SV10", "SVXY", "SPY", "SSO", "UPRO"]:
    for name, s in sig.items():
        r, n = run(s, asset)
        for pn, (a, b) in periods.items():
            st = stats(r.loc[a:b]); pt = pertrade(s.loc[a:b], asset)
            rows.append(dict(asset=asset, signal=name, period=pn, **{k: st[k] for k in ("cagr", "maxdd", "sharpe")},
                             trades=len(pt), avg_trade=round(pt.mean() * 100, 2) if len(pt) else np.nan,
                             win=round((pt > 0).mean() * 100) if len(pt) else np.nan, time_in=round(s.loc[a:b].mean() * 100)))
res = pd.DataFrame(rows)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(res.to_string(index=False))
res.to_csv("out_index_signals.csv", index=False)
# check synthetic vs real SVXY after Mar 2018 (-0.5x era) and SVIX after 2022
chk = pd.DataFrame({"SVXY": oo["SVXY"], "SV05": oo["SV05"], "SVIX": oo["SVIX"], "SV10": oo["SV10"]}).loc["2018-04-01":]
print("corr SVXY~SV05", chk[["SVXY", "SV05"]].corr().iloc[0, 1], stats(chk["SVXY"]), stats(chk["SV05"]))
c2 = chk.loc["2022-04-01":]; print("SVIX vs SV10", stats(c2["SVIX"]), stats(c2["SV10"]))
# random-timing benchmark: same number of spells and same time-in, 500 shuffles (block shuffle of spells)
rng = np.random.default_rng(1)
def random_bench(on, asset, a, b, n=500):
    on = on.loc[a:b].astype(int).values; r = oo[asset].loc[a:b].fillna(0).values
    # spell lengths
    ch = np.flatnonzero(np.diff(on)) + 1; segs = np.split(on, ch)
    ons = [len(s) for s in segs if s[0] == 1]; offs = [len(s) for s in segs if s[0] == 0]
    outs = []
    for _ in range(n):
        rng.shuffle(ons); rng.shuffle(offs); seq = []
        for i in range(max(len(ons), len(offs))):
            if i < len(offs): seq += [0] * offs[i]
            if i < len(ons): seq += [1] * ons[i]
        seq = np.array(seq[:len(r)]); tr = np.abs(np.diff(seq, prepend=0))
        rr = seq * r - tr * COST; outs.append(((1 + rr).prod()) ** (252 / len(rr)) - 1)
    return np.percentile(outs, [5, 50, 95]) * 100
for asset, name in [("SV05", "contango (VIX<VIX3M)"), ("SV05", "contango AND VRP"), ("SV10", "contango AND VRP"), ("UPRO", "contango (VIX<VIX3M)"), ("SPY", "contango (VIX<VIX3M)")]:
    for pn, (a, b) in periods.items():
        print(asset, name, pn, "random 5/50/95 pct CAGR:", np.round(random_bench(sig[name], asset, a, b), 1))
# --- the lead candidate in detail: short vol only when contango AND VIX > realised ---
print("\nLEAD CANDIDATE DETAIL")
s = sig["contango AND VRP"]
for asset in ("SV05", "SVXY", "SV10"):
    for cost in (0.001, 0.003):
        r, _ = run(s, asset, cost=cost); x = oo["SPY"]
        for pn, (a, b) in periods.items():
            rr, xx = r.loc[a:b].dropna(), x.loc[a:b].dropna(); rr, xx = rr.align(xx, join="inner")
            beta = np.cov(rr, xx)[0, 1] / xx.var(); alpha = (rr.mean() - beta * xx.mean()) * 252
            resid = rr - beta * xx; t = (rr.mean() - beta * xx.mean()) / (resid.std() / len(rr) ** .5)
            print(asset, "cost/side", cost, pn, stats(rr), "beta %.2f alpha %.1f%%/yr t %.1f corr %.2f" % (beta, alpha * 100, t, np.corrcoef(rr, xx)[0, 1]))
r, _ = run(s, "SV05"); yr = pd.DataFrame({"candidate -0.5x": r, "always short vol -0.5x": oo["SV05"], "SPY": oo["SPY"]}).dropna()
print(((1 + yr).groupby(yr.index.year).prod() - 1).mul(100).round(1).to_string())
