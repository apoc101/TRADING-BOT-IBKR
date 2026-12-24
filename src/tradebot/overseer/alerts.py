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


def title(key: str) -> str:
    return f"Overseer alert: {key}"


def find_issue(s, repo: str, key: str) -> int | None:
    """The open overseer issue for this alert key, whichever side opened it."""
    r = s.get(f"{API}/repos/{repo}/issues", params={"state": "open", "labels": "overseer", "per_page": 100}, timeout=30)
    if r.status_code != 200:
        raise requests.RequestException(f"HTTP {r.status_code} listing issues")
    t = title(key)
    return next((i["number"] for i in r.json() if i["title"] == t or i["title"].startswith(t + " - ")), None)


def _alert_repo() -> tuple[str | None, str | None]:
    """Where alert issues go, and the token for it. The code repository is public and an alert names positions, so when
    the bot's data lives in its own private repository (DATA_REPO, set from config/data_repo.txt) the issues go there."""
    code, data = os.environ.get("GITHUB_REPOSITORY"), os.environ.get("DATA_REPO")
    if data and data != code:
        return data, os.environ.get("DATA_REPO_TOKEN")
    return code, os.environ.get("GITHUB_TOKEN")


def sync(open_alerts: dict[str, int], findings: list[dict], halt: dict, when: str, log=print,
         repo: str | None = None, token: str | None = None, session=None) -> dict[str, int]:
    """Open an issue for each new alert, close the ones that cleared. Returns the new key -> issue number map.
    Never raises: a failed alert must not stop the log being saved."""
    repo, token = repo or _alert_repo()[0], token or _alert_repo()[1]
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
            # "Overseer alert: <key> - ...": the server's alerts (sync_via_worker) use "Overseer alert: <key>", and each
            # side can find and close the other's issue by that start
            r = s.post(f"{API}/repos/{repo}/issues", json={"title": f"{title(key)} - {f['message'][:80]}", "body": body, "labels": ["overseer"]}, timeout=30)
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
            if not num:                                  # raised on the trading server: find it by its title
                num = find_issue(s, repo, key)
                if num is None:
                    out.pop(key)                         # nothing open any more
                    continue
            s.post(f"{API}/repos/{repo}/issues/{num}/comments", json={"body": note}, timeout=30)
            r = s.patch(f"{API}/repos/{repo}/issues/{num}", json={"state": "closed"}, timeout=30)
            if r.status_code in (200, 404, 410):
                out.pop(key)
            else:
                log(f"overseer: could not close issue {num}: HTTP {r.status_code}")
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
