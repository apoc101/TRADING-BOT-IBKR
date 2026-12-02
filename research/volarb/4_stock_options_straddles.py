"""True implied-vs-realised test on stock options, using Alpaca's free option bars (history starts Feb 2024).
Each month, the Monday after monthly expiry, price the at-the-money straddle expiring next month on each stock,
compare its implied move with the stock's recent realised move, and hold to expiry.
Usage: python 4_stock_options_straddles.py <cache_dir>"""
import os, sys, json, time, datetime as dt, urllib.request, urllib.parse, numpy as np, pandas as pd
CACHE = sys.argv[1]; os.makedirs(CACHE, exist_ok=True)
H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
def get(url, params):
    u = url + "?" + urllib.parse.urlencode(params)
    for a in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60))
        except Exception as e: err = e; time.sleep(2 * (a + 1))
    raise err
def paged(url, params):
    out = {}; tok = None
    while True:
        p = dict(params);
        if tok: p["page_token"] = tok
        j = get(url, p)
        for s, b in (j.get("bars") or {}).items(): out.setdefault(s, []).extend(b)
        tok = j.get("next_page_token")
        if not tok: return out
# no splits Feb 2024 - Nov 2025, liquid options
STOCKS = "AAPL MSFT AMZN GOOGL META TSLA AMD JPM BAC XOM CVX UNH HD DIS BA INTC CSCO PFE KO PG JNJ V MA CRM ADBE ORCL QCOM MU PYPL UBER F GM C WFC GS NKE SBUX T VZ SPY QQQ IWM".split()
pf = f"{CACHE}/raw_daily.json"
if os.path.exists(pf): raw = json.load(open(pf))
else:
    raw = paged("https://data.alpaca.markets/v2/stocks/bars", dict(symbols=",".join(STOCKS), timeframe="1Day", start="2023-10-01", end="2025-11-22", adjustment="raw", feed="sip", limit=10000))
    json.dump(raw, open(pf, "w"))
px = pd.DataFrame({s: pd.Series({b["t"][:10]: b["c"] for b in bars}) for s, bars in raw.items()}); px.index = pd.to_datetime(px.index)
days = px.index
def third_friday(y, m):
    d = dt.date(y, m, 15)
    while d.weekday() != 4: d += dt.timedelta(1)
    return pd.Timestamp(d)
exps = [third_friday(y, m) for y in (2024, 2025) for m in range(1, 13)]
exps = [e for e in exps if pd.Timestamp("2024-03-01") <= e <= pd.Timestamp("2025-11-21")]
def occ(s, e, cp, k): return f"{s}{e:%y%m%d}{cp}{int(round(k * 1000)):08d}"
rows = []
for e in exps:
    prev = third_friday(e.year if e.month > 1 else e.year - 1, e.month - 1 if e.month > 1 else 12)
    entry = days[days > prev][0]
    if e not in days: expd = days[days < e][-1]      # holiday Friday
    else: expd = e
    cf = f"{CACHE}/opt_{e:%Y%m%d}.json"
    if os.path.exists(cf): ob = json.load(open(cf))
    else:
        syms = []
        for s in STOCKS:
            S0 = px.at[entry, s]
            ks = set()
            for inc in (1, 2.5, 5, 10):
                base = round(S0 / inc) * inc
                ks |= {base - inc, base, base + inc}
            syms += [occ(s, e, cp, k) for k in ks if k > 0 for cp in "CP"]
        ob = {}
        for i in range(0, len(syms), 100):
            ob.update(paged("https://data.alpaca.markets/v1beta1/options/bars", dict(symbols=",".join(syms[i:i+100]), timeframe="1Day",
                            start=f"{entry:%Y-%m-%d}", end=f"{entry + pd.Timedelta(days=1):%Y-%m-%d}", limit=10000)))
        json.dump(ob, open(cf, "w"))
    for s in STOCKS:
        S0 = px.at[entry, s]; ST = px.at[expd, s]
        if np.isnan(S0) or np.isnan(ST): continue
        best = None
        ks = sorted({float(k[-8:]) / 1000 for k in ob if k.startswith(f"{s}{e:%y%m%d}")}, key=lambda k: abs(k - S0))
        for k in ks:
            cb, pb = ob.get(occ(s, e, "C", k)), ob.get(occ(s, e, "P", k))
            if cb and pb and cb[0]["v"] >= 10 and pb[0]["v"] >= 10:
                best = (k, cb[0]["c"], pb[0]["c"]); break
        if not best or abs(best[0] / S0 - 1) > 0.02: continue
        k, cpx, ppx = best; prem = cpx + ppx
        T = (expd - entry).days / 365
        iv = prem / (0.8 * S0 * T ** .5)                       # at-the-money approximation
        hist = np.log(px[s].loc[:entry]).diff().iloc[-20:].std() * 252 ** .5
        path = np.log(px[s].loc[entry:expd]).diff().dropna()
        fut = path.std() * 252 ** .5
        payoff = abs(ST - k)
        rows.append(dict(expiry=e, entry=entry, sym=s, S0=S0, K=k, prem=prem, cost_usd=prem * 100, iv=iv, rv20=hist, rv_after=fut,
                         ratio=iv / hist, gross=payoff / prem - 1))
df = pd.DataFrame(rows); df.to_csv("out_straddles.csv", index=False)
COST = 0.03   # 2% of premium to cross the spread on entry (two legs), ~1% exit/commission
df["net_buy"] = df.gross - COST; df["net_sell"] = -df.gross - COST
print("straddles", len(df), "months", df.expiry.nunique(), "median cost of one straddle $", round(df.cost_usd.median()))
print("implied vs realised: mean IV %.1f%%, prior 20d RV %.1f%%, RV over the holding month %.1f%%, share with IV > later RV %.0f%%" % (df.iv.mean()*100, df.rv20.mean()*100, df.rv_after.mean()*100, (df.iv > df.rv_after).mean()*100))
def line(n, d):
    bym = d.groupby("expiry").net_buy.mean()
    print(f"{n:38s} n={len(d):4d}  buy avg {d.net_buy.mean()*100:6.1f}%  median {d.net_buy.median()*100:6.1f}%  win {(d.net_buy>0).mean()*100:3.0f}%  months+ {(bym>0).sum()}/{len(bym)}  t {bym.mean()/bym.std()*len(bym)**.5:5.2f} | sell avg {d.net_sell.mean()*100:6.1f}%  worst sell {d.net_sell.min()*100:7.0f}%")
st = df[~df.sym.isin(["SPY", "QQQ", "IWM"])]
line("all stocks", st); line("index ETFs (SPY QQQ IWM)", df[df.sym.isin(["SPY", "QQQ", "IWM"])])
for half, d in (("first half Mar24-Dec24", st[st.expiry < "2025-01-01"]), ("second half 2025", st[st.expiry >= "2025-01-01"])):
    q = d.groupby("expiry").ratio.transform(lambda x: pd.qcut(x, 3, labels=False, duplicates="drop"))
    for i, lab in enumerate(["cheap (IV low vs realised)", "middle", "dear (IV high vs realised)"]):
        line(f"{half}: {lab}", d[q == i])
