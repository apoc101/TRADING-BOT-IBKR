#!/usr/bin/env bash
# One IBKR paper pass: refresh the code and the trading log, trade, then push the log (branch paper-log, folder ibkr/).
set -euo pipefail
BOT=/srv/tradebot/bot
LOG=/srv/tradebot/paper-log
# the server never edits code: always match GitHub main exactly
cd "$BOT" && { git fetch -q origin main && git reset -q --hard origin/main; } || echo "code update failed; using the current checkout"
logsync() {   # explicit refspec: "git pull --rebase origin paper-log" can fail with "Cannot rebase onto multiple branches"
  # a rewritten history on GitHub: carry over only the commits not pushed yet (same as sync.sh)
  local ref=refs/remotes/origin/paper-log old
  old=$(git rev-parse -q --verify $ref || true)
  git fetch -q origin "+refs/heads/paper-log:$ref" || return 1
  if [ -n "$old" ] && ! git merge-base --is-ancestor "$old" $ref; then
    git rebase -q --onto $ref "$old" && return 0
    git rebase --abort 2>/dev/null || true; git update-ref $ref "$old"; return 1
  fi
  git rebase -q $ref || { git rebase --abort 2>/dev/null || true; return 1; }
}
# one lock around paper-log git work on this server (shared with sync.sh and alpaca_jobs.sh, docs/server-jobs.md)
L=/srv/tradebot/state/paperlog.lock
mkdir -p /srv/tradebot/state 2>/dev/null || true
[ -e "$L" ] || touch "$L" 2>/dev/null || true
[ -r "$L" ] || L=/dev/null           # never let the lock stop a pass
exec 9<"$L"
# where the data branches live (config/data_repo.txt); a checkout that cannot move yet stays where it is
. "$BOT/deploy/server/data_remote.sh" 2>/dev/null || data_point() { return 0; }
cd "$LOG" && { flock -w 120 9 && { data_point "$LOG" || echo "data remote: ${DATA_PROBLEM:-not moved}"; logsync; }; s=$?; flock -u 9; [ $s = 0 ]; } || echo "log pull failed"
mkdir -p "$LOG/ibkr"
cd "$BOT"
status=0
"$BOT/.venv/bin/python" -m tradebot.paper.run --state "$LOG/ibkr" --broker ibkr || status=$?
cd "$LOG"
flock -w 120 9 || echo "paper-log lock busy; pushing anyway"
git add ibkr
if ! git diff --cached --quiet; then
  git commit -q -m "IBKR paper pass $(date -u +%FT%H:%MZ)"
  for i in 1 2 3 4; do
    git push -q origin HEAD:paper-log && break
    logsync || sleep $((i * 5))
  done
fi
date -u +%FT%TZ > /srv/tradebot/last_pass.txt
exit $status
