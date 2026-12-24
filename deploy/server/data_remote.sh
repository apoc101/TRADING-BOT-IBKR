#!/usr/bin/env bash
# Where the server's data branches (paper-log, research-data) live. SOURCE this file; it is safe under "set -eu" and
# when the setting is missing.
#
# The setting is one line in config/data_repo.txt: owner/name of the data repository. Missing or empty means the
# branches live in the code repository, as they always did. With a value, the data goes to that repository through
# the ssh host alias "github-data", which uses the server's second deploy key (made by sync.sh, see data_key).
#
#   DATA_REPO    owner/name from the setting, or empty
#   DATA_URL     the git remote every data checkout should push to (DATA_REMOTE_BASE replaces the alias in tests)
#   data_point <checkout> [branch] [reset]   point the checkout's origin at DATA_URL if it is not there yet.
#       The checkouts are shallow, so it first fetches the branch from the new remote and moves only when the two
#       share a commit (then the usual rebase works). "reset" is for throwaway checkouts that are reset to the
#       remote every run: the branch only has to exist there. Returns 0 when origin is DATA_URL afterwards; on 1 the
#       checkout stays where it was and DATA_PROBLEM says why.
#   data_where <checkout>   prints "data" or "bot": where that checkout pushes now ("none" if it does not exist)
_DR_BOT=${BOT:-/srv/tradebot/bot}
DATA_PROBLEM=""
_dr_git() { if [ "$(id -u)" = 0 ] && id tradebot >/dev/null 2>&1; then sudo -u tradebot git "$@"; else git "$@"; fi; }
DATA_REPO=$(grep -v '^[[:space:]]*#' "$_DR_BOT/config/data_repo.txt" 2>/dev/null | tr -d ' \t\r' | grep -m1 . || true)
case "$DATA_REPO" in */*) ;; *) DATA_REPO="" ;; esac
_DR_BOT_URL=$(_dr_git -C "$_DR_BOT" remote get-url origin 2>/dev/null || true)
if [ -n "$DATA_REPO" ]; then DATA_URL="${DATA_REMOTE_BASE:-git@github-data:}$DATA_REPO.git"; else DATA_URL=$_DR_BOT_URL; fi

data_point() {
  local c=$1 b=${2:-paper-log} mode=${3:-} cur
  cur=$(_dr_git -C "$c" remote get-url origin 2>/dev/null) || { DATA_PROBLEM="$(basename "$c"): no checkout"; return 1; }
  [ -n "$DATA_URL" ] || { DATA_PROBLEM="no data remote known"; return 1; }
  [ "$cur" = "$DATA_URL" ] && return 0
  if ! _dr_git -C "$c" fetch -q "$DATA_URL" "+refs/heads/$b:refs/remotes/data-check/$b" 2>/dev/null; then
    DATA_PROBLEM="$(basename "$c"): cannot read branch $b from the data remote (key not added, or branch missing)"
    return 1
  fi
  if [ "$mode" != reset ] && ! _dr_git -C "$c" merge-base HEAD "refs/remotes/data-check/$b" >/dev/null 2>&1; then
    DATA_PROBLEM="$(basename "$c"): branch $b on the data remote shares no commit with this checkout (top it up first)"
    return 1
  fi
  _dr_git -C "$c" remote set-url origin "$DATA_URL" || { DATA_PROBLEM="$(basename "$c"): could not change the remote"; return 1; }
  # The tracking ref still names the OLD remote's tip. Left there, the next sync would see the new remote's tip as a
  # rewritten history and carry over only unpushed commits, losing whatever reached the old remote after the new
  # one was seeded. Naming the new remote's tip instead makes the sync an ordinary rebase that replays them all.
  _dr_git -C "$c" update-ref "refs/remotes/origin/$b" "refs/remotes/data-check/$b" \
    || { DATA_PROBLEM="$(basename "$c"): moved, but the tracking ref could not be set"; return 1; }
  return 0
}

data_where() {
  local cur
  cur=$(_dr_git -C "$1" remote get-url origin 2>/dev/null) || { echo none; return 0; }
  if [ "$cur" = "$_DR_BOT_URL" ]; then echo bot; else echo data; fi
}

# The second deploy key (root only, from sync.sh). A deploy key belongs to one repository, so the data repository
# needs its own. Only the PUBLIC half is ever copied anywhere; it is what gets pasted into GitHub.
data_key() {
  local home=/home/tradebot key=/home/tradebot/.ssh/id_ed25519_data
  [ "$(id -u)" = 0 ] || return 0
  if [ ! -f "$key" ]; then
    sudo -u tradebot mkdir -p "$home/.ssh" && sudo -u tradebot ssh-keygen -q -t ed25519 -N "" -C "trading-data" -f "$key" || return 1
  fi
  if ! grep -qs '^Host github-data$' "$home/.ssh/config"; then
    printf '\nHost github-data\n  HostName github.com\n  User git\n  IdentityFile %s\n  IdentitiesOnly yes\n' "$key" \
      | sudo -u tradebot tee -a "$home/.ssh/config" >/dev/null
    chmod 600 "$home/.ssh/config"
  fi
  echo "$key.pub"
}
