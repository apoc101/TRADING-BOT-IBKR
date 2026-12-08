#!/usr/bin/env bash
# Installs the order-flow recorder on the shared server, AFTER deploy/server/ has set up IB Gateway.
# Run as root:  sudo bash /srv/tradebot/bot/deploy/recorder/install.sh
set -euo pipefail
BOT=/srv/tradebot/bot
[ -d "$BOT/.venv" ] || { echo "Run deploy/server/ first (no $BOT/.venv)"; exit 1; }
systemctl list-unit-files ibgateway.service >/dev/null || { echo "ibgateway.service is missing: run deploy/server/ first"; exit 1; }
sudo -u tradebot "$BOT/.venv/bin/pip" install -q -e "$BOT[orderflow]"
install -d -o tradebot -g tradebot -m 750 /srv/tradebot/orderflow
touch /srv/tradebot/.env && chmod 600 /srv/tradebot/.env && chown tradebot:tradebot /srv/tradebot/.env
for k in CRAWLER_BOT_TOKEN GITHUB_TOKEN R2_ACCOUNT_ID R2_ACCESS_KEY_ID R2_SECRET_ACCESS_KEY R2_BUCKET; do
  grep -q "^$k=" /srv/tradebot/.env || echo "note: $k is not set in /srv/tradebot/.env (see deploy/recorder/env.example)"
done
install -m 644 "$BOT"/deploy/recorder/tradebot-recorder.service /etc/systemd/system/
install -m 644 "$BOT"/deploy/recorder/tradebot-orderflow-backup.service /etc/systemd/system/
install -m 644 "$BOT"/deploy/recorder/tradebot-orderflow-backup.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now tradebot-recorder.service tradebot-orderflow-backup.timer
echo "Recorder installed. Status: systemctl status tradebot-recorder; heartbeat: /srv/tradebot/orderflow/status.json"
