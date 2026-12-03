"""One pass of the crawler reader: fetch what is new from the news crawler and store it in the log.

Runs just before each paper-trader pass (see .github/workflows/paper-trader.yml). It only collects:
the trader and the dashboard read the stored files, so a slow or broken crawler can never hold up
or change a trade.

Writes under <state>/crawler/:
  state.json                  next_after (the crawler's bookmark, so no signal is read twice)
  days/<date>/signals.jsonl   every signal, as the crawler sent it, by New York date first seen
  latest.json                 health, market backdrop, themes, watchlist, outcomes, shape problems

Usage:
  python -m tradebot.crawler.run --state paper-log            one pass
  python -m tradebot.crawler.run --smoke [--symbol AAPL]      call every endpoint, compare with BOT_API.md
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

from tradebot.config import load_rulebook
from tradebot.crawler.client import Crawler, CrawlerError, missing

NY = "America/New_York"
OUTCOMES_EVERY_H = 6


def _load(f: Path, default):
    try:
        return json.loads(f.read_text()) if f.exists() else default
    except (ValueError, OSError):
        return default


def one_pass(state: Path, cr: Crawler, now: pd.Timestamp | None = None, excluded=()) -> dict:
    """Fetch, store, and return the snapshot written to latest.json."""
    now = now or pd.Timestamp.now(tz="UTC")
    root = state / "crawler"
    root.mkdir(parents=True, exist_ok=True)
    st = _load(root / "state.json", {})
    prev = _load(root / "latest.json", {})
    snap = dict(fetched_at=now.isoformat(), configured=cr.configured, health=None, market=prev.get("market"),
                themes=prev.get("themes"), watchlist=prev.get("watchlist"), outcomes=prev.get("outcomes"),
                outcomes_at=prev.get("outcomes_at"), new_signals=0, errors=[], shape_problems=[])
    if not cr.configured:
        snap["health"] = {"ok": False, "reasons": ["CRAWLER_BOT_TOKEN is not set"], "collectors": []}
        (root / "latest.json").write_text(json.dumps(snap, indent=1))
        return snap

    snap["health"] = cr.health()
    probs = set()

    try:
        sigs, nxt, more = cr.signals(st.get("next_after"))
        for s in sigs:
            probs.update(missing("signal", s))
            try:
                day = pd.Timestamp(s["first_seen_at"]).tz_convert(NY).date().isoformat()
            except (KeyError, ValueError, TypeError):
                day = now.tz_convert(NY).date().isoformat()
            d = root / "days" / day
            d.mkdir(parents=True, exist_ok=True)
            with open(d / "signals.jsonl", "a") as fh:
                fh.write(json.dumps(s, separators=(",", ":")) + "\n")
        st.update(next_after=nxt, last_ok_at=now.isoformat())
        snap.update(new_signals=len(sigs), more=more)
        (root / "state.json").write_text(json.dumps(st, indent=1))      # the bookmark, straight after the signals
    except CrawlerError as e:
        snap["errors"].append(str(e))

    def grab(name, call, kind):
        try:
            body = call()
            probs.update(missing(kind, body))
            snap[name] = body
        except CrawlerError as e:
            snap["errors"].append(str(e))

    grab("market", cr.market, "market")
    grab("themes", cr.themes, "themes")
    grab("watchlist", cr.watchlist, "watchlist")
    wl = snap.get("watchlist")
    if isinstance(wl, dict) and isinstance(wl.get("items"), list):
        for it in wl["items"][:5]:
            probs.update(missing("watch_item", it))
        # stocks the bot must never trade never appear as candidates anywhere
        wl["items"] = [it for it in wl["items"] if isinstance(it, dict) and it.get("ticker") not in set(excluded)]
        wl["count"] = len(wl["items"])
    try:
        last = pd.Timestamp(snap["outcomes_at"])
        stale = pd.isna(last) or last < now - pd.Timedelta(hours=OUTCOMES_EVERY_H)     # never fetched = stale
    except (ValueError, TypeError):
        stale = True
    if stale:
        grab("outcomes", cr.outcomes, "outcomes")
        if not any("outcomes" in e for e in snap["errors"]):
            snap["outcomes_at"] = now.isoformat()
    snap["shape_problems"] = sorted(probs)
    (root / "latest.json").write_text(json.dumps(snap, indent=1))
    return snap


def smoke(cr: Crawler, symbol: str = "AAPL") -> int:
    """BOT_API.md step 3: call each endpoint once and list any promised field that is missing."""
    if not cr.configured:
        print("CRAWLER_BOT_TOKEN is not set: nothing to test.")
        return 1
    bad = 0
    h = cr.health()
    print(f"health: ok={h.get('ok')} reasons={h.get('reasons')}")
    for c in h.get("collectors") or []:
        print(f"  collector {c.get('name')}: {c.get('status')} (age {c.get('age_minutes')} min)")
    calls = [("signals", lambda: cr.get("/api/bot/signals", limit=5)), ("watchlist", cr.watchlist), ("market", cr.market),
             ("themes", cr.themes), ("outcomes", cr.outcomes), ("ticker", lambda: cr.ticker(symbol))]
    for kind, call in calls:
        try:
            body = call()
        except CrawlerError as e:
            print(f"{kind}: FAILED {e}")
            bad += 1
            continue
        miss = missing(kind, body)
        if kind == "signals":
            for s in body.get("signals") or []:
                miss += [m for m in missing("signal", s) if m not in miss]
        if kind == "watchlist":
            for it in (body.get("items") or [])[:5]:
                miss += [m for m in missing("watch_item", it) if m not in miss]
        size = {"signals": lambda b: len(b.get("signals") or []), "watchlist": lambda b: b.get("count"),
                "market": lambda b: b.get("regime"), "themes": lambda b: b.get("hot"),
                "outcomes": lambda b: len(b.get("by_label") or []), "ticker": lambda b: b.get("ticker")}[kind](body)
        print(f"{kind}: {'OK' if not miss else 'MISSING ' + ', '.join(miss)} ({size})")
        bad += bool(miss)
    print("Smoke test passed: the feed matches BOT_API.md." if not bad else
          f"Smoke test: {bad} endpoint(s) differ from BOT_API.md. Report this to the crawler project.")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="paper-log")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--symbol", default="AAPL")
    a = ap.parse_args()
    cr = Crawler()
    if a.smoke:
        return smoke(cr, a.symbol)
    snap = one_pass(Path(a.state), cr, excluded=load_rulebook()["universe"]["excluded_symbols"])
    h = snap["health"] or {}
    print(f"crawler: ok={h.get('ok')} new signals={snap['new_signals']} errors={snap['errors']} "
          f"shape problems={snap['shape_problems']} reasons={h.get('reasons')}")
    return 0        # collecting news must never fail the trading job


if __name__ == "__main__":
    sys.exit(main())
