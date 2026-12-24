"""The research loop reaches the data branches through research/autolab/datasrc.py (config/data_repo.txt)."""
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "autolab"))
import datasrc  # noqa: E402


def _git(*a, cwd):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=cwd, check=True,
                   capture_output=True)


@pytest.fixture
def clone(tmp_path, monkeypatch):
    """A code checkout whose remote holds a results branch with a ledger and a report."""
    up = tmp_path / "up"
    up.mkdir()
    _git("init", "-q", "-b", "main", cwd=up)
    (up / "README").write_text("code\n")
    _git("add", "-A", cwd=up); _git("commit", "-q", "-m", "code", cwd=up)
    _git("checkout", "-q", "-b", "autolab-data", cwd=up)
    led, rep = up / "research/autolab/ledger", up / "research/autolab/reports"
    led.mkdir(parents=True); rep.mkdir(parents=True)
    (led / "ideas.jsonl").write_text('{"a": 1}\n{"a": 2}\n')
    (led / "idea_backlog.jsonl").write_text('{"id": "B1", "status": "queued, with a long note"}\n')
    (rep / "latest.json").write_text('{"v": "branch"}')
    _git("add", "-A", cwd=up); _git("commit", "-q", "-m", "results", cwd=up)
    _git("checkout", "-q", "main", cwd=up)
    work = tmp_path / "work"
    subprocess.run(["git", "clone", "-q", str(up), str(work)], check=True, capture_output=True)
    monkeypatch.setattr(datasrc, "REPO", work)
    monkeypatch.setattr(datasrc.datarepo, "name", lambda: "")
    monkeypatch.setattr(datasrc, "_REF", {})
    return work


def test_a_fresh_clone_gets_its_ledger_and_reports_from_the_results_branch(clone):
    out = datasrc.pull_results(clone)
    assert out["written"] == 3 and out["replaced"] == 0
    assert (clone / "research/autolab/ledger/ideas.jsonl").read_text().count("\n") == 2
    assert (clone / "research/autolab/reports/latest.json").read_text() == '{"v": "branch"}'
    assert datasrc.pull_results(clone)["written"] == 0            # a second pull changes nothing


def test_a_pull_never_loses_local_work(clone):
    led, rep = clone / "research/autolab/ledger", clone / "research/autolab/reports"
    led.mkdir(parents=True); rep.mkdir(parents=True)
    (led / "ideas.jsonl").write_text('{"a": 1}\n{"a": 2}\n{"a": 3}\n')         # a round appended and did not push
    (led / "idea_backlog.jsonl").write_text('{"id": "B1", "status": "DONE"}\n')  # hand edit, shorter than the branch
    (rep / "latest.json").write_text('{"v": "local, newer"}')
    out = datasrc.pull_results(clone)
    assert out["kept_local"] == 3 and out["replaced"] == 0
    assert (led / "ideas.jsonl").read_text().count("\n") == 3
    assert "DONE" in (led / "idea_backlog.jsonl").read_text()
    assert "local" in (rep / "latest.json").read_text()


def test_a_pull_updates_stale_local_copies(clone):
    led, rep = clone / "research/autolab/ledger", clone / "research/autolab/reports"
    led.mkdir(parents=True); rep.mkdir(parents=True)
    (led / "ideas.jsonl").write_text('{"a": 1}\n')                 # shorter than the branch: an older copy
    (rep / "latest.json").write_text('{"v": "old"}')
    old = time.time() - 30 * 86400
    os.utime(rep / "latest.json", (old, old))                      # last written long before the branch's commit
    out = datasrc.pull_results(clone)
    assert out["replaced"] == 2
    assert (led / "ideas.jsonl").read_text().count("\n") == 2
    assert (rep / "latest.json").read_text() == '{"v": "branch"}'


def test_reads_follow_the_one_setting(clone, monkeypatch):
    assert datasrc.repo_name() == datasrc.BOT_REPO and datasrc.remote() == "origin"
    assert datasrc.show("autolab-data", "research/autolab/reports/latest.json") == b'{"v": "branch"}'
    assert datasrc.ls("autolab-data", "research/autolab/ledger") == ["idea_backlog.jsonl", "ideas.jsonl"]
    assert datasrc.show("autolab-data", "no/such/file") is None and datasrc.show("no-such-branch", "x") is None
    monkeypatch.setattr(datasrc.datarepo, "name", lambda: "someone/some-data")
    assert datasrc.repo_name() == "someone/some-data"
    assert datasrc.remote() == "data"                              # the helper adds the remote on first use
    url = subprocess.run(["git", "-C", str(clone), "remote", "get-url", "data"], capture_output=True, text=True)
    assert url.stdout.strip() == "https://github.com/someone/some-data.git"


def test_inbox_check_finds_only_lines_not_yet_in_the_backlog():
    import inbox_check
    inboxes = {"a": [{"id": "W1"}, {"id": "W2"}, {"id": "W3"}], "b": None, "c": [{"id": None, "unreadable": "x"}]}
    backlog = '{"id": "B1", "source": "weekly review W1"}\n'
    new = inbox_check.new_lines(inboxes, backlog, aliases={"W3": "B9"})
    assert new == {"a": [{"id": "W2"}], "c": [{"id": None, "unreadable": "x"}]}       # unreadable source left out
    assert inbox_check._lines('{"id": "N1"}\n\nnot json\n') == [{"id": "N1"}, {"id": None, "unreadable": "not json"}]
