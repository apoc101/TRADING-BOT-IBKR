#!/usr/bin/env bash
# Runs one step of a job with its output kept out of the public job log.
#
#   quiet.sh NAME command...
#
# This repository is public, so anything a step prints can be read by anyone, and the bots print every signal,
# order and position. The full output goes to a file inside the data checkout instead
# (paper-log/logs/actions/<New York date>/<job>.log, saved with the rest of the log), and the public log gets one
# line: the step's name, how many lines it wrote and, if it failed, the exit status and the kind of error.
# The file keeps the last 400 lines of each step and two weeks of days.
# The step's exit status is passed on unchanged.
set -uo pipefail

name=$1; shift
dir=${QUIET_LOG_DIR:-paper-log/logs/actions/$(TZ=America/New_York date +%F)}
file=$dir/${QUIET_LOG_NAME:-${GITHUB_WORKFLOW:-job}-$(date -u +%H%M)}.log
file=${file// /-}
mkdir -p "$dir" 2>/dev/null || { dir=${RUNNER_TEMP:-/tmp}; file=$dir/quiet.log; }

tmp=$(mktemp)
"$@" > "$tmp" 2>&1
status=$?
lines=$(wc -l < "$tmp")
keep=${QUIET_KEEP_LINES:-400}
{ echo "-- $(date -u +%T) $name (exit $status, $lines lines)"
  [ "$lines" -gt "$keep" ] && echo "(first $((lines - keep)) lines left out)"
  tail -n "$keep" "$tmp"; } >> "$file"
# the private log keeps two weeks of days
cutoff=$(date -u -d '14 days ago' +%F 2>/dev/null || true)
if [ -n "$cutoff" ] && [ -d "$(dirname "$dir")" ]; then
  for d in "$(dirname "$dir")"/20??-??-??; do
    [ -d "$d" ] && [[ "$(basename "$d")" < "$cutoff" ]] && rm -rf "$d"
  done
fi
if [ "$status" = 0 ]; then
  echo "$name: ok ($lines lines in the private log)"
else
  # the kind of error only (for example "AlpacaError"), never its text, which can carry orders and positions
  kind=$(grep -E '^[A-Za-z_][A-Za-z0-9_.]*(Error|Exception|Exit|Interrupt)\b' "$tmp" | tail -1 | sed -E 's/[:( ].*//')
  [ "$status" = 124 ] && kind="ran out of time"
  echo "::error::$name failed (exit $status${kind:+, $kind}); details are in the private log"
fi
rm -f "$tmp"
exit "$status"
