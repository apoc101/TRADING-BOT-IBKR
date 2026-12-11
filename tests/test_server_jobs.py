"""The Alpaca pass and post-day analysis on the trading server (docs/server-jobs.md)."""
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


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_worker_stands_github_down_only_for_a_fresh_primary_server(tmp_path):
    src = (ROOT / "dashboard" / "worker" / "worker.js").read_text()
    (tmp_path / "w.mjs").write_text(src)
    js = """
import { serverCovers } from './w.mjs';
const now = Date.parse('2026-12-14T15:16:00Z');
const at = (m) => new Date(now - m * 60000).toISOString();
const j = (mode, m, pd = 'shadow') => ({ pass: { finished_at: at(m), modes: { pass: mode, postday: pd } } });
console.log(JSON.stringify([
  !!serverCovers(j('primary', 13), 'paper-trader.yml', now),
  !!serverCovers(j('primary', 40), 'paper-trader.yml', now),
  !!serverCovers(j('shadow', 13), 'paper-trader.yml', now),
  !!serverCovers(null, 'paper-trader.yml', now),
  !!serverCovers(j('primary', 13), 'post-day-analysis.yml', now),
  !!serverCovers(j('primary', 13, 'primary'), 'post-day-analysis.yml', now),
]));
"""
    (tmp_path / "t.mjs").write_text(js)
    out = subprocess.run(["node", str(tmp_path / "t.mjs")], capture_output=True, text=True, check=True).stdout
    assert json.loads(out) == [True, False, False, False, False, True]
