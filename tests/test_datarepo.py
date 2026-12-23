import subprocess

from tradebot.data import datarepo


def _git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)


def test_empty_setting_means_the_bot_repo(tmp_path, monkeypatch):
    monkeypatch.setattr(datarepo, "SETTING", tmp_path / "missing.txt")
    assert datarepo.name() == ""
    assert datarepo.remote(tmp_path) == "origin"
    f = tmp_path / "data_repo.txt"
    f.write_text("\n# comment only\n")
    monkeypatch.setattr(datarepo, "SETTING", f)
    assert datarepo.remote(tmp_path) == "origin"


def test_setting_adds_and_repoints_the_data_remote(tmp_path, monkeypatch):
    _git(tmp_path, "init", "-q")
    f = tmp_path / "data_repo.txt"
    f.write_text("someone/some-data\n")
    monkeypatch.setattr(datarepo, "SETTING", f)
    assert datarepo.remote(tmp_path) == "data"
    assert _git(tmp_path, "remote", "get-url", "data").stdout.strip() == "https://github.com/someone/some-data.git"
    f.write_text("someone/other-data\n")
    assert datarepo.remote(tmp_path) == "data"
    assert _git(tmp_path, "remote", "get-url", "data").stdout.strip() == "https://github.com/someone/other-data.git"


def test_local_follows_the_data_checkout(tmp_path, monkeypatch):
    monkeypatch.delenv("TRADEBOT_DATA_DIR", raising=False)
    assert datarepo.local("research/movers/ledger") == datarepo.REPO / "research/movers/ledger"
    monkeypatch.setenv("TRADEBOT_DATA_DIR", str(tmp_path))
    assert datarepo.local("research/movers/ledger") == tmp_path / "research/movers/ledger"
