"""News-type tracker: how stocks move after each kind of news, and which kinds of stock move most.

James, 5 Dec 2026: "a tracker of how stocks move with each news type ... different news would affect one
ticker more than it would affect another." Descriptive and records only: nothing here feeds a rule.
A cell that looks strong goes to the research loop as a pre-stated idea, to be tested through its gates.

One row per stock, reaction day and catalyst tag (tags from tradebot.newslab.tags, shared with the live
daily review):
- Sources: the crawler's signals (paper-log crawler/, from 2 Dec 2026) and Alpaca news headlines (from
  29 Apr 2026), single-stock items and items naming up to 5 stocks (longer lists are round-ups).
- Reaction day: news before 16:00 New York reacts that session; later news reacts the next session.
  (Half-day closes are treated as 16:00.)
- Moves, from adjusted daily bars:
    gap   = reaction-day open vs the previous close (news that came out before the open only)
    day   = reaction-day close vs the previous close (the whole first reaction)
    d1    = the next session's close vs the reaction-day close (follow-through)
    d5    = the close 5 sessions later vs the reaction-day close
  each also as excess over SPY for the same window (x_gap, x_day, x_d1, x_d5).
- Traits known before the reaction day (previous close): size (crawler market cap, else SEC shares x
  price), traded value, price, 20-day run-up, SPY trend, before or during market hours, and the stock's
  own past reactions to the same tag.
- Thin cells are shrunk toward their tag's average (empirical Bayes), so a cell of 5 events can't look
  like a pattern. A cell is only called out once it has 30 events.

The news history starts 29 Apr 2026, inside the research loop's locked holdout (from 1 Dec 2025), so none
of this can count as a test. Output on paper-log:
    news_tracker/events/<reaction day>.csv.gz   finished rows (all four moves known)
    news_tracker/pending.csv.gz                 rows still waiting for later closes
    news_tracker/state.json                     how far the news has been read
    analysis/news_tracker.json and .md          the summary
"""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.newslab import tags as T

NY = "America/New_York"
MEASURES = ["gap", "day", "d1", "d5"]
KEY = ["symbol", "reaction_date", "tag"]
EVENT_COLS = KEY + ["direction", "first_time", "in_hours", "n_headlines", "sources", "label", "title", "crawler_mcap",
                    "price", "dollar_vol_m", "mcap", "run_up_20d", "spy_trend"] + MEASURES + [f"x_{m}" for m in MEASURES]
FINAL_COLS = [c for c in EVENT_COLS if c not in ("title", "label")]
BANDS = {
    "size": ("mcap", [3e8, 1e9, 1e10], ["under $300m", "$300m-1bn", "$1-10bn", "$10bn+"]),
    "traded_value": ("dollar_vol_m", [3, 20], ["under $3m/day", "$3-20m/day", "$20m+/day"]),
    "price": ("price", [5, 20], ["under $5", "$5-20", "$20+"]),
    "run_up_20d": ("run_up_20d", [-0.15, 0.15], ["down 15%+", "flat", "up 15%+"]),
}
MIN_CELL = 30                  # events before a cell is called out
CLIP = 0.5                     # excess moves are capped at +/-50% in averages (a few 10x squeezes would swamp them)
MIN_SHOWN = 10                 # events before a cell is shown at all
ROUNDUP_SYMBOLS = 5


# ---------- news in ----------
def alpaca_news(start: pd.Timestamp, end: pd.Timestamp, pause: float = 0.31) -> list[dict]:
    """Alpaca news headlines between two UTC times (about 1,500 a day, 50 per request)."""
    import requests
    h = {"APCA-API-KEY-ID": os.environ["APCA_API_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["APCA_API_SECRET_KEY"]}
    out, tok, s = [], None, requests.Session()
    while True:
        p = {"start": start.isoformat(), "end": end.isoformat(), "limit": 50, "sort": "asc", "include_content": "false"}
        if tok:
            p["page_token"] = tok
        r = None
        for i in range(6):
            try:
                r = s.get("https://data.alpaca.markets/v1beta1/news", headers=h, params=p, timeout=30)
                if r.status_code == 200:
                    break
            except requests.RequestException:
                pass
            time.sleep(2 ** i)
        if r is None or r.status_code != 200:
            raise RuntimeError(f"Alpaca news request failed ({None if r is None else r.status_code})")
        d = r.json()
        out += [{"created_at": n["created_at"], "symbols": n.get("symbols") or [], "headline": n.get("headline") or ""}
                for n in d.get("news", [])]
        tok = d.get("next_page_token")
        if not tok:
            return out
        time.sleep(pause)


def headlines_from_alpaca(items: list[dict]) -> pd.DataFrame:
    rows = []
    for n in items:
        syms = [s for s in n["symbols"] if s and s.isalpha() and len(s) <= 5]
        if not syms or len(n["symbols"]) > ROUNDUP_SYMBOLS:
            continue
        for s in syms:
            rows.append({"symbol": s.upper(), "time": n["created_at"], "source": "alpaca", "label": "", "title": n["headline"],
                         "crawler_mcap": np.nan})
    return pd.DataFrame(rows)


def headlines_from_files(files: list[Path]) -> pd.DataFrame:
    """Saved Alpaca news (research/news_history/alpaca_news.py format), for the one-off seed."""
    items = []
    for f in files:
        d = pd.read_csv(f, usecols=["created_at", "symbols", "headline"])
        for t, s, h in d.itertuples(index=False):
            items.append({"created_at": t, "symbols": str(s).split(",") if isinstance(s, str) else [], "headline": str(h)})
    return headlines_from_alpaca(items)


def headlines_from_crawler(state: Path, after: str | None) -> pd.DataFrame:
    from tradebot.newslab import dataset as D
    sig = D.read_signals(state)
    if sig.empty:
        return pd.DataFrame()
    if after:
        sig = sig[sig["seen_at"] > pd.Timestamp(after)]
    return pd.DataFrame({"symbol": sig["symbol"], "time": sig["seen_at"].astype(str), "source": "crawler",
                         "label": sig["label"].fillna(""), "title": sig["title"].fillna(""),
                         "crawler_mcap": pd.to_numeric(sig["market_cap"], errors="coerce")})


# ---------- headlines -> events ----------
def to_events(h: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
    """Tag each headline, place it on its reaction day, and keep one row per stock, day and tag."""
    if h.empty:
        return pd.DataFrame(columns=EVENT_COLS)
    h = h.copy()
    h["tag"] = [T.tag_title(t, l) for t, l in zip(h["title"], h["label"])]
    h = h[h["tag"] != T.PRICE_ONLY]
    t = pd.to_datetime(h["time"], utc=True, format="ISO8601").dt.tz_convert(NY)
    closes = pd.DatetimeIndex([pd.Timestamp(d.date()).tz_localize(NY) + pd.Timedelta(hours=16) for d in dates])
    k = closes.searchsorted(t, side="right")                  # first session whose close is after the news
    ok = k < len(dates)
    h, t, k = h[ok], t[ok], k[ok]
    h["reaction_date"] = [str(dates[i].date()) for i in k]
    opens = closes[k] - pd.Timedelta(hours=6, minutes=30)
    h["in_hours"] = (t >= opens).to_numpy()
    h["first_time"] = t.dt.strftime("%Y-%m-%d %H:%M").to_numpy()
    h["direction"] = [T.direction(x) for x in h["title"]]
    h = h.sort_values("first_time")
    g = h.groupby(KEY, sort=False)
    ev = g.agg(first_time=("first_time", "first"), in_hours=("in_hours", "first"), n_headlines=("title", "size"),
               sources=("source", lambda s: "|".join(sorted(set(s)))), label=("label", "first"),
               title=("title", lambda s: str(s.iloc[0])[:120]), direction=("direction", "first"),
               crawler_mcap=("crawler_mcap", "max")).reset_index()
    return ev.reindex(columns=EVENT_COLS)


def shares_lookup(path: Path | None):
    """SEC shares outstanding (research-data sec/shares.csv.gz): f(symbol, date) -> latest filed figure, or NaN."""
    if not path or not Path(path).exists():
        return lambda sym, day: np.nan
    s = pd.read_csv(path, usecols=["ticker", "filed", "shares"]).dropna()
    s = s.sort_values("filed")
    by = {k: (g["filed"].to_numpy(str), g["shares"].to_numpy(float)) for k, g in s.groupby("ticker")}

    def f(sym, day):
        if sym not in by:
            return np.nan
        filed, sh = by[sym]
        i = np.searchsorted(filed, day, side="right") - 1
        return sh[i] if i >= 0 else np.nan
    return f


def measure(ev: pd.DataFrame, p: dict, shares=None) -> pd.DataFrame:
    """Fill traits (from the close before the reaction day) and every move the panel already covers."""
    if ev.empty:
        return ev
    shares = shares or (lambda sym, day: np.nan)
    c = p["close"]
    dates = c.index
    col = {s: j for j, s in enumerate(c.columns)}
    O, C, RC = p["open"].to_numpy("float64"), c.to_numpy("float64"), p["rclose"].to_numpy("float64")
    DV = (c * p["volume"]).rolling(20, min_periods=10).median().to_numpy("float64")
    T_ = len(dates)
    pos = {str(d.date()): i for i, d in enumerate(dates)}
    ev = ev.copy().reset_index(drop=True)
    n = ev["symbol"].map(col).to_numpy(dtype="float64")
    k = ev["reaction_date"].map(pos).to_numpy(dtype="float64")
    ok = np.isfinite(n) & np.isfinite(k) & (k >= 1)
    n = np.where(ok, n, 0).astype(int)
    k = np.where(ok, k, 1).astype(int)

    def at(A, kk):
        inb = ok & (kk >= 0) & (kk < T_)
        out = np.full(len(ev), np.nan)
        out[inb] = A[kk[inb], n[inb]]
        return out

    pc, prc = at(C, k - 1), at(RC, k - 1)
    ev["price"] = np.round(prc, 4)
    ev["dollar_vol_m"] = np.round(at(DV, k - 1) / 1e6, 3)
    sh = np.array([shares(s, d) if o and pd.isna(m) else np.nan
                   for s, d, o, m in zip(ev["symbol"], ev["reaction_date"], ok, ev["crawler_mcap"])], dtype=float)
    ev["mcap"] = np.where(ev["crawler_mcap"].notna(), pd.to_numeric(ev["crawler_mcap"], errors="coerce"), sh * prc)
    with np.errstate(divide="ignore", invalid="ignore"):
        ev["run_up_20d"] = np.where(k >= 21, pc / at(C, k - 21) - 1, np.nan)
        legs = {"gap": (k - 1, k, O), "day": (k - 1, k, C), "d1": (k, k + 1, C), "d5": (k, k + 5, C)}
        moves = {m: at(E, b) / at(C, a) - 1 for m, (a, b, E) in legs.items()}
    moves["gap"] = np.where(ev["in_hours"].astype(bool), np.nan, moves["gap"])
    for m, x in moves.items():
        ev[m] = x
    spy = col.get("SPY")
    if spy is not None:
        ma = c["SPY"].rolling(20, min_periods=10).mean().to_numpy()
        S = C[:, spy]
        kk = np.clip(k, 1, T_ - 1)
        trend = np.where(S[kk - 1] >= ma[kk - 1], "up", "down")
        ev["spy_trend"] = np.where(ok & np.isfinite(ma[kk - 1]), trend, None)
        for m, (a, b, E) in legs.items():
            sa = np.where((a >= 0) & (a < T_), S[np.clip(a, 0, T_ - 1)], np.nan)
            ES = E[:, spy]
            sb = np.where((b >= 0) & (b < T_), ES[np.clip(b, 0, T_ - 1)], np.nan)
            ev[f"x_{m}"] = moves[m] - (sb / sa - 1)
    return ev


def finished(ev: pd.DataFrame, last_date: str) -> pd.Series:
    """A row is final once its 5-day move is in, or the stock had no bars 12+ days after the reaction day."""
    stale = pd.to_datetime(ev["reaction_date"]) < pd.Timestamp(last_date) - pd.Timedelta(days=12)
    return ev["d5"].notna() | stale


# ---------- summary ----------
def band(df: pd.DataFrame, trait: str) -> pd.Series:
    if trait in BANDS:
        colname, cuts, names = BANDS[trait]
        x = pd.to_numeric(df[colname], errors="coerce")
        out = pd.Series(pd.cut(x, [-np.inf] + cuts + [np.inf], labels=names, right=False), index=df.index).astype(object)
        return out.where(x.notna(), None)
    if trait == "timing":
        return df["in_hours"].map({True: "during hours", False: "before the open"})
    if trait == "spy_trend":
        return df["spy_trend"].map({"up": "SPY above 20-day avg", "down": "SPY below 20-day avg"})
    if trait == "own_history":
        return df["own_history"]
    raise KeyError(trait)


def own_history(df: pd.DataFrame) -> pd.Series:
    """How this stock reacted to the same tag before (whole first-day excess move), known at the time."""
    d = df.sort_values("reaction_date")
    prior_abs = (d.assign(a=d["x_day"].abs()).groupby(["symbol", "tag"])["a"]
                 .transform(lambda s: s.shift(1).expanding().mean()))
    out = pd.Series("first time", index=d.index, dtype=object)
    out[prior_abs >= 0.05] = "big movers before (5%+)"
    out[(prior_abs < 0.05)] = "small movers before"
    return out.reindex(df.index)


def shrink(n: np.ndarray, mean: np.ndarray, var: np.ndarray, grand: float) -> tuple[np.ndarray, float]:
    """Empirical-Bayes shrinkage of cell means toward the tag mean; returns (shrunk means, prior weight k)."""
    ok = n >= 2
    if ok.sum() < 2:
        return np.full_like(mean, grand), np.inf
    within = np.nanmean(var[ok])
    between = max(np.nanvar(mean[ok]) - np.nanmean(var[ok] / n[ok]), 1e-6)
    k = float(np.clip(within / between, 5, 500))
    return (n * mean + k * grand) / (n + k), k


def summarise(df: pd.DataFrame, as_of: str) -> dict:
    df = df.copy()
    df["tagd"] = np.where(df["tag"].isin(["analyst", "guidance"]) & (df["direction"] != ""),
                          df["tag"] + " " + df["direction"], df["tag"])
    df["own_history"] = own_history(df)
    types, cells = [], []
    for tg, g in df.groupby("tagd"):
        row = {"tag": tg, "events": int(len(g)), "stocks": int(g["symbol"].nunique()),
               "since": str(g["reaction_date"].min())}
        for m in MEASURES:
            x = pd.to_numeric(g[f"x_{m}"], errors="coerce").dropna().clip(-CLIP, CLIP)
            row[f"n_{m}"] = int(len(x))
            row[f"x_{m}_mean"] = None if x.empty else round(100 * float(x.mean()), 3)
            row[f"x_{m}_median"] = None if x.empty else round(100 * float(x.median()), 3)
            row[f"{m}_up_share"] = None if x.empty else round(float((x > 0).mean()), 3)
        types.append(row)
        for trait in list(BANDS) + ["timing", "spy_trend", "own_history"]:
            b = band(g, trait)
            for m in ("day", "d5"):
                x = pd.to_numeric(g[f"x_{m}"], errors="coerce").clip(-CLIP, CLIP)
                gg = pd.DataFrame({"b": b, "x": x}).dropna()
                if gg.empty:
                    continue
                st = gg.groupby("b")["x"].agg(["size", "mean", "var", "median"]).reset_index()
                st["var"] = st["var"].fillna(st["var"].mean() if st["var"].notna().any() else 0.0)
                grand = float(gg["x"].mean())
                sh, k = shrink(st["size"].to_numpy(float), st["mean"].to_numpy(float), st["var"].to_numpy(float), grand)
                for (bb, n, mu, _, md), s_ in zip(st.itertuples(index=False), sh):
                    if n < MIN_SHOWN:
                        continue
                    cells.append({"tag": tg, "trait": trait, "band": bb, "measure": f"x_{m}", "events": int(n),
                                  "mean": round(100 * mu, 3), "median": round(100 * md, 3), "shrunk": round(100 * s_, 3),
                                  "tag_mean": round(100 * grand, 3), "prior_weight": None if not np.isfinite(k) else round(k, 1),
                                  "lift": round(100 * (s_ - grand), 3), "enough": bool(n >= MIN_CELL)})
    types.sort(key=lambda r: -r["events"])
    standouts = sorted([c for c in cells if c["enough"]], key=lambda c: -abs(c["lift"]))[:15]
    return {"as_of": as_of, "events": int(len(df)), "since": None if df.empty else str(df["reaction_date"].min()),
            "sources": df["sources"].str.split("|").explode().value_counts().to_dict() if len(df) else {},
            "types": types, "cells": cells, "standouts": standouts,
            "note": ("Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. "
                     "Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average "
                     f"(empirical Bayes); moves are capped at +/-50% in averages; cells under {MIN_CELL} events are never called out. A standout goes to the "
                     "research loop as a pre-stated idea, not into a rule.")}


def report_md(s: dict) -> str:
    f = lambda x: "-" if x is None else f"{x:+.2f}%"
    L = [f"# News-type tracker ({s['as_of']})", "", s["note"], "",
         f"{s['events']:,} stock-days with news since {s['since']}.", "",
         "## By news type (excess over SPY)", "",
         "| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |", "|---|---|---|---|---|---|---|---|"]
    for r in s["types"]:
        L.append(f"| {r['tag']} | {r['events']:,} | {r['stocks']:,} | {f(r['x_gap_mean'])} | {f(r['x_day_mean'])} | "
                 f"{f(r['x_d1_mean'])} | {f(r['x_d5_mean'])} | {'-' if r['d5_up_share'] is None else format(r['d5_up_share'], '.0%')} |")
    L += ["", f"## Which stocks move most (cells with {MIN_CELL}+ events, furthest from their tag's average after shrinkage)", "",
          "| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |", "|---|---|---|---|---|---|---|---|"]
    for c in s["standouts"]:
        L.append(f"| {c['tag']} | {c['trait']} | {c['band']} | {c['measure']} | {c['events']} | {f(c['mean'])} | "
                 f"{f(c['shrunk'])} | {f(c['tag_mean'])} |")
    return "\n".join(L) + "\n"


# ---------- storage ----------
def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"symbol": str, "reaction_date": str}) if path.exists() else pd.DataFrame(columns=EVENT_COLS)


def load_all(state: Path) -> pd.DataFrame:
    base = Path(state) / "news_tracker"
    parts = [_read(f) for f in sorted((base / "events").glob("*.csv.gz"))] + [_read(base / "pending.csv.gz")]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=EVENT_COLS)


def save(state: Path, ev: pd.DataFrame, last_date: str) -> None:
    base = Path(state) / "news_tracker"
    (base / "events").mkdir(parents=True, exist_ok=True)
    ev = ev[~(ev["price"].isna() & finished(ev, last_date))]        # never priced (not a listed US stock): drop
    done = finished(ev, last_date)
    for d, g in ev[done].groupby("reaction_date"):
        f = base / "events" / f"{d}.csv.gz"
        old = _read(f)
        g = _compact(g)
        g = pd.concat([old, g], ignore_index=True).drop_duplicates(KEY, keep="last") if len(old) else g
        g.reindex(columns=FINAL_COLS).sort_values(["tag", "symbol"]).to_csv(f, index=False)
    ev[~done].reindex(columns=EVENT_COLS).to_csv(base / "pending.csv.gz", index=False)


def _compact(g: pd.DataFrame) -> pd.DataFrame:
    """Finished rows are kept small (about 35 KB a day): no headline text, rounded numbers."""
    g = g.copy()
    for c in MEASURES + [f"x_{m}" for m in MEASURES] + ["run_up_20d"]:
        g[c] = pd.to_numeric(g[c], errors="coerce").round(4)
    for c in ("price", "dollar_vol_m"):
        g[c] = pd.to_numeric(g[c], errors="coerce").round(3)
    for c in ("mcap", "crawler_mcap"):
        g[c] = pd.to_numeric(g[c], errors="coerce").round(-5)
    return g


def merge_new(pending: pd.DataFrame, new: pd.DataFrame) -> pd.DataFrame:
    """Add new events to pending ones; a stock-day-tag seen again gets its headline count and sources added."""
    if new.empty:
        return pending
    if pending.empty:
        return new
    both = pd.concat([pending, new], ignore_index=True)
    agg = both.groupby(KEY, sort=False).agg(
        first_time=("first_time", "min"), in_hours=("in_hours", "first"), n_headlines=("n_headlines", "sum"),
        sources=("sources", lambda s: "|".join(sorted(set("|".join(s.dropna()).split("|"))))),
        label=("label", "first"), title=("title", "first"), direction=("direction", "first"),
        crawler_mcap=("crawler_mcap", "max")).reset_index()
    return agg.reindex(columns=EVENT_COLS)


# ---------- the nightly step ----------
def run(state: Path, now: pd.Timestamp | None = None, build=None, news=alpaca_news, shares_path: Path | None = None) -> dict:
    """Read new news (crawler + Alpaca since the last run), measure what the panel covers, write the summary."""
    now = now or pd.Timestamp.now(tz="UTC")
    state = Path(state)
    base = state / "news_tracker"
    base.mkdir(parents=True, exist_ok=True)
    st = {}
    try:
        st = json.loads((base / "state.json").read_text())
    except (OSError, ValueError):
        pass
    if build is None:
        from tradebot.pipeline import shadow
        build = shadow.panel
    p, _ = build(now, set())
    dates = p["close"].index
    last = str(dates[-1].date())
    pending = _read(base / "pending.csv.gz")
    since = pd.Timestamp(st["alpaca_until"]) if st.get("alpaca_until") else now - pd.Timedelta(days=3)
    since = max(since, now - pd.Timedelta(days=7))
    until = now - pd.Timedelta(minutes=1)
    heads = [headlines_from_alpaca(news(since, until)), headlines_from_crawler(state, st.get("crawler_until"))]
    heads = pd.concat([h for h in heads if len(h)], ignore_index=True) if any(len(h) for h in heads) else pd.DataFrame()
    new = to_events(heads, dates)
    ev = merge_new(pending, new)
    ev = measure(ev, p, shares_lookup(shares_path))
    save(state, ev, last)
    crawler_times = heads.loc[heads["source"] == "crawler", "time"] if len(heads) else pd.Series(dtype=str)
    st = {"alpaca_until": until.isoformat(), "crawler_until": max([st.get("crawler_until") or ""] + list(crawler_times)) or None,
          "last_session": last, "updated": now.isoformat()}
    (base / "state.json").write_text(json.dumps(st, indent=1))
    s = summarise(load_all(state), last)
    (state / "analysis").mkdir(exist_ok=True)
    (state / "analysis" / "news_tracker.json").write_text(json.dumps(s, indent=1, default=str))
    (state / "analysis" / "news_tracker.md").write_text(report_md(s))
    return s


def seed(state: Path, start: str, now: pd.Timestamp | None = None, news=alpaca_news, build=None,
         shares_path: Path | None = None, log=print) -> dict:
    """One-off: rebuild the history from Alpaca news since `start` (29 Apr 2026 is where it begins).

    About 30 news requests per day of history plus a long price panel: roughly 40 minutes in GitHub Actions.
    Run it once by hand (workflow "News tracker seed"); the nightly step keeps it up to date afterwards."""
    now = now or pd.Timestamp.now(tz="UTC")
    state = Path(state)
    if build is None:
        from tradebot.pipeline import shadow
        shadow._research_path()
        import data as ad
        days = (now - pd.Timestamp(start, tz="UTC")).days + 45
        build = lambda n, extra: shadow._download(n, extra, ad, days=days)
    p, _ = build(now, set())
    dates = p["close"].index
    items = []
    for d in pd.date_range(pd.Timestamp(start, tz="UTC"), now.normalize(), freq="D"):
        items += news(d, min(d + pd.Timedelta(days=1), now - pd.Timedelta(minutes=1)), pause=0.1)   # ~190 requests/min
        if d.day == 1:
            log(f"  news read to {d.date()}: {len(items):,} items")
    heads = [headlines_from_alpaca(items), headlines_from_crawler(state, None)]
    heads = pd.concat([h for h in heads if len(h)], ignore_index=True)
    ev = measure(to_events(heads, dates), p, shares_lookup(shares_path))
    save(state, ev, str(dates[-1].date()))
    base = state / "news_tracker"
    crawler = heads.loc[heads["source"] == "crawler", "time"]
    (base / "state.json").write_text(json.dumps({"alpaca_until": (now - pd.Timedelta(minutes=1)).isoformat(),
                                                 "crawler_until": crawler.max() if len(crawler) else None,
                                                 "last_session": str(dates[-1].date()), "updated": now.isoformat(),
                                                 "seeded_from": start}, indent=1))
    s = summarise(load_all(state), str(dates[-1].date()))
    (state / "analysis").mkdir(exist_ok=True)
    (state / "analysis" / "news_tracker.json").write_text(json.dumps(s, indent=1, default=str))
    (state / "analysis" / "news_tracker.md").write_text(report_md(s))
    return s


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default="paper-log")
    ap.add_argument("--sec-shares", default=None, help="research-data sec/shares.csv.gz, for market caps")
    ap.add_argument("--seed-from", default=None, help="one-off: rebuild the history from this date (YYYY-MM-DD)")
    a = ap.parse_args()
    sp = Path(a.sec_shares) if a.sec_shares else None
    s = seed(Path(a.state), a.seed_from, shares_path=sp) if a.seed_from else run(Path(a.state), shares_path=sp)
    print(f"news tracker: {s['events']} stock-days with news since {s['since']}; {len(s['standouts'])} standout cells")


if __name__ == "__main__":
    main()
