# The overseer and the kill switch

The overseer is the sixth bot in the pipeline (crawler, setup, decision, executor, daily reviewer, overseer).
It watches the whole model, changes no trading rule and never trades. The one thing it may do alone is
switch **new** trades off. Only James switches them back on.

## When it runs

- After the bots on every 15-minute pass (a step in the "Paper trader" workflow).
- Once after the close (a step in the "Post-day analysis" workflow): the end-of-day check.

## What it checks

| Check | What it compares | If it fails |
| --- | --- | --- |
| Broker vs records | Alpaca's positions against the reclaim and squeeze bots' own position files | Seen twice in a row: alert and trading off |
| Never-trade list | Any holding in an excluded symbol (TJX) | Alert and trading off |
| Stops | Every open trade has a live stop order at the broker | Seen twice in a row: alert and trading off |
| Daily loss | Each sleeve's realised loss today against its balance at the day's start | 2%: shown on the dashboard. 4% (the limit has failed): alert and trading off |
| Missed runs | More than 40 minutes between checks in market hours; at the close, fewer than 80% of the day's passes | Alert |
| Errors | New errors in the bots' logs; a bot step that failed | Shown; alert after three checks in a row or a failed step |
| Stale inputs | News feed older than 45 minutes; today's scores file missing | Shown on the dashboard |

"Twice in a row" exists because a stop can fill in the seconds between a bot's pass and the check; the
bot records it on its next pass. Settings are in `config/overseer.yaml`.

## The kill switch

`control/halt.json` on the `paper-log` branch. While it says halted, the reclaim bot and the squeeze bot
log every would-be trade as skipped with the reason and open nothing. Open trades keep their stops and
timed exits. If the file cannot be read, the bots treat it as halted.

- **Dashboard**: Safety page, Overseer card, "Stop new trades" / "Switch trading back on". The button starts
  the "Bot control" workflow; it takes effect within about a minute.
- **GitHub**: Actions, "Bot control", Run workflow, choose halt or resume.
- **The overseer** sets it for the failures marked "trading off" above. It never clears it.

Every change is kept in `control/history.jsonl`.

## Alerts

Each alert opens a GitHub issue labelled `overseer` on this repo (one per problem, closed with a note
when the check passes again). GitHub emails the repo owner for new issues, so there is no mail password
to manage. Check that Watch is set to "All Activity" on the repo if no email arrives.

## Where it writes (branch `paper-log`)

- `overseer/latest.json`: the latest check (the dashboard reads it)
- `days/<date>/overseer.jsonl`: one line per check
- `overseer/state.json`: its own memory (streaks, open alerts)

## Limits to know

- It runs inside GitHub Actions. If GitHub stops running the workflows entirely, the overseer stops too;
  it reports the gap on the next run and at the end of the day, not during it. An outside watchdog comes
  with the always-on server (phase 5 of the pipeline plan).
- It does not close positions. A close-all button is a separate decision.

## Server health check (every 5 minutes)

Added 10 Dec 2026 after IB Gateway stayed down from midnight New York into the next afternoon unnoticed.

- **On the server** (`deploy/server/sync.sh`, every 10 min): if the Gateway's API port has been closed for 20+
  minutes outside IBKR's nightly reset (23:45-01:15 New York), it restarts `ibgateway` itself, at most once an hour.
- **Off the server** (dashboard Worker cron, every 5 min, all week, `serverHealth` in `dashboard/worker/worker.js`):
  reads the watcher's last snapshot (KV `ibkr`). Problems: `server_silent` (no snapshot for 20 min in recorder hours,
  50 min otherwise, 90 min around the nightly reset), `recorder_down` (not recording, disconnected or no tick for
  15 min, 04:10-20:00 New York weekdays), `competing_session` (a live IBKR login is taking the data).
- A problem that lasts two checks (~10 min) starts the "Server alert" workflow, which opens a GitHub issue labelled
  `server` (GitHub emails the owner). When the check passes again the issue is closed with a note. State in KV
  `health`, written only on a change.
- Email straight from the Worker (11 Dec): with the secrets `RESEND_API_KEY` and `ALERT_EMAIL` set (repo secrets, put
  on the Worker by "Deploy dashboard"), each alert and its all-clear is also emailed through Resend, using no
  GitHub Actions minutes. An alert counts as sent if either route works. Without a verified domain Resend only
  delivers to the address the Resend account was opened with, which is all this needs.
- Two more findings in regular hours: `recorder_thin` (under 100 quote rows a minute) and `recorder_few_names`
  (under 60 names streaming, or more than 15 refused for lack of data lines).
