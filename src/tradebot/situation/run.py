"""Live situation step: describe today's stocks from the files the bots already save. Records only.

Runs after each 15-minute pass (and after the close). It reads no price feed and calls no API:

  who     symbols with a setup today, open positions (Alpaca paper, IBKR paper, the switcher's forward book),
          pre-market gappers of 5%+ and the hourly engine's movers
  move    the hourly engine's latest observation (gap, move since the prior close, relative volume, pattern
          tags), else the scan's move, else the pre-market gap
  why     crawler signals since the previous session's close, through the shared news tagger
  market  the research loop's scenario bands for today (autolab/scenarios.json `now`, else the switcher's
          conditions in autolab/switch_today.json)

Output: <state>/situations/<date>.jsonl (a line each time a stock's situation changes) and situations/latest.json.

    python -m tradebot.situation.run --state paper-log
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

from tradebot.newslab import tags as news_tags
from tradebot.situation import labels, record

NY = "America/New_York"
EXCLUDED = {"TJX"}


def _json(f: Path, default=None):
    try:
        return json.loads(Path(f).read_text())
    except (OSError, ValueError):
        return default


def _csv(f: Path) -> pd.DataFrame:
    try:
        return pd.read_csv(f)
    except (OSError, ValueError, pd.errors.ParserError):
        return pd.DataFrame()


def bands(state: Path, date: str) -> dict:
    """Today's scenario bands. They describe the session that opens after `as_of`, so a file dated today or the
    previous session is current; anything else is used but marked stale by the caller's log line."""
    now = (_json(state / "autolab" / "scenarios.json", {}) or {}).get("now") or {}
    sw = _json(state / "autolab" / "switch_today.json", {}) or {}
    out = dict(sw.get("conditions") or {})
    out.update({k: v for k, v in now.items() if k in labels.MARKET_LAYERS and v})
    out["as_of"] = now.get("as_of") or sw.get("as_of")
    sv = now.get("stock_vol")
    out["stock_vol"] = sv if isinstance(sv, dict) else {}             # {symbol: calm|normal|hot}, from the research loop
    return out


def prior_close(now: pd.Timestamp) -> pd.Timestamp:
    """16:00 New York on the previous weekday (holidays only widen the window by a day)."""
    d = now.tz_convert(NY).normalize() - pd.Timedelta(days=1)
    while d.weekday() >= 5:
        d -= pd.Timedelta(days=1)
    return d + pd.Timedelta(hours=16)


def catalysts(state: Path, now: pd.Timestamp) -> dict[str, dict]:
    """Per symbol since the prior close: catalyst tag, direction, halted, market cap."""
    since, out = prior_close(now), {}
    base = state / "crawler" / "days"
    for d in pd.date_range(since.normalize().tz_localize(None), now.tz_convert(NY).normalize().tz_localize(None)):
        f = base / d.strftime("%Y-%m-%d") / "signals.jsonl"
        if not f.exists():
            continue
        for line in f.read_text().splitlines():
            try:
                s = json.loads(line)
                seen = pd.Timestamp(s["first_seen_at"])
            except (ValueError, KeyError, TypeError):
                continue
            sym = s.get("ticker")
            if not sym or seen < since or seen > now:
                continue
            data = s.get("data") if isinstance(s.get("data"), dict) else {}
            if data.get("roundup") or data.get("matched_by") == "name":
                continue                                  # says little about this stock (crawler contract)
            o = out.setdefault(sym, {"tags": [], "dirs": [], "halted": False, "market_cap": None})
            if s.get("type") == "trading-halt":
                o["halted"] = True
            o["tags"].append(news_tags.tag_title(s.get("title"), s.get("label")))
            o["dirs"].append(news_tags.direction(s.get("title")))
            if s.get("market_cap"):
                o["market_cap"] = s["market_cap"]
    for o in out.values():
        o["catalyst"] = news_tags.best_tag(o["tags"])
        ds = {d for d in o["dirs"] if d}
        o["direction"] = ds.pop() if len(ds) == 1 else ""
    return out


def observations(state: Path, date: str) -> pd.DataFrame:
    """The hourly engine's latest observation per symbol today (empty before 10:30 New York)."""
    d = state / "intraday_patterns" / "days" / date
    frames = [_csv(f) for f in sorted(d.glob("obs_*.csv.gz"))] if d.exists() else []
    frames = [f for f in frames if len(f)]
    if not frames:
        return pd.DataFrame()
    obs = pd.concat(frames, ignore_index=True).sort_values("window")
    return obs.drop_duplicates("symbol", keep="last").set_index("symbol")


def holders(state: Path, date: str) -> dict[str, tuple[str, str]]:
    """symbol -> (source, strategy) for everything the bots hold or set up today. Later sources do not overwrite."""
    out: dict[str, tuple[str, str]] = {}
    for f, src in ((state / "state.json", "position"), (state / "ibkr" / "state.json", "position")):
        for p in (_json(f, {}) or {}).get("positions") or []:
            if p.get("symbol"):
                out.setdefault(p["symbol"], (src, str(p.get("sleeve") or p.get("strategy") or "")))
    for p in (_json(state / "shadow" / "switch.json", {}) or {}).get("book") or []:
        if p.get("symbol"):
            out.setdefault(p["symbol"], ("forward_book", str(p.get("part") or "")))
    for base in (state, state / "ibkr"):
        f = base / "days" / date / "setups.jsonl"
        if f.exists():
            for line in f.read_text().splitlines():
                try:
                    s = json.loads(line)
                except ValueError:
                    continue
                if s.get("symbol"):
                    part = (s.get("evidence") or {}).get("part")
                    out.setdefault(s["symbol"], ("setup", str(part or s.get("strategy") or "")))
    return out


def one_pass(state: Path, now: pd.Timestamp | None = None) -> dict:
    state = Path(state)
    now = now or pd.Timestamp.now(tz="UTC")
    ny = now.tz_convert(NY)
    date, clock = ny.strftime("%Y-%m-%d"), ny.strftime("%H:%M")
    b = bands(state, date)
    cats = catalysts(state, now)
    obs = observations(state, date)
    held = holders(state, date)
    scan = _csv(state / "days" / date / "scan.csv")
    scan = scan.drop_duplicates("symbol", keep="last").set_index("symbol") if len(scan) else scan
    pre = _csv(state / "days" / date / "premarket.csv")
    pre = pre.drop_duplicates("symbol", keep="last").set_index("symbol") if len(pre) else pre

    who: dict[str, tuple[str, str]] = dict(held)
    if len(pre):
        for sym in pre.index[pre["gap_pct"].abs() >= 100 * labels.GAP]:
            who.setdefault(sym, ("premarket", ""))
    if len(obs):
        for sym in obs.index[obs["sample"] == "mover"]:
            who.setdefault(sym, ("mover", ""))

    rows = []
    for sym, (source, strategy) in sorted(who.items()):
        if sym in EXCLUDED:
            continue
        gap = move = rvol = pats = None
        if len(obs) and sym in obs.index:
            o = obs.loc[sym]
            gap, move, rvol, pats = o.get("gap"), o.get("day_ret"), o.get("rvol"), o.get("tags")
            pats = pats if isinstance(pats, str) else None
        if move is None and len(scan) and sym in scan.index:
            m = labels._num(scan.loc[sym].get("day_change_pct"))
            move = None if m is None else m / 100
        if gap is None and len(pre) and sym in pre.index:
            g = labels._num(pre.loc[sym].get("gap_pct"))
            gap = None if g is None else g / 100
        c = cats.get(sym, {})
        halted = bool(c.get("halted")) or bool(len(scan) and sym in scan.index and str(scan.loc[sym].get("halted_24h")).lower() in ("true", "1", "yes"))
        rows.append(record.build(sym, date=date, time=clock, source=source, strategy=strategy, gap=gap, move=move,
                                 rvol=rvol, catalyst=c.get("catalyst"), direction=c.get("direction", ""), halted=halted,
                                 patterns=pats, bands=b, market_cap=c.get("market_cap"),
                                 stock_vol=str(b["stock_vol"].get(sym) or "")))
    added = record.write(state, date, rows)
    s = record.summary(state, date, now=now.strftime("%Y-%m-%dT%H:%M:%SZ"), bands=b)
    s["added"] = added
    return s


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", required=True)
    a = ap.parse_args()
    s = one_pass(Path(a.state))
    top = ", ".join(f"{e} {len(v)}" for e, v in s["by_event"].items())
    print(f"Situations {s['date']}: {s['stocks']} stocks, {s['added']} new or changed. Market {s['cell'] or 'unknown'}. {top}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
