#!/usr/bin/env bash
# One-time setup of the always-on trading server (Ubuntu 24.04, run as root): firewall, Docker, IB Gateway (PAPER)
# with IBC, the bot, and the 15-minute IBKR paper pass. Safe to re-run. See docs/ibkr.md.
#
#   curl -fsSL <raw url of this file> -o setup.sh && sudo bash setup.sh
#
# It asks for: the GitHub deploy key to be added (it prints it), the Alpaca paper keys, the crawler token (optional),
# and the IBKR PAPER username and password. Nothing here can log into or trade a live account.
set -euo pipefail
REPO=git@github.com:apoc101/TRADING-BOT-IBKR.git
ROOT=/srv/tradebot
[ "$(id -u)" = 0 ] || { echo "run as root (sudo bash setup.sh)"; exit 1; }

echo "== 1/7 system packages and firewall"
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -yq git python3-venv python3-pip ufw ca-certificates curl unattended-upgrades docker.io docker-compose-v2
ufw default deny incoming
ufw default allow outgoing
ufw allow OpenSSH
ufw --force enable
systemctl enable --now docker

echo "== 2/7 user and folders"
id tradebot >/dev/null 2>&1 || useradd -m -s /bin/bash tradebot
mkdir -p "$ROOT" "$ROOT/orderflow"
chown tradebot:tradebot "$ROOT" "$ROOT/orderflow"

echo "== 3/7 GitHub deploy key"
KEY=/home/tradebot/.ssh/id_ed25519
if [ ! -f "$KEY" ]; then
  sudo -u tradebot mkdir -p /home/tradebot/.ssh
  sudo -u tradebot ssh-keygen -q -t ed25519 -N "" -C "tradebot-server" -f "$KEY"
fi
sudo -u tradebot bash -c 'ssh-keyscan -t ed25519 github.com >> ~/.ssh/known_hosts 2>/dev/null; sort -u -o ~/.ssh/known_hosts ~/.ssh/known_hosts'
echo
echo "Add this key on GitHub: repo TRADING-BOT-IBKR -> Settings -> Deploy keys -> Add deploy key,"
echo "title 'trading server', TICK 'Allow write access' (the bot pushes its log to branch paper-log):"
echo
cat "$KEY.pub"
echo
until sudo -u tradebot git ls-remote "$REPO" HEAD >/dev/null 2>&1; do
  read -r -p "Press Enter once the key is added (Ctrl+C to stop)... " _
done

echo "== 4/7 code and trading log"
if [ ! -d "$ROOT/bot/.git" ]; then sudo -u tradebot git clone -q "$REPO" "$ROOT/bot"; else sudo -u tradebot git -C "$ROOT/bot" pull -q --ff-only; fi
# the data branches may live in their own repository (config/data_repo.txt, deploy/server/data_remote.sh): that one
# needs a second deploy key, because a deploy key belongs to one repository
BOT=$ROOT/bot
. "$ROOT/bot/deploy/server/data_remote.sh"
if [ -n "$DATA_REPO" ]; then
  pub=$(data_key)
  sudo -u tradebot bash -c 'ssh-keyscan -t ed25519 github.com >> ~/.ssh/known_hosts 2>/dev/null; sort -u -o ~/.ssh/known_hosts ~/.ssh/known_hosts'
  echo "Add this second key on GitHub: repo $DATA_REPO -> Settings -> Deploy keys, TICK 'Allow write access':"
  echo; cat "$pub"; echo
  until sudo -u tradebot git ls-remote "$DATA_URL" HEAD >/dev/null 2>&1; do
    read -r -p "Press Enter once the key is added (Ctrl+C to stop)... " _
  done
fi
if [ ! -d "$ROOT/paper-log/.git" ]; then
  sudo -u tradebot git clone -q --depth 50 --branch paper-log --single-branch "$DATA_URL" "$ROOT/paper-log"
fi
sudo -u tradebot git -C "$ROOT/paper-log" config user.name "tradebot-server"
sudo -u tradebot git -C "$ROOT/paper-log" config user.email "tradebot-server@users.noreply.github.com"
sudo -u tradebot git -C "$ROOT/paper-log" config pull.rebase true
[ -d "$ROOT/bot/.venv" ] || sudo -u tradebot python3 -m venv "$ROOT/bot/.venv"
sudo -u tradebot "$ROOT/bot/.venv/bin/pip" install -q --upgrade pip
sudo -u tradebot "$ROOT/bot/.venv/bin/pip" install -q -e "$ROOT/bot[ibkr]"

echo "== 5/7 secrets"
if [ ! -f "$ROOT/.env" ]; then
  read -r -p "Alpaca paper API key id: " A_ID
  read -r -s -p "Alpaca paper API secret: " A_SECRET; echo
  read -r -s -p "News crawler bot token (Enter to skip): " C_TOKEN; echo
  echo "Cloudflare R2 for the order-flow recorder's backups (Enter to skip each):"
  read -r -p "  R2 account id: " R2_ACC
  read -r -p "  R2 access key id: " R2_KEY
  read -r -s -p "  R2 secret access key: " R2_SECRET; echo
  sed -e "s|^APCA_API_KEY_ID=.*|APCA_API_KEY_ID=$A_ID|" -e "s|^APCA_API_SECRET_KEY=.*|APCA_API_SECRET_KEY=$A_SECRET|" \
      -e "s|^CRAWLER_BOT_TOKEN=.*|CRAWLER_BOT_TOKEN=$C_TOKEN|" -e "s|^R2_ACCOUNT_ID=.*|R2_ACCOUNT_ID=$R2_ACC|" \
      -e "s|^R2_ACCESS_KEY_ID=.*|R2_ACCESS_KEY_ID=$R2_KEY|" -e "s|^R2_SECRET_ACCESS_KEY=.*|R2_SECRET_ACCESS_KEY=$R2_SECRET|" \
      "$ROOT/bot/deploy/server/env.example" > "$ROOT/.env"
  chown tradebot:tradebot "$ROOT/.env"; chmod 600 "$ROOT/.env"
fi
if [ ! -f "$ROOT/gateway.env" ]; then
  echo "IBKR PAPER login (the paper username from IBKR, not your live one):"
  read -r -p "  paper username: " T_USER
  read -r -s -p "  paper password: " T_PASS; echo
  umask 077
  printf 'TWS_USERID=%s\nTWS_PASSWORD=%s\n' "$T_USER" "$T_PASS" > "$ROOT/gateway.env"
  chmod 600 "$ROOT/gateway.env"
fi

echo "== 6/7 IB Gateway (paper)"
install -m 644 "$ROOT/bot/deploy/server/ibgateway.service" /etc/systemd/system/ibgateway.service
install -m 644 "$ROOT/bot/deploy/server/tradebot-ibkr.service" /etc/systemd/system/tradebot-ibkr.service
install -m 644 "$ROOT/bot/deploy/server/tradebot-ibkr.timer" /etc/systemd/system/tradebot-ibkr.timer
systemctl daemon-reload
systemctl enable --now ibgateway.service
echo "waiting for the Gateway to log in (up to 3 minutes)..."
ok=0
for i in $(seq 1 18); do
  sleep 10
  if sudo -u tradebot bash -c "set -a; . $ROOT/.env; set +a; IBKR_ALLOW_ORDERS=0 $ROOT/bot/.venv/bin/python -m tradebot.broker.check" >/tmp/ibkr_check.txt 2>&1; then ok=1; break; fi
done
cat /tmp/ibkr_check.txt
[ "$ok" = 1 ] || { echo "Gateway check failed. See: journalctl -u ibgateway -n 100"; exit 1; }

echo "== 7/7 15-minute IBKR paper pass"
systemctl enable --now tradebot-ibkr.timer
systemctl list-timers tradebot-ibkr.timer --no-pager
echo
if [ -f "$ROOT/bot/deploy/recorder/install.sh" ]; then
  echo "== extra: order-flow recorder (deploy/recorder)"
  bash "$ROOT/bot/deploy/recorder/install.sh" || echo "recorder install failed; see above"
fi
echo "== extra: live IBKR paper view for the dashboard (read-only watcher, client 51)"
bash "$ROOT/bot/deploy/server/install_watch.sh" || echo "watcher install failed; see above"
echo "Done. Gateway: systemctl status ibgateway | Passes: journalctl -u tradebot-ibkr -n 50 | Log: branch paper-log, folder ibkr/"
