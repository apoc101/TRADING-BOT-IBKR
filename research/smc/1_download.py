"""Download raw (unadjusted) 5-minute RTH bars for index ETFs missing from the cached archive.
Intraday-only tests need no split adjustment. Usage: python 1_download.py <out_dir>"""
import os, sys, time, requests, numpy as np, pandas as pd
OUT = sys.argv[1]
H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
URL = "https://data.alpaca.markets/v2/stocks/bars"

def fetch(sym, start="2016-01-01", end="2026-11-25"):
    rows, tok = [], None
    while True:
        p = dict(symbols=sym, timeframe="5Min", adjustment="raw", start=start, end=end, limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        for a in range(6):
            r = requests.get(URL, params=p, headers=H, timeout=60)
            if r.status_code == 200: break
            time.sleep(3 * (a + 1))
        j = r.json()
        rows += [(b["t"], b["o"], b["h"], b["l"], b["c"], b["v"]) for b in (j.get("bars") or {}).get(sym, [])]
        tok = j.get("next_page_token")
        if not tok: return rows

for s in sys.argv[2:] or ["QQQ", "DIA"]:
    df = pd.DataFrame(fetch(s), columns="t o h l c v".split())
    t = pd.to_datetime(df.t, utc=True).dt.tz_convert("America/New_York")
    mins = t.dt.hour * 60 + t.dt.minute - 570
    k = (mins >= 0) & (mins < 390)
    df, t, mins = df[k], t[k], mins[k]
    np.savez_compressed(f"{OUT}/{s}.npz", date=(t.dt.year*10000+t.dt.month*100+t.dt.day).values.astype(np.int32),
                        bar=(mins // 5).values.astype(np.int32), **{c: df[c].values.astype(float) for c in "ohlcv"})
    print(s, len(df), flush=True)
