#!/usr/bin/env bash
# The Alpaca paper pass (every 15 minutes) or the post-day analysis, on the trading server (docs/server-jobs.md).
# Started by tradebot-alpaca-pass.timer / tradebot-postday.timer, as user tradebot with /srv/tradebot/.env.
# The same steps, in the same order, as .github/workflows/paper-trader.yml and post-day-analysis.yml.
# config/server_jobs.yaml sets the mode of each job:
#   off      nothing happens.
#   shadow   the job runs on a throwaway copy of the log (paper-log-shadow, reset to GitHub's copy every run) with no
#            orders (paper.run --shadow: nothing but reads ever reaches Alpaca), no saving, no dashboard update, no
#            alerts and no research-data push. Only its report is saved, to paper-log server/jobs/.
#   primary  the job runs for real on its own checkout (paper-log-jobs) and saves to paper-log as the workflows do.
# Code: /srv/tradebot/bot, kept at GitHub main by sync.sh; this script never changes it.
# Git: own checkouts, so it never works in the tree that sync.sh and run_pass.sh share; the shared lock
# state/paperlog.lock is still held around every fetch, rebase, commit and push to paper-log.
set -uo pipefail
JOB=${1:?usage: alpaca_jobs.sh pass|postday}
ROOT=/srv/tradebot
BOT=$ROOT/bot
PY=$BOT/.venv/bin/python
JOBS=$ROOT/paper-log-jobs          # the real log (primary); every run's report is saved from here
SHADOW=$ROOT/paper-log-shadow      # throwaway copy for shadow runs
RD=$ROOT/research-data             # sparse checkout of branch research-data: finra/ and sec/shares.csv.gz
STATE=$ROOT/jobs_state
LOCK=$ROOT/state/paperlog.lock
mkdir -p "$STATE" "$ROOT/state" 2>/dev/null
[ -e "$LOCK" ] || touch "$LOCK" 2>/dev/null
[ -r "$LOCK" ] || { echo "no paper-log lock file ($LOCK)"; exit 1; }
exec 9<"$LOCK"                     # flock works on a read-only descriptor, whoever created the file
cd "$BOT" || exit 1
# Where the data branches (paper-log, research-data) live: deploy/server/data_remote.sh sets DATA_URL from
# config/data_repo.txt (the private data repository once it is named there) and offers data_point <checkout>,
# which moves an existing checkout's origin over. Without the helper, or with no repository named: this code
# repository, as before.
DATA_URL=""
# shellcheck disable=SC1091
[ -f "$BOT/deploy/server/data_remote.sh" ] && . "$BOT/deploy/server/data_remote.sh"
REPO=${DATA_URL:-$(git -C "$BOT" remote get-url origin)}
repoint() {   # repoint CHECKOUT [BRANCH] [reset]: under the lock; the job carries on either way
  declare -F data_point >/dev/null || return 0
  data_point "$@" >> "$LOGF" 2>&1 || echo "$1 stays on its old remote: ${DATA_PROBLEM:-unknown reason}" | tee -a "$LOGF"
  return 0
}
NYDATE=$(TZ=America/New_York date +%F)

MODE=$("$PY" -m tradebot.serverjobs mode "$JOB" 2>/dev/null || echo off)
[ "$MODE" = off ] && exit 0

# one Alpaca job at a time (a pass never overlaps the post-day run; a pass stuck behind one is skipped)
exec 8>"$STATE/alpaca_jobs.lock"
flock -w "$([ "$JOB" = postday ] && echo 1200 || echo 120)" 8 || { echo "another Alpaca job is still running; skipped"; exit 0; }

LOGF=$STATE/$JOB.log
[ -f "$LOGF" ] && [ "$(stat -c %s "$LOGF")" -gt 5000000 ] && mv "$LOGF" "$LOGF.1"
STARTED=$(date -u +%FT%TZ)
echo "== $STARTED $JOB ($MODE)" | tee -a "$LOGF"
declare -A ST
FAILNOTE=""

step() {   # step NAME SECONDS command...: runs it, logs it, keeps its exit status for the report
  local name=$1 secs=$2
  shift 2
  echo "-- $(date -u +%T) $name" >> "$LOGF"
  local out; out=$(mktemp)
  timeout "$secs" "$@" > "$out" 2>&1
  ST[$name]=$?
  cat "$out" >> "$LOGF"
  if [ "${ST[$name]}" != 0 ]; then
    echo "$name exited ${ST[$name]}" | tee -a "$LOGF"
    # the end of what a failed step printed goes into the run report, so a failure can be read without the server
    FAILNOTE+="${FAILNOTE:+ | }$name (${ST[$name]}): $(tail -c 400 "$out" | tr '\n\r\t' '   ' | tr -s ' ')"
  fi
  rm -f "$out"
  return "${ST[$name]}"
}
steps_json() {
  local k out="{" sep=""
  for k in "${!ST[@]}"; do out+="$sep\"$k\": ${ST[$k]}"; sep=", "; done
  echo "$out}"
}

# ---- git -----------------------------------------------------------------------------------------------------
ensure_log() {   # a paper-log checkout of our own
  [ -d "$1/.git" ] && return 0
  git clone -q --depth 50 --branch paper-log --single-branch "$REPO" "$1" || return 1
  git -C "$1" config user.name "trading-server"
  git -C "$1" config user.email "41898282+github-actions[bot]@users.noreply.github.com"
}
logsync() {   # explicit refspec (plain "git pull --rebase" can fail here); both the workflows and this script rewrite
              # dashboard/data.json, so a rebase that stops on that one file keeps ours ("theirs" during a rebase)
  # a rewritten history on GitHub: carry over only the commits not pushed yet (same as sync.sh)
  local ref=refs/remotes/origin/paper-log old
  old=$(git -C "$1" rev-parse -q --verify $ref)
  git -C "$1" fetch -q origin "+refs/heads/paper-log:$ref" || return 1
  if [ -n "$old" ] && ! git -C "$1" merge-base --is-ancestor "$old" $ref; then
    git -C "$1" rebase -q --onto $ref "$old" >/dev/null 2>&1 && return 0
  else
    git -C "$1" rebase -q $ref >/dev/null 2>&1 && return 0
  fi
  if git -C "$1" checkout --theirs dashboard/data.json 2>/dev/null && git -C "$1" add dashboard/data.json \
     && GIT_EDITOR=true git -C "$1" rebase --continue >/dev/null 2>&1; then
    return 0
  fi
  git -C "$1" rebase --abort 2>/dev/null
  return 1
}
prepare() {   # $1 checkout, $2 "reset" for a throwaway copy: start from GitHub's paper-log exactly
  ensure_log "$1" || return 1
  flock -w 120 9 || { echo "paper-log lock busy"; return 1; }
  if [ "${2:-}" = reset ]; then repoint "$1" paper-log reset; else repoint "$1" paper-log; fi
  git -C "$1" rebase --abort 2>/dev/null
  local ok=0
  if [ "${2:-}" = reset ]; then
    git -C "$1" reset -q --hard && git -C "$1" clean -fdq      # a throwaway copy: nothing in it is kept
    git -C "$1" fetch -q origin "+refs/heads/paper-log:refs/remotes/origin/paper-log" && git -C "$1" reset -q --hard origin/paper-log || ok=1
  else
    # records a run left behind when it was cut short (orders it placed are in them): keep them, never discard
    git -C "$1" add -A
    git -C "$1" diff --cached --quiet || { git -C "$1" commit -q -m "Paper log (server, saved after an interrupted run) $(date -u +%FT%H:%MZ)" \
      && echo "paper-log: saved what an interrupted run left behind" | tee -a "$LOGF"; }
  fi
  if [ "${2:-}" != reset ] && ! logsync "$1"; then
    # a local commit that will not replay (a conflict other than the dashboard file): drop it rather than stay stuck
    if git -C "$1" reset -q --hard origin/paper-log; then
      echo "paper-log: an unsaved local commit could not be replayed and was dropped" | tee -a "$LOGF"
      ST[dropped_local_commit]=1
    else
      ok=1
    fi
  fi
  flock -u 9
  return $ok
}
save() {   # $1 checkout, $2 commit message
  flock -w 120 9 || { echo "paper-log lock busy; not saved"; return 1; }
  local i ok=0
  git -C "$1" add -A
  if ! git -C "$1" diff --cached --quiet; then
    git -C "$1" commit -q -m "$2"
    ok=1
    for i in 1 2 3 4; do
      git -C "$1" push -q origin HEAD:paper-log && { ok=0; break; }
      logsync "$1" || sleep $((i * 5))
    done
    [ $ok = 0 ] || echo "could not save the log after 4 tries" | tee -a "$LOGF"
  fi
  flock -u 9
  return $ok
}
ensure_rd() {   # research-data, sparse: only what these jobs read or write
  if [ ! -d "$RD/.git" ]; then
    git clone -q --depth 1 --filter=blob:none --sparse --branch research-data --single-branch "$REPO" "$RD" || return 1
    git -C "$RD" sparse-checkout set --no-cone /finra/ /sec/shares.csv.gz || return 1
    git -C "$RD" config user.name "short-data"
    git -C "$RD" config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  fi
  repoint "$RD" research-data reset
  git -C "$RD" rebase --abort 2>/dev/null
  git -C "$RD" fetch -q --depth 1 origin "+refs/heads/research-data:refs/remotes/origin/research-data" \
    && git -C "$RD" reset -q --hard origin/research-data
}
rd_save() {   # $1 commit message
  git -C "$RD" add -A finra
  git -C "$RD" diff --cached --quiet && return 0
  git -C "$RD" commit -q -m "$1"
  local i
  for i in 1 2 3; do
    git -C "$RD" push -q origin HEAD:research-data && return 0
    # no --depth here: the rebase needs the commits between our shallow base and the new tip to find where it forked
    git -C "$RD" fetch -q origin "+refs/heads/research-data:refs/remotes/origin/research-data" \
      && git -C "$RD" rebase -q origin/research-data || { git -C "$RD" rebase --abort 2>/dev/null; sleep 5; }
  done
  return 1
}

# ---- the run ---------------------------------------------------------------------------------------------------
prepare "$JOBS" || { echo "could not prepare $JOBS" | tee -a "$LOGF"; exit 1; }
# 08:46 New York: a check-in before the first pass (git works, config read, heartbeat sent), so the Worker knows the
# server is doing the 09:01 pass. No trading step runs.
if [ "$JOB" = pass ] && [ "$(TZ=America/New_York date +%H%M)" -lt 0855 ]; then
  "$PY" -m tradebot.serverjobs record pass --state "$JOBS" --mode "$MODE" --started "$STARTED" --ran 0 --note "pre-open check-in"
  save "$JOBS" "server pre-open check-in $(date -u +%FT%H:%MZ)"
  exit 0
fi
if [ "$MODE" = primary ]; then
  LOG=$JOBS
  # GitHub (the fallback) may already have done this slot's job: never run it twice
  if why=$("$PY" -m tradebot.serverjobs covered "$JOB" --state "$LOG"); then
    echo "skipped: $why" | tee -a "$LOGF"
    "$PY" -m tradebot.serverjobs record "$JOB" --state "$JOBS" --mode "$MODE" --started "$STARTED" --ran 0 --note "$why"
    save "$JOBS" "server $JOB skipped $(date -u +%FT%H:%MZ)"
    exit 0
  fi
else
  LOG=$SHADOW
  prepare "$SHADOW" reset || { echo "could not prepare $SHADOW" | tee -a "$LOGF"; exit 1; }
  EVENTS=$SHADOW/days/$NYDATE/events.jsonl
  BEFORE=$( [ -f "$EVENTS" ] && wc -l < "$EVENTS" || echo 0)
fi
# cut short (systemd's time limit, a stop): save what this run wrote before going, as the workflows' "always" step does
if [ "$MODE" = primary ]; then
  trap 'echo "stopped; saving" | tee -a "$LOGF"; save "$LOG" "Paper log (server, run stopped) $(date -u +%FT%H:%MZ)"; exit 1' TERM INT
fi
# shadow runs send nothing out: no alerts, no heartbeat from the overseer, no dashboard
if [ "$MODE" = primary ]; then QUIET=(env); else QUIET=(env -u DASHBOARD_URL -u IBKR_PUSH_TOKEN -u GITHUB_TOKEN); fi

if [ "$JOB" = pass ]; then
  step crawler 120 "$PY" -m tradebot.crawler.run --state "$LOG"
  if [ "$MODE" = primary ]; then
    step trader 480 "$PY" -m tradebot.paper.run --state "$LOG"
  else
    step trader 480 "$PY" -m tradebot.paper.run --state "$LOG" --shadow
  fi
  TRADER_OUTCOME=$([ "${ST[trader]}" = 0 ] && echo success || echo failure)
  # the short book paper runner (fade book; Alpaca paper). Shadow: decisions only, no order leaves the server
  if [ "$MODE" = primary ]; then
    step shorts 120 "$PY" -m tradebot.shorts.run --state "$LOG"
  else
    step shorts 120 "$PY" -m tradebot.shorts.run --state "$LOG" --shadow
  fi
  # IBKR borrow fees and availability near the open, once a day (the movers lab's short research; records only)
  hm=$(TZ=America/New_York date +%H%M)
  if [ "$MODE" = primary ] && [ "$hm" -ge 0935 ] && [ "$(cat "$LOG/shortdata/open_snap.txt" 2>/dev/null)" != "$NYDATE" ]; then
    if ensure_rd && step borrow_open 180 "$PY" research/news_history/finra_backfill.py --update "$RD/finra" --parts ibkr --snap open \
       && rd_save "IBKR borrow open snapshot $NYDATE"; then
      mkdir -p "$LOG/shortdata" && echo "$NYDATE" > "$LOG/shortdata/open_snap.txt"
    fi
  fi
  step intraday 180 "$PY" -m tradebot.intraday.run --state "$LOG"
  step situations 30 "$PY" -m tradebot.situation.run --state "$LOG"
  step book_risk 30 "$PY" -m tradebot.risk.run --state "$LOG"
  step overseer 120 "${QUIET[@]}" TRADER_OUTCOME="$TRADER_OUTCOME" "$PY" -m tradebot.overseer.run --state "$LOG"
  OUTCOME=$TRADER_OUTCOME
else
  step overseer 180 "${QUIET[@]}" "$PY" -m tradebot.overseer.run --state "$LOG" --end-of-day
  step intraday 240 "$PY" -m tradebot.intraday.run --state "$LOG"
  step newslab 900 "$PY" -m tradebot.newslab.run --state "$LOG"
  step borrow 120 "$PY" -m tradebot.data.borrow --state "$LOG"
  ensure_rd >> "$LOGF" 2>&1 || echo "research-data checkout failed" | tee -a "$LOGF"
  if [ "$MODE" = primary ]; then
    step short_data 360 "$PY" research/news_history/finra_backfill.py --update "$RD/finra" --parts ibkr,shortint,shvol \
      && rd_save "Short-side data top-up $(date -u +%F) UTC (server)"
  fi
  step shadow_strategies 360 "$PY" -m tradebot.pipeline.shadow --state "$LOG"
  step switcher 600 env SEC_SHARES="$RD/sec/shares.csv.gz" "$PY" -m tradebot.pipeline.switcher --state "$LOG"
  step situations 60 "$PY" -m tradebot.situation.run --state "$LOG"
  step book_risk 180 "$PY" -m tradebot.risk.run --state "$LOG" --clusters
  # what the day's decisions would really have filled at, from the recorder's quotes (read-only on its files)
  step fill_sim 240 "$PY" -m tradebot.fillsim --day-dir "${ORDERFLOW_ROOT:-/srv/tradebot/orderflow}/$NYDATE" --state "$LOG"
  step tracker 360 "$PY" -m tradebot.newslab.tracker --state "$LOG" --sec-shares "$RD/sec/shares.csv.gz"
  step analyst 600 "$PY" -m tradebot.analyst.run --state "$LOG"
  OUTCOME=$([ "${ST[analyst]}" = 0 ] && echo success || echo failure)
fi

if [ "$MODE" = primary ]; then
  # the run list the dashboard shows, then the dashboard itself, then the report again with the dashboard's result
  "$PY" -m tradebot.serverjobs record "$JOB" --state "$LOG" --mode "$MODE" --outcome "$OUTCOME" --started "$STARTED" \
    --steps "$(steps_json)" --note "${FAILNOTE:0:1200}" --no-heartbeat
  step dashboard 120 env TRADER_OUTCOME="${TRADER_OUTCOME:-}" "$PY" -m tradebot.dashboard.build --state "$LOG" --publish
  "$PY" -m tradebot.serverjobs record "$JOB" --state "$LOG" --mode "$MODE" --outcome "$OUTCOME" --started "$STARTED" \
    --steps "$(steps_json)" --note "${FAILNOTE:0:1200}"
  save "$LOG" "$([ "$JOB" = pass ] && echo "Paper log" || echo "Post-day analysis") (server) $(date -u '+%Y-%m-%d %H:%M') UTC"
else
  step dashboard 120 "$PY" -m tradebot.dashboard.build --state "$LOG" --out "$STATE/shadow_dashboard.json"
  "$PY" -m tradebot.serverjobs record "$JOB" --state "$JOBS" --mode "$MODE" --outcome "$OUTCOME" --started "$STARTED" \
    --steps "$(steps_json)" --note "${FAILNOTE:0:1200}" --events "$EVENTS" --after "$BEFORE"
  save "$JOBS" "server $JOB shadow report $(date -u +%FT%H:%MZ)"
fi
echo "== $(date -u +%FT%TZ) $JOB done: $OUTCOME" | tee -a "$LOGF"
exit 0
