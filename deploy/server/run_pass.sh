#!/usr/bin/env bash
# One IBKR paper pass: refresh the code and the trading log, trade, then push the log (branch paper-log, folder ibkr/).
set -euo pipefail
BOT=/srv/tradebot/bot
LOG=/srv/tradebot/paper-log
# the server never edits code: always match GitHub main exactly
cd "$BOT" && { git fetch -q origin main && git reset -q --hard origin/main; } || echo "code update failed; using the current checkout"
logsync() {   # explicit refspec: "git pull --rebase origin paper-log" can fail with "Cannot rebase onto multiple branches"
  git fetch -q origin "+refs/heads/paper-log:refs/remotes/origin/paper-log" && git rebase -q origin/paper-log \
    || { git rebase --abort 2>/dev/null || true; return 1; }
}
cd "$LOG" && logsync || echo "log pull failed"
mkdir -p "$LOG/ibkr"
cd "$BOT"
status=0
"$BOT/.venv/bin/python" -m tradebot.paper.run --state "$LOG/ibkr" --broker ibkr || status=$?
cd "$LOG"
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
