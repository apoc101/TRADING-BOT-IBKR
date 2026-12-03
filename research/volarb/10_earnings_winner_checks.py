"""Robustness checks for the earnings-winner rule: gapped up 3%+ on earnings, still above the open at 10:00,
buy at 10:00, sell at the close 3 days later. Usage: python 10_earnings_winner_checks.py <dt_signals.pkl> <earnings.csv> <sp500_membership.csv>"""
import sys, pickle, numpy as np, pandas as pd
d = pickle.load(open(sys.argv[1], "rb")); c = d["c"]; idx = c.index; cols = c.columns
COST = 0.002
def trades(t, name, k):
    M = d["sig"][(t, name)]; G = (d["c5"] / d["ent"][t]) * (c.shift(-k) / c) - 1
    ok = d["elig"] & d["ent"][t].notna(); mkt = G.where(ok).mean(axis=1)
    tr = G.where(M).stack().dropna().rename("gross").to_frame(); tr["mkt"] = mkt.reindex(tr.index.get_level_values(0)).values
    tr["net"] = tr.gross - COST; return tr
NAME = "gapped up 3%+ at the open, earnings, still above the open"
tr = trades("1000", NAME, 3)
y = tr.index.get_level_values(0).year
print("BY YEAR (net of 0.2% costs; edge = over the average stock, same time and hold)")
print(pd.DataFrame({"trades": tr.net.groupby(y).size(), "net %": (tr.net.groupby(y).mean() * 100).round(2), "win %": ((tr.net > 0).groupby(y).mean() * 100).round(0),
                    "edge %": ((tr.gross - tr.mkt).groupby(y).mean() * 100).round(2), "worst %": (tr.net.groupby(y).min() * 100).round(1)}).to_string())
print("all: net %.2f%%, median %.2f%%, win %.0f%%, 5th pct %.1f%%, n %d" % (tr.net.mean() * 100, tr.net.median() * 100, (tr.net > 0).mean() * 100, tr.net.quantile(.05) * 100, len(tr)))
print("\nWORSE FILLS: extra cost per round trip -> net per trade 2016-20 / 2021-25")
for extra in (0, 0.001, 0.002, 0.004):
    print(f"  +{extra*100:.1f}%:", [round((tr.net[(y >= a) & (y <= b)].mean() - extra) * 100, 2) for a, b in ((2016, 2020), (2021, 2025))])
m = pd.read_csv(sys.argv[3], parse_dates=["start_date", "end_date"]); m["ticker"] = m.ticker.str.replace(".", "-")
member = pd.DataFrame(False, index=idx, columns=cols)
for t, s, e in m[["ticker", "start_date", "end_date"]].itertuples(index=False):
    if t in member.columns: member.loc[s:(e if pd.notna(e) else None), t] = True
mem = member.stack()[tr.index].values
print("\nINDEX MEMBERS AT THE TIME only: n %d, net 2016-20 %.2f%%, 2021-25 %.2f%%; not yet members: n %d, net %.2f%%" % (
    mem.sum(), tr.net[mem & (y <= 2020)].mean() * 100, tr.net[mem & (y >= 2021)].mean() * 100, (~mem).sum(), tr.net[~mem].mean() * 100))
ed = pd.read_csv(sys.argv[2], parse_dates=["date"]); ed["ticker"] = ed.ticker.str.replace(".", "-")
E = pd.DataFrame(False, index=idx, columns=cols); pos = idx.searchsorted(ed.date.values)
for t, p_ in zip(ed.ticker.values, pos):
    if t in E.columns and p_ < len(idx): E.iat[p_, E.columns.get_loc(t)] = True
et = E.stack()[tr.index].values
print("filed today: n %d net %.2f%%; filed yesterday (after-close release): n %d net %.2f%%" % (et.sum(), tr.net[et].mean() * 100, (~et).sum(), tr.net[~et].mean() * 100))
print("\nNEIGHBOURS (net %, 2016-20 / 2021-25)")
for t in ("0945", "1000", "1030", "1130", "1300"):
    for nm in (NAME, "gapped up 3%+ at the open, earnings", "up 5%+ on the day, earnings"):
        for k in (1, 2, 3):
            x = trades(t, nm, k); yy = x.index.get_level_values(0).year
            print(f"  {t} {nm[:48]:48s} hold {k}: {x.net[yy<=2020].mean()*100:5.2f} / {x.net[yy>=2021].mean()*100:5.2f}  n {len(x)}")
# path: what the 3 days look like, and a mirror test on earnings losers
for nm in ("down 3%+ on the day, earnings",):
    x = trades("1000", nm, 3); yy = x.index.get_level_values(0).year
    print(f"\nmirror, {nm}: net {x.net[yy<=2020].mean()*100:.2f} / {x.net[yy>=2021].mean()*100:.2f} (buying; a short would earn the opposite before borrow costs)")
tr.to_csv("out_earnings_winner_trades.csv")
