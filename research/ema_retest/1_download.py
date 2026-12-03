"""Download what the EMA retest test needs on top of the cached 5-minute archive.
 a) daily bars (raw and split-adjusted) for every archived stock -> split factors
 b) split-adjusted 5-minute bars for 3x / inverse ETFs
Usage: python 1_download.py <archive_5min_dir> <work_dir>
"""
import os, sys, time, json, requests, numpy as np, pandas as pd
ARCH, WORK = sys.argv[1], sys.argv[2]
H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
URL = "https://data.alpaca.markets/v2/stocks/bars"
ETFS = "TQQQ SQQQ SOXL SOXS UPRO SPXU SPXL SPXS TNA TZA FAS FAZ LABU LABD TECL TECS UDOW SDOW FNGU NUGT DUST ERX QQQ SPY".split()

def fetch(symbols, tf, adj, start, end):
    rows, tok = [], None
    while True:
        p = dict(symbols=",".join(symbols), timeframe=tf, adjustment=adj, start=start, end=end, limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        for a in range(6):
            try:
                r = requests.get(URL, params=p, headers=H, timeout=60)
                if r.status_code == 200: break
                time.sleep(3 * (a + 1))
            except Exception:
                time.sleep(3 * (a + 1))
        else:
            raise RuntimeError(r.text[:200])
        j = r.json()
        for s, bars in (j.get("bars") or {}).items():
            rows += [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = j.get("next_page_token")
        if not tok: return rows

def daily():
    syms = sorted({f[:-4] for d in ("old", "recent") for f in os.listdir(f"{ARCH}/{d}")})
    out = {}
    for adj in ("raw", "split"):
        rows = []
        for i in range(0, len(syms), 50):
            rows += fetch([s.replace("-", ".") for s in syms[i:i+50]], "1Day", adj, "2016-01-01", "2026-11-25")
            print(adj, i, len(rows), flush=True)
        df = pd.DataFrame(rows, columns="sym t o h l c v".split())
        df["sym"] = df.sym.str.replace(".", "-", regex=False)
        df["date"] = df.t.str[:10].str.replace("-", "").astype(int)
        out[adj] = df.set_index(["sym", "date"]).c
    f = (out["split"] / out["raw"]).rename("factor").reset_index()
    f.to_parquet(f"{WORK}/split_factors.parquet")

def etf5():
    os.makedirs(f"{WORK}/etf5", exist_ok=True)
    for s in ETFS[int(os.environ.get("PART", 0))::int(os.environ.get("PARTS", 1))]:
        if os.path.exists(f"{WORK}/etf5/{s}.npz"): continue
        rows = fetch([s], "5Min", "split", "2017-01-01", "2026-11-25")
        df = pd.DataFrame(rows, columns="sym t o h l c v".split())
        t = pd.to_datetime(df.t, utc=True).dt.tz_convert("America/New_York")
        mins = t.dt.hour * 60 + t.dt.minute - 570
        k = (mins >= 0) & (mins < 390)
        df, t, mins = df[k], t[k], mins[k]
        np.savez_compressed(f"{WORK}/etf5/{s}.npz", date=(t.dt.year*10000+t.dt.month*100+t.dt.day).values.astype(np.int32),
                            bar=(mins // 5).values.astype(np.int32), **{c: df[c].values.astype(float) for c in "ohlcv"})
        print(s, len(df), flush=True)

if __name__ == "__main__":
    {"daily": daily, "etf": etf5}[sys.argv[3]]()
