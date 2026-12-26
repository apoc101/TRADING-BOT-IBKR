"""Publish the loop's results where the rest of the pipeline reads: branch `paper-log`, folder `autolab/`.

The nightly reviewer, the dashboard and the emails all read `paper-log`, so this is how research results
reach the main loop. Only the `autolab/` folder is written; nothing the bots use is touched. Runs at the
end of each round (1:32 AM UK, outside the bots' hours) and retries on a push race.
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import datasrc
from controls import HERE

REPO = HERE.parents[1]
FILES = ("latest.json", "scoreboard.md", "proposals.md", "forward.md", "forward.json", "context.md", "context.json",
         "scenarios.json", "scenarios.md", "extended_hours_study.md", "deposit_sim.json", "switch_today.json",
         "switch_account.json",
         "intraday_ack.json",     # the receipt for the hourly intraday pattern engine (docs/intraday-patterns.md)
         "data_freshness.json",   # newest day in each research data store and the ideas a stale one silences
         "tape_learnings.json")   # "what the bot learned" for the dashboard Server page (tape/learnings.py)     # the receipt for the hourly intraday pattern engine (docs/intraday-patterns.md)


def _run(*args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=180)


def publish(today: str) -> bool:
    reports = HERE / "reports"
    try:                                   # refresh "what the bot learned" (tape findings) for the dashboard
        import importlib.util
        spec = importlib.util.spec_from_file_location("tape_learnings", HERE / "tape" / "learnings.py")
        mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); mod.write()
    except Exception as e:
        print("publish: tape learnings skipped:", e)
    rounds = sorted(reports.glob("round-*.md"))
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "paper-log"
        for attempt in range(4):
            _run("git", "fetch", "-q", datasrc.remote(), "paper-log", cwd=REPO)
            if wt.exists():
                _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO)
            r = _run("git", "worktree", "add", "-q", "--detach", str(wt), "FETCH_HEAD", cwd=REPO)
            if r.returncode:
                print("publish: cannot check out paper-log:", r.stderr.strip()); return False
            dst = wt / "autolab"
            dst.mkdir(exist_ok=True)
            for name in FILES:
                if (reports / name).exists():
                    shutil.copy(reports / name, dst / name)
            if rounds:
                shutil.copy(rounds[-1], dst / "last_round.md")
            sig = sorted((reports / "signals").glob("20*.jsonl"))
            if sig:                        # signals of the day for the bots (they read paper-log only)
                (dst / "signals").mkdir(exist_ok=True)
                shutil.copy(sig[-1], dst / "signals" / sig[-1].name)
                shutil.copy(sig[-1], dst / "signals" / "latest.jsonl")
            _run("git", "add", "autolab", cwd=wt)
            if not _run("git", "status", "--porcelain", cwd=wt).stdout.strip():
                print("publish: nothing changed"); _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO); return True
            _run("git", "-c", "user.name=research-loop", "-c", "user.email=research-loop@users.noreply.github.com",
                 "commit", "-q", "-m", f"Research loop results {today}", cwd=wt)
            r = _run("git", "push", "-q", datasrc.remote(), "HEAD:paper-log", cwd=wt)
            _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO)
            if r.returncode == 0:
                print("publish: results pushed to paper-log/autolab/"); return True
            time.sleep(5 * (attempt + 1))
    print("publish: push to paper-log failed after retries")
    return False
