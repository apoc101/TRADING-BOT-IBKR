#!/usr/bin/env bash
# Installs the live IBKR paper view for the dashboard (docs/ibkr.md, "Watching the bot").
# Run once on the server:  sudo bash /srv/tradebot/bot/deploy/server/install_watch.sh
# It makes a random push token (if there isn't one), saves it in /srv/tradebot/.env, starts the watcher and prints
# the token ONCE so you can paste it into GitHub as the repo secret IBKR_PUSH_TOKEN. Then run "Deploy dashboard".
set -euo pipefail
ENV=/srv/tradebot/.env
BOT=/srv/tradebot/bot
grep -q '^DASHBOARD_URL=' "$ENV" || echo 'DASHBOARD_URL=https://bot-dashboard.apocf1modding.workers.dev' >> "$ENV"
if ! grep -q '^IBKR_PUSH_TOKEN=.\+' "$ENV"; then
  sed -i '/^IBKR_PUSH_TOKEN=/d' "$ENV"
  echo "IBKR_PUSH_TOKEN=$(openssl rand -hex 32)" >> "$ENV"
  new=1
fi
chown tradebot:tradebot "$ENV"; chmod 600 "$ENV"
install -m 644 "$BOT/deploy/server/tradebot-ibkr-watch.service" /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now tradebot-ibkr-watch.service
systemctl restart tradebot-ibkr-watch.service
sleep 5
systemctl --no-pager --lines=5 status tradebot-ibkr-watch.service || true
echo
if [ "${new:-0}" = 1 ]; then
  echo "Copy this token into GitHub: repo Settings > Secrets and variables > Actions > New repository secret,"
  echo "name IBKR_PUSH_TOKEN, then run the 'Deploy dashboard' workflow:"
  echo
  grep '^IBKR_PUSH_TOKEN=' "$ENV" | cut -d= -f2
else
  echo "Token already set (not shown again). To see it: sudo grep IBKR_PUSH_TOKEN $ENV"
fi
