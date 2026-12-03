"""Download daily adjusted bars (Alpaca SIP) for every stock in the 5-min archive.
Usage: python 1_download_daily.py <archive_dir> <out_dir>"""
import os, sys, glob, json, time, urllib.request, urllib.parse
import numpy as np
arch, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
syms = sorted({os.path.basename(f)[:-4] for f in glob.glob(arch + '/**/*.npz', recursive=True)})
H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
def get(params):
    url = "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(params)
    for a in range(6):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60))
        except Exception as e:
            time.sleep(2 * (a + 1)); err = e
    raise err
for i in range(0, len(syms), 25):
    chunk = [s for s in syms[i:i+25] if not os.path.exists(f"{out}/{s}.npz")]
    if not chunk: continue
    rows = {s: [] for s in chunk}; tok = None
    while True:
        p = dict(symbols=",".join(s.replace('-', '.') for s in chunk), timeframe="1Day", start="2015-06-01",
                 end="2026-11-25", adjustment="all", feed="sip", limit=10000, sort="asc")
        if tok: p["page_token"] = tok
        j = get(p)
        for s, bars in (j.get("bars") or {}).items():
            rows[s.replace('.', '-')] += [(int(b["t"][:10].replace('-', '')), b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
        tok = j.get("next_page_token")
        if not tok: break
    for s, r in rows.items():
        a = np.array(r, dtype=float) if r else np.zeros((0, 6))
        np.savez_compressed(f"{out}/{s}.npz", date=a[:, 0].astype(np.int32), o=a[:, 1], h=a[:, 2], l=a[:, 3], c=a[:, 4], v=a[:, 5])
    print(i, len(syms), flush=True)
