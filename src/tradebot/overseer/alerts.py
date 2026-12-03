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
