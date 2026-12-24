"""Push the research loop's ledger and reports to the data branch `autolab-data` (audit item 5, James 12 Dec 2026).

Code goes to main through small PRs; the ledger (append-only) and reports change every round, so they live on their
own branch instead of piling commits onto code PRs. Run at the end of every round:
    python research/autolab/push_data.py "4 PM round: idea_x FAIL"
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import datasrc

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
BRANCH = datasrc.RESULTS_BRANCH
TRAILER = ("\n\nCo-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>\n"
           "Claude-Session: https://claude.ai/code/session_01UUCKzw7dkgFoX6W92s39Fr")


def _run(*a, cwd=REPO):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)


def push(message: str) -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        wt = Path(tmp) / "data"
        for attempt in range(4):
            _run("git", "fetch", "-q", datasrc.remote(), BRANCH)
            if wt.exists():
                _run("git", "worktree", "remove", "--force", str(wt))
            r = _run("git", "worktree", "add", "-q", "--detach", str(wt), "FETCH_HEAD")
            if r.returncode:
                print("push_data: cannot check out", BRANCH, r.stderr.strip()); return False
            for sub in ("ledger", "reports"):
                dst = wt / "research" / "autolab" / sub
                shutil.copytree(HERE / sub, dst, dirs_exist_ok=True)
            _run("git", "add", "research/autolab", cwd=wt)
            if not _run("git", "status", "--porcelain", cwd=wt).stdout.strip():
                print("push_data: nothing changed"); _run("git", "worktree", "remove", "--force", str(wt)); return True
            _run("git", "commit", "-q", "-m", message + TRAILER, cwd=wt)
            r = _run("git", "push", "-q", datasrc.remote(), f"HEAD:{BRANCH}", cwd=wt)
            _run("git", "worktree", "remove", "--force", str(wt))
            if r.returncode == 0:
                print(f"push_data: ledger + reports pushed to {BRANCH}"); return True
            time.sleep(5 * (attempt + 1))
    print("push_data: push failed after retries")
    return False


if __name__ == "__main__":
    sys.exit(0 if push(" ".join(sys.argv[1:]) or "Research loop data") else 1)
