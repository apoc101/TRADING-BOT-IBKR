# Order-flow recorder

Status, 8 Dec 2026: built, not yet running. It needs the shared always-on server (thread "Connect the bot to
IBKR", `deploy/server/`) and, for live data, IBKR market data subscriptions. **Records only: it connects
read-only and never places an order.**

## Why

The end goal is a bot that reads the tape the way a discretionary trader does: who is lifting offers, where size
sits in the book, how a stock trades into and out of a halt. None of that is in daily or minute bars, and IBKR
doesn't sell order-flow history, so we record our own. After 2-3 months of sessions the research loop trains
models on it (step 4, not built here).

## What it records

Each US trading day, 04:00-20:00 New York (pre-market and after-hours included):

| Stream | What | Who |
| --- | --- | --- |
| `l1` | Bid, ask, sizes, last, volume, high/low, halted flag, shortable shares, about every 250 ms | up to 85 names (15 lines left for the bot) |
| `trades` | Every trade (tick-by-tick "AllLast"): exchange time, price, size, venue, conditions | hottest 3 |
| `quotes` | Every top-of-book change (tick-by-tick "BidAsk") | hottest 2 |
| `depth` | Level 2 book changes, 20 levels a side, by venue/market maker (SMART depth) | hottest 3 |
| `events` | Watchlist adds/drops and why, hot set changes, halts and resumes (crawler, incremental every 2 minutes, millisecond halt times, keyed on the halt id; plus IBKR's own halted flag), every crawler signal id, connection and data errors | all |

The 3/5 limits are IBKR's defaults at 100 market data lines: 3 Level 2 books and 5 tick-by-tick streams.
Quote Booster packs raise them later if needed.

## Watchlist

Built at 04:00 and rebuilt every 15 minutes (`src/tradebot/orderflow/watchlist.py`). Sources, strongest first;
a name in several sources adds their weights:

1. **gap**: crawler `/api/bot/premarket` gappers (whole market, 10%+): the 08:00 NY list from ~08:35 NY, replaced by the 09:00 list from ~09:35 NY (complete lists only)
2. **scanner**: IBKR's own scanner (top % gainers, hot by volume, top losers), live from 04:00
3. **switcher**: today's switcher candidates (paper-log `shadow/switch_candidates.json`, read from the bot's checkout at `/srv/tradebot/paper-log`)
4. **news**: crawler signals for a ticker in the last 20 hours (roundups and repeats left out); new signals
   during the day join at the next rebuild
5. **crawler**: the crawler's ranked catalyst watchlist

SPY, QQQ and IWM are always streamed for context. Never TJX. Under $1 left out.

**Hot set**: every 5 minutes each name is scored by dollar volume traded in the last 5 minutes, boosted by how
far it has moved on the day. The top names get tick-by-tick and Level 2. A hot name keeps its slot at least 10
minutes, and a challenger needs 1.5x the weakest incumbent's score, so slots don't flap.

## Files

On the server, `/srv/tradebot/orderflow/`:

- `<YYYY-MM-DD>/l1.parquet`, `trades.parquet`, `quotes.parquet`, `depth.parquet`, `events.parquet` (zstd);
  during the day these are `<stream>/part-*.parquet`, written every 60 s, joined at the session end
- `<YYYY-MM-DD>/watchlist.json` (latest list and why), `summary.json` (row counts, errors)
- `status.json`: heartbeat every 30 s (connected, names streaming, hot set, rows, last tick age, errors), for
  the overseer
- `backup.json`: last backup result

Timestamps are int64 nanoseconds UTC. `trades`/`quotes` carry both the exchange time (`ts`) and arrival
(`recv_ts`).

Nightly at 20:30 New York the backup timer compacts finished days and uploads them to Cloudflare R2
(`orderflow/<date>/<file>`), then deletes local days older than 21 days once R2 holds every file at the same
size. R2's first 10 GB are free, then about $0.015/GB a month. Expected size is a few hundred MB a day; the first
week's `backup.json` gives the real figure.

## Running it

```bash
python -m tradebot.orderflow.run watchlist      # today's list from crawler + switcher, no IBKR needed
python -m tradebot.orderflow.run check AAPL     # connect, stream one name 20 s, say which data came back
python -m tradebot.orderflow.run record         # the service: record every session
python -m tradebot.orderflow.run backup         # the nightly job
```

Install on the server after `deploy/server/`: `sudo bash /srv/tradebot/bot/deploy/recorder/install.sh`.
Settings: `deploy/recorder/env.example`. Client id 41, Gateway paper port 4002, live ports refused, paper
accounts (`DU…`) only.

Until the paid data is on, set `ORDERFLOW_DELAYED=1`: it records free 15-minute delayed Level 1 so the
plumbing can be tested. Tick-by-tick and Level 2 need live subscriptions.

## IBKR market data (James subscribes in Client Portal)

Prices from IBKR UK's market data page, non-professional, per month:

| Subscription | Cost | Gives |
| --- | --- | --- |
| NYSE (Network A), Network B, Nasdaq (Network C) Level 1 | $1.50 each, $4.50 total | Consolidated quotes and trades for every US stock; enough for `l1` and tick-by-tick |
| Nasdaq TotalView-OpenView | $16.50 | Level 2 (`depth`), the full Nasdaq book |

- The cheaper route to Level 1 is Networks A+B+C ($4.50). The "Snapshot bundle + Add-On Streaming" route costs
  $10 + $4.50 unless the $10 is waived for trading activity.
- IBKR switches market data on only when the account holds at least USD 500 equity plus the subscription cost.
- Subscriptions are bought on the live account and shared with paper (Settings → Paper Trading Account → share
  real-time market data).
- TotalView shows Nasdaq's book. For NYSE-listed names it shows only the Nasdaq venue's orders (NYSE OpenBook is
  $25 a month more and isn't planned). Most hot small caps are Nasdaq-listed.
- **A live login elsewhere takes the data.** While the paper Gateway records, a live TWS or IBKR Mobile session
  that pulls market data cuts the paper feed (error 10197, logged in `status.json`).

### Competing sessions (error 10197)

IBKR gives market data to one session per username. While TWS (live or paper) or IBKR Mobile is open on James's
username, the server's paper Gateway gets no data (`status.json`: `"competing_session": true`, rows stop). Use
Client Portal in a browser instead during US hours. The recorder heals itself: after 5 minutes with no Level 1
update from any name it cancels and re-requests every stream (an `events` row `resubscribe`), every 2 minutes
until data flows again.
