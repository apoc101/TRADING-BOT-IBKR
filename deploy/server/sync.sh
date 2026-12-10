#!/usr/bin/env bash
# Hands-off server upkeep, every 10 minutes (tradebot-sync.timer). Runs as root. Nothing here needs James's PC.
#  1. Deploy: when GitHub main has moved since the last deploy, match it, reinstall Python deps if pyproject changed,
#     reinstall changed systemd units, and restart the services whose code changed. The recorder is restarted
#     only before 09:15 or after 20:05 New York (never in regular hours; a brief premarket gap is accepted). IB Gateway is never restarted here.
#  2. Report: copy a status snapshot (services, versions, recorder heartbeat, backup, backfill, tape reports) to
#     branch paper-log, folder server/, so Claude and the dashboard can see the server from GitHub alone.
#     Also the hourly order-flow features the intraday pattern engine reads (server/intraday_tape/, tape.py).
set -uo pipefail
ROOT=/srv/tradebot
BOT=$ROOT/bot
LOG=$ROOT/paper-log
OF=$ROOT/orderflow
STATE=$ROOT/deploy_state
mkdir -p "$STATE"
asbot() { sudo -u tradebot "$@"; }
now_ny() { TZ=America/New_York date +%H%M; }

# ---- 1. deploy -------------------------------------------------------------------------------------------------
asbot git -C "$BOT" fetch -q origin main || echo "fetch failed"
new=$(asbot git -C "$BOT" rev-parse origin/main 2>/dev/null || echo "")
old=$(cat "$STATE/deployed" 2>/dev/null || asbot git -C "$BOT" rev-parse HEAD)
if [ -n "$new" ] && [ "$new" != "$old" ]; then
  changed=$(asbot git -C "$BOT" diff --name-only "$old" "$new" 2>/dev/null || echo "ALL")
  asbot git -C "$BOT" reset -q --hard "$new"
  echo "$changed" | grep -qE '^pyproject.toml$|^ALL$' && asbot "$BOT/.venv/bin/pip" install -q -e "$BOT[orderflow]"
  for u in deploy/recorder/*.service deploy/recorder/*.timer deploy/server/tradebot-*.service deploy/server/tradebot-*.timer; do
    inst=0
    echo "$changed" | grep -qxF "$u" && [ -f "/etc/systemd/system/$(basename "$u")" ] && inst=1
    [[ "$u" == *backfill* || "$u" == *sync* ]] && [ ! -f "/etc/systemd/system/$(basename "$u")" ] && inst=1
    if [ $inst = 1 ]; then
      install -m 644 "$BOT/$u" /etc/systemd/system/ && echo "unit $(basename "$u") installed"
      reload=1
    fi
  done
  [ "${reload:-0}" = 1 ] && systemctl daemon-reload
  for t in tradebot-orderflow-backfill.timer tradebot-sync.timer; do
    [ -f /etc/systemd/system/$t ] && ! systemctl is-enabled -q $t && systemctl enable --now $t
  done
  echo "$changed" | grep -qE '^src/tradebot/orderflow/|^src/tradebot/crawler/|^config/orderflow|^deploy/recorder/|^pyproject.toml$|^ALL$' \
    && touch "$STATE/restart_recorder"
  echo "$changed" | grep -qE '^src/tradebot/broker/|^deploy/server/tradebot-ibkr-watch|^pyproject.toml$|^ALL$' \
    && systemctl is-enabled -q tradebot-ibkr-watch 2>/dev/null && systemctl restart tradebot-ibkr-watch
  echo "$changed" | grep -qE '^deploy/server/(docker-compose.yml|ibgateway.service)$' && touch "$STATE/gateway_change_pending"
  echo "$new" > "$STATE/deployed"
  echo "$(date -u +%FT%TZ) deployed ${new:0:7} (was ${old:0:7})" >> "$STATE/history.log"
fi
t=$(now_ny)
if [ -f "$STATE/restart_recorder" ] && { [ "$t" -ge 2005 ] || [ "$t" -lt 0915 ]; }; then
  systemctl restart tradebot-recorder && rm -f "$STATE/restart_recorder" \
    && echo "$(date -u +%FT%TZ) recorder restarted for new code" >> "$STATE/history.log"
fi

# ---- 2. report -------------------------------------------------------------------------------------------------
[ -d "$LOG/.git" ] || exit 0
# explicit refspec + rebase onto the tracking ref: "git pull --rebase" can fail with "Cannot rebase onto multiple
# branches" when FETCH_HEAD holds several refs
logsync() {
  asbot git -C "$LOG" fetch -q origin "+refs/heads/paper-log:refs/remotes/origin/paper-log" \
    && asbot git -C "$LOG" rebase -q origin/paper-log || { asbot git -C "$LOG" rebase --abort 2>/dev/null; return 1; }
}
logsync || echo "log sync failed"
D=$LOG/server
asbot mkdir -p "$D/reports"
# hourly order-flow features for the intraday pattern engine (src/tradebot/intraday/tape.py): every finished
# hourly window, one row per streamed stock, into server/intraday_tape/ (pushed below). Quick when nothing is due;
# a failure never stops the status report.
timeout 180 sudo -u tradebot "$BOT/.venv/bin/python" -m tradebot.intraday.tape --root "$OF" --out "$D/intraday_tape" \
  >> "$STATE/intraday_tape.log" 2>&1 || echo "intraday tape export failed"
{
  echo "{"
  echo "\"time\": \"$(date -u +%FT%TZ)\","
  echo "\"code\": \"$(asbot git -C "$BOT" rev-parse --short HEAD)\","
  echo "\"deployed\": \"$(cut -c1-7 "$STATE/deployed" 2>/dev/null)\","
  echo "\"recorder_restart_pending\": $([ -f "$STATE/restart_recorder" ] && echo true || echo false),"
  echo "\"gateway_change_pending\": $([ -f "$STATE/gateway_change_pending" ] && echo true || echo false),"
  echo "\"reboot_required\": $([ -f /var/run/reboot-required ] && echo true || echo false),"
  echo "\"disk_free_gb\": $(df -BG --output=avail "$ROOT" | tail -1 | tr -dc 0-9),"
  echo "\"orderflow_mb\": $(du -sm "$OF" 2>/dev/null | cut -f1 || echo 0),"
  echo "\"services\": {"
  first=1
  for s in ibgateway tradebot-recorder tradebot-ibkr-watch tradebot-ibkr.timer tradebot-orderflow-backup.timer tradebot-orderflow-backfill.timer tradebot-orderflow-backfill tradebot-sync.timer; do
    [ $first = 1 ] || echo ","
    first=0
    printf '"%s": "%s"' "$s" "$(systemctl is-active $s 2>/dev/null)"
  done
  echo "}}"
} > /tmp/server_status.json
install -o tradebot -m 644 /tmp/server_status.json "$D/status.json"
for f in status.json backup.json; do
  [ -f "$OF/$f" ] && install -o tradebot -m 644 "$OF/$f" "$D/orderflow_$f"
done
[ -f "$OF/history/status.json" ] && install -o tradebot -m 644 "$OF/history/status.json" "$D/backfill_status.json"
# a backfill that failed in the night gets one retry (21:00-03:00 New York), so one bad start doesn't lose the night
if systemctl is-failed -q tradebot-orderflow-backfill 2>/dev/null; then
  t=$(now_ny); night=$(TZ=America/New_York date -d "-4 hours" +%F)
  if { [ "$t" -ge 2100 ] || [ "$t" -lt 300 ]; } && [ "$(cat "$STATE/backfill_retry" 2>/dev/null)" != "$night" ]; then
    echo "$night" > "$STATE/backfill_retry"
    systemctl reset-failed tradebot-orderflow-backfill && systemctl start --no-block tradebot-orderflow-backfill \
      && echo "$(date -u +%FT%TZ) backfill restarted after a failure" >> "$STATE/history.log"
  fi
fi
# the backfill's own log (last run): start, phases, errors, exit status, so a failed night can be diagnosed remotely
{ systemctl show tradebot-orderflow-backfill -p ActiveState -p Result -p ExecMainStatus -p ExecMainExitTimestamp 2>/dev/null
  journalctl -u tradebot-orderflow-backfill --since "-30 hours" --no-pager -q -o short-iso 2>/dev/null | tail -80
} > /tmp/backfill_log.txt; install -o tradebot -m 644 /tmp/backfill_log.txt "$D/backfill_log.txt"
[ -f "$OF/history/study.md" ] && install -o tradebot -m 644 "$OF/history/study.md" "$D/backfill_study.md"
[ -f "$OF/history/study.json" ] && install -o tradebot -m 644 "$OF/history/study.json" "$D/backfill_study.json"
# research files the cloud research loop reads from paper-log: build the backfill study once if missing, then export
# compact daily feature files (cheap when nothing changed)
if [ -d "$OF/history" ] && [ ! -f "$OF/history/study.md" ]; then
  timeout 300 sudo -u tradebot env ORDERFLOW_ROOT="$OF" "$BOT/.venv/bin/python" -m tradebot.orderflow.run study >> "$STATE/study.log" 2>&1
fi
timeout 120 sudo -u tradebot "$BOT/.venv/bin/python" -c "from tradebot.orderflow import pool; print(pool.export('$OF'))" >> "$STATE/pool.log" 2>&1
[ -f "$OF/history/study.md" ] && install -o tradebot -m 644 "$OF/history/study.md" "$D/backfill_study.md"
[ -f "$OF/history/study.json" ] && install -o tradebot -m 644 "$OF/history/study.json" "$D/backfill_study.json"
[ -d "$OF/pool" ] && { asbot mkdir -p "$D/orderflow_pool"; cp -ru "$OF/pool/." "$D/orderflow_pool/"; chown -R tradebot:tradebot "$D/orderflow_pool"; }
ls -1 "$OF"/reports/*.md 2>/dev/null | tail -10 | while read -r f; do install -o tradebot -m 644 "$f" "$D/reports/"; done
latest=$(ls -1d "$OF"/20??-??-?? 2>/dev/null | tail -1)
[ -n "$latest" ] && [ -f "$latest/summary.json" ] && install -o tradebot -m 644 "$latest/summary.json" "$D/orderflow_last_summary.json"
[ -n "$latest" ] && [ -f "$latest/watchlist.json" ] && install -o tradebot -m 644 "$latest/watchlist.json" "$D/orderflow_watchlist.json"
journalctl -u tradebot-recorder -u ibgateway -u tradebot-orderflow-backfill --since "-15 min" --no-pager -q 2>/dev/null \
  | grep -iE 'error|warn|fail|10197|2152|login' | tail -40 > /tmp/server_log.txt
install -o tradebot -m 644 /tmp/server_log.txt "$D/recent_warnings.txt"
tail -50 "$STATE/history.log" 2>/dev/null > /tmp/deploys.txt && install -o tradebot -m 644 /tmp/deploys.txt "$D/deploys.txt"
cd "$LOG" || exit 0
asbot git add server
if ! asbot git diff --cached --quiet; then
  asbot git commit -q -m "server status $(date -u +%FT%H:%MZ)"
  for i in 1 2 3 4; do
    asbot git push -q origin HEAD:paper-log && break
    logsync || sleep $((i * 5))
  done
fi
exit 0
