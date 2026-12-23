"""Where the data branches (paper-log, research-data, autolab-data) live.

One setting: config/data_repo.txt on main. Empty or missing = the bot repo itself (remote "origin").
A line "owner/name" = that GitHub repo, reached through a git remote called "data" that is added on first use.

    from tradebot.data import datarepo
    ref = datarepo.fetch("research-data")          # commit id, or None if the fetch failed
    git show <ref>:finra/short_interest.csv.gz
    p = datarepo.local("research/movers/ledger")   # folder to read and write results in

Result files that leave the public repo keep their paths on the data repo's main branch. Point TRADEBOT_DATA_DIR at a
checkout of it and local() resolves there; with the variable unset it resolves inside the bot repo, as before.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
SETTING = REPO / "config" / "data_repo.txt"


def name() -> str:
    """owner/name of the data repo, or "" while the data still lives in the bot repo."""
    try:
        for line in SETTING.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                return line
    except OSError:
        pass
    return ""


def remote(repo: Path = REPO) -> str:
    """Git remote to use for the data branches; adds or repoints the "data" remote when a data repo is set."""
    n = name()
    if not n:
        return "origin"
    url = f"https://github.com/{n}.git"
    cur = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "data"], capture_output=True, text=True)
    if cur.returncode != 0:
        subprocess.run(["git", "-C", str(repo), "remote", "add", "data", url], capture_output=True)
    elif cur.stdout.strip() != url:
        subprocess.run(["git", "-C", str(repo), "remote", "set-url", "data", url], capture_output=True)
    return "data"


def fetch(branch: str, repo: Path = REPO, timeout: int = 600) -> str | None:
    """Fetch one data branch and return its commit id (None if it could not be fetched)."""
    r = subprocess.run(["git", "-C", str(repo), "fetch", "-q", remote(repo), branch], capture_output=True, timeout=timeout)
    if r.returncode != 0:
        return None
    out = subprocess.run(["git", "-C", str(repo), "rev-parse", "FETCH_HEAD"], capture_output=True, text=True)
    return out.stdout.strip() or None


def local(rel: str, repo: Path = REPO) -> Path:
    """Path of a results file or folder: inside the TRADEBOT_DATA_DIR checkout if set, else inside the bot repo."""
    d = os.environ.get("TRADEBOT_DATA_DIR", "").strip()
    return (Path(d) if d else repo) / rel
