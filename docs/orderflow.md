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
far it has moved on the day, and x1.5 when news, a pre-market gap or a switcher pick is behind it (the slots go to
in-play stocks with a reason, the setups the bot will trade). The top 3 names get tick-by-tick and Level 2. A hot
name keeps its slot at least 15 minutes (a whole episode), and a challenger needs 1.5x the weakest incumbent's
score, so slots don't flap.

**ETFs filtered out** (`exclude_etps`, James 9 Dec 2026): the account can't trade ETFs/ETNs incl. leveraged and
inverse ones (permission retry ~7 Jan 2027), so they never stream or take a hot slot; SPY/QQQ/IWM (core) stay. The
check uses IBKR's contract details (stockType), plus the fund name for single-stock leveraged ETFs ("2x Long AVAV"),
cached per name; each ETP seen is logged as an `instrument` event with its underlying.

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

## Research outputs (features, tape report, backfill)

All research only; nothing here places orders.

- **Features** (`src/tradebot/orderflow/features.py`): one row per symbol per minute in `<day>/features.parquet`.
  Level 1: mid, spread (bps), top-of-book size imbalance, volume. Tick-by-tick trades: prints, volume, buyer- vs
  seller-initiated volume (quote rule, then tick rule), trade imbalance, VWAP, average size, block share (prints of
  $10k+), tape speed and busiest second. Tick-by-tick quotes: order-flow imbalance (Cont, Kukanov and Stoikov 2014).
  Level 2: book rebuilt from IBKR's insert/update/delete messages; top-5 bid/ask size, imbalance over 5 and 10 levels.
  Labels: this minute's return and the next 1, 5 and 15 minutes (log, from the mid).
- **Tape report** (`report.py`): `<day>/tape_report.md` + `.json`, copy in `/srv/tradebot/orderflow/reports/`.
  Per hot name: move, prints, buyer share, spread, busiest second, book imbalance, strongest pressure bursts and what
  followed, and a 5-minute table. Across hot names: how each signal lined up with the next 5 minutes (rank
  correlation, top vs bottom fifth). One day is an anecdote; the research loop pools days.
- Both are made by the nightly backup (20:30 New York) before upload, or by hand:
  `python -m tradebot.orderflow.run analyse [--day YYYY-MM-DD]`.
- **Historical ticks backfill** (`backfill.py`, timer `tradebot-orderflow-backfill`, Mon-Fri 20:45 New York, stops
  03:30): IBKR `reqHistoricalTicks` trades (09:30-10:30) and quotes (09:30-10:00) for name-days from
  `config/orderflow_movers.csv` (Jan 2025 on, |move| 25%+ or gap 20%+, $1+, $5m+ traded). Two picks per date:
  **gap** = top 5 by |opening gap| among 20%+ gaps (known at 09:30, no hindsight; 2,283 name-days) and **move** = top 5
  by dollar volume (chosen with the whole day's move: hindsight, rank statistics only; 2,421). Order: gap picks before
  the research holdout (`holdout`, 2025-12-01) oldest first, then move-only picks before it, then later dates newest
  first. `history/picks.csv` and the pool's `pick` column say how each name-day was chosen. Caveat: the $1+ and $5m+
  filters use the same day's close and volume (mild hindsight on which names exist, not on direction). Read-only, client id 61, 12 s between requests (50 per 10 min, IBKR allows 60), so it
  never competes with the recorder. No Level 2 history exists at IBKR. Files: `history/<date>/trades/part-<SYM>.parquet`
  and `quotes/`, progress in `history/progress.json`; uploaded to R2 under `history/`. A name whose median print is
  more than 35% from the daily close is skipped as a reused ticker or split mismatch. Features work on these days too:
  `run analyse --day history/<date>`.

## No PC needed (tradebot-sync)

`deploy/server/sync.sh` runs every 10 minutes (`tradebot-sync.timer`, as root):

1. **Deploy:** when GitHub `main` moves, the server matches it, reinstalls Python packages if `pyproject.toml`
   changed, installs changed systemd units, restarts the dashboard watcher if broker code changed, and restarts the
   recorder for orderflow/crawler code, but only before 09:15 or after 20:05 New York (never in regular hours). IB Gateway is never
   restarted automatically; a compose change is flagged as `gateway_change_pending`. So merging a PR on GitHub (phone
   is fine) is a deploy.
2. **Report:** a snapshot goes to branch `paper-log`, folder `server/`: `status.json` (services, code version, pending
   restarts, reboot flag, disk), `orderflow_status.json` (recorder heartbeat), `orderflow_backup.json`,
   `orderflow_watchlist.json`, `orderflow_last_summary.json`, `backfill_status.json`, `reports/<day>.md` (tape
   reports), `recent_warnings.txt` (last 15 min of recorder/Gateway warnings) and `deploys.txt`.

One-time install (the last step that needs the PC): `sudo bash /srv/tradebot/bot/deploy/server/install_sync.sh`.

### Backfill study and weekend runs (9 Dec)
- The Friday-night backfill keeps running through the weekend, until Monday 03:30 New York (`stop_time` skips Saturday
  and Sunday), which roughly doubles the weekly throughput. `history/status.json` updates after every name-day.
- After each run, `history_study.py` puts every backfilled day through `features.build` (the same features as the
  live recorder and the hourly engine). It pools per-name-day rank correlations and top/bottom-fifth next moves for
  trade_imb, ofi_norm, block_share, speed, max_speed, avg_size and spread, with t-stats by name-day and by date, into
  `history/study.md` and `.json`, mirrored to paper-log `server/backfill_study.*`. Run by hand: `run study`.
- Level 2 probe: `hot.depth` is 6. If IBKR answers 309 ("Max number (N) of market depth requests"), the recorder
  drops to N for the day (`depth_slots` in status.json), so the account's real cap is learned for free.

### End-of-day 1-minute bars (9 Dec)
Before the movers backfill, each night's run pulls IBKR 1-minute TRADES and BID_ASK bars (04:00-20:00 New York) for:
every name the recorder streamed that day, then tickers with crawler news that day (up to 300), then
`config/orderflow_eod_tickers.txt`, and on Fridays every crawler ticker note (`config/crawler_tickers.txt`, ~4,400
names; the weekend run has room). Two paced requests a name. Output `eod/<date>/bars.parquet`: ts, symbol, open, high,
low, close, volume, vwap, trades, bid (time-weighted), ask (time-weighted), ask_max, bid_min. Level 2 can't be pulled
after the fact (IBKR keeps no book history), so the book only exists for names recorded live.

### Research pool in paper-log (9 Dec)
For the cloud research loop (no R2 access): `pool.py` writes one compact file per day, `pool/live/<date>.parquet`
(hot names only, all features incl. Level 2) and `pool/backfill/<date>.parquet` (backfilled movers), and the sync mirrors
them to paper-log `server/orderflow_pool/{live,backfill}/`. Files are immutable per day (rewritten only if the source
grew) to keep git history small. The sync also builds `history/study.md` once if it is missing.
