"""Download Alpaca's news history (headlines, symbols, times) to monthly gzip CSVs. Resumable.

Usage: python research/news_history/alpaca_news.py OUT_DIR [START_DATE]
"""
import csv
import gzip
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests

H = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
start = pd.Timestamp(sys.argv[2] if len(sys.argv) > 2 else "2026-04-29", tz="UTC")
end = pd.Timestamp.now(tz="UTC").normalize()
s = requests.Session()
for day in pd.date_range(start, end - pd.Timedelta(days=1), freq="D"):
    f = out / f"news_{day:%Y-%m-%d}.csv.gz"
    if f.exists():
        continue
    rows, tok = [], None
    while True:
        p = {"start": day.isoformat(), "end": (day + pd.Timedelta(days=1)).isoformat(), "limit": 50, "sort": "asc", "include_content": "false"}
        if tok:
            p["page_token"] = tok
        for i in range(6):
            try:
                r = s.get("https://data.alpaca.markets/v1beta1/news", headers=H, params=p, timeout=30)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(2 ** i)
        d = r.json()
        for n in d.get("news", []):
            rows.append([n["id"], n["created_at"], ",".join(n.get("symbols") or []), n.get("source"), (n.get("headline") or "").replace("\n", " ")[:300],
                         (n.get("summary") or "").replace("\n", " ")[:300]])
        tok = d.get("next_page_token")
        time.sleep(0.6)          # ~100 a minute, well under the 200 a minute the live bot shares
        if not tok:
            break
    tmp = f.with_suffix(".tmp")
    with gzip.open(tmp, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "created_at", "symbols", "source", "headline", "summary"])
        w.writerows(rows)
    tmp.rename(f)
    print(day.date(), len(rows), flush=True)
