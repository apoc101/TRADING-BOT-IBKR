# Connecting the bot to IBKR (paper)

Status, 8 Dec 2026: the connection is tested on James's PC (TWS, paper login, read-only). The order adapter
is built. Paper order tests come next, then a small always-on cloud server with IB Gateway.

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

## Hosting plan

James's PC is for setup and short tests only. Continuous IBKR paper trading moves to a ~£4-5/month cloud
server (4 GB) running IB Gateway with IBC for unattended restarts, as soon as the paper order tests pass.
Cloudflare stays the 15-minute timer and dashboard host. Cloudflare Containers were considered and rejected
(~$25-30/month always-on, and restarts wipe the disk).
