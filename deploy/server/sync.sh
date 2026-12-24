#!/usr/bin/env bash
# Hands-off server upkeep, every 10 minutes (tradebot-sync.timer). Runs as root. Nothing here needs James's PC.
#  1. Deploy: when GitHub main has moved since the last deploy, match it, reinstall Python deps if pyproject changed,
#     reinstall changed systemd units, and restart the services whose code changed. The recorder is restarted
#     only before 09:15 or after 20:05 New York (never in regular hours; a brief premarket gap is accepted). IB Gateway
#     is not restarted for deploys; see 1b.
#  1b. Gateway watchdog: if the Gateway's API port (127.0.0.1:4002) has been closed for 20+ minutes outside IBKR's
#     nightly reset (23:45-01:15 New York), restart ibgateway (paper login, no 2FA), at most once an hour. On 10 Dec
#     2026 the Gateway never came back from its nightly restart and the recorder lost the whole session.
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
# The repository is public: IBKR account numbers and this server's name never go into the logs it publishes.
HOST_RE=$(hostname -s 2>/dev/null | sed 's/[^A-Za-z0-9_-]//g'); [ -n "$HOST_RE" ] || HOST_RE=vps-none
mask() { sed -E -e 's/\b(D[UF][A-Z]?|U)[0-9]{5,9}\b/<account>/g' -e "s/\\b(vps-[0-9A-Za-z]+|$HOST_RE)\\b(\\.[A-Za-z0-9.-]+)?/<server>/g"; }

# ---- 1. deploy -------------------------------------------------------------------------------------------------
asbot git -C "$BOT" fetch -q origin main || echo "fetch failed"
new=$(asbot git -C "$BOT" rev-parse origin/main 2>/dev/null || echo "")
old=$(cat "$STATE/deployed" 2>/dev/null || asbot git -C "$BOT" rev-parse HEAD)
# the recorder's own units are kept equal to the repo on every run, not only in the deploy that changed them: the
# backfill unit sat on its first version (8 h limit, 1G) for 10 days because the deploy that changed it missed it.
# Installing a unit never restarts anything; a running job keeps its old limits until its next start.
for u in "$BOT"/deploy/recorder/*.service "$BOT"/deploy/recorder/*.timer; do
  i="/etc/systemd/system/$(basename "$u")"
  if [ -f "$i" ] && ! cmp -s "$u" "$i"; then
    install -m 644 "$u" /etc/systemd/system/ && systemctl daemon-reload \
      && echo "$(date -u +%FT%TZ) unit $(basename "$u") brought up to date" >> "$STATE/history.log"
  fi
done
if [ -n "$new" ] && [ "$new" != "$old" ]; then
  changed=$(asbot git -C "$BOT" diff --name-only "$old" "$new" 2>/dev/null || echo "ALL")
  asbot git -C "$BOT" reset -q --hard "$new"
  echo "$changed" | grep -qE '^pyproject.toml$|^ALL$' && asbot "$BOT/.venv/bin/pip" install -q -e "$BOT[orderflow]"
  for u in deploy/recorder/*.service deploy/recorder/*.timer deploy/server/tradebot-*.service deploy/server/tradebot-*.timer; do
    inst=0
    echo "$changed" | grep -qxF "$u" && [ -f "/etc/systemd/system/$(basename "$u")" ] && inst=1
    [[ "$u" == *backfill* || "$u" == *sync* || "$u" == *tradebot-alpaca-pass* || "$u" == *tradebot-postday* ]] \
      && [ ! -f "/etc/systemd/system/$(basename "$u")" ] && inst=1
    if [ $inst = 1 ]; then
      install -m 644 "$BOT/$u" /etc/systemd/system/ && echo "unit $(basename "$u") installed"
      reload=1
    fi
  done
  [ "${reload:-0}" = 1 ] && systemctl daemon-reload
  # the Alpaca pass and post-day timers (docs/server-jobs.md) do nothing until config/server_jobs.yaml says so
  for t in tradebot-orderflow-backfill.timer tradebot-sync.timer tradebot-alpaca-pass.timer tradebot-postday.timer; do
    [ -f /etc/systemd/system/$t ] && ! systemctl is-enabled -q $t && systemctl enable --now $t
  done
  echo "$changed" | grep -qE '^src/tradebot/orderflow/|^src/tradebot/crawler/|^config/orderflow|^deploy/recorder/|^pyproject.toml$|^ALL$' \
    && touch "$STATE/restart_recorder"
  asbot git -C "$BOT" log --format=%B "$old..$new" 2>/dev/null | grep -qF '[recorder-urgent]' \
    && [ -f "$STATE/restart_recorder" ] && touch "$STATE/restart_recorder_urgent"
  echo "$changed" | grep -qE '^src/tradebot/broker/|^deploy/server/tradebot-ibkr-watch|^pyproject.toml$|^ALL$' \
    && systemctl is-enabled -q tradebot-ibkr-watch 2>/dev/null && systemctl restart tradebot-ibkr-watch
  echo "$changed" | grep -qE '^deploy/server/(docker-compose.yml|ibgateway.service)$' && touch "$STATE/gateway_change_pending"
  echo "$new" > "$STATE/deployed"
  echo "$(date -u +%FT%TZ) deployed ${new:0:7} (was ${old:0:7})" >> "$STATE/history.log"
fi
# Units added after a deploy: installed and enabled here, outside the deploy block, because the run that deploys a
# commit still executes the old copy of this script (bash read it before the reset). The next run, 10 minutes later,
# is the new script. Does nothing once the units are in place. docs/server-jobs.md
newunits=0
for u in deploy/server/tradebot-alpaca-pass.service deploy/server/tradebot-alpaca-pass.timer \
         deploy/server/tradebot-postday.service deploy/server/tradebot-postday.timer; do
  if [ -f "$BOT/$u" ] && [ ! -f "/etc/systemd/system/$(basename "$u")" ]; then
    install -m 644 "$BOT/$u" /etc/systemd/system/ && echo "unit $(basename "$u") installed" && newunits=1
  fi
done
[ $newunits = 1 ] && systemctl daemon-reload
for t in tradebot-alpaca-pass.timer tradebot-postday.timer; do
  [ -f /etc/systemd/system/$t ] && ! systemctl is-enabled -q $t && systemctl enable --now $t \
    && echo "$(date -u +%FT%TZ) enabled $t" >> "$STATE/history.log"
done
t=$(now_ny)
dow=$(TZ=America/New_York date +%u)
# New recorder code waits for the session to end: a restart inside 04:00-20:00 New York drops every stream for a
# minute or two and resets the hot slots (on 11 Dec a routine deploy restarted it at 05:51). So: restart only
# 20:05-03:50 New York or at the weekend. A fix that cannot wait says [recorder-urgent] in a commit message and
# may also restart before 09:15, never in regular hours.
ok=0
{ [ "$t" -ge 2005 ] || [ "$t" -lt 350 ] || [ "$dow" -ge 6 ]; } && ok=1
[ -f "$STATE/restart_recorder_urgent" ] && [ "$t" -lt 915 ] && ok=1
if [ -f "$STATE/restart_recorder" ] && [ $ok = 1 ]; then
  systemctl restart tradebot-recorder && rm -f "$STATE/restart_recorder" "$STATE/restart_recorder_urgent" \
    && echo "$(date -u +%FT%TZ) recorder restarted for new code" >> "$STATE/history.log"
fi

# ---- 1a. weekend reboot --------------------------------------------------------------------------------------------
# Ubuntu asks for a reboot after kernel/security updates (/var/run/reboot-required). Do it by itself on Saturday
# 06:00-07:00 New York, when nothing records and no pass runs; at most once in 6 days. Every service that is
# running is enabled first so it starts again at boot, and the weekend backfill is started again after the boot.
do_reboot=0
if [ -f /var/run/reboot-required ] && [ "$dow" = 6 ] && [ "$t" -ge 600 ] && [ "$t" -lt 700 ] \
   && [ $(( $(date +%s) - $(cat "$STATE/rebooted_at" 2>/dev/null || echo 0) )) -ge 518400 ]; then
  for u in docker ibgateway tradebot-recorder tradebot-ibkr-watch tradebot-ibkr.timer tradebot-orderflow-backup.timer \
           tradebot-orderflow-backfill.timer tradebot-sync.timer; do
    systemctl is-active -q $u 2>/dev/null && ! systemctl is-enabled -q $u 2>/dev/null && systemctl enable $u 2>/dev/null
  done
  systemctl is-active -q tradebot-orderflow-backfill 2>/dev/null && touch "$STATE/resume_backfill"
  date +%s > "$STATE/rebooted_at"
  echo "$(date -u +%FT%TZ) weekend reboot for system updates" >> "$STATE/history.log"
  touch "$STATE/reboot_pending"
fi
# an early exit further down (no log checkout, lock busy) must not lose the reboot: the flag waits for the next run
[ -f "$STATE/reboot_pending" ] && do_reboot=1
if [ -f "$STATE/resume_backfill" ] && [ $do_reboot = 0 ]; then
  rm -f "$STATE/resume_backfill"
  [ "$dow" -ge 6 ] && systemctl start --no-block tradebot-orderflow-backfill \
    && echo "$(date -u +%FT%TZ) backfill started again after the reboot" >> "$STATE/history.log"
fi

# ---- 1b. gateway watchdog ----------------------------------------------------------------------------------------
gw_up=1
timeout 3 bash -c '</dev/tcp/127.0.0.1/4002' 2>/dev/null || gw_up=0
gw_down_min=0
if [ $gw_up = 1 ]; then
  rm -f "$STATE/gw_down_since"
else
  [ -f "$STATE/gw_down_since" ] || date +%s > "$STATE/gw_down_since"
  gw_down_min=$(( ( $(date +%s) - $(cat "$STATE/gw_down_since") ) / 60 ))
  last=$(cat "$STATE/gw_restarted_at" 2>/dev/null || echo 0)
  if [ "$gw_down_min" -ge 20 ] && ! { [ "$t" -ge 2345 ] || [ "$t" -lt 115 ]; } && [ $(( $(date +%s) - last )) -ge 3600 ]; then
    date +%s > "$STATE/gw_restarted_at"
    systemctl restart ibgateway \
      && echo "$(date -u +%FT%TZ) gateway restarted by watchdog (API port closed ${gw_down_min} min)" >> "$STATE/history.log"
  fi
fi

# ---- 2. report -------------------------------------------------------------------------------------------------
[ -d "$LOG/.git" ] || exit 0
# One lock around every fetch/rebase/commit/push to paper-log on this server: this script, run_pass.sh (IBKR pass)
# and alpaca_jobs.sh (Alpaca pass and post-day analysis, docs/server-jobs.md) all push to it.
LOCK=$ROOT/state/paperlog.lock
mkdir -p "$ROOT/state" && { [ -e "$LOCK" ] || install -o tradebot -g tradebot -m 644 /dev/null "$LOCK"; }
exec 9<"$LOCK"
# where the data branches live (config/data_repo.txt; empty = this repository, as before) and the second deploy key
data_problem=""
. "$BOT/deploy/server/data_remote.sh" 2>/dev/null || { DATA_REPO=""; data_point() { return 0; }; data_where() { echo bot; }; data_key() { :; }; }
data_pub=$(data_key 2>/dev/null || true)
# explicit refspec + rebase onto the tracking ref: "git pull --rebase" can fail with "Cannot rebase onto multiple
# branches" when FETCH_HEAD holds several refs
# If the branch's history was rewritten on GitHub, only commits not pushed yet are carried over (never the old history).
logsync() {
  local ref=refs/remotes/origin/paper-log old
  old=$(asbot git -C "$LOG" rev-parse -q --verify $ref)
  asbot git -C "$LOG" fetch -q origin "+refs/heads/paper-log:$ref" || return 1
  if [ -n "$old" ] && ! asbot git -C "$LOG" merge-base --is-ancestor "$old" $ref; then
    asbot git -C "$LOG" rebase -q --onto $ref "$old" && return 0
    asbot git -C "$LOG" rebase --abort 2>/dev/null; asbot git -C "$LOG" update-ref $ref "$old"; return 1
  fi
  asbot git -C "$LOG" rebase -q $ref || { asbot git -C "$LOG" rebase --abort 2>/dev/null; return 1; }
}
if flock -w 120 9; then data_point "$LOG" || data_problem=$DATA_PROBLEM; logsync || echo "log sync failed"; flock -u 9; else echo "paper-log lock busy; no sync"; fi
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
  echo "\"gateway_api\": $([ $gw_up = 1 ] && echo '"up"' || echo '"down"'),"
  echo "\"gateway_down_min\": $gw_down_min,"
  echo "\"disk_free_gb\": $(df -BG --output=avail "$ROOT" | tail -1 | tr -dc 0-9),"
  echo "\"orderflow_mb\": $(du -sm "$OF" 2>/dev/null | cut -f1 || echo 0),"
  printf '"data_remote": {"wanted": "%s", "checkouts": {' "$DATA_REPO"
  sep=""
  for c in paper-log paper-log-jobs paper-log-shadow research-data; do
    w=$(data_where "$ROOT/$c"); [ "$w" = none ] && continue
    printf '%s"%s": "%s"' "$sep" "$c" "$w"; sep=", "
  done
  printf '}, "problem": "%s"},\n' "$(printf %s "$data_problem" | tr -d '"\\')"
  echo "\"services\": {"
  first=1
  for s in ibgateway tradebot-recorder tradebot-ibkr-watch tradebot-ibkr.timer tradebot-orderflow-backup.timer tradebot-orderflow-backfill.timer tradebot-orderflow-backfill tradebot-sync.timer tradebot-alpaca-pass.timer tradebot-postday.timer; do
    [ $first = 1 ] || echo ","
    first=0
    printf '"%s": "%s"' "$s" "$(systemctl is-active $s 2>/dev/null)"
  done
  echo "}}"
} > /tmp/server_status.json
install -o tradebot -m 644 /tmp/server_status.json "$D/status.json"
# the PUBLIC half of the data deploy key, for pasting into the data repository's Deploy keys (never the private half)
[ -n "${data_pub:-}" ] && [ -f "$data_pub" ] && install -o tradebot -m 644 "$data_pub" "$D/data_deploy_key.pub"
for f in status.json backup.json restore_test.json; do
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
# the Gateway's own log (IBC login steps), passwords never printed by IBC; any line naming one is dropped anyway
( cd "$BOT/deploy/server" && timeout 30 docker compose -p ibgateway logs --tail 120 --no-color 2>&1 ) \
  | grep -viE 'password|passwd|secret|token' | tail -100 | mask > /tmp/gateway_log.txt
install -o tradebot -m 644 /tmp/gateway_log.txt "$D/gateway_log.txt"
# the backfill's own log (last run): start, phases, errors, exit status, so a failed night can be diagnosed remotely
{ systemctl show tradebot-orderflow-backfill -p ActiveState -p Result -p ExecMainStatus -p ExecMainExitTimestamp 2>/dev/null
  journalctl -u tradebot-orderflow-backfill --since "-30 hours" --no-pager -q -o short-iso 2>/dev/null | tail -80
} | mask > /tmp/backfill_log.txt; install -o tradebot -m 644 /tmp/backfill_log.txt "$D/backfill_log.txt"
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
  | grep -iE 'error|warn|fail|10197|2152|login' | tail -40 | mask > /tmp/server_log.txt
install -o tradebot -m 644 /tmp/server_log.txt "$D/recent_warnings.txt"
tail -50 "$STATE/history.log" 2>/dev/null > /tmp/deploys.txt && install -o tradebot -m 644 /tmp/deploys.txt "$D/deploys.txt"
cd "$LOG" || exit 0
flock -w 120 9 || { echo "paper-log lock busy; status not pushed"; exit 0; }
asbot git add server
if ! asbot git diff --cached --quiet; then
  asbot git commit -q -m "server status $(date -u +%FT%H:%MZ)"
  for i in 1 2 3 4; do
    asbot git push -q origin HEAD:paper-log && break
    logsync || sleep $((i * 5))
  done
fi
# the weekend reboot goes last, after the status (and its log line) has been pushed
[ "${do_reboot:-0}" = 1 ] && rm -f "$STATE/reboot_pending" && systemctl reboot
exit 0
