"""The Alpaca pass and post-day analysis on the trading server (docs/server-jobs.md)."""
import os
import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from tradebot import serverjobs as sj

ROOT = Path(__file__).resolve().parents[1]
SERVER = ROOT / "deploy" / "server"


def ts(s):
    return pd.Timestamp(s, tz="America/New_York").tz_convert("UTC")


# --- config ------------------------------------------------------------------------------------------------------
def test_mode_reads_the_flat_config_and_waits_for_the_start_date(tmp_path):
    f = tmp_path / "c.yaml"
    f.write_text("# note\npass: primary   # comment\npostday: shadow\nstart: 2026-12-14\n")
    cfg = sj.read_config(f)
    assert sj.mode("pass", ts("2026-12-11 10:00"), cfg) == "off"
    assert sj.mode("pass", ts("2026-12-14 09:01"), cfg) == "primary"
    assert sj.mode("postday", ts("2026-12-14 16:20"), cfg) == "shadow"
    assert sj.mode("pass", ts("2026-12-14 10:00"), {"pass": "yes"}) == "off"
    assert sj.mode("pass", ts("2026-12-14 10:00"), {}) == "off"


def test_the_workflows_sed_reads_the_real_config_the_same_way():
    cfg = sj.read_config()
    for job in ("pass", "postday"):
        out = subprocess.run(["sed", "-n", rf"s/^{job}: *\([a-z]*\).*/\1/p", str(sj.CONFIG)], capture_output=True, text=True).stdout.strip()
        assert out == cfg[job] and out in sj.MODES
    for wf in ("paper-trader.yml", "post-day-analysis.yml"):
        assert "config/server_jobs.yaml" in (ROOT / ".github" / "workflows" / wf).read_text()


# --- never twice ---------------------------------------------------------------------------------------------------
def test_covered_spots_a_pass_github_already_ran_for_this_slot(tmp_path):
    d = tmp_path / "days" / "2026-12-14"
    d.mkdir(parents=True)
    (d / "events.jsonl").write_text("\n".join(json.dumps(e) for e in [
        {"time": "10:02:30", "kind": "pass"}, {"time": "10:16:40", "kind": "signal"}, {"time": "10:17:05", "kind": "pass"}]) + "\n")
    assert sj.covered("pass", tmp_path, ts("2026-12-14 10:16:10"))          # GitHub's 10:16 pass logged at 10:17:05
    assert sj.covered("pass", tmp_path, ts("2026-12-14 10:31:00")) is None   # nothing yet for the 10:30 slot
    assert sj.covered("pass", tmp_path, ts("2026-12-15 10:16:00")) is None   # another day
    # the 15:54 extra pass looks back 6 minutes, like the Worker
    assert sj.slot_start(ts("2026-12-14 15:54")) == ts("2026-12-14 15:48")
    assert sj.slot_start(ts("2026-12-14 15:46:20")) == ts("2026-12-14 15:45")


def test_covered_postday_uses_the_analysts_days_done(tmp_path):
    (tmp_path / "analysis").mkdir()
    (tmp_path / "analysis" / "days_done.txt").write_text("2026-12-11\n")
    assert sj.covered("postday", tmp_path, ts("2026-12-14 16:20")) is None
    (tmp_path / "analysis" / "days_done.txt").write_text("2026-12-11\n2026-12-14\n")
    assert "already done" in sj.covered("postday", tmp_path, ts("2026-12-14 16:20"))


# --- records and heartbeat -----------------------------------------------------------------------------------------
class Resp:
    def __init__(self, code=200):
        self.status_code, self.text = code, ""


def test_record_writes_status_runs_and_one_heartbeat(tmp_path, monkeypatch):
    monkeypatch.setenv("DASHBOARD_URL", "https://dash.example/")
    monkeypatch.setenv("IBKR_PUSH_TOKEN", "tok")
    sent = []
    post = lambda url, **kw: (sent.append((url, kw)), Resp())[1]
    now = ts("2026-12-14 10:03")
    sj.record("pass", tmp_path, "primary", "success", "2026-12-14T15:01:00Z", {"trader": 0}, now=now, post=post, beat=False)
    sj.record("pass", tmp_path, "primary", "failure", "2026-12-14T15:01:00Z", {"trader": 0, "dashboard": 1}, now=now, post=post)
    status = json.loads((tmp_path / "server" / "jobs" / "status.json").read_text())
    runs = json.loads((tmp_path / "server" / "jobs" / "runs.json").read_text())
    assert status["pass"]["steps"] == {"trader": 0, "dashboard": 1} and status["pass"]["duration_s"] == 120
    assert len(runs) == 1 and runs[0]["conclusion"] == "failure" and runs[0]["event"] == "server"
    assert len(sent) == 1 and sent[0][0] == "https://dash.example/api/push/jobs"
    assert sent[0][1]["json"]["job"] == "pass" and sent[0][1]["headers"]["Authorization"] == "Bearer tok"
    assert set(sent[0][1]["json"]["modes"]) == {"pass", "postday"}


def test_shadow_record_keeps_the_throwaway_runs_decisions(tmp_path, monkeypatch):
    monkeypatch.delenv("DASHBOARD_URL", raising=False)
    ev = tmp_path / "events.jsonl"
    ev.write_text("\n".join(json.dumps(e) for e in [
        {"time": "10:00:00", "kind": "pass"},
        {"time": "10:16:30", "kind": "signal", "symbol": "AAA", "decision": "skip", "why": "score", "extra": [1] * 50},
        {"time": "10:16:40", "kind": "dry_run_buy", "symbol": "BBB", "qty": 3},
        {"time": "10:16:41", "kind": "chatter"}]) + "\n")
    evs = sj.new_events(ev, 1)
    assert [e["kind"] for e in evs] == ["signal", "dry_run_buy"] and "extra" not in evs[0]
    sj.record("pass", tmp_path, "shadow", "success", "2026-12-14T15:16:00Z", {}, now=ts("2026-12-14 10:18"), events=evs)
    lines = (tmp_path / "server" / "jobs" / "shadow" / "2026-12-14.jsonl").read_text().splitlines()
    assert len(lines) == 1 and json.loads(lines[0])["events"][1]["symbol"] == "BBB"


# --- shadow runs never touch the account ----------------------------------------------------------------------------
def test_shadow_alpaca_sends_nothing_but_reads(monkeypatch):
    monkeypatch.setenv("APCA_API_KEY_ID", "k")
    monkeypatch.setenv("APCA_API_SECRET_KEY", "s")
    from tradebot.paper.alpaca import ShadowAlpaca
    a = ShadowAlpaca()
    seen = []

    def request(method, url, **kw):
        seen.append(method)
        assert method == "GET", "a shadow run sent a write to Alpaca"
        r = type("R", (), {"status_code": 200, "content": b"{}", "json": lambda self: {"is_open": True}})()
        return r
    monkeypatch.setattr(a.s, "request", request)
    o = a.submit(symbol="AAA", qty="5", side="sell", type="limit", limit_price="9.5")
    assert o["status"] == "canceled" and o["filled_qty"] == "0" and o["symbol"] == "AAA"
    assert a.wait_final(o["id"], 1)["status"] == "canceled"
    assert a.replace("real-stop-id", stop_price="9")["id"].startswith("shadow-")
    a.cancel("real-stop-id")
    assert a.clock() == {"is_open": True}
    assert seen == ["GET"]
    with pytest.raises(SystemExit):
        from tradebot.paper import run
        monkeypatch.setattr("sys.argv", ["run", "--shadow", "--broker", "ibkr"])
        run.main()


# --- dashboard and alerts without GitHub or Cloudflare tokens -------------------------------------------------------
def test_dashboard_publishes_through_the_worker_and_lists_server_runs(tmp_path, monkeypatch):
    from tradebot.dashboard import build
    for k in ("CLOUDFLARE_API_TOKEN", "CLOUDFLARE_ACCOUNT_ID", "GITHUB_TOKEN", "GITHUB_REPOSITORY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("DASHBOARD_URL", "https://dash.example")
    monkeypatch.setenv("IBKR_PUSH_TOKEN", "tok")
    sent = {}

    class R:
        def raise_for_status(self):
            pass
    monkeypatch.setattr(build.requests, "post", lambda url, **kw: (sent.update(url=url, **kw), R())[1])
    assert "via the Worker" in build.publish({"a": 1})
    assert sent["url"] == "https://dash.example/api/push/dashboard" and json.loads(sent["data"]) == {"a": 1}
    d = tmp_path / "server" / "jobs"
    d.mkdir(parents=True)
    (d / "runs.json").write_text(json.dumps([dict(id=1, job="pass", mode="primary", event="server"),
                                             dict(id=2, job="pass", mode="shadow"), dict(id=3, job="postday", mode="primary")]))
    assert [r["id"] for r in build.workflow_runs(state=tmp_path)] == [1]
    monkeypatch.delenv("DASHBOARD_URL")
    assert build.publish({}).startswith("skipped")


def test_overseer_alerts_go_through_the_worker_on_the_server(monkeypatch):
    from tradebot.overseer import alerts
    for k in ("GITHUB_TOKEN", "GITHUB_REPOSITORY"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv("DASHBOARD_URL", "https://dash.example")
    monkeypatch.setenv("IBKR_PUSH_TOKEN", "tok")
    sent = []
    monkeypatch.setattr(alerts.requests, "post", lambda url, **kw: (sent.append(kw["json"]), Resp())[1])
    f = [dict(key="mismatch", level="alert", message="Broker and records disagree", halt=True), dict(key="note", level="info", message="x")]
    out = alerts.sync({}, f, {"halted": True}, "10:05", log=lambda *_: None)
    assert out == {"mismatch": 0} and sent[0]["action"] == "open" and sent[0]["kind"] == "overseer"
    assert "switched off" in sent[0]["message"]
    out = alerts.sync(out, [], {}, "10:20", log=lambda *_: None)
    assert out == {} and sent[-1] == {"action": "close", "key": "mismatch", "message": "", "kind": "overseer"}


def test_github_overseer_closes_an_alert_the_server_opened(monkeypatch):
    from tradebot.overseer import alerts

    class S:
        def __init__(self):
            self.calls = []

        def get(self, url, **kw):
            self.calls.append(("get", url))
            return type("R", (), {"status_code": 200, "json": lambda _: [
                {"number": 7, "title": "Overseer alert: other"}, {"number": 9, "title": "Overseer alert: mismatch"}]})()

        def post(self, url, **kw):
            self.calls.append(("post", url, kw.get("json", {}).get("title")))
            return type("R", (), {"status_code": 201, "json": lambda _: {"number": 11}})()

        def patch(self, url, **kw):
            self.calls.append(("patch", url))
            return type("R", (), {"status_code": 200})()
    s = S()
    out = alerts.sync({"mismatch": 0}, [dict(key="stale", level="alert", message="Data is old")], {}, "10:00",
                      log=lambda *_: None, repo="o/r", token="t", session=s)
    assert out == {"stale": 11}
    assert ("post", "https://api.github.com/repos/o/r/issues", "Overseer alert: stale - Data is old") in s.calls
    assert ("patch", "https://api.github.com/repos/o/r/issues/9") in s.calls


# --- the server files -------------------------------------------------------------------------------------------------
def test_server_scripts_parse_and_units_are_capped_and_installed():
    for sh in ("alpaca_jobs.sh", "sync.sh", "run_pass.sh"):
        subprocess.run(["bash", "-n", str(SERVER / sh)], check=True)
    assert (SERVER / "alpaca_jobs.sh").stat().st_mode & 0o111
    for t in ("tradebot-alpaca-pass.timer", "tradebot-postday.timer"):
        txt = (SERVER / t).read_text()
        assert "America/New_York" in txt and "Persistent=false" in txt
    for s, mem in (("tradebot-alpaca-pass.service", "MemoryMax=2G"), ("tradebot-postday.service", "MemoryMax=3G")):
        txt = (SERVER / s).read_text()
        assert mem in txt and "User=tradebot" in txt and "EnvironmentFile=/srv/tradebot/.env" in txt and "Nice=" in txt
    sync = (SERVER / "sync.sh").read_text()
    assert "*tradebot-alpaca-pass*" in sync and "tradebot-postday.timer" in sync and "paperlog.lock" in sync
    assert "paperlog.lock" in (SERVER / "run_pass.sh").read_text()
    job = (SERVER / "alpaca_jobs.sh").read_text()
    assert "paper.run --state \"$LOG\" --shadow" in job and "flock -w 120 9" in job


def _shell_function(script, name):
    """A function's source, lifted out of a server script so it can run on its own."""
    lines = (SERVER / script).read_text().splitlines()
    i = next(k for k, x in enumerate(lines) if x.startswith(f"{name}() {{"))
    if lines[i].endswith("}"):
        return lines[i]
    return "\n".join(lines[i:next(k for k in range(i, len(lines)) if lines[k] == "}") + 1])


def test_published_server_logs_hide_account_numbers_and_the_server_name():
    # made-up values: the repository is public
    text = ("dialog: DUX000111 Trader Workstation Configuration\nDec 23 vps-0a1b2c3d python[1]: U0001112 and DU000111\n"
            "at vps-0a1b2c3d.vps.example.net and myhost\nStock(conId=902535773, symbol='UNH') ERROR 10197 DURN\n")
    out = subprocess.run(["bash", "-c", "HOST_RE=myhost\n" + _shell_function("sync.sh", "mask") + "\nmask"],
                         input=text, capture_output=True, text=True, check=True).stdout
    assert out == ("dialog: <account> Trader Workstation Configuration\nDec 23 <server> python[1]: <account> and <account>\n"
                   "at <server> and <server>\nStock(conId=902535773, symbol='UNH') ERROR 10197 DURN\n")
    sync = (SERVER / "sync.sh").read_text()
    for f in ("gateway_log", "backfill_log", "server_log"):
        assert f"| mask > /tmp/{f}.txt" in sync


@pytest.mark.parametrize("script", ["sync.sh", "run_pass.sh", "alpaca_jobs.sh"])
def test_log_sync_follows_a_rewritten_history_and_keeps_unpushed_commits(tmp_path, script):
    def git(d, *a):
        return subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                              check=True, capture_output=True, text=True).stdout.strip()

    def commit(d, name, text):
        (d / name).write_text(text)
        git(d, "add", "-A")
        git(d, "commit", "-q", "-m", f"{name} {text}")

    remote, seed, server = tmp_path / "r.git", tmp_path / "seed", tmp_path / "server"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "paper-log", str(seed)], check=True)
    commit(seed, "base", "1")
    base = git(seed, "rev-parse", "HEAD")
    commit(seed, "log", "secret 1")
    commit(seed, "log", "secret 2")
    git(seed, "push", "-q", str(remote), "paper-log")
    subprocess.run(["git", "clone", "-q", "-b", "paper-log", str(remote), str(server)], check=True)
    git(server, "config", "user.name", "s"), git(server, "config", "user.email", "s@example.com")
    commit(server, "trades", "unpushed")
    git(seed, "reset", "-q", "--hard", base)                  # the same history, rewritten
    commit(seed, "log", "masked 1")
    commit(seed, "log", "masked 2")
    git(seed, "push", "-q", "-f", str(remote), "paper-log")
    call = f'asbot() {{ "$@"; }}\nLOG={server}\ncd {server}\n{_shell_function(script, "logsync")}\nlogsync {server}'
    for _ in range(2):                                         # the second sync is an ordinary one
        subprocess.run(["bash", "-c", call], check=True)
        assert (server / "log").read_text() == "masked 2" and (server / "trades").read_text() == "unpushed"
        assert "secret" not in git(server, "log", "-p", "HEAD")
        assert git(server, "rev-list", "--count", "origin/paper-log..HEAD") == "1"


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_worker_stands_github_down_only_for_a_primary_server_that_is_reporting(tmp_path):
    src = (ROOT / "dashboard" / "worker" / "worker.js").read_text()
    (tmp_path / "w.mjs").write_text(src)
    js = """
import { serverCovers } from './w.mjs';
const T = (iso) => Date.parse(iso);
const at = (now, m) => new Date(now - m * 60000).toISOString();
const pass = (now, m, mode = 'primary', pd = 'primary') => ({ finished_at: at(now, m), modes: { pass: mode, postday: pd } });
const P = 'paper-trader.yml', D = 'post-day-analysis.yml';
const n1 = T('2026-12-14T15:16:00Z');                // 10:16 New York
const n2 = T('2026-12-14T14:01:00Z');                // 09:01, after the 08:46 check-in
const w20 = T('2026-12-14T20:20:00Z');               // 15:20 New York (winter's early post-day cron)
const w21 = T('2026-12-14T21:20:00Z');               // 16:20 New York
const w22 = T('2026-12-14T22:20:00Z');               // 17:20 New York (late check)
console.log(JSON.stringify([
  !!serverCovers({ pass: pass(n1, 14) }, P, n1),                                   // previous slot reported
  !!serverCovers({ pass: pass(n1, 30) }, P, n1),                                   // missed a pass: GitHub runs
  !!serverCovers({ pass: pass(n1, 14, 'shadow') }, P, n1),                         // shadow never stands GitHub down
  !!serverCovers(null, P, n1),
  !!serverCovers({ pass: pass(n2, 15) }, P, n2),                                   // first pass of the day
  !!serverCovers({ pass: pass(w20, 4) }, D, w20),                                  // too early: server runs it at 16:20
  !!serverCovers({ pass: pass(w21, 26) }, D, w21),                                 // server starting it now
  !!serverCovers({ pass: pass(w22, 86), postday: { finished_at: at(w22, 50), outcome: 'success', modes: { pass: 'primary', postday: 'primary' } } }, D, w22),
  !!serverCovers({ pass: pass(w22, 86), postday: { finished_at: at(w22, 50), outcome: 'failure', modes: { pass: 'primary', postday: 'primary' } } }, D, w22),
  !!serverCovers({ pass: pass(w22, 86) }, D, w22),                                 // server's post-day never came
  !!serverCovers({ pass: pass(w22, 86, 'primary', 'shadow') }, D, w22, true),      // late check only when primary
  !!serverCovers({ pass: pass(w21, 26, 'primary', 'shadow') }, D, w21),            // post-day not primary: GitHub runs
]));
"""
    (tmp_path / "t.mjs").write_text(js)
    out = subprocess.run(["node", str(tmp_path / "t.mjs")], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == [True, False, False, False, True, True, True, True, False, False, True, False]


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_worker_health_findings_for_jobs_silence_minutes_and_backup(tmp_path):
    src = (ROOT / "dashboard" / "worker" / "worker.js").read_text()
    (tmp_path / "w.mjs").write_text(src)
    js = """
import * as W from './w.mjs';
const t = (s) => Date.parse(s); const iso = (ms) => new Date(ms).toISOString();
const now = t("2026-12-14T16:00:00Z"); // Mon 11:00 NY
const rec = { state: "recording", connected: true, last_tick_age_s: 1, l1_rows_per_min: 2000, streaming: 68, status_age_s: 5 };
const snap = (ageMin, extra = {}) => ({ at: iso(now - ageMin * 60000), us_hours: true, recorder: rec, server: {}, ...extra });
const jobs = (passAge, mode = "primary", pd = null) => ({ pass: { modes: { pass: mode, postday: mode }, finished_at: iso(now - passAge * 60000), ran: true, outcome: "success" }, ...(pd ? { postday: pd } : {}) });
const k = (x) => Object.keys(x).join(",") || "-";
const eve = t("2026-12-14T23:30:00Z"); // 18:30 NY
console.log(JSON.stringify([
  k(W.healthFindings(snap(2), now, { jobs: jobs(5) })),
  k(W.healthFindings(snap(16), now)),
  k(W.healthFindings({ ...snap(16), us_hours: false }, now)),
  k(W.healthFindings(snap(25), now)),
  k(W.healthFindings(snap(2), now, { jobs: jobs(40) })),
  k(W.healthFindings(snap(2), now, { jobs: jobs(40, "shadow") })),
  k(W.jobFindings({ pass: { modes: { pass: "primary" }, finished_at: iso(now - 60000), ran: true, outcome: "failure" } }, now)),
  k(W.jobFindings({ pass: { modes: { pass: "primary", postday: "primary" }, finished_at: iso(eve - 3 * 3600000) } }, eve)),
  k(W.jobFindings({ pass: { modes: { pass: "primary", postday: "primary" }, finished_at: iso(eve - 3 * 3600000) }, postday: { finished_at: iso(eve - 3600000), ran: true, outcome: "success" } }, eve)),
  k(W.jobFindings(jobs(4000), t("2026-12-12T16:00:00Z"))),
  k(W.usageFindings({ minutes: 1850 })), k(W.usageFindings({ minutes: 900 })), k(W.usageFindings({ minutes: null })),
  W.actionsMinutes({ usageItems: [{ product: "Actions", unitType: "Minutes", quantity: 700.4 }, { product: "actions", unitType: "minutes", quantity: 90 }, { product: "Actions", unitType: "GigabyteHours", quantity: 5 }, { product: "Copilot", unitType: "Minutes", quantity: 9 }] }),
  k(W.healthFindings(snap(2, { server: { restore: { ok: false, day: "2026-11-01", problems: ["l1.parquet: unreadable"] } } }), now))
]));
"""
    (tmp_path / "t.mjs").write_text(js)
    out = subprocess.run(["node", str(tmp_path / "t.mjs")], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == ["-", "server_silent", "-", "server_silent", "pass_stale", "-", "pass_failing", "postday_missing",
                               "-", "-", "actions_minutes", "-", "-", 790, "backup_restore_failed"]


def test_data_remote_helper_moves_a_shallow_checkout_only_when_safe(tmp_path):
    """config/data_repo.txt decides where paper-log is pushed; a shallow checkout moves only once the data repository
    shares a commit with it, and an empty setting means the code repository, as before."""
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null"}
    git = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, env=env, check=True, capture_output=True, text=True)
    code = tmp_path / "code.git"
    git("init", "-q", "--bare", str(code))
    w = tmp_path / "w"
    git("clone", "-q", str(code), str(w))
    (w / "config").mkdir()
    (w / "config" / "data_repo.txt").write_text("# comment only\n")
    git("add", "-A", cwd=w); git("commit", "-qm", "code", cwd=w); git("push", "-q", "origin", "HEAD:main", cwd=w)
    git("checkout", "-q", "--orphan", "paper-log", cwd=w)
    for i in range(4):
        (w / "log.txt").write_text(str(i)); git("add", "-A", cwd=w); git("commit", "-qm", f"log {i}", cwd=w)
    git("push", "-q", "origin", "paper-log", cwd=w)
    bot = tmp_path / "bot"
    git("clone", "-q", "--branch", "main", f"file://{code}", str(bot))
    log = tmp_path / "paper-log"
    git("clone", "-q", "--depth", "2", "--branch", "paper-log", "--single-branch", f"file://{code}", str(log))
    data = tmp_path / "o" / "data.git"
    data.parent.mkdir()
    git("init", "-q", "--bare", str(data))

    def helper(cmd):
        r = subprocess.run(["bash", "-euc", f'BOT={bot}; . {SERVER}/data_remote.sh; {cmd}'], env={
            **env, "DATA_REMOTE_BASE": f"file://{tmp_path}/"}, capture_output=True, text=True)
        return r.returncode, r.stdout.strip()

    # empty setting: nothing changes
    assert helper(f'data_point {log}; echo "[$DATA_REPO]" $(data_where {log})') == (0, "[] bot")
    (bot / "config" / "data_repo.txt").write_text("# where the data lives\no/data\n")
    # the data repository has no such branch yet: stay, and say why
    rc, out = helper(f'data_point {log} || echo "$DATA_PROBLEM"; data_where {log}')
    assert "cannot read branch paper-log" in out and out.endswith("bot")
    # seeded with unrelated history: still refused (a rebase could not work); a throwaway checkout may move
    o = tmp_path / "other"
    git("init", "-q", str(o)); (o / "x").write_text("x"); git("add", "-A", cwd=o); git("commit", "-qm", "x", cwd=o)
    git("push", "-q", str(data), "HEAD:paper-log", cwd=o)
    rc, out = helper(f'data_point {log} || echo "$DATA_PROBLEM"; data_where {log}')
    assert "shares no commit" in out and out.endswith("bot")
    # seeded from the full mirror, one commit ahead of the server (someone else pushed): moves, and a rebase + push works
    (w / "log.txt").write_text("ahead"); git("add", "-A", cwd=w); git("commit", "-qm", "ahead", cwd=w)
    git("push", "-q", "-f", str(data), "paper-log:paper-log", cwd=w)
    assert helper(f'data_point {log}; data_where {log}') == (0, "data")
    git("fetch", "-q", "origin", "+refs/heads/paper-log:refs/remotes/origin/paper-log", cwd=log)
    git("rebase", "-q", "origin/paper-log", cwd=log)
    (log / "server.txt").write_text("s"); git("add", "-A", cwd=log); git("commit", "-qm", "server", cwd=log)
    git("push", "-q", "origin", "HEAD:paper-log", cwd=log)
    assert "server" in git("log", "--format=%s", "-1", "paper-log", cwd=data).stdout
    assert helper(f'data_point {log}; data_where {log}') == (0, "data")     # already there: nothing to do


def _logsync(script: str) -> str:
    """The logsync function of a server script, as written."""
    lines = (SERVER / script).read_text().splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.startswith("logsync() {"))
    j = next(k for k in range(i, len(lines)) if lines[k] == "}")
    return "\n".join(lines[i:j + 1])


@pytest.mark.parametrize("script,call", [("sync.sh", "logsync"), ("run_pass.sh", "logsync"),
                                         ("alpaca_jobs.sh", 'logsync "$LOG"')])
def test_nothing_is_lost_when_the_old_remote_is_ahead_of_the_seed_at_the_switch(tmp_path, script, call):
    """The data repository is seeded, then the old remote gets more commits before the server switches. Those commits
    and the server's own unpushed one must all arrive in the data repository, through each script's real logsync."""
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null"}
    git = lambda *a, cwd=None: subprocess.run(["git", *a], cwd=cwd, env=env, check=True, capture_output=True, text=True)
    code = tmp_path / "code.git"
    git("init", "-q", "--bare", str(code))
    w = tmp_path / "w"
    git("clone", "-q", str(code), str(w))
    (w / "config").mkdir()
    (w / "config" / "data_repo.txt").write_text("o/data\n")
    git("add", "-A", cwd=w); git("commit", "-qm", "code", cwd=w); git("push", "-q", "origin", "HEAD:main", cwd=w)
    git("checkout", "-q", "--orphan", "paper-log", cwd=w)
    git("rm", "-rqf", ".", cwd=w)

    def old_remote_commit(name):
        (w / f"{name}.txt").write_text(name); git("add", "-A", cwd=w); git("commit", "-qm", name, cwd=w)
        git("push", "-q", "origin", "paper-log", cwd=w)
    for i in range(5):
        old_remote_commit(f"before{i}")
    data = tmp_path / "o" / "data.git"
    data.parent.mkdir()
    git("init", "-q", "--bare", str(data))
    git("push", "-q", str(data), "paper-log:paper-log", cwd=w)             # the seed (full history)
    for i in range(3):
        old_remote_commit(f"after_seed{i}")                                 # the old remote moves on
    bot = tmp_path / "bot"
    git("clone", "-q", "--branch", "main", f"file://{code}", str(bot))
    log = tmp_path / "paper-log"                                            # shallow, up to date with the OLD remote
    git("clone", "-q", "--depth", "6", "--branch", "paper-log", "--single-branch", f"file://{code}", str(log))
    (log / "unpushed.txt").write_text("u"); git("add", "-A", cwd=log); git("commit", "-qm", "unpushed", cwd=log)
    sh = f'''set -u
BOT={bot}; LOG={log}; asbot() {{ "$@"; }}
. {SERVER}/data_remote.sh
{_logsync(script)}
cd "$LOG"
data_point "$LOG" || {{ echo "not moved: $DATA_PROBLEM"; exit 1; }}
{call} || {{ echo "logsync failed"; exit 1; }}
git push -q origin HEAD:paper-log
'''
    r = subprocess.run(["bash", "-c", sh], env={**env, "DATA_REMOTE_BASE": f"file://{tmp_path}/"},
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    got = git("log", "--format=%s", "paper-log", cwd=data).stdout.split()
    assert got == ["unpushed", "after_seed2", "after_seed1", "after_seed0"] + [f"before{i}" for i in (4, 3, 2, 1, 0)]


def test_alerts_go_to_the_data_repository_when_one_is_named(monkeypatch):
    from tradebot.overseer import alerts
    monkeypatch.setenv("GITHUB_REPOSITORY", "me/code")
    monkeypatch.setenv("GITHUB_TOKEN", "code-token")
    monkeypatch.delenv("DATA_REPO", raising=False)
    assert alerts._alert_repo() == ("me/code", "code-token")
    monkeypatch.setenv("DATA_REPO", "me/code")                    # the same repository: nothing changes
    assert alerts._alert_repo() == ("me/code", "code-token")
    monkeypatch.setenv("DATA_REPO", "me/data")
    monkeypatch.setenv("DATA_REPO_TOKEN", "data-token")
    assert alerts._alert_repo() == ("me/data", "data-token")


def test_public_workflows_keep_bot_output_out_of_the_job_log():
    """The code repository is public: no bot step may print to the job log or the job summary, and the data
    branches are reached through the "data" remote only."""
    import re
    wf = ROOT / ".github" / "workflows"
    for name in ("paper-trader", "post-day-analysis", "switcher-run", "intraday-patterns", "news-tracker-seed", "bot-control"):
        src = (wf / f"{name}.yml").read_text()
        assert "data_remote.sh" in src, name
        assert not re.search(r"origin (paper-log|research-data)", src), name
        for line in src.splitlines():
            if re.search(r"python (-m tradebot\.|research/)", line) and "--kv-id" not in line:
                assert "quiet.sh" in line, f"{name}: {line.strip()}"
            if "GITHUB_STEP_SUMMARY" in line:
                assert "Skipped:" in line, f"{name}: {line.strip()}"
