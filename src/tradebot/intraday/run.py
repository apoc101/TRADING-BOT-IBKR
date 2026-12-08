"""Run the hourly intraday pattern engine once: `python -m tradebot.intraday.run --state paper-log`.

Called on every 15-minute bot pass and once after the close; it does nothing (and makes no request) until
an hourly window is finished and visible on the delayed feed. `--date 2026-12-07 --backfill` rebuilds a
past day as if each hour had been analysed on time. Research only: it never places an order.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import yaml

from ..paper.alpaca import Alpaca
from .engine import Engine

ROOT = Path(__file__).resolve().parents[3]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="paper-log")
    ap.add_argument("--date", help="New York date to (re)build; default = whatever is due now")
    ap.add_argument("--backfill", action="store_true", help="treat --date as finished: analyse every hour of it")
    ap.add_argument("--force", action="store_true", help="ignore the 'nothing due yet' shortcut")
    ap.add_argument("--days", type=int, default=0, help="with --backfill: rebuild this many finished sessions up to --date (or yesterday)")
    ap.add_argument("--pause", type=float, default=0.0, help="seconds between data requests (use ~0.5 while the bots are trading)")
    ap.add_argument("--now", help="pretend it is this UTC time (testing)")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(ROOT / "config" / "intraday_patterns.yaml"))
    eng = Engine(Path(a.state), Alpaca(), cfg, now=pd.Timestamp(a.now, tz="UTC") if a.now else None)
    eng.pause = a.pause
    if a.backfill and a.days:
        from .clock import NY, rule_session
        now, days = eng.now, []
        d = pd.Timestamp(a.date) if a.date else now.tz_convert(NY).tz_localize(None).normalize()
        today = rule_session(d.strftime("%Y-%m-%d"))
        if not a.date and today and now < today[1] + pd.Timedelta(minutes=20):      # today's session is not finished yet
            d -= pd.Timedelta(days=1)
        while len(days) < a.days:
            if rule_session(d.strftime("%Y-%m-%d")):
                days.append(d.strftime("%Y-%m-%d"))
            d -= pd.Timedelta(days=1)
        for day in reversed(days):
            if (eng.day_dir(day) / "hourly").exists() and not a.force:
                print("intraday patterns:", day, "already recorded, skipped")
                continue
            print("intraday patterns:", eng.run(day=day, backfill=True, light=True), flush=True)
        from .engine import refresh
        new = refresh(eng, now.tz_convert(NY).strftime("%Y-%m-%d"))
        print("intraday patterns: knowledge base rebuilt;", len(new), "ideas sent", flush=True)
        return 0
    out = eng.run(day=a.date, backfill=a.backfill, force=a.force)
    print("intraday patterns:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
