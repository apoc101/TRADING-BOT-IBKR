"""One door to the data branches (paper-log, research-data, autolab-data) for the research loop.

Where they live is one setting, config/data_repo.txt, read by tradebot.data.datarepo: empty means the bot repo
itself (remote "origin"); a line "owner/name" means that repo (remote "data"). Nothing in research/autolab names a
remote or a repository any more; it asks here.

    ref = datasrc.fetch("research-data")                 # commit id or None
    raw = datasrc.show("research-data", "sec/shares.csv.gz")
    raw = datasrc.api_raw("paper-log", "server/orderflow_pool/spread_bands.json")   # GitHub API, no clone needed
    datasrc.pull_results()                               # ledger/ and reports/ from autolab-data, at round start
"""
from __future__ import annotations

import io
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))
from tradebot.data import datarepo  # noqa: E402

BOT_REPO = "apoc101/trading-bot-ibkr"
RESULTS_BRANCH = "autolab-data"
RESULTS = ("research/autolab/ledger", "research/autolab/reports")
APPEND_ONLY = {"trials.jsonl", "ideas.jsonl", "holdout_opens.jsonl", "amendments.jsonl", "context_log.jsonl"}
_REF: dict = {}


def repo_name() -> str:
    """owner/name of the repository that holds the data branches (for GitHub API paths)."""
    return datarepo.name() or BOT_REPO


def remote() -> str:
    """Git remote that holds the data branches ("origin" or "data")."""
    return datarepo.remote(REPO)


def fetch(branch: str, timeout: int = 600, fresh: bool = False) -> str | None:
    """Fetch a data branch once per process (again with fresh=True) and return its commit id, or None."""
    if fresh or branch not in _REF:
        ref = datarepo.fetch(branch, REPO, timeout)
        if ref is None:
            return _REF.get(branch)
        _REF[branch] = ref
    return _REF[branch]


def show(branch: str, path: str, timeout: int = 300) -> bytes | None:
    """Content of one file on a data branch, or None when the branch or the file cannot be read."""
    ref = fetch(branch)
    if ref is None:
        return None
    r = subprocess.run(["git", "-C", str(REPO), "show", f"{ref}:{path}"], capture_output=True, timeout=timeout)
    return r.stdout if r.returncode == 0 else None


def ls(branch: str, path: str = "") -> list[str]:
    """Names directly under a folder of a data branch ([] when unreadable)."""
    ref = fetch(branch)
    if ref is None:
        return []
    r = subprocess.run(["git", "-C", str(REPO), "ls-tree", "--name-only", f"{ref}:{path}"],
                       capture_output=True, text=True, timeout=60)
    return r.stdout.split() if r.returncode == 0 else []


def api_raw(branch: str, path: str, timeout: int = 120) -> bytes | None:
    """One file through the GitHub API (for large branches that are not worth fetching, such as paper-log)."""
    r = subprocess.run(["gh", "api", f"repos/{repo_name()}/contents/{path}?ref={branch}", "-H",
                        "Accept: application/vnd.github.raw"], capture_output=True, timeout=timeout)
    if r.returncode != 0 or (r.stdout[:1] == b"{" and b'"Not Found"' in r.stdout[:200]):
        return None
    return r.stdout


def api_ls(branch: str, path: str, timeout: int = 120) -> list[str]:
    """Names in a folder through the GitHub API ([] when unreadable)."""
    r = subprocess.run(["gh", "api", f"repos/{repo_name()}/contents/{path}?ref={branch}", "--jq", ".[].name"],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout.split() if r.returncode == 0 else []


def pull_results(dest: Path = REPO) -> dict:
    """Bring ledger/ and reports/ from the results branch into the working tree, at the start of a round.

    The results branch is the kept copy once the two folders leave the public repo, so a fresh clone starts with
    neither. A file that is missing here is written. A file that differs is replaced only when that cannot lose
    work: an append-only ledger file keeps whichever copy is longer; anything else (reports, and ledger files that
    are edited in place such as the backlog) keeps the local copy if it was changed after the branch's last commit
    (a round that wrote but did not manage to push, or a hand edit made this round)."""
    out = {"written": 0, "replaced": 0, "kept_local": 0, "ref": None}
    ref = fetch(RESULTS_BRANCH, fresh=True)
    if ref is None:
        print(f"pull_results: cannot fetch {RESULTS_BRANCH}; working with the local copy")
        return out
    out["ref"] = ref
    when = subprocess.run(["git", "-C", str(REPO), "show", "-s", "--format=%ct", ref], capture_output=True, text=True)
    committed = float(when.stdout.strip() or 0)
    raw = subprocess.run(["git", "-C", str(REPO), "archive", ref, *RESULTS], capture_output=True, timeout=600)
    if raw.returncode != 0:
        print("pull_results: nothing to pull:", raw.stderr.decode(errors="replace").strip()[:200])
        return out
    with tarfile.open(fileobj=io.BytesIO(raw.stdout)) as tar:
        for m in tar:
            if not m.isfile():
                continue
            new = tar.extractfile(m).read()
            p = dest / m.name
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(new); out["written"] += 1
                continue
            old = p.read_bytes()
            if old == new:
                continue
            if p.name in APPEND_ONLY and p.parent.name == "ledger":
                take = len(new) > len(old)
            else:
                take = p.stat().st_mtime <= committed
            if take:
                p.write_bytes(new); out["replaced"] += 1
            else:
                out["kept_local"] += 1
    print(f"pull_results: {out['written']} new, {out['replaced']} replaced, {out['kept_local']} local copies kept "
          f"({RESULTS_BRANCH} at {ref[:8]})")
    return out


if __name__ == "__main__":
    pull_results()
