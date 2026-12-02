"""RSI x Fear & Greed backtest on daily bars.

Signal at day t's close (RSI of adjusted close, CNN Fear & Greed close value of day t).
Entry at day t+1's open. Exit at the open after the exit rule fires at a close, or after the
max hold. Long only, S&P 500 members on day t, price > $5, 20-day average $ volume > $10m,
no earnings from 2 days before entry to 5 days after (known to Jul 2025 only). Never TJX.

Outputs (research/rsi_feargreed/out/):
  variants.csv   every variant: trades, trades/yr, gross/net per trade, edge over random, by period
  index.csv      the same rules on SPY / QQQ / UPRO / TQQQ
  fg_buckets.csv next-5-day return of RSI(2)<10 dips by Fear & Greed bucket
"""
import itertools

import numpy as np
import pandas as pd

from common import DESIGN_END, ETFS, OUT, earnings_near, fear_greed, fee_frac, load_daily, membership_mask, rsi

rng = np.random.default_rng(7)
OUT.mkdir(parents=True, exist_ok=True)

d = load_daily()
c, o, v = d["c"], d["o"], d["v"]
idx = c.index
stocks = [s for s in c.columns if s not in ETFS and s != "TJX"]
fg = fear_greed(idx)

C, O = c[stocks], o[stocks]
mem = membership_mask(idx, C.columns)
dvol = (C * v[stocks]).rolling(20).mean()
elig = mem & (C > 5) & (dvol > 10e6) & O.shift(-1).notna()
earn = earnings_near(idx, C.columns)
elig_ne = elig & ~earn
ma200 = C.rolling(200).mean()
ma5 = C.rolling(5).mean()
R = {2: rsi(C, 2), 7: rsi(C, 7), 14: rsi(C, 14)}
print("eligible stock-days per day (median):", int(elig.sum(1).median()), "members matched:", int(mem.any().sum()))

Cv, Ov = C.values, O.values
r2v, ma5v = R[2].values, ma5.values
T = len(idx)
years = {"design": (idx >= "2016-01-01") & (idx <= DESIGN_END), "check": idx > DESIGN_END}


def trade_returns(rows, cols, exit_rule, hold):
    """Gross return entry open t+1 -> exit open; also the exit row and days held."""
    ret = np.full(len(rows), np.nan)
    held = np.zeros(len(rows), dtype=int)
    for k, (t, j) in enumerate(zip(rows, cols)):
        e = t + 1
        if e >= T or np.isnan(Ov[e, j]):
            continue
        x = min(e + hold, T - 1)
        if exit_rule == "rsi":
            for s in range(e, min(e + hold, T - 1)):
                if r2v[s, j] > 70 or Cv[s, j] > ma5v[s, j]:
                    x = s + 1
                    break
        px = Ov[x, j]
        if np.isnan(px):  # delisted / missing open: use last close available
            col = Cv[e:x + 1, j]
            col = col[~np.isnan(col)]
            px = col[-1] if len(col) else np.nan
        ret[k] = px / Ov[e, j] - 1
        held[k] = x - e
    return ret, held


def random_matched(rows, held, base):
    """Random eligible stock on the same day, same holding period: mean over 10 draws."""
    out = []
    ev = base.values
    for _ in range(10):
        rr = []
        for t, h in zip(rows, held):
            pool = np.flatnonzero(ev[t])
            if not len(pool):
                continue
            j = rng.choice(pool)
            e, x = t + 1, min(t + 1 + max(h, 1), T - 1)
            if np.isnan(Ov[e, j]) or np.isnan(Ov[x, j]):
                continue
            rr.append(Ov[x, j] / Ov[e, j] - 1)
        out.append(np.mean(rr) if rr else np.nan)
    return float(np.nanmean(out))


ENTRY = {"RSI2<5": (2, 5), "RSI2<10": (2, 10), "RSI7<20": (7, 20), "RSI14<30": (14, 30)}
FG = {"any": lambda f: f.notna() | f.isna(), "F&G<45 fear": lambda f: f < 45, "F&G<25 extreme fear": lambda f: f < 25,
      "F&G>55 greed": lambda f: f > 55, "F&G>75 extreme greed": lambda f: f > 75}
TREND = {"none": None, "above 200d": ma200}
EXITS = {"RSI2>70 or close>5d avg, max 10d": ("rsi", 10), "fixed 5d": ("fixed", 5)}

rows_out, sample_trades = [], {}
for (en, (n, lvl)), (fn, ff), (tn, tm), (xn, (rule, hold)) in itertools.product(
        ENTRY.items(), FG.items(), TREND.items(), EXITS.items()):
    sig = elig_ne & (R[n] < lvl)
    if tm is not None:
        sig &= C > tm
    sig = sig & ff(fg).values[:, None]
    t_idx, j_idx = np.nonzero(sig.values)
    ret, held = trade_returns(t_idx, j_idx, rule, hold)
    ok = ~np.isnan(ret)
    t_idx, j_idx, ret, held = t_idx[ok], j_idx[ok], ret[ok], held[ok]
    entry_px = Ov[np.minimum(t_idx + 1, T - 1), j_idx]
    rec = {"entry": en, "fear_greed": fn, "trend": tn, "exit": xn}
    for pn, pm in years.items():
        sel = pm[t_idx]
        nyrs = pm.sum() / 252
        r = ret[sel]
        rec[f"{pn}_trades"] = int(sel.sum())
        rec[f"{pn}_trades_per_yr"] = round(sel.sum() / nyrs, 1)
        rec[f"{pn}_gross_%"] = round(100 * r.mean(), 3) if len(r) else np.nan
        for g in (300, 1000):
            rec[f"{pn}_net_{g}_%"] = round(100 * (r - fee_frac(entry_px[sel], g)).mean(), 3) if len(r) else np.nan
        rec[f"{pn}_win_%"] = round(100 * (r > 0).mean(), 1) if len(r) else np.nan
        if len(r) >= 30:
            # random-matched benchmark on a sample of up to 3000 trades for speed
            s = np.flatnonzero(sel)
            s = rng.choice(s, size=min(3000, len(s)), replace=False)
            rnd = random_matched(t_idx[s], held[s], elig_ne)
            rec[f"{pn}_random_gross_%"] = round(100 * rnd, 3)
            rec[f"{pn}_edge_vs_random_%"] = round(100 * (ret[s].mean() - rnd), 3)
            rec[f"{pn}_avg_days"] = round(held[sel].mean(), 1)
    rows_out.append(rec)
    print(en, fn, tn, xn, rec.get("design_trades"), rec.get("design_net_1000_%"), rec.get("check_net_1000_%"), flush=True)
    sample_trades[(en, fn, tn, xn)] = pd.DataFrame({"date": idx[t_idx], "symbol": C.columns[j_idx], "ret": ret,
                                                    "held": held, "rsi": R[n].values[t_idx, j_idx],
                                                    "fg": fg.values[t_idx], "px": entry_px})

pd.DataFrame(rows_out).to_csv(OUT / "variants.csv", index=False)
pd.to_pickle(sample_trades, OUT.parent.parent.parent / "data" / "cache" / "rsifg" / "trades.pkl")

# Fear & Greed buckets for the plain RSI(2)<10 dip, 5-day fixed hold
tr = sample_trades[("RSI2<10", "any", "none", "fixed 5d")].copy()
tr["fee1000"] = fee_frac(tr["px"].values, 1000)
tr["bucket"] = pd.cut(tr["fg"], [-1, 15, 25, 35, 45, 55, 65, 75, 101])
tr["period"] = np.where(tr["date"] <= DESIGN_END, "design", "check")
b = tr.groupby(["period", "bucket"], observed=True).agg(trades=("ret", "size"), gross=("ret", "mean"),
                                                        net1000=("ret", lambda x: (x - tr.loc[x.index, "fee1000"]).mean()))
b[["gross", "net1000"]] *= 100
b.round(3).to_csv(OUT / "fg_buckets.csv")
print(b.round(3))

# Index / leveraged ETF version
irows = []
for sym in ["SPY", "QQQ", "UPRO", "TQQQ"]:
    cc, oo = c[[sym]], o[sym].values
    rr = {2: rsi(cc, 2)[sym].values, 14: rsi(cc, 14)[sym].values}
    m5 = cc[sym].rolling(5).mean().values
    m200 = c["SPY"].rolling(200).mean().values > 0  # placeholder all-true
    ccv = cc[sym].values
    for (en, (n, lvl)), (fn, ff) in itertools.product({"RSI2<10": (2, 10), "RSI2<5": (2, 5), "RSI14<30": (14, 30)}.items(), FG.items()):
        fm = ff(fg).values
        t = 0
        trades = []
        while t < T - 2:
            if rr[n][t] < lvl and fm[t] and not np.isnan(oo[t + 1]):
                e = t + 1
                x = min(e + 10, T - 1)
                for s in range(e, min(e + 10, T - 1)):
                    if rr[2][s] > 70 or ccv[s] > m5[s]:
                        x = s + 1
                        break
                trades.append((t, oo[x] / oo[e] - 1, oo[e]))
                t = x
            else:
                t += 1
        if not trades:
            continue
        tt = np.array([a[0] for a in trades]); r = np.array([a[1] for a in trades]); px = np.array([a[2] for a in trades])
        rec = {"symbol": sym, "entry": en, "fear_greed": fn}
        for pn, pm in years.items():
            sel = pm[tt]
            rec[f"{pn}_trades"] = int(sel.sum())
            rec[f"{pn}_net_1000_%"] = round(100 * (r[sel] - fee_frac(px[sel], 1000)).mean(), 3) if sel.any() else np.nan
            rec[f"{pn}_win_%"] = round(100 * (r[sel] > 0).mean(), 1) if sel.any() else np.nan
        irows.append(rec)
pd.DataFrame(irows).to_csv(OUT / "index.csv", index=False)
print(pd.DataFrame(irows).to_string())
