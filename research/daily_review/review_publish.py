"""Push review results to branch `paper-log`, folder `daily_review/`, where the nightly reviewer and dashboard read.

Only `daily_review/` is written; nothing the bots use is touched. Retries on a push race (the bots push
every 15 minutes in US hours).
"""
from __future__ import annotations

import shutil
import subprocess
import tempfile
import time
from pathlib import Path

import common as C
from common import REPO


def _run(*args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=180)


def publish(files: dict[str, Path], message: str) -> bool:
    """files: {path inside daily_review/: local file}."""
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "paper-log"
        for attempt in range(4):
            rem = C.data_remote()            # bot repo or the private data repo (config/data_repo.txt)
            _run("git", "fetch", "-q", rem, "paper-log", cwd=REPO)
            if wt.exists():
                _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO)
            r = _run("git", "worktree", "add", "-q", "--detach", str(wt), "FETCH_HEAD", cwd=REPO)
            if r.returncode:
                print("publish: cannot check out paper-log:", r.stderr.strip())
                return False
            for rel, src in files.items():
                dst = wt / "daily_review" / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(src, dst)
            _run("git", "add", "daily_review", cwd=wt)
            if not _run("git", "status", "--porcelain", cwd=wt).stdout.strip():
                _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO)
                print("publish: nothing changed")
                return True
            _run("git", "-c", "user.name=daily-review", "-c", "user.email=daily-review@users.noreply.github.com",
                 "commit", "-q", "-m", message, cwd=wt)
            r = _run("git", "push", "-q", rem, "HEAD:paper-log", cwd=wt)
            _run("git", "worktree", "remove", "--force", str(wt), cwd=REPO)
            if r.returncode == 0:
                print("publish: pushed to paper-log/daily_review/")
                return True
            time.sleep(5 * (attempt + 1))
    print("publish: push failed after retries")
    return False
