"""One pass of the crawler reader: fetch what is new from the news crawler and store it in the log.

Runs just before each paper-trader pass (see .github/workflows/paper-trader.yml). It only collects:
the trader and the dashboard read the stored files, so a slow or broken crawler can never hold up
or change a trade.

Writes under <state>/crawler/:
  state.json                  next_after (the crawler's bookmark, so no signal is read twice)
  days/<date>/signals.jsonl   every signal, as the crawler sent it, by New York date first seen
  latest.json                 health, market backdrop, themes, watchlist, outcomes, earnings dates,
                              shape problems

Usage:
  python -m tradebot.crawler.run --state paper-log            one pass
  python -m tradebot.crawler.run --smoke [--symbol AAPL]      call every endpoint, compare with BOT_API.md
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd

from tradebot.config import load_rulebook
from tradebot.crawler import news
from tradebot.crawler.client import Crawler, CrawlerError, missing

NY = "America/New_York"
OUTCOMES_EVERY_H = 6
EARNINGS_EVERY_H = 3
ACTIONS_EVERY_H = 8         # about three calls a day; CRAWLER_CORPORATE_ACTIONS=0 switches it off (see one_pass)
BORROW_CHANGES_EVERY_H = 1
BACKFILL_DAYS = 30          # one-off: history from before the bot's first read (the crawler allows 30 days)
BACKFILL_PAGES = 15         # per pass, so a long history spreads over a few passes


def _load(f: Path, default):
    try:
        return json.loads(f.read_text()) if f.exists() else default
    except (ValueError, OSError):
        return default


def _store(root: Path, sigs: list[dict], now: pd.Timestamp) -> None:
    for s in sigs:
        try:
            day = pd.Timestamp(s["first_seen_at"]).tz_convert(NY).date().isoformat()
        except (KeyError, ValueError, TypeError):
            day = now.tz_convert(NY).date().isoformat()
        d = root / "days" / day
        d.mkdir(parents=True, exist_ok=True)
        with open(d / "signals.jsonl", "a") as fh:
            fh.write(json.dumps(s, separators=(",", ":")) + "\n")


def _first_stored_id(root: Path) -> int | None:
    ids = []
    for f in (root / "days").glob("*/signals.jsonl") if (root / "days").exists() else []:
        for line in f.read_text().splitlines():
            try:
                ids.append(int(json.loads(line)["id"]))
            except (ValueError, KeyError, TypeError):
                continue
    return min(ids) if ids else None


def backfill(root: Path, cr: Crawler, st: dict, now: pd.Timestamp) -> int:
    """Fill in up to 30 days of signals from before the first read. Resumes over passes; runs to done once."""
    if st.get("backfill") == "done":
        return 0
    stop = st.get("backfill_stop") or _first_stored_id(root)
    if stop is None:                       # nothing stored yet: the normal read will start the history
        return 0
    st["backfill_stop"] = stop
    since = (now - pd.Timedelta(days=BACKFILL_DAYS)).isoformat()
    sigs, nxt, more = cr.signals(st.get("backfill_after"), max_pages=BACKFILL_PAGES, since=since, stop_at=stop)
    _store(root, sigs, now)
    st["backfill_after"] = nxt
    if not more:
        st["backfill"] = "done"
    return len(sigs)


def _keep_changes(root: Path, body) -> None:
    """Append borrow changes not stored yet to crawler/borrow_changes.jsonl (the 24-hour answer overlaps run to run)."""
    items = [x for x in (body or {}).get("items") or [] if isinstance(x, dict)] if isinstance(body, dict) else []
    f = root / "borrow_changes.jsonl"
    seen = set()
    if f.exists():
        for line in f.read_text().splitlines()[-5000:]:
            try:
                d = json.loads(line)
                seen.add((d.get("at"), d.get("symbol"), d.get("kind")))
            except ValueError:
                pass
    new = [x for x in items if (x.get("at"), x.get("symbol"), x.get("kind")) not in seen]
    if new:
        with f.open("a") as fh:
            fh.writelines(json.dumps(x, separators=(",", ":")) + "\n" for x in new)


def one_pass(state: Path, cr: Crawler, now: pd.Timestamp | None = None, excluded=(), universe=()) -> dict:
    """Fetch, store, and return the snapshot written to latest.json."""
    now = now or pd.Timestamp.now(tz="UTC")
    root = state / "crawler"
    root.mkdir(parents=True, exist_ok=True)
    st = _load(root / "state.json", {})
    prev = _load(root / "latest.json", {})
    snap = dict(fetched_at=now.isoformat(), configured=cr.configured, health=None, market=prev.get("market"),
                themes=prev.get("themes"), watchlist=prev.get("watchlist"), outcomes=prev.get("outcomes"),
                outcomes_at=prev.get("outcomes_at"), earnings=prev.get("earnings"), earnings_at=prev.get("earnings_at"),
                corporate_actions=prev.get("corporate_actions"), corporate_actions_at=prev.get("corporate_actions_at"),
                borrow_changes=prev.get("borrow_changes"), borrow_changes_at=prev.get("borrow_changes_at"),
                new_signals=0, backfilled=0, errors=[], shape_problems=[])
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
        _store(root, sigs, now)
        st.update(next_after=nxt, last_ok_at=now.isoformat())
        snap.update(new_signals=len(sigs), more=more)
        (root / "state.json").write_text(json.dumps(st, indent=1))      # the bookmark, straight after the signals
    except CrawlerError as e:
        snap["errors"].append(str(e))
    try:
        snap["backfilled"] = backfill(root, cr, st, now)
    except CrawlerError as e:
        snap["errors"].append(f"backfill: {e}")
    snap["backfill"] = st.get("backfill") or "in progress"
    (root / "state.json").write_text(json.dumps(st, indent=1))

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
    def due(key: str, hours: float) -> bool:
        try:
            last = pd.Timestamp(snap[key])
            return bool(pd.isna(last) or last < now - pd.Timedelta(hours=hours))     # never fetched = due
        except (ValueError, TypeError):
            return True

    if due("outcomes_at", OUTCOMES_EVERY_H):
        grab("outcomes", cr.outcomes, "outcomes")
        if not any("outcomes" in e for e in snap["errors"]):
            snap["outcomes_at"] = now.isoformat()
    syms = sorted(set(universe) - set(excluded))
    if syms and due("earnings_at", EARNINGS_EVERY_H):
        grab("earnings", lambda: cr.earnings(syms), "earnings")
        if not any("earnings" in e for e in snap["errors"]):
            snap["earnings_at"] = now.isoformat()
    # added by the crawler on 6 Dec 2026; stored for the reviewer and research, used by no rule.
    # Paused on 7 Dec 2026 (one call read up to ~770,000 rows of the crawler's database allowance) and back on from
    # 8 Dec: the crawler fixed that query (its PR 58) and asked for a few calls a day, since splits and listing
    # notices change slowly. CRAWLER_CORPORATE_ACTIONS=0 switches it off again. Never while the crawler says it
    # has paused itself: the answer would be stale and the call would only add load.
    paused = bool((snap["health"] or {}).get("paused"))
    if os.environ.get("CRAWLER_CORPORATE_ACTIONS", "1") != "0" and not paused and due("corporate_actions_at", ACTIONS_EVERY_H):
        grab("corporate_actions", cr.corporate_actions, "corporate_actions")
        if not any("corporate-actions" in e for e in snap["errors"]):
            snap["corporate_actions_at"] = now.isoformat()
    if due("borrow_changes_at", BORROW_CHANGES_EVERY_H):
        grab("borrow_changes", cr.borrow_changes, "borrow_changes")
        if not any("borrow/changes" in e for e in snap["errors"]):
            snap["borrow_changes_at"] = now.isoformat()
            _keep_changes(root, snap["borrow_changes"])
    snap["shape_problems"] = sorted(probs)
    snap["incomplete_windows"] = news.gaps()                   # when the crawler was not collecting (config/news_gaps.json)
    try:
        snap["seen_delay"] = news.delay_summary(root, now)     # how fast wire releases reach the crawler, by day
    except Exception as e:  # noqa: BLE001 - a summary must never stop the reader
        snap["errors"].append(f"seen_delay: {type(e).__name__}: {e}")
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
             ("themes", cr.themes), ("outcomes", cr.outcomes), ("earnings", lambda: cr.earnings([symbol])),
             ("ticker", lambda: cr.ticker(symbol)),
             ("borrow", lambda: cr.borrow([symbol, "BRK.B"])), ("borrow_changes", cr.borrow_changes),
             ("corporate_actions", cr.corporate_actions)]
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
        if kind == "borrow":
            for it in body.get("items") or []:
                miss += [m for m in missing("borrow_item", it) if m not in miss]
        if kind == "watchlist":
            for it in (body.get("items") or [])[:5]:
                miss += [m for m in missing("watch_item", it) if m not in miss]
        size = {"signals": lambda b: len(b.get("signals") or []), "watchlist": lambda b: b.get("count"),
                "market": lambda b: b.get("regime"), "themes": lambda b: b.get("hot"),
                "outcomes": lambda b: len(b.get("by_label") or []), "ticker": lambda b: b.get("ticker"),
                "borrow": lambda b: f"{b.get('age_minutes')} min old, " + ", ".join(
                    f"{x.get('symbol')} listed={x.get('listed')} fee={x.get('fee_pct_year')}" for x in b.get("items") or []),
                "borrow_changes": lambda b: f"{len(b.get('items') or [])} changes",
                "corporate_actions": lambda b: f"{len(b.get('items') or [])} actions",
                "earnings": lambda b: f"complete={b.get('complete')}, {len(b.get('items') or [])} dates"}[kind](body)
        print(f"{kind}: {'OK' if not miss else 'MISSING ' + ', '.join(miss)} ({size})")
        bad += bool(miss)
    try:                                                       # crawler handover 8 Dec 2026: how fresh are wire releases?
        since = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=1)).isoformat()
        sg = cr.get("/api/bot/signals", since=since, limit=200).get("signals") or []
        d = sorted(float(x["seen_delay_minutes"]) for x in sg if str(x.get("source") or "").startswith(news.LIVE_PREFIX)
                   and isinstance(x.get("seen_delay_minutes"), (int, float)) and 0 <= x["seen_delay_minutes"] <= 1440)
        print(f"seen delay, wire releases in the last hour: {len(d)} releases" + (f", median {d[len(d) // 2]:.0f} min, "
              f"longest {d[-1]:.0f} min" if d else "") + f" ({len(sg)} signals of all kinds)")
        print(f"health: paused={h.get('paused')} last_tick_at={h.get('last_tick_at')} earnings_dates_ok={h.get('earnings_dates_ok')}")
    except CrawlerError as e:
        print(f"seen delay: not measured ({e})")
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
    try:
        from tradebot.paper.scores import universe
        uni = universe()
    except Exception:  # noqa: BLE001 - no stock list just means no earnings dates this pass
        uni = []
    snap = one_pass(Path(a.state), cr, excluded=load_rulebook()["universe"]["excluded_symbols"], universe=uni)
    h = snap["health"] or {}
    print(f"crawler: ok={h.get('ok')} new signals={snap['new_signals']} backfilled={snap['backfilled']} errors={snap['errors']} "
          f"shape problems={snap['shape_problems']} reasons={h.get('reasons')}")
    return 0        # collecting news must never fail the trading job


if __name__ == "__main__":
    sys.exit(main())
