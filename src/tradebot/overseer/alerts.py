"""Raise the overseer's alerts as GitHub issues (label "overseer"): GitHub emails the repo owner for each
new issue, so no mail password is needed. One open issue per alert key; closed with a note once it clears."""
from __future__ import annotations

import os

import requests

API = "https://api.github.com"


def _session(token: str) -> requests.Session:
    s = requests.Session()
    s.headers.update({"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json",
                      "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "tradebot-overseer"})
    return s


def sync(open_alerts: dict[str, int], findings: list[dict], halt: dict, when: str, log=print,
         repo: str | None = None, token: str | None = None, session=None) -> dict[str, int]:
    """Open an issue for each new alert, close the ones that cleared. Returns the new key -> issue number map.
    Never raises: a failed alert must not stop the log being saved."""
    repo, token = repo or os.environ.get("GITHUB_REPOSITORY"), token or os.environ.get("GITHUB_TOKEN")
    out = dict(open_alerts)
    if not (repo and token) and session is None:
        if os.environ.get("DASHBOARD_URL") and os.environ.get("IBKR_PUSH_TOKEN"):
            return sync_via_worker(out, findings, halt, when, log)
        log("overseer: no GITHUB_TOKEN/GITHUB_REPOSITORY; alerts are in the log and dashboard only")
        return out
    s = session or _session(token)
    alerts = {f["key"]: f for f in findings if f["level"] == "alert"}
    still = {f["key"] for f in findings}
    for key, f in alerts.items():
        if key in out:
            continue
        body = (f"{f['message']}\n\nRaised {when} by the overseer.\n\n"
                + ("**New trades are switched off.** Open trades are still managed (stops and timed exits). "
                   "Switch trading back on from the dashboard or the \"Bot control\" workflow once you have looked.\n"
                   if f.get("halt") or halt.get("halted") else "Trading carries on; this is for your attention.\n"))
        try:
            r = s.post(f"{API}/repos/{repo}/issues", json={"title": f"Overseer alert: {f['message'][:90]}", "body": body, "labels": ["overseer"]}, timeout=30)
            if r.status_code == 201:
                out[key] = r.json()["number"]
            else:
                log(f"overseer: could not open an issue for {key}: HTTP {r.status_code} {r.text[:200]}")
        except requests.RequestException as e:
            log(f"overseer: could not open an issue for {key}: {e}")
    for key, num in list(out.items()):
        if key in still:
            continue
        try:
            note = f"Cleared at {when}: the check passes again."
            if halt.get("halted"):
                note += " New trades stay switched off until you switch them back on."
            s.post(f"{API}/repos/{repo}/issues/{num}/comments", json={"body": note}, timeout=30)
            s.patch(f"{API}/repos/{repo}/issues/{num}", json={"state": "closed"}, timeout=30)
            out.pop(key)
        except requests.RequestException as e:
            log(f"overseer: could not close issue {num}: {e}")
    return out


def _body(f: dict, halt: dict, when: str) -> str:
    return (f"{f['message']}\n\nRaised {when} by the overseer on the trading server. "
            + ("New trades are switched off; open trades are still managed. Switch trading back on from the dashboard "
               "or the Bot control workflow once you have looked." if f.get("halt") or halt.get("halted")
               else "Trading carries on; this is for your attention."))


def sync_via_worker(out: dict[str, int], findings: list[dict], halt: dict, when: str, log=print, post=None) -> dict[str, int]:
    """On the trading server there is no GitHub token: ask the dashboard Worker (POST /api/push/alert, the server's
    IBKR_PUSH_TOKEN) to start the "Server alert" workflow, which opens or closes an "Overseer alert: <key>" issue.
    The issue number isn't known here, so open alerts are kept as key -> 0."""
    url, tok = os.environ["DASHBOARD_URL"].rstrip("/"), os.environ["IBKR_PUSH_TOKEN"]
    post = post or requests.post

    def send(action: str, key: str, message: str = "") -> bool:
        try:
            r = post(f"{url}/api/push/alert", json={"action": action, "key": key, "message": message[:900], "kind": "overseer"},
                     headers={"Authorization": f"Bearer {tok}"}, timeout=30)
            if 200 <= r.status_code < 300:
                return True
            log(f"overseer: the Worker refused the {action} alert for {key}: HTTP {r.status_code} {r.text[:200]}")
        except requests.RequestException as e:
            log(f"overseer: could not reach the Worker for {key}: {e}")
        return False

    still = {f["key"] for f in findings}
    for f in findings:
        if f["level"] == "alert" and f["key"] not in out and send("open", f["key"], _body(f, halt, when)):
            out[f["key"]] = 0
    for key in [k for k in out if k not in still]:
        if send("close", key):
            out.pop(key)
    return out
