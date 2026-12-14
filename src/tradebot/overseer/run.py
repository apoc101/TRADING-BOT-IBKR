"""One check of the whole model. Runs after the bots on every 15-minute pass, and once after the close.

It reads the bots' own records and the broker, runs the checks in checks.py, writes
<state>/overseer/latest.json (the dashboard shows it) and a line in <state>/days/<date>/overseer.jsonl,
raises alerts as GitHub issues, and switches new trades off (tradebot.control) when a check says the
records, the stops or the loss limit cannot be trusted. It never changes a rule and never trades.

Usage: python -m tradebot.overseer.run --state paper-log [--end-of-day]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
from pathlib import Path

import pandas as pd
import yaml

from tradebot import control
from tradebot.config import load_rulebook
from tradebot.overseer import alerts
from tradebot.overseer import checks as C

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]


def _json(f: Path, default):
    try:
        return json.loads(f.read_text()) if f.exists() else default
    except (ValueError, OSError):
        return default


def _events(f: Path) -> list[dict]:
    out = []
    if f.exists():
        for line in f.read_text().splitlines():
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def _realised(trades_csv: Path, date_col: str, today: str, start: dict[str, float]) -> tuple[dict, dict]:
    """(net today per sleeve, balance at the start of today per sleeve)."""
    today_net = {s: 0.0 for s in start}
    day_start = dict(start)
    if trades_csv.exists() and trades_csv.stat().st_size:
        t = pd.read_csv(trades_csv)
        if len(t) and date_col in t.columns:
            t["net_usd"] = pd.to_numeric(t["net_usd"], errors="coerce").fillna(0.0)
            for s in start:
                x = t[t["sleeve"] == s]
                today_net[s] = float(x.loc[x[date_col].astype(str) == today, "net_usd"].sum())
                day_start[s] = start[s] + float(x.loc[x[date_col].astype(str) < today, "net_usd"].sum())
    return today_net, day_start


def _shorts_sleeves() -> dict:
    """The short book runner's sleeves (config/shorts.yaml); {} if the file is missing."""
    try:
        return yaml.safe_load((Path(__file__).resolve().parents[3] / "config" / "shorts.yaml").read_text()).get("sleeves", {})
    except OSError:
        return {}


def gather(state: Path, alp, cfg: dict, pcfg: dict, scfg: dict, rules: dict, now: pd.Timestamp, st: dict, end_of_day: bool) -> tuple[list[C.Finding], dict]:
    """Run every check. Returns the findings and the facts shown on the dashboard. Updates st (streaks)."""
    ny = now.tz_convert(NY)
    today = ny.date().isoformat()
    if st.get("date") != today:
        st.update(date=today, last_check_at=None, errors_seen={}, error_streak=0)
    found: list[C.Finding] = []

    # 1. broker vs records
    reclaim = _json(state / "state.json", {}).get("positions", [])
    squeeze = _json(state / "squeeze" / "state.json", {}).get("positions", [])
    squeeze = squeeze + _json(state / "shorts" / "state.json", {}).get("positions", [])     # the short book runner's paper shorts
    expected = C.expected_positions(reclaim, squeeze)
    broker = C.broker_positions(alp.positions() or [])
    diffs = C.reconcile(expected, broker)
    found += C.check_reconcile(diffs, st.get("reconcile_streak", 0), cfg["reconcile"]["confirm_checks"])
    st["reconcile_streak"] = st.get("reconcile_streak", 0) + 1 if diffs else 0
    found += C.check_excluded(expected, broker, rules["universe"]["excluded_symbols"])

    # 2. every open trade has a live stop (not after the close: day stops have expired by then)
    stop_streak = {}
    if not end_of_day:
        status = {}
        for p in reclaim + squeeze:
            if p.get("stop_order_id"):
                try:
                    status[p["stop_order_id"]] = alp.order(p["stop_order_id"])["status"]
                except Exception:  # noqa: BLE001 - an order we cannot read counts as not live
                    status[p["stop_order_id"]] = None
        fs = C.check_stops(reclaim + squeeze, status, st.get("stop_streak", {}), cfg["reconcile"]["confirm_checks"])
        found += fs
        stop_streak = {f.key.split(":", 1)[1]: st.get("stop_streak", {}).get(f.key.split(":", 1)[1], 0) + 1 for f in fs}
    st["stop_streak"] = stop_streak

    # 3. the daily loss limit held
    net, base = {}, {}
    for csv, col, sl in ((state / "trades.csv", "date", pcfg["sleeves"]), (state / "squeeze" / "trades.csv", "exit_date", scfg.get("sleeves", {})),
                         (state / "shorts" / "trades.csv", "exit_date", _shorts_sleeves())):
        n, b = _realised(csv, col, today, {k: float(v["start_balance_usd"]) for k, v in sl.items()})
        net.update(n)
        base.update(b)
    found += C.check_loss(net, base, cfg["loss"]["warn_pct"], cfg["loss"]["halt_pct"])

    # 4. the passes are arriving
    passes = sum(e.get("kind") == "pass" for e in _events(state / "days" / today / "events.jsonl"))
    if end_of_day and ny.hour < 16:
        # not the end of today's session yet (a late or early run): counting now would report a day that hasn't
        # finished as missed, as the 10 Dec 2026 08:54 UTC run did ("0 of 26 passes"), so coverage is not judged
        pass
    elif end_of_day:
        slots = 0
        try:
            cal = alp.calendar(today, today)
            if cal and cal[0]["date"] == today:
                o, c = pd.Timestamp(f"{today} {cal[0]['open']}"), pd.Timestamp(f"{today} {cal[0]['close']}")
                slots = int((c - o).total_seconds() // 900)
        except Exception:  # noqa: BLE001
            slots = 0
        found += C.check_coverage(passes, slots, cfg["heartbeat"]["min_day_coverage_pct"])
    else:
        last = st.get("last_check_at")
        gap = (now - pd.Timestamp(last)).total_seconds() / 60 if last else None
        found += C.check_heartbeat(gap, cfg["heartbeat"]["max_gap_minutes"])
        st["last_check_at"] = now.isoformat()

    # 5. errors in the bots' logs, and steps that failed
    new_err = []
    seen = st.get("errors_seen", {})
    for name, f in (("trader", state / "days" / today / "events.jsonl"), ("squeeze", state / "squeeze" / "days" / today / "events.jsonl"),
                    ("shorts", state / "shorts" / "days" / today / "events.jsonl")):
        errs = [e for e in _events(f) if e.get("kind") == "error"]
        new_err += [f"{name}: {e.get('note') or e}" for e in errs[seen.get(name, 0):]]
        seen[name] = len(errs)
    st["errors_seen"] = seen
    found += C.check_errors(new_err, st.get("error_streak", 0), cfg["errors"]["alert_after_checks"])
    st["error_streak"] = st.get("error_streak", 0) + 1 if new_err else 0
    if not end_of_day:
        found += C.check_step("paper trader", os.environ.get("TRADER_OUTCOME"))

    # 6. inputs are fresh
    if not end_of_day:
        cr = _json(state / "crawler" / "latest.json", None)
        if cr and cr.get("configured"):
            age = (now - pd.Timestamp(cr["fetched_at"])).total_seconds() / 60
            found += C.check_crawler(age, (cr.get("health") or {}).get("ok"), cfg["crawler"]["max_age_minutes"])
        mins = (ny - ny.normalize()).total_seconds() / 60 - 570
        found += C.check_scores((state / "days" / today / "scores.csv").exists(), mins)
        cand, swj = _json(state / "shadow" / "switch_candidates.json", None), _json(state / "shadow" / "switch.json", {})
        if cand is not None:                                     # the switcher forward test is running
            fixed = bool(swj.get("finalized")) and swj.get("entry_date") == today
            found += C.check_switcher(cand.get("for_session"), today, fixed, mins)

    facts = dict(records=expected, broker=broker, passes_today=passes, realised_today={k: round(v, 2) for k, v in net.items()},
                 open_trades=len(reclaim) + len(squeeze))
    return found, facts


def write(state: Path, now: pd.Timestamp, findings: list[C.Finding], facts: dict, mode: str) -> dict:
    halt = control.status(state)
    out = dict(checked_at=now.isoformat(timespec="seconds"), mode=mode, status=C.overall(findings),
               findings=[f.as_dict() for f in findings], halt=halt, **facts)
    root = state / "overseer"
    root.mkdir(parents=True, exist_ok=True)
    (root / "latest.json").write_text(json.dumps(out, indent=1, default=str))
    day = state / "days" / now.tz_convert(NY).date().isoformat()
    day.mkdir(parents=True, exist_ok=True)
    with open(day / "overseer.jsonl", "a") as fh:
        fh.write(json.dumps(dict(time=now.tz_convert(NY).strftime("%H:%M:%S"), mode=mode, status=out["status"], halted=bool(halt.get("halted")),
                                 findings=[f"{f.level}: {f.message}" for f in findings]), default=str) + "\n")
    return out


def one_check(state: Path, alp, cfg: dict, pcfg: dict, scfg: dict, rules: dict, now: pd.Timestamp | None = None,
              end_of_day: bool = False, raise_alerts=alerts.sync, log=print) -> dict | None:
    now = now or pd.Timestamp.now(tz="UTC")
    is_open = alp.clock()["is_open"]
    if not end_of_day and not is_open:
        log("Market closed; nothing to check.")
        return None
    if end_of_day and is_open:
        log("Market still open; the end-of-day check waits for the close.")
        return None
    sp = state / "overseer" / "state.json"
    st = _json(sp, {})
    try:
        findings, facts = gather(state, alp, cfg, pcfg, scfg, rules, now, st, end_of_day)
    except Exception as e:  # noqa: BLE001 - a broken overseer must say so, not vanish
        findings, facts = [C.Finding("overseer", "alert", f"The overseer itself failed: {type(e).__name__}: {e}")], {}
        log(traceback.format_exc()[-1500:])
    for f in findings:
        if f.halt:
            control.set_halt(state, "overseer", f.message, now.to_pydatetime())
            break
    out = write(state, now, findings, facts, "end of day" if end_of_day else "pass")
    st["open_alerts"] = raise_alerts(st.get("open_alerts", {}), out["findings"], out["halt"], now.tz_convert(NY).strftime("%d %b %H:%M New York"), log=log)
    sp.write_text(json.dumps(st, indent=1, default=str))
    log(f"overseer: {out['status']}" + ("; TRADING HALTED" if out["halt"].get("halted") else ""))
    for f in findings:
        log(f"  {f.level}: {f.message}")
    return out


def main() -> int:
    from tradebot.paper.alpaca import Alpaca
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    ap.add_argument("--config", default=str(ROOT / "config" / "overseer.yaml"))
    ap.add_argument("--end-of-day", action="store_true", help="the after-close check: the day's pass count and the final records")
    a = ap.parse_args()
    load = lambda p: yaml.safe_load(open(ROOT / "config" / p))  # noqa: E731
    one_check(Path(a.state), Alpaca(), yaml.safe_load(open(a.config)), load("paper.yaml"), load("squeeze.yaml"), load_rulebook(), end_of_day=a.end_of_day)
    return 0


if __name__ == "__main__":
    sys.exit(main())
