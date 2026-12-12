"""Command line for the order-flow recorder (records only, never orders).

  python -m tradebot.orderflow.run record            run forever: record each US session 04:00-20:00 New York
  python -m tradebot.orderflow.run record --now      record now until the session end (testing; ignores the clock)
  python -m tradebot.orderflow.run watchlist         print today's watchlist from the crawler + switcher (no IBKR)
  python -m tradebot.orderflow.run backup            compact finished days, upload to R2, prune old local days
  python -m tradebot.orderflow.run check [SYMBOL]    connect, stream SYMBOL for 20 s, report what data came back
  python -m tradebot.orderflow.run analyse [--day D] features.parquet + tape report for a day (default: latest)
  python -m tradebot.orderflow.run backfill [--limit N]  overnight IBKR historical ticks for past movers (client 61)
  python -m tradebot.orderflow.run study              pooled tape evidence over the backfill (history/study.md)

Settings (environment): IBKR_HOST (127.0.0.1), ORDERFLOW_PORT (4002 = Gateway paper), ORDERFLOW_CLIENT_ID (41),
ORDERFLOW_ROOT (/srv/tradebot/orderflow), ORDERFLOW_DELAYED=1 (use free delayed data until subscriptions are on),
CRAWLER_BOT_TOKEN, GITHUB_TOKEN (read-only, for the switcher's picks) or PAPER_LOG_DIR, R2_* (backup.py).
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime, timedelta, timezone

from tradebot.orderflow import watchlist as wl
from tradebot.orderflow.recorder import Recorder, load_config, ny_now

ROOT = os.environ.get("ORDERFLOW_ROOT", "/srv/tradebot/orderflow")


def _crawler():
    from tradebot.crawler.client import Crawler
    return Crawler()


def cmd_watchlist(cfg) -> int:
    day = ny_now().strftime("%Y-%m-%d")
    since = (datetime.now(timezone.utc) - timedelta(hours=cfg["watchlist"]["news_hours"])).isoformat()
    src, info = wl.crawler_sources(_crawler(), day, since, cfg["min_price"])
    src["switcher"] = wl.from_switcher(wl.read_switcher(os.environ.get("PAPER_LOG_DIR")), day)
    ranked = wl.rank(src, cfg["lines"], cfg["core"], cfg["excluded"])
    print(f"{day}: {len(ranked)} names; sources " + ", ".join(f"{k} {len(v)}" for k, v in src.items()))
    if info.get("errors"):
        print("crawler errors:", "; ".join(info["errors"]))
    for e in ranked:
        print(f"  {e.symbol:6s} {'core' if e.core else f'{e.score:5.2f}'}  " + "; ".join(e.reasons[:3]))
    return 0


def cmd_check(cfg, symbol: str) -> int:
    from ib_async import IB
    import tempfile
    rec = Recorder(IB(), tempfile.mkdtemp(prefix="orderflow-check-"), cfg)
    rec.connect()
    from tradebot.orderflow.store import Store
    rec.day = ny_now().strftime("%Y-%m-%d")
    rec.store = Store(rec.root, rec.day)
    rec.watch([symbol])
    rec.set_hot([symbol])
    rec.ib.sleep(20)
    t = rec.tickers.get(symbol)
    print(json.dumps({"symbol": symbol, "data_type": getattr(t, "marketDataType", None),
                      "bid": getattr(t, "bid", None), "ask": getattr(t, "ask", None), "last": getattr(t, "last", None),
                      "rows": {k: len(v) for k, v in rec.store.buf.items()}, "no_data": sorted(rec.no_data),
                      "errors": rec.errors}, indent=1, default=str))
    print("data_type 1 = live, 3 = delayed. Rows in 'trades'/'depth' need the paid subscriptions (or US hours).")
    rec.end_day()
    rec.ib.disconnect()
    return 0


def cmd_analyse(root: str, day: str | None) -> int:
    from pathlib import Path
    from tradebot.orderflow.backup import analyse, days
    from tradebot.orderflow.store import compact
    if day:
        d = Path(root) / day
    else:
        done = [p for p in days(Path(root)) if (p / "summary.json").exists()]
        if not done:
            print("no finished day yet")
            return 1
        d = done[-1]
    if (d / "summary.json").exists():
        compact(d)
    out = analyse(Path(root), d)
    print(json.dumps(out, indent=1, default=str))
    if (d / "tape_report.md").exists():
        print(f"report: {d / 'tape_report.md'}")
    return 0 if "error" not in out else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["record", "watchlist", "backup", "check", "analyse", "backfill", "study"])
    ap.add_argument("--day", default=None, help="analyse: YYYY-MM-DD, or history/YYYY-MM-DD for a backfilled day")
    ap.add_argument("--limit", type=int, default=None, help="backfill: at most N name-days (testing)")
    ap.add_argument("symbol", nargs="?", default="AAPL")
    ap.add_argument("--root", default=ROOT)
    ap.add_argument("--config", default=None)
    ap.add_argument("--now", action="store_true", help="record now until the configured session end")
    a = ap.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    cfg = load_config(a.config)
    if a.cmd == "watchlist":
        return cmd_watchlist(cfg)
    if a.cmd == "backup":
        from tradebot.orderflow.backup import run
        rep = run(a.root, ny_now().strftime("%Y-%m-%d"), cfg["retention_days"])
        print(json.dumps(rep, indent=1))
        return 0 if all(d.get("verified", True) for d in rep["days"].values()) else 1
    if a.cmd == "analyse":
        return cmd_analyse(a.root, a.day)
    if a.cmd == "study":
        from tradebot.orderflow.history_study import run as study
        from tradebot.orderflow import pool
        print(json.dumps({"study": study(a.root), "pool": pool.export(a.root)}, indent=1))
        return 0
    if a.cmd == "backfill":
        from tradebot.orderflow.backfill import main as backfill
        print(json.dumps(backfill(a.root, cfg.get("history"), a.limit), indent=1))
        return 0
    if a.cmd == "check":
        return cmd_check(cfg, a.symbol.upper())
    from ib_async import IB
    rec = Recorder(IB(), a.root, cfg, crawler=_crawler())
    if a.now:
        day = ny_now().strftime("%Y-%m-%d")
        import pandas as pd
        end_s = pd.Timestamp(f"{day} {cfg['session']['end']}", tz="America/New_York").timestamp()
        rec.run_session(day, end_s if end_s > time.time() else time.time() + 600)
        return 0
    rec.run_forever()
    return 0


if __name__ == "__main__":
    sys.exit(main())
