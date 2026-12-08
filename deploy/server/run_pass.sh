#!/usr/bin/env bash
# One IBKR paper pass: refresh the code and the trading log, trade, then push the log (branch paper-log, folder ibkr/).
set -euo pipefail
BOT=/srv/tradebot/bot
LOG=/srv/tradebot/paper-log
cd "$BOT" && git pull -q --ff-only origin main || echo "code pull failed; using the current checkout"
cd "$LOG" && git pull -q --rebase origin paper-log || { git rebase --abort 2>/dev/null || true; echo "log pull failed"; }
mkdir -p "$LOG/ibkr"
cd "$BOT"
status=0
"$BOT/.venv/bin/python" -m tradebot.paper.run --state "$LOG/ibkr" --broker ibkr || status=$?
cd "$LOG"
git add ibkr
if ! git diff --cached --quiet; then
  git commit -q -m "IBKR paper pass $(date -u +%FT%H:%MZ)"
  for i in 1 2 3 4; do
    git push -q origin paper-log && break
    git pull -q --rebase origin paper-log || { git rebase --abort; sleep $((i * 5)); }
  done
fi
date -u +%FT%TZ > /srv/tradebot/last_pass.txt
exit $status
