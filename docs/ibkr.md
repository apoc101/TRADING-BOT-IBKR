# Connecting the bot to IBKR (paper)

Status, 8 Dec 2026: connection and paper orders tested on James's PC (TWS, paper login). Server setup is in
`deploy/server/` and waits for James to rent the server.

## Why it doesn't run on GitHub

IBKR's API only talks to TWS or IB Gateway, and one of those has to stay logged in. GitHub runners start
fresh every 15 minutes, so the part that sends orders runs on the same machine as TWS/Gateway. Research,
the nightly jobs and the dashboard stay on GitHub. Market data still comes from Alpaca, so no IBKR data
subscriptions are needed.

## TWS settings (paper)

Global Configuration → API → Settings: **Enable ActiveX and Socket Clients**, **Read-Only API** ticked
(untick only for paper order tests), socket port **7497**, **Allow connections from localhost only**. Lock and
Exit: Never lock, Auto restart. IBKR asks for a fresh login with IBKR Mobile approval about once a week.

## Code

- `src/tradebot/broker/ibkr.py`: `IBKR` answers the bots' order calls (`submit`, `order`, `cancel`, `replace`,
  `wait_final`, `positions`, `account`) with Alpaca-shaped order dicts. `Hybrid(alpaca, ibkr)` sends orders to
  IBKR and everything else (quotes, bars, assets, calendar, clock) to Alpaca, so the bots don't change.
- `src/tradebot/broker/check.py`: `python -m tradebot.broker.check` (read-only), `--order-test` (1 share far
  below the market, then cancelled), `--fill-test` (1 share bought and sold at market, US hours only).
- Install with `pip install .[ibkr]` (ib_async).

## Safety rules (in the adapter, not configurable from the bots)

- Paper only: ports 7496/4001 refused; every account must start with `DU`, or it disconnects.
- Read-only unless `IBKR_ALLOW_ORDERS=1`.
- Never TJX. No short sales (Cash account): a sell above the shares held is refused.
- Order value cap `IBKR_MAX_ORDER_USD` (default 2,000 USD).
- Fills and fill times are IBKR's own.

## Settings

`IBKR_HOST` (127.0.0.1), `IBKR_PORT` (7497 TWS paper, 4002 Gateway paper), `IBKR_CLIENT_ID` (31).
Client ids in use: 11 research borrow download, 21 connection test, 31 the bot.

## The always-on server (deploy/server/)

James's PC is for setup and short tests only (paper order test passed there on 8 Dec). Continuous IBKR paper
trading runs on one small cloud server, shared with the order-flow recorder (deploy/recorder/, client 41):
OVHcloud VPS-2, UK, 4 vCores / 8 GB, about £7.55 a month (Hetzner's CX plans were out of stock). Cloudflare
Containers were rejected (~$25-30/month always-on, restarts wipe the disk).

- `setup.sh` (Ubuntu 24.04, as root, safe to re-run): ufw (SSH only), Docker, user `tradebot`, a GitHub deploy key
  with write access (for the paper-log branch), the code in /srv/tradebot/bot with a venv, the log in
  /srv/tradebot/paper-log, secrets in /srv/tradebot/.env and /srv/tradebot/gateway.env (paper login, mode 600),
  then it starts the Gateway, checks the connection read-only and enables the timer.
- `docker-compose.yml` + `ibgateway.service`: IB Gateway paper with IBC (image gnzsnz/ib-gateway, host network,
  API on 127.0.0.1:4002), daily restart 23:50 New York.
- `tradebot-ibkr.timer` + `.service` + `run_pass.sh`: every 15 minutes in US hours, pull code and log, run
  `python -m tradebot.paper.run --state /srv/tradebot/paper-log/ibkr --broker ibkr`, push the log. The IBKR run
  keeps its own state in paper-log `ibkr/`, so it never touches the Alpaca trader's files.
- IBKR still wants a fresh login roughly weekly; a paper login normally has no 2FA prompt.

## Watching the bot: the dashboard's "IBKR paper" page

IBKR lets a paper account have only one username and one session at a time, so TWS on James's PC can't open
the paper account while the server's Gateway holds it (the Gateway takes the session back: EXISTING_SESSION_DETECTED_ACTION=primary).
Instead, `tradebot.broker.watch` (service `tradebot-ibkr-watch`, client id 51, read-only) reads the account and pushes a
snapshot to the dashboard Worker (POST `/api/ibkr`, KV key `ibkr`) within about 10 seconds of any change to positions,
open orders, today's fills or the bot's decisions (`days/<date>/events.jsonl`), plus a heartbeat with fresh prices every
3 minutes in US hours (30 minutes otherwise). About 150-300 KV writes on a trading day, inside the free 1,000.
It uses no market data lines (prices come from portfolio updates).

Install once on the server: `sudo bash /srv/tradebot/bot/deploy/server/install_watch.sh`. It makes the push token, saves it in
`/srv/tradebot/.env` and prints it once: add it as the GitHub repo secret `IBKR_PUSH_TOKEN`, then run "Deploy dashboard".
Logs: `journalctl -u tradebot-ibkr-watch -n 30`.

Client ids: 11 borrow research, 21 connection test, 31 bot, 41 order-flow recorder, 51 dashboard watcher.
