"""Attach news (Alpaca, from 29 Apr 2026) and SEC 8-Ks to each big-mover event.

For event day t the look-back window runs from the close two sessions before t
(so a release up to ~2 sessions early counts as a *lagged* catalyst, the EVRL
pattern) to the close of t. Stories are classified:
  - recap: movers lists and "why X is trading higher" style coverage written
    after the move started (not a cause)
  - roundup: stories tagging more than 5 symbols (weak)
  - catalyst: everything else
Each event gets: news_same (catalyst since the previous close), news_lag (catalyst
in the earlier session only), recap_only, n_stories, and 8-K flags from the SEC
history on branch research-data (sec/sec_8k.csv.gz, accepted times in New York time).

Resumable: raw API pages are cached per event day in ~/.cache/movers/news/.
Usage: python -I research/movers/news.py
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
NEWS = OUT / "news"
RECAP = re.compile(
    r"(stocks? moving|movers|gainers|losers|trading (higher|lower)|shares (are )?(up|down|higher|lower)|"
    r"mid-?day|pre-?market|after-?hours|session|52-week|why .{1,40} (is|are|shares) |"
    r"(jump|surge|soar|spike|climb|rall(y|ies)|rise|rises|tumble|plunge|sink|fall)s?\b.{0,30}(on|after|in)\b|"
    r"\bunusual (options|volume)\b|top \d+|halted|halt\b|price target)", re.I)
# Alpaca's news feed (now fiscal.ai, no longer Benzinga) only goes back to 29 Apr 2026,
# checked 4 Dec 2026. Before that, SEC 8-Ks are the only dated-catalyst source here.
NEWS_START = pd.Timestamp("2026-04-29")
MIN_GAP = 1.0 / 2.6   # seconds between requests: ~155 a minute, the paper bots keep the rest


def headers():
    return {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}


_last = [0.0]


def get(params):
    for i in range(8):
        wait = MIN_GAP - (time.time() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/v1beta1/news", params=params,
                             headers=headers(), timeout=60)
            if r.status_code == 429:
                time.sleep(10); continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException as e:
            print("  retry", e, flush=True)
            time.sleep(2 ** i)
    raise RuntimeError("news API gave up")


def close_utc(day) -> pd.Timestamp:
    return pd.Timestamp(f"{pd.Timestamp(day).date()} 16:00", tz="America/New_York").tz_convert("UTC")


def fetch_day(day, prev2, syms):
    path = NEWS / f"{pd.Timestamp(day).date()}.json"
    if path.exists():
        return json.loads(path.read_text())
    items = []
    for i in range(0, len(syms), 50):
        tok = None
        while True:
            p = {"symbols": ",".join(syms[i:i + 50]), "start": close_utc(prev2).isoformat(),
                 "end": close_utc(day).isoformat(), "limit": 50, "include_content": "false"}
            if tok:
                p["page_token"] = tok
            d = get(p)
            items += [{k: n.get(k) for k in ("created_at", "headline", "symbols", "source")} for n in d.get("news", [])]
            tok = d.get("next_page_token")
            if not tok:
                break
    path.write_text(json.dumps(items))
    return items


def main():
    ev = pd.read_parquet(OUT / "events.parquet")
    NEWS.mkdir(parents=True, exist_ok=True)
    days = sorted(ev.date.unique())
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from autolab import data as ad
    cal = ad.load_shared(30)["close"].index
    cols = {c: [] for c in ("news_same", "news_lag", "recap_only", "n_stories", "first_catalyst")}
    by_day = {}
    for j, day in enumerate(days):
        i = cal.get_loc(day)
        prev1, prev2 = cal[i - 1], cal[i - 2]
        syms = sorted(ev.loc[ev.date == day, "sym"].unique())
        items = fetch_day(day, prev2, syms) if prev2 >= NEWS_START else None
        by_day[day] = (items, close_utc(prev1))
        if j % 100 == 0:
            print(j, len(days), day.date(), None if items is None else len(items), flush=True)
    rows = []
    for r in ev.itertuples():
        items, cut = by_day[r.date]
        if items is None:
            rows.append(dict(news_covered=False, news_same=0, news_lag=0, recap=0, n_stories=0, first_catalyst=None))
            continue
        mine = [n for n in items if r.sym in (n["symbols"] or [])]
        cat_same = cat_lag = recap = 0
        first = None
        for n in mine:
            ts = pd.Timestamp(n["created_at"])
            weak = len(n["symbols"] or []) > 5
            if RECAP.search(n["headline"] or "") or weak:
                recap += ts >= cut
                continue
            if ts >= cut:
                cat_same += 1
            else:
                cat_lag += 1
            first = ts if first is None or ts < first else first
        rows.append(dict(news_covered=True, news_same=cat_same, news_lag=cat_lag, recap=recap,
                         n_stories=len(mine), first_catalyst=first))
    ev = pd.concat([ev.reset_index(drop=True), pd.DataFrame(rows)], axis=1)

    # SEC 8-Ks in the same windows (company filings are often the release itself)
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    k8["ts"] = pd.to_datetime(k8.accepted).dt.tz_localize("America/New_York", ambiguous="NaT",
                                                          nonexistent="NaT").dt.tz_convert("UTC")
    k8 = k8.dropna(subset=["ts"]).sort_values("ts")
    g = {s: d.ts.values for s, d in k8.groupby("ticker")}
    same8 = []; lag8 = []
    for r in ev.itertuples():
        ts = g.get(r.sym)
        i = cal.get_loc(r.date)
        a, b, c = (close_utc(x).to_datetime64() for x in (cal[i - 2], cal[i - 1], r.date))
        if ts is None:
            same8.append(0); lag8.append(0); continue
        same8.append(int(((ts >= b) & (ts < c)).sum()))
        lag8.append(int(((ts >= a) & (ts < b)).sum()))
    ev["k8_same"], ev["k8_lag"] = same8, lag8
    ev.to_parquet(OUT / "events_news.parquet")
    print(ev[["news_same", "news_lag", "recap", "k8_same", "k8_lag"]].gt(0).mean())


if __name__ == "__main__":
    main()
