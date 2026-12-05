"""Shared helpers for the daily strategy review and the weekly pattern study.

Records only: nothing here sends an order. Reads
  - the research loop's shared daily price panel (project files autolab/cache/panel-*.npz) and tops it up
    with any missing days from Alpaca (SIP daily bars, free plan),
  - the research loop's extended-hours panel (autolab/cache/extended_hours.npz),
  - the crawler feed the paper bot stores on branch paper-log (crawler/days/<date>/signals.jsonl),
  - Alpaca news (fiscal.ai since 29 Apr 2026),
  - Alpaca's borrow flags (paper account assets endpoint) for short signals.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
AUTOLAB = Path(os.environ.get("AUTOLAB_DIR", REPO / "research" / "autolab"))
PF = Path("/mnt/project-files")
SHARED = PF / "autolab" / "cache"
OUT = PF / "daily-review"
LOCAL = Path(os.environ.get("REVIEW_CACHE", Path.home() / ".cache" / "daily_review"))
NY = ZoneInfo("America/New_York")
NEVER = {"TJX"}

sys.path.insert(0, str(AUTOLAB))


# ---------------------------------------------------------------- Alpaca
def _headers():
    return {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"],
            "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}


_last = [0.0]


def get(url: str, params: dict | None = None, pace: float = 0.45) -> dict:
    """GET with pacing (~130/min, the key is shared with the bots and the research loop) and retries."""
    for i in range(8):
        wait = _last[0] + pace - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            r = requests.get(url, params=params, headers=_headers(), timeout=60)
            if r.status_code == 429:
                time.sleep(10 + 5 * i)
                continue
            if r.status_code == 404:
                return {}
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(3 + 2 * i)
    return {}


# ---------------------------------------------------------------- prices
FIELDS = ("open", "high", "low", "close", "volume", "rclose")


def load_panel(top_up: bool = True) -> dict:
    """Newest shared daily panel (split-adjusted OHLCV + raw close), topped up to the last finished session."""
    idx = sorted(SHARED.glob("panel-*-index.npz"))
    tag = idx[-1].name[len("panel-"):-len("-index.npz")]
    ix = np.load(idx[-1], allow_pickle=True)
    dates = pd.DatetimeIndex(ix["dates"].astype("datetime64[ns]"))
    syms = list(ix["symbols"])
    panel = {k: pd.DataFrame(np.load(SHARED / f"panel-{tag}-{k}.npz")["a"], index=dates, columns=syms)
             for k in FIELDS}
    if top_up:
        panel = _top_up(panel)
    return panel


def last_finished_session(now: dt.datetime | None = None) -> dt.date:
    """Latest US session whose daily bar is final and allowed on the free plan (close + 16 min)."""
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(NY)
    d = now.date()
    if now.time() < dt.time(16, 20):
        d -= dt.timedelta(days=1)
    while d.weekday() >= 5:
        d -= dt.timedelta(days=1)
    return d


def _top_up(panel: dict) -> dict:
    last = panel["close"].index[-1].date()
    end = last_finished_session()
    if end <= last:
        return panel
    LOCAL.mkdir(parents=True, exist_ok=True)
    cache = LOCAL / f"topup-{last}-{end}.pkl"
    if cache.exists():
        extra = pd.read_pickle(cache)
    else:
        syms = list(panel["close"].columns)
        start = (last + dt.timedelta(days=1)).isoformat()
        rows = {"all": [], "raw": []}
        for adj in ("all", "raw"):
            for i in range(0, len(syms), 1000):
                chunk = syms[i:i + 1000]
                tok = None
                while True:
                    p = {"symbols": ",".join(chunk), "timeframe": "1Day", "start": start, "end": end.isoformat(),
                         "adjustment": adj, "feed": "sip", "limit": 10000}
                    if tok:
                        p["page_token"] = tok
                    d = get("https://data.alpaca.markets/v2/stocks/bars", p)
                    for s, bars in (d.get("bars") or {}).items():
                        rows[adj] += [(b["t"][:10], s, b["o"], b["h"], b["l"], b["c"], b["v"]) for b in bars]
                    tok = d.get("next_page_token")
                    if not tok:
                        break
        cols = ["date", "sym", "open", "high", "low", "close", "volume"]
        a = pd.DataFrame(rows["all"], columns=cols)
        r = pd.DataFrame(rows["raw"], columns=cols)
        extra = {"adj": a, "raw": r}
        pd.to_pickle(extra, cache)
    a, r = extra["adj"], extra["raw"]
    if a.empty:
        return panel
    a["date"] = pd.to_datetime(a["date"]); r["date"] = pd.to_datetime(r["date"])
    new_dates = sorted(set(a["date"]) - set(panel["close"].index))
    out = {}
    for k in FIELDS:
        src, col = (r, "close") if k == "rclose" else (a, k)
        w = src.pivot_table(index="date", columns="sym", values=col, aggfunc="last")
        w = w.reindex(index=new_dates, columns=panel["close"].columns).astype("float32")
        out[k] = pd.concat([panel[k], w])
    return out


def non_common() -> set[str]:
    """Units, warrants, rights, preferreds and notes (by Alpaca asset name)."""
    p = SHARED / "assets.json"
    if not p.exists():
        return set()
    rx = re.compile(r"\bunits?\b|warrant|\brights?\b|preferred|\bnotes?\b|debenture|\bpfd\b", re.I)
    return {a["symbol"] for a in json.loads(p.read_text()) if rx.search(a.get("name") or "")}


def market(panel: dict):
    from data import CACHE, funds  # research loop
    from engine import Market
    if not (CACHE / "assets.json").exists() and (SHARED / "assets.json").exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        (CACHE / "assets.json").write_bytes((SHARED / "assets.json").read_bytes())
    f = funds()          # funds/ETFs/ETNs must be excluded: fail loudly rather than score them
    return Market(panel, f | NEVER)


def ext_panel() -> dict | None:
    """Extended-hours panel: ah_vol (previous evening 16:00-20:00), pm_vol / pm_px / pm_hi / pm_lo (04:00-09:00)."""
    p = SHARED / "extended_hours.npz"
    if not p.exists():
        return None
    z = np.load(p, allow_pickle=True)
    dates = pd.DatetimeIndex(z["dates"].astype("datetime64[ns]"))
    return {k: pd.DataFrame(z[k], index=dates, columns=list(z["symbols"]))
            for k in ("ah_vol", "pm_vol", "pm_px", "pm_hi", "pm_lo", "ah16")}


# ---------------------------------------------------------------- news
def fetch_paper_log():
    subprocess.run(["git", "-C", str(REPO), "fetch", "-q", "origin", "paper-log"], check=False)


def crawler_signals(day: dt.date) -> list[dict]:
    """Crawler signals stored by the paper bot for one UTC date (empty if none)."""
    r = subprocess.run(["git", "-C", str(REPO), "show", f"origin/paper-log:crawler/days/{day}/signals.jsonl"],
                       capture_output=True, text=True)
    if r.returncode:
        return []
    out = []
    for line in r.stdout.splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def alpaca_news(start: dt.datetime, end: dt.datetime, symbols: list[str] | None = None) -> list[dict]:
    """Alpaca news headlines between two UTC times, all stocks or only `symbols` (cached per window)."""
    LOCAL.mkdir(parents=True, exist_ok=True)
    tag = "" if not symbols else "-" + str(abs(hash(",".join(sorted(symbols)))) % 10**10)
    key = LOCAL / f"news-{start:%Y%m%dT%H%M}-{end:%Y%m%dT%H%M}{tag}.json"
    if key.exists():
        return json.loads(key.read_text())
    out = []
    groups = [None] if not symbols else [sorted(symbols)[i:i + 50] for i in range(0, len(symbols), 50)]
    for grp in groups:
        tok = None
        while True:
            p = {"start": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "end": end.strftime("%Y-%m-%dT%H:%M:%SZ"),
                 "limit": 50, "sort": "asc"}
            if grp:
                p["symbols"] = ",".join(grp)
            if tok:
                p["page_token"] = tok
            d = get("https://data.alpaca.markets/v1beta1/news", p)
            out += [{"t": n["created_at"], "headline": n["headline"], "symbols": n.get("symbols") or [],
                     "source": n.get("source")} for n in d.get("news") or []]
            tok = d.get("next_page_token")
            if not tok:
                break
    if end < dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=1):
        key.write_text(json.dumps(out))
    return out


# Catalyst tags, first match wins (order = how strongly the tag explains a move).
TAGS = [
    ("offering", r"offering|priced|pricing of|registered direct|private placement|at-the-market|\batm\b|"
                 r"convertible|shelf|prospectus|424b|unregistered share|warrant (exercise|inducement)|dilut"),
    ("m&a", r"acqui|merger|to be acquired|buyout|takeover|tender offer|definitive agreement|go(ing)?[- ]private|"
            r"strategic alternatives|special committee|business combination"),
    ("fda/clinical", r"\bfda\b|phase [1-3i]|\btrial\b|clinical|approv|pdufa|topline|readout|breakthrough designation|"
                     r"orphan drug|\bnda\b|\bbla\b"),
    ("earnings", r"results|earnings|quarter|\bq[1-4]\b|revenue|\beps\b|fiscal (year|20)"),
    ("guidance", r"guidance|outlook|forecast|raises|reaffirm|preliminary"),
    ("reverse split", r"reverse (stock )?split|1-for-\d|charter change"),
    ("contract/deal", r"contract|agreement|partner|collaborat|\border\b|award|selected|integrat|deploy|supply|"
                      r"licens|purchase order|joint venture|mou\b"),
    ("analyst", r"upgrade|downgrade|price target|initiat|outperform|overweight|underweight|\brating\b|coverage"),
    ("crypto/treasury", r"bitcoin|crypto|ethereum|\bbtc\b|\beth\b|solana|treasury (strategy|reserve)|token|blockchain"),
    ("ai/tech theme", r"\bai\b|artificial intelligence|data cent|\bgpu\b|quantum|robot|nuclear|drone"),
    ("buyback/dividend", r"buyback|repurchase|dividend|special distribution"),
    ("legal", r"lawsuit|class action|investigat|investor alert|shareholder alert|securities fraud|\blaw firm\b|"
              r"rosen|pomerantz|levi & korsinsky|bragar"),
    ("listing/compliance", r"deficiency|delist|minimum bid|regain(ed|s)? compliance|listing notice|nasdaq notif"),
    ("insider/stake", r"insider buy|13d|stake|activist|form 4"),
]
CRAWLER_LABEL = {
    "offering": "offering", "unregistered share sale": "offering", "earnings": "earnings",
    "clinical-trial": "fda/clinical", "merger-acquisition": "m&a", "charter change (reverse split?)": "reverse split",
    "insider buy": "insider/stake", "13D stake": "insider/stake", "legal": "legal", "listing notice": "listing/compliance",
    "dividend": "buyback/dividend", "8-K 1.01": "contract/deal", "8-K 2.02": "earnings", "8-K 3.01": "listing/compliance",
}
# Crawler labels that say "it moved" or "a filing exists" but not why.
WEAK = {"mover 10%", "mover 25%", "mover 50%", "mover 100%", "volatility pause", "other halt", "news halt",
        "sec-8k", "sec-6k", "other news", "news", "insider sell", "8-K 5.07", "8-K 9.01", "earnings-date",
        "investor-event", "recognition"}
RANK = [t for t, _ in TAGS] + ["filing/other news", "no news"]
_RX = [(t, re.compile(rx, re.I)) for t, rx in TAGS]


def tag_title(title: str, label: str | None = None) -> str:
    if label in CRAWLER_LABEL:
        return CRAWLER_LABEL[label]
    for t, rx in _RX:
        if rx.search(title or ""):
            return t
    return "filing/other news"


def news_index(start: dt.datetime, end: dt.datetime, crawler_days: list[dt.date],
               symbols: list[str] | None = None) -> pd.DataFrame:
    """One row per (symbol, headline) from the crawler (if stored) and Alpaca news, with a catalyst tag."""
    rows = []
    for d in crawler_days:
        for s in crawler_signals(d):
            t = pd.Timestamp(s.get("event_time") or s.get("first_seen_at"))
            seen = pd.Timestamp(s.get("first_seen_at") or s.get("event_time"))
            label = s.get("label") or ""
            if label.startswith("mover") or label in ("volatility pause", "other halt"):
                tag = "price-only"
            else:
                tag = tag_title(s.get("title", ""), label)
            rows.append({"sym": s.get("ticker"), "t": t, "seen": seen, "src": "crawler:" + (s.get("source") or ""),
                         "label": label, "title": s.get("title", ""), "tag": tag, "trust": s.get("trust"),
                         "shares": s.get("shares_outstanding"), "float_bucket": s.get("float_bucket"),
                         "mcap": s.get("market_cap")})
    for n in alpaca_news(start, end, symbols):
        for s in n["symbols"][:5]:          # long symbol lists are round-ups, not stock news
            rows.append({"sym": s, "t": pd.Timestamp(n["t"]), "seen": pd.Timestamp(n["t"]), "src": "alpaca",
                         "label": "", "title": n["headline"], "tag": tag_title(n["headline"]), "trust": None,
                         "shares": None, "float_bucket": None, "mcap": None})
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    for c in ("t", "seen"):
        df[c] = pd.to_datetime(df[c], utc=True, errors="coerce")
    return df[(df["t"] >= pd.Timestamp(start)) & (df["t"] <= pd.Timestamp(end))]


def best_tag(tags) -> str:
    tags = [t for t in tags if t and t != "price-only"]
    if not tags:
        return "no news"
    return min(tags, key=lambda t: RANK.index(t) if t in RANK else len(RANK))


def session_window(day: dt.date, prev_day: dt.date) -> tuple[dt.datetime, dt.datetime]:
    """From the previous session's close (16:00 NY) to this session's close: the news a day's move can react to."""
    a = dt.datetime.combine(prev_day, dt.time(16, 0), NY).astimezone(dt.timezone.utc)
    b = dt.datetime.combine(day, dt.time(16, 0), NY).astimezone(dt.timezone.utc)
    return a, b


def borrow(sym: str) -> dict:
    d = get(f"https://paper-api.alpaca.markets/v2/assets/{sym}")
    return {"shortable": d.get("shortable"), "easy_to_borrow": d.get("easy_to_borrow"),
            "borrow_status": d.get("borrow_status")}


def pct(x, nd=2):
    return "n/a" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{100 * x:+.{nd}f}%"


def to_md(df: pd.DataFrame, index: bool = True) -> str:
    """Markdown table without the optional tabulate package."""
    d = df.reset_index() if index else df
    cols = [str(c) for c in d.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in d.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(x, float) and not np.isfinite(x)) else str(x) for x in row) + " |")
    return "\n".join(out)
