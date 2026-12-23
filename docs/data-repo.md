# Code here, data in a private repository

This repository holds the code and is public. The bot's records live on three branches (`paper-log`,
`research-data`, `autolab-data`). `config/data_repo.txt` names the repository that holds them, as `owner/name` on
one line. While it names nothing, the branches are read from and written to this repository, as before.

## What reads the setting

| Where | How |
|---|---|
| Workflows | `.github/scripts/data_remote.sh`, run once after the code checkout. It adds the git remote `data` and every step fetches from and pushes to `data`, never `origin`, for those branches. A separate data repository is reached with the secret `DATA_REPO_TOKEN` (a fine-grained token for that repository only: Contents and Issues, read and write). |
| Trading server | `deploy/server/data_remote.sh` sets `DATA_URL` and offers `data_point <checkout> [branch] [reset]`, which moves an existing checkout's `origin` over. `alpaca_jobs.sh` uses both. The server reaches the data repository with its own deploy key. |
| Alerts | The overseer (`src/tradebot/overseer/alerts.py`) and the "Server alert" workflow open their GitHub issues on the data repository, because an alert names positions. |

## Nothing about trades in public

Anyone can read this repository's job logs, job summaries, pull requests, commit messages and issues.

- Every bot step in a workflow runs through `.github/scripts/quiet.sh NAME command...`. The public log gets one
  line per step: its name, how many lines it wrote and, on a failure, the exit status and the kind of error. The
  output itself goes to `logs/actions/<New York date>/<workflow>-<HHMM>.log` on `paper-log` (last 400 lines of
  each step, two weeks of days).
- No workflow writes results to the job summary. Only "Skipped: ..." lines and deploy messages go there.
- "Server alert" hides its message input before the step that uses it starts.
- `tests/test_server_jobs.py` fails if a workflow step runs a bot module without `quiet.sh`, writes results to the
  summary, or reaches a data branch through `origin`.
- Pull request text, commit messages and comments are written by people and threads: keep positions, account
  details and server details out of them.

## Switching over

1. Create the private repository and copy the three branches into it.
2. Add the secret `DATA_REPO_TOKEN` here, and the server's deploy key there.
3. Commit the repository's name to `config/data_repo.txt`. Workflows use it from their next run, and the server
   from its next sync.
