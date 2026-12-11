# The Alpaca pass and post-day analysis on the trading server

Audit, 11 Dec 2026, approved by James. GitHub Actions minutes were on course to pass the free 2,000 a month around
18-23 Dec. Most of them go on the 15-minute Alpaca paper pass and the post-day analysis, so both move onto the OVH
server that already runs IB Gateway, the IBKR paper pass and the order-flow recorder. GitHub stays as the fallback.
These were agreed with the recorder thread, which looks after the server.

## Files

| File | What it does |
| --- | --- |
| `config/server_jobs.yaml` | The mode of each job (`pass`, `postday`): `off`, `shadow` or `primary`, plus a `start` date |
| `deploy/server/alpaca_jobs.sh` | One run of either job. It runs the same steps in the same order as `paper-trader.yml` / `post-day-analysis.yml` |
| `deploy/server/tradebot-alpaca-pass.{service,timer}` | The pass at :01/:16/:31/:46 from 09:00 to 15:46 New York, plus 15:54. Capped at 2 GB memory, 1.5 CPU, nice 5 |
| `deploy/server/tradebot-postday.{service,timer}` | Post-day at 16:20 New York. Capped at 3 GB, 1.5 CPU, nice 10. Done before the 20:45 backfill starts |
| `src/tradebot/serverjobs.py` | The mode, the "already done?" check, the run records and the heartbeat |
| `paper-log server/jobs/` | `status.json` (last run of each job), `runs.json` (the last 40 runs), `shadow/<date>.jsonl` (shadow runs' decisions) |

`sync.sh` installs and enables the units on its next deploy, so a merge is the deploy and nobody needs ssh. With a
job `off`, the timer still fires, but the script exits at once.

## Modes

- **off**: GitHub only, as before.
- **shadow** (the parallel days): GitHub trades and saves as before. The server also runs the job on a throwaway
  copy of the log (`/srv/tradebot/paper-log-shadow`, reset to GitHub's copy each run). Shadow runs never change
  anything:
  - No orders. `paper.run --shadow` uses `ShadowAlpaca`, which answers every write itself as "cancelled, nothing filled". Only reads reach Alpaca.
  - No saving of the copy.
  - No dashboard publish (the build goes to a local file only).
  - No overseer alerts.
  - No research-data push.
  Only the run's report is saved, to `server/jobs/`: step exit codes, how long it took, peak memory, and the decisions the pass made. Compare those with GitHub's for the same slot.
- **primary**: the server runs the job for real, on its own checkout (`/srv/tradebot/paper-log-jobs`).
  - It saves to paper-log like the workflows do.
  - It publishes the dashboard through the Worker (`POST /api/push/dashboard`).
  - It raises overseer alerts through the Worker (`POST /api/push/alert`, which starts the "Server alert" workflow with kind `overseer`).
  - It sends a heartbeat after every run (`POST /api/push/jobs`, kept in Worker KV `jobs`).

All three calls use the server's existing `IBKR_PUSH_TOKEN`, so the server needs no GitHub or Cloudflare token.

## Fallback, and never twice

- **Worker:** while the server's pass is `primary` and its last heartbeat is under 35 minutes old, the Worker doesn't start `paper-trader.yml` (see `serverCovers` in `worker.js`). Two missed passes and GitHub takes over again by itself. Post-day works the same way: if the server's pass is reporting and `postday` is `primary`, the Worker doesn't start `post-day-analysis.yml`.
- **GitHub's spare schedule:** it stands down for a job that is `primary`, via a gate step in `paper-trader.yml` and the gate job in `post-day-analysis.yml`. A run started by the Worker or by hand always goes ahead.
- **Server, before each run:** it checks whether GitHub already did this slot. For the pass, that means a `pass` or `premarket` event since the quarter hour, or 6 minutes back for 15:54. For post-day, today's date in `analysis/days_done.txt`. If so, it records a skipped run and stops.
- **Remaining overlap:** the two can still overlap only in the minute the server comes back after an outage. The overseer's broker-against-records check catches a double order.

## Git on the server

The server runs three writers to paper-log: `sync.sh` (every 10 minutes), `run_pass.sh` (the IBKR pass) and these jobs.

- `alpaca_jobs.sh` works in its own checkouts, never in the tree the other two share. Running a pass there would leave it dirty for minutes, and their rebases would fail.
- All three scripts take `/srv/tradebot/state/paperlog.lock` (flock, 120 s wait) around every fetch, rebase, commit and push. Each pushes with an explicit refspec, then a rebase, and up to 4 tries.
- A rebase that stops on `dashboard/data.json` keeps the run's own copy, as the workflows do.
- If a local commit won't replay for any other reason, it is dropped and the run notes `dropped_local_commit`. This stops the checkout getting stuck.

`/srv/tradebot/research-data` is a sparse, shallow checkout holding only `finra/` and `sec/shares.csv.gz`. It is used by:
- the daily IBKR borrow snapshot at the open;
- the nightly short-side top-up;
- the switcher and the news tracker, which read `sec/shares.csv.gz` (the workflows take it from `/tmp`).

## Cutover

1. Merge. On the first deploy, `sync.sh` installs and enables the timers. The config ships with both jobs on `shadow` from **Monday 14 Dec 2026**, after the server's weekend OS reboot.
2. After one clean shadow day, check `server/jobs/status.json`, `shadow/2026-12-14.jsonl` and `memory_peak_mb`. Every step should be 0, each pass should finish well inside 15 minutes, and the decisions should match GitHub's passes.
3. Change `pass: primary` (and `postday: primary`) in `config/server_jobs.yaml`. That one-line merge is the cutover.
4. Tell the recorder thread, so its 5-minute Worker health check can add a "pass stale" finding from KV `jobs` (or `server/jobs/status.json`).

Going back is the same edit, back to `shadow` or `off`.

## Notes

- Alerts raised by the GitHub overseer before the cutover are titled "Overseer alert: <message>". The server's are titled "Overseer alert: <key>". An alert that is already open at the switch therefore won't be closed by the server; close it by hand.
- The dashboard's "Recent runs" list comes from `server/jobs/runs.json` when the dashboard is built on the server, which has no GitHub token.
- The timers fire on weekdays only. Market holidays are left to the pass itself, which checks Alpaca's clock.
