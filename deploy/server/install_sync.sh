#!/usr/bin/env bash
# One-time: after this the server keeps itself up to date and reports to GitHub, with no PC needed.
# Run once:  sudo bash /srv/tradebot/bot/deploy/server/install_sync.sh
set -euo pipefail
BOT=/srv/tradebot/bot
sudo -u tradebot git -C "$BOT" fetch -q origin main && sudo -u tradebot git -C "$BOT" reset -q --hard origin/main
mkdir -p /srv/tradebot/deploy_state
for u in deploy/server/tradebot-sync.service deploy/server/tradebot-sync.timer \
         deploy/recorder/tradebot-orderflow-backfill.service deploy/recorder/tradebot-orderflow-backfill.timer \
         deploy/recorder/tradebot-orderflow-backup.service deploy/recorder/tradebot-orderflow-backup.timer; do
  install -m 644 "$BOT/$u" /etc/systemd/system/
done
systemctl daemon-reload
systemctl enable --now tradebot-sync.timer tradebot-orderflow-backfill.timer tradebot-orderflow-backup.timer
sudo -u tradebot git -C "$BOT" rev-parse origin/main > /srv/tradebot/deploy_state/deployed
systemctl restart tradebot-recorder
bash "$BOT/deploy/server/sync.sh"
echo "Done. Server status now on GitHub: branch paper-log, folder server/ (updates every 10 min)."
