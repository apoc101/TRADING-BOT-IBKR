"""Profit arms a trailing stop, checked on 15-minute bars (James, 5 Dec 2026).

Instead of covering at a fixed profit target: once the short is A% in profit (measured on 15-minute lows), keep
a buy-stop W% above the lowest 15-minute low since entry and cover when a later bar trades up to it (at that
bar's open if it opens above the stop). If the short never reaches A% profit it covers at the planned close
(day 5 or day 10). Regular-hours bars only; within a bar the stop is checked against the lowest low of EARLIER
bars, so a bar's own low-then-high is never assumed to help.

Pre-stated primary version (before any result was seen): arm at 20%, trail 15%, max 10 days.
Grid around it: arm 10/20/30%, trail 10/15/25%, max 5/10 days. Separate pre-stated filter: no biotech/health
names (company name keywords; spotted by James on 5 Dec after the fact, so it is its own trial).
Shorts: rank-1 crash-prone liquid in-play name a day, no repeat shorts, entry at the next open.
Decision years 2022 to Nov 2025; Dec 2025 onward shown as an illustration only (already looked at once).

Steps (cached): picks -> ~/.cache/movers/crash_picks.parquet; 15-min bars -> ~/.cache/movers/bars15/<SYM>_<start>.parquet
Usage: python -I research/movers/crash_short_intraday.py
"""
from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

OUT = Path.home() / ".cache" / "movers"
BARS = OUT / "bars15"
START = pd.Timestamp("2022-01-01")
SPLIT = pd.Timestamp("2025-12-01")
BIO = re.compile(r"bio|pharm|therap|genom|genetic|oncol|medic|health|clinic|vaccin|immun|cell|neuro|cure|thera|diagnos|"
                 r"life ?science|surg|rx\b", re.I)
SLIP = {2: 0.0005, 1: 0.0015}
BORROW = {2: 0.03, 1: 0.10}
STOP_SLIP = 0.01


def picks():
    f = OUT / "crash_picks.parquet"
    if f.exists():
        return pd.read_parquet(f)
    import direction as di
    B = di.build(live=True)
    RC, dv, ti, ni, XM, up, dn, d, cols, dates = (B[k] for k in ("RC", "dv", "ti", "ni", "XM", "up", "dn", "d", "cols", "dates"))
    from sklearn.ensemble import HistGradientBoostingClassifier
    design = d <= di.DESIGN_END
    kw = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
    cu = HistGradientBoostingClassifier(**kw).fit(XM[design], up[design])
    cd = HistGradientBoostingClassifier(**kw).fit(XM[design], dn[design])
    sel = d >= START - pd.Timedelta(days=10)
    pdn = cd.predict_proba(XM[sel])[:, 1]
    sc = np.log(cu.predict_proba(XM[sel])[:, 1] + 1e-6) - np.log(pdn + 1e-6)
    rc, dvv = RC[ti[sel], ni[sel]], dv[ti[sel], ni[sel]]
    tier = np.where((rc >= 5) & (dvv >= 20e6), 2, np.where((rc >= 5) & (dvv >= 3e6), 1, 0))
    df = pd.DataFrame({"t": ti[sel], "n": ni[sel], "signal": d[sel], "sc": sc, "p_down15": pdn, "tier": tier, "raw_close": rc})
    df = df[df.tier >= 1]
    df["rank"] = df.groupby("t").sc.rank(method="first")
    df = df[df["rank"] <= 3].copy()
    df["symbol"] = cols[df.n.values]
    T = len(dates)
    df["entry"] = [dates[t + 1] if t + 1 < T else pd.NaT for t in df.t]
    df["day10"] = [dates[min(t + 10, T - 1)] for t in df.t]
    df["day5"] = [dates[min(t + 5, T - 1)] for t in df.t]
    df.to_parquet(f)
    return df


def fetch(sym, start, end):
    f = BARS / f"{sym}_{start.date()}.parquet"
    if f.exists():
        return pd.read_parquet(f)
    H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    end_cap = min(end + pd.Timedelta(hours=21), pd.Timestamp.utcnow().tz_localize(None) - pd.Timedelta(minutes=20))
    rows, token = [], None
    while True:
        q = dict(timeframe="15Min", start=start.strftime("%Y-%m-%dT00:00:00Z"), end=end_cap.strftime("%Y-%m-%dT%H:%M:%SZ"),
                 adjustment="split", feed="sip", limit=10000)
        if token:
            q["page_token"] = token
        url = f"https://data.alpaca.markets/v2/stocks/{urllib.parse.quote(sym)}/bars?" + urllib.parse.urlencode(q)
        for attempt in range(4):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
                break
            except Exception:  # noqa: BLE001
                time.sleep(2 * (attempt + 1))
        else:
            r = {"bars": []}
        rows += r.get("bars") or []
        token = r.get("next_page_token")
        if not token:
            break
    b = pd.DataFrame(rows)
    if len(b):
        b["t"] = pd.to_datetime(b.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
        mins = b.t.dt.hour * 60 + b.t.dt.minute
        b = b[(mins >= 570) & (mins < 960)][["t", "o", "h", "l", "c", "v"]].reset_index(drop=True)
    else:
        b = pd.DataFrame(columns=["t", "o", "h", "l", "c", "v"])
    b.to_parquet(f)
    return b


def sim_trade(b, entry_day, last_day_5, last_day_10, max_days, arm, trail):
    """Return (gross short return, exit time, reason) using 15-minute bars."""
    w = b[(b.t >= entry_day) & (b.t < (last_day_5 if max_days == 5 else last_day_10) + pd.Timedelta(days=1))]
    if len(w) == 0:
        return np.nan, None, "no bars"
    ep = w.o.iloc[0]
    low = np.inf
    armed = False
    for r in w.itertuples(index=False):
        if armed:
            stop = low * (1 + trail)
            if r.o >= stop and r.t != w.t.iloc[0]:
                return 1 - r.o * (1 + STOP_SLIP) / ep, r.t, "trail (gap)"
            if r.h >= stop:
                return 1 - stop * (1 + STOP_SLIP) / ep, r.t, "trail"
        low = min(low, r.l)
        if arm is not None and low <= ep * (1 - arm):
            armed = True
    return 1 - w.c.iloc[-1] / ep, w.t.iloc[-1], f"day {max_days} close"


def main():
    pk = picks()
    pk = pk[(pk.signal >= START) & pk.entry.notna()]
    r1 = pk[pk["rank"] == 1].sort_values("t").copy()
    last, keep = {}, []
    for r in r1.itertuples():
        keep.append(not (r.symbol in last and r.t - last[r.symbol] < 5))
        if keep[-1]:
            last[r.symbol] = r.t
    r1 = r1[np.array(keep)].copy()
    # names for the biotech filter
    from direction_trades import alpaca_assets
    names = alpaca_assets().set_index("symbol")["name"]
    sec = pd.read_csv(OUT / "sec" / "tickers.csv.gz").drop_duplicates("ticker").set_index("ticker")["name"]
    r1["name"] = [names.get(s, sec.get(s, "")) for s in r1.symbol]
    r1["bio"] = r1.name.fillna("").str.contains(BIO)
    BARS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    for i, r in enumerate(r1.itertuples()):
        fetch(r.symbol, r.entry, r.day10)
        if i % 100 == 0:
            print(f"bars {i}/{len(r1)} {time.time() - t0:.0f}s", flush=True)
    variants = [(h, None, None) for h in (5, 10)] + [(h, a, w) for h in (5, 10) for a in (0.10, 0.20, 0.30) for w in (0.10, 0.15, 0.25)]
    fee = {}
    for r in r1.itertuples():
        shares = max(np.floor(500 / r.raw_close), 1)
        comm = min(max(0.0035 * shares, 0.35), 0.01 * shares * r.raw_close) + 0.0032 * shares
        fee[r.Index] = 2 * comm / (shares * r.raw_close) + 2 * SLIP[r.tier]
    res = []
    for h, a, w in variants:
        out = []
        for r in r1.itertuples():
            b = fetch(r.symbol, r.entry, r.day10)
            g, ext, why = sim_trade(b, r.entry, r.day5, r.day10, h, a, w)
            days = max(1, int(np.busday_count(r.entry.date(), (ext or r.entry).date())) + 1) if ext is not None else h
            out.append((r.Index, g, g - fee[r.Index] - BORROW[r.tier] * days / 252, why))
        o = pd.DataFrame(out, columns=["i", "gross", "net", "why"]).set_index("i")
        o = o.join(r1[["signal", "symbol", "bio"]])
        lab = f"cover at day {h} close" if a is None else f"arm at {a:.0%} profit, trail {w:.0%} on 15-min bars, max {h} days"
        for filt, m in (("all names", np.ones(len(o), bool)), ("no biotech", ~o.bio.values)):
            x = o[m & o.net.notna().values]
            pre, post = x[x.signal < SPLIT], x[x.signal >= SPLIT]
            yrs = pre.net.groupby(pre.signal.dt.year).mean()
            res.append(dict(exit=lab, names=filt, n_2022_nov2025=len(pre), net_2022_nov2025=pre.net.mean(),
                            median=pre.net.median(), win=(pre.net > 0).mean(),
                            without_best_1pct=pre.net.sort_values().iloc[:int(len(pre) * .99)].mean(),
                            trailed=(pre.why.str.startswith("trail")).mean(), worst_year=yrs.min(),
                            years=" ".join(f"{y}:{v:+.1%}" for y, v in yrs.items()),
                            n_since_dec2025=len(post), net_since_dec2025=post.net.mean()))
        if (h, a, w) == (10, 0.20, 0.15):
            o.to_csv(OUT / "intraday_primary_trades.csv")
    res = pd.DataFrame(res)
    res.to_csv(OUT / "intraday_trail.csv", index=False)
    pd.set_option("display.width", 260, "display.max_colwidth", 70, "display.max_rows", 100)
    for filt in ("all names", "no biotech"):
        print(f"\n== {filt}: rank-1 shorts, no repeats")
        print(res[res.names == filt].drop(columns="names").sort_values("net_2022_nov2025", ascending=False).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
