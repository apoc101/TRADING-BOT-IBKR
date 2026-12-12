"""Helpers for the Alpaca paper pass and the post-day analysis when they run on the trading server
(deploy/server/alpaca_jobs.sh, docs/server-jobs.md). The shell script does the git work; this module answers its
questions and writes its records, so the logic can be tested.

  python -m tradebot.serverjobs mode pass                 -> off | shadow | primary (config/server_jobs.yaml)
  python -m tradebot.serverjobs covered pass --state LOG  -> exit 0 if GitHub already ran this slot's pass
  python -m tradebot.serverjobs record pass --state LOG --mode M --outcome O --started ISO [--steps JSON] [--ran 0|1]

The record step writes <state>/server/jobs/status.json (last run of each job), runs.json (the last 40 runs, which
the dashboard shows when there is no GitHub token) and, when DASHBOARD_URL and IBKR_PUSH_TOKEN are set, sends a
heartbeat to the dashboard Worker (POST /api/push/jobs). The Worker skips its GitHub dispatch while a primary
server job is reporting (dashboard/worker/worker.js serverCovers).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import pandas as pd

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "config" / "server_jobs.yaml"
JOBS = ("pass", "postday")
MODES = ("off", "shadow", "primary")
KEEP_RUNS = 40


def read_config(path: Path = CONFIG) -> dict:
    """The flat `key: value` file. Parsed by hand (no YAML library) the same way the workflows' gate parses it."""
    out = {}
    try:
        text = Path(path).read_text()
    except OSError:
        return out
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def mode(job: str, now: pd.Timestamp | None = None, cfg: dict | None = None) -> str:
    """The job's mode today. Anything unknown, or a day before `start`, is "off"."""
    cfg = read_config() if cfg is None else cfg
    m = cfg.get(job, "off")
    if m not in MODES:
        return "off"
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    start = cfg.get("start")
    if start:
        try:
            if now.tz_convert(NY).date() < pd.Timestamp(start).date():
                return "off"
        except ValueError:
            return "off"
    return m


def slot_start(now: pd.Timestamp) -> pd.Timestamp:
    """The time after which a pass counts as this slot's: the quarter hour, or 6 minutes back for the :54 extra pass
    (the same rule as the Worker's coveredFrom)."""
    if now.minute % 15 >= 8:                       # the 15:54 extra pass
        return now - pd.Timedelta(minutes=6)
    return now.floor("15min")


def covered(job: str, state: Path, now: pd.Timestamp | None = None) -> str | None:
    """Why this run is not needed (another runner already did it), or None."""
    now = (pd.Timestamp.now(tz="UTC") if now is None else now).tz_convert(NY)
    today = now.date().isoformat()
    if job == "postday":
        f = state / "analysis" / "days_done.txt"
        if f.exists() and today in f.read_text().split():
            return f"post-day analysis for {today} already done"
        return None
    f = state / "days" / today / "events.jsonl"
    if not f.exists():
        return None
    since = slot_start(now).strftime("%H:%M:%S")
    for line in reversed(f.read_text().splitlines()):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("kind") in ("pass", "premarket") and str(e.get("time", "")) >= since:
            return f"a pass already ran at {e['time']} New York for this slot"
        if str(e.get("time", "")) < since:
            break
    return None


def memory_peak_mb() -> int | None:
    """Peak memory of this job's cgroup so far (systemd puts each service in its own), in MB."""
    try:
        rel = next(line.split("::", 1)[1] for line in Path("/proc/self/cgroup").read_text().splitlines() if line.startswith("0::"))
        return round(int(Path("/sys/fs/cgroup" + rel.strip(), "memory.peak").read_text()) / 2**20)
    except (OSError, StopIteration, ValueError):
        return None


def record(job: str, state: Path, mode_: str, outcome: str, started: str, steps: dict | None = None, ran: bool = True,
           note: str = "", now: pd.Timestamp | None = None, post=None, events: list[dict] | None = None, beat: bool = True) -> dict:
    now = pd.Timestamp.now(tz="UTC") if now is None else now
    t0 = pd.Timestamp(started)
    t0 = t0.tz_localize("UTC") if t0.tzinfo is None else t0
    entry = dict(job=job, mode=mode_, ran=ran, outcome=outcome, started_at=t0.isoformat(), finished_at=now.isoformat(),
                 duration_s=round((now - t0).total_seconds()), steps=steps or {}, note=note, memory_peak_mb=memory_peak_mb(),
                 modes={j: mode(j, now) for j in JOBS})
    d = state / "server" / "jobs"
    d.mkdir(parents=True, exist_ok=True)
    sf = d / "status.json"
    try:
        status = json.loads(sf.read_text())
    except (OSError, ValueError):
        status = {}
    status[job] = entry
    sf.write_text(json.dumps(status, indent=1))
    if ran:
        rf = d / "runs.json"
        try:
            runs = json.loads(rf.read_text())
        except (OSError, ValueError):
            runs = []
        runs = [r for r in runs if not (r.get("id") == int(t0.timestamp()) and r.get("job") == job)]   # recorded twice per run
        runs.insert(0, dict(id=int(t0.timestamp()), job=job, mode=mode_, status="completed",
                            conclusion="success" if outcome == "success" else "failure", event="server",
                            started_at=t0.isoformat(), updated_at=now.isoformat(), url=None))
        rf.write_text(json.dumps(runs[:KEEP_RUNS], indent=1))
    if events is not None:                        # shadow runs: what the throwaway pass decided, for comparison
        sh = d / "shadow"
        sh.mkdir(exist_ok=True)
        day = now.tz_convert(NY).date().isoformat()
        with open(sh / f"{day}.jsonl", "a") as fh:
            fh.write(json.dumps(dict(entry, events=events), default=str) + "\n")
    if beat:
        heartbeat(entry, post=post)
    return entry


def new_events(path: Path, after: int, keep=("pass", "premarket", "signal", "dry_run_buy", "entry", "exit", "error",
                                               "unresolved", "halted", "shadow_order")) -> list[dict]:
    """The events a shadow run added to its copy of the day's log (lines after `after`), decisions only."""
    try:
        lines = Path(path).read_text().splitlines()[after:]
    except OSError:
        return []
    out = []
    for line in lines:
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("kind") in keep:
            out.append({k: e[k] for k in ("time", "kind", "symbol", "sleeve", "decision", "why", "note", "qty", "bar") if k in e})
    return out[:300]


def heartbeat(entry: dict, post=None) -> bool:
    url, tok = os.environ.get("DASHBOARD_URL"), os.environ.get("IBKR_PUSH_TOKEN")
    if not (url and tok):
        return False
    import requests
    post = post or requests.post
    body = {k: entry[k] for k in ("job", "mode", "ran", "outcome", "finished_at", "duration_s", "modes")}
    import time
    for attempt in range(3):          # a lost heartbeat means GitHub runs the next slot too: try hard
        try:
            r = post(f"{url.rstrip('/')}/api/push/jobs", json=body, timeout=15, headers={"Authorization": f"Bearer {tok}"})
            if 200 <= r.status_code < 300:
                return True
            print(f"heartbeat refused: HTTP {r.status_code}", file=sys.stderr)
        except Exception as e:  # noqa: BLE001
            print(f"heartbeat failed: {e}", file=sys.stderr)
        if attempt < 2:
            time.sleep(3)
    return False


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("mode", "covered", "record"))
    ap.add_argument("job", choices=JOBS)
    ap.add_argument("--state", default="paper-log")
    ap.add_argument("--mode", default="")
    ap.add_argument("--outcome", default="success")
    ap.add_argument("--started", default="")
    ap.add_argument("--steps", default="{}", help="JSON: step name -> exit status")
    ap.add_argument("--ran", type=int, default=1)
    ap.add_argument("--note", default="")
    ap.add_argument("--no-heartbeat", action="store_true", help="write the records only (the run records again at its end)")
    ap.add_argument("--events", default="", help="shadow runs: the throwaway copy's events.jsonl")
    ap.add_argument("--after", type=int, default=0, help="with --events: lines that were there before the run")
    a = ap.parse_args(argv)
    if a.what == "mode":
        print(mode(a.job))
        return 0
    if a.what == "covered":
        why = covered(a.job, Path(a.state))
        if why:
            print(why)
            return 0
        return 1
    try:
        steps = json.loads(a.steps)
    except ValueError:
        steps = {"_raw": a.steps}
    ev = new_events(Path(a.events), a.after) if a.events else None
    record(a.job, Path(a.state), a.mode, a.outcome, a.started or pd.Timestamp.now(tz="UTC").isoformat(), steps, bool(a.ran),
           a.note, events=ev, beat=not a.no_heartbeat)
    return 0


if __name__ == "__main__":
    sys.exit(main())
