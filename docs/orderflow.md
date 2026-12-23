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

### Hot-slot design (FROZEN 11 Dec 2026, selection `2026-12-11.strata3`)

Supersedes the "Hot set" paragraph above. Research on the recordings is only valid if it knows how a name came to
be recorded, so the rule is fixed and carries a label. The three Level 2 / tick-by-tick slots each sample one
situation (`watchlist.pick_strata`, settings under `hot:` in `config/orderflow.yaml`):

| Slot | Takes | Label in the data |
|---|---|---|
| 1 catalyst | the most active name with crawler news or a pre-market gap behind it | `catalyst` |
| 2 no-news | the most active name with no news, gap, switcher pick or halt behind it (an unexplained mover) | `nonews` |
| 3 flex | a name halted or resumed in the last 30 minutes (the latest); else a switcher candidate scoring at least half the best free name; else the most active free name | `flex:halt`, `flex:switcher`, `flex` |

- "Most active" is the same live score as before: log dollar volume of the last 5 minutes x (1 + |move today| / 10).
- A slot with no name of its situation takes the most active free name, labelled `fill`.
- A name keeps its slot 15 minutes. After that it goes when it no longer fits the slot, or when a challenger that
  fits scores 1.5x as much. Challengers only compete inside their own slot.
- The two highest-scoring of the three also get tick-by-tick quotes (IBKR allows 5 tick-by-tick streams).
- A stock the crawler sees halt is put on the watchlist at once (reason `halt`) and stays an hour.
- ETFs/ETNs never take a slot. Level 2 stays at 3 books: 6 were accepted on 11 Dec and ate the data lines.

Where the label is: a `selection` event at the start of every session (label + settings), `slot` and `sel` on every
`hot_on` event, `selection` and `hot_slots` in `status.json`, and columns `sel` and `hot_slot` on every row of the
pool files (`pool/live`, `pool/live_l1`). Days before the freeze say `pre-freeze` (the rule changed on 9 Dec) and
their slots say `score`.

**To change the rule**: give `hot.selection` a new label, describe the change here, tell the research loop, and
update the hash in `tests/test_orderflow.py::test_hot_selection_is_frozen` (the test fails until you do).

### Data lines (11 Dec)

IBKR refuses Level 1 requests with error 101 once the account's lines are full. The recorder then learns the cap
(`line_cap` in `status.json`), stops asking past it, and probes two refused names every 15 minutes.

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
   The repository is public, so `sync.sh` hides IBKR account numbers and the server's name in the logs it publishes.

One-time install (the last step that needs the PC): `sudo bash /srv/tradebot/bot/deploy/server/install_sync.sh`.

### Backfill study and weekend runs (9 Dec)
- The Friday-night backfill keeps running through the weekend, until Monday 03:30 New York (`stop_time` skips Saturday
  and Sunday), which roughly doubles the weekly throughput. `history/status.json` updates after every name-day.
- One stop time is fixed when the run starts and both phases use it (`stop_time`); a start inside a weekday's
  recording hours (03:30-20:05 New York) does nothing. The bars are for the last finished session (`eod_day`) and get
  at most half of the run (`eod_share`). A request IBKR never answers times out after 120 s and the run waits 5
  minutes (`stall_wait`) instead of hanging or writing the name off. The server sync keeps the recorder's systemd
  units equal to the repo on every run. (All from 20 Dec 2026: the unit had been stuck on an 8-hour limit, and a
  run whose bars ended at 03:30 carried on into Friday 18 Dec's session until that limit killed it.)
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

### Gap files and spread files (11 Dec, `quality.py`)

Made with the pool export and mirrored to paper-log `server/orderflow_pool/`:

- `gaps/<date>.json`: holes in a live day, from the number of names with Level 1 rows in each minute of 04:00-20:00
  New York. `no_data` = nothing arrived; `thin` = regular hours with under half the day's usual number of names.
  Also `rth_coverage_pct`. Research must not read a hole as a quiet market. Built from `features.parquet`, so a
  day's file appears after the nightly backup.
- `spreads/<date>.parquet`: quoted spread per symbol and part of the day (`pre`, `open5` = 09:30-09:35, `open`,
  `mid`, `close`, `post`): date, symbol, part, source (`l1` live quotes / `eod` nightly bid-ask bars), price,
  dollar_vol, day_dollar_vol (regular hours), n_min, spread_bps_median/p25/p75/p90.
- `spread_bands.json`: all days pooled by price band (1-2, 2-5, 5-10, 10-20, 20-50, 50+) x daily dollar volume
  (under 1m, 1-3m, 3-5m, 5-20m, 20-100m, 100m+) x part, one vote per symbol-day, with `half_spread_bps_median`
  (one crossing) and `name_days` per cell. For slippage calibration in the research loop.

Live: `status.json` carries `l1_rows_per_min`; the dashboard's 5-minute health check alerts when it is under 100 in
regular hours (`recorder_thin`) or when under 45 names stream (`recorder_few_names`; 60 until 14 Dec, lowered because the line limit settles at 55 to 68 with 3 Level 2 books).

### Deploys and reboots (11 Dec)

New recorder code restarts the recorder only 20:05-03:50 New York or at the weekend. A fix that cannot wait puts
`[recorder-urgent]` in a commit message and may also restart before 09:15, never in regular hours. When Ubuntu wants
a reboot, the sync does it on Saturday 06:00-07:00 New York and starts the weekend backfill again afterwards.

### Server page on the dashboard (11 Dec)

`#server` (Control group) shows what the server is doing: recorder state, names tracked and the data-line limit,
quote rows a minute, the 3 Level 2 slots with why each name holds its slot, the day's slot changes, every tracked
name with why it is on the list, holes in today's recording and the last days' gap files, the Alpaca jobs, backfill
progress, services, disk, code version and the deploy log. It is fed by the watcher's push (`server` in the snapshot,
built by `broker.watch.server_part` from the recorder's `status.json`: `watching`, `hot_slots`, `hot_log`, `quiet`;
plus `/tmp/server_status.json` and the deploy log) and by `/api/server` (jobs and open alerts from KV). A change of
hot names counts as news, so the page follows slot changes within about 10 seconds; otherwise it refreshes with the
heartbeat (3 minutes in US hours, 10 while recording). Read-only.

### History, ticker panel and the news tie-in (11 Dec)

- `history.py` writes `pool/history/<date>.json` and `pool/tracked_history.json` with the pool export: per recorded
  day, one row per stock with why it was tracked, the crawler news items that arrived for it (`crawler_signal`
  events: label, headline, time), minutes tracked, Level 2 minutes by slot, halts, and the regular-hours move, range
  and dollar volume.
- The watcher pushes that file plus the research loop's `autolab/tape_learnings.json` (from the paper-log checkout)
  to the Worker (`POST /api/push/history`, read back by `GET /api/history`) whenever either changes.
- The Server page's History section shows it by This week / This month / All time: totals, "What was learned"
  (findings with status, effect and how many stock-sessions back them), and every stock tracked, each opening to
  its days, reasons, headlines and the findings its recordings fed.
- Clicking the "Names tracked" box opens the live list with why each name is tracked. Clicking any tracked stock
  opens a side panel with our facts about it and the news crawler's own Ticker analysis page
  (`https://stock-crawler.apocf1modding.workers.dev/#/ticker/<SYM>`) in a frame, with a link to open it directly.
- On the News page a story's stock shows "recorded" (and "+ Level 2") when the server recorded it that day or in
  the next session.
- Data lines: the learned `line_cap` now creeps back up by two every 15 minutes after the last refusal, so a
  passing 101 at a rebuild can no longer leave the list stuck low (68 fell to 55 on 11 Dec).


## Order-flow chart and situations table (11 Dec, second part)

- `history.export_tape` writes `<root>/dash/tape/<date>.json` with the pool export: per stock, minute by minute
  (minutes from 04:00 New York): mid price, shares, order-flow imbalance, quote-size lean, and for Level 2 names the
  share of trades at the ask and the 5-level book lean, plus Level 2 periods, news and halts. About 0.5 to 2 MB a day,
  kept 60 days on the server. It is NOT under `pool/`, so it is not mirrored to paper-log.
- The watcher pushes each new or changed day once to the dashboard (`POST /api/push/tape?date=`, remembered in
  `dash/tape/pushed.json`); the Worker keeps it as text under KV `tape:<date>` for 120 days and serves it from
  `GET /api/tape?date=` without parsing it.
- Ticker panel: "Order flow on the day" shows price, buying and selling pressure and shares traded on one time axis
  (5-minute bars, UK times), with the Level 2 periods shaded, news and halts marked, a hover read-out and a
  half-hour table. Pressure uses the order-flow imbalance when most minutes have it, else the quote-size lean.
- Server page History: "Situations covered" counts stock-days by situation (news, gap, no-news mover, halt, switcher
  pick), how many had Level 2 and for how long, and the average regular-hours move. The bar fills at about 100
  stock-days with Level 2: a rough guide, not a research gate.

## Halts file for research (12 Dec)

`pool/halts/<date>.csv` (paper-log `server/orderflow_pool/halts/`), written once a session has finished and never
changed after. One row per halt seen in the session: `date, symbol, halted_at, resumed_at` (UTC; `resumed_at` empty
if still halted at 20:00 New York), `halt_code, reason, news_halt, source` (`crawler` = the market-wide halt feed,
all US stocks; `ibkr` = IBKR's halted flag on streamed names), `halt_id, seen_delay_minutes, watched`. Sessions from
9 Dec 2026; older halts must come from the crawler.

The backup restore test is described in `docs/overseer.md`.

## Liquid in-play slots (19 Dec 2026, label `2026-12-19.liquid18`)

Approved by James on 19 Dec after the first order-flow test batch (project files
`orderflow-ideas/orderflow-ideas-batch1-2026-12-18.md`): 80% of recorded stock-days had spreads of 0.3% or more,
where a round trip costs more than any minute-scale tape edge found so far. So a fixed share of the Level 1 list now
goes to liquid names that are in play, where a small edge can survive costs.

- **Liquid universe** (`orderflow/liquid.py`): US common stocks with a last close of $20+ and $100m+ traded a day on
  average over 20 sessions. Seed in `config/orderflow_liquid.csv` (841 names on 18 Dec); the nightly backup
  refreshes the server's copy (`<root>/liquid_universe.csv`) from Alpaca daily bars when it is over 6 days old.
- **In play** (`watchlist.liquid_rows`): a liquid name with a crawler news signal (last 20 hours), a place on the
  crawler's pre-market gap list, earnings today (crawler calendar, read once at the session start), or a place on
  one of four IBKR scans run over $20+ stocks only (top gainers, top losers, hot by volume, most active by dollars).
  Catalysts add up, so news plus a scanner place ranks above either alone; a name already holding a place gets a
  small bonus so the set does not churn.
- **Reservation** (`watchlist.rank_reserved`): the best 18 take places straight after SPY/QQQ/IWM; the rest of the
  list is the usual ranking. Once IBKR's line limit for the day is learned, the list is cut to it, so the 18 come
  out of the bottom of the usual list (the weakest small names) instead of queueing behind names already streaming.
- **Spread check**: a reserved name quoted wider than 30 bps at a 15-minute rebuild in regular hours (09:45-15:55
  New York) loses its place for the day (`liquid_wide` event).
- **Level 2 unchanged**: a name that is on the list only through the reservation is never offered to the hot-slot
  rule, so `2026-12-11.strata3` still describes what earns a Level 2 slot. A liquid name that would have made the
  usual list anyway (news, gap) competes for a slot as before. Giving one slot to liquid names would be a new hot
  label; not done.
- **Where it shows**: reasons start with `liquid ` (for example `liquid news earnings, scanner HOT_BY_VOLUME`);
  events `watch_selection` (label + settings at session start) and `watchlist` (`liquid`: names holding a place);
  `status.json` `watch_selection`, `liquid`, `liquid_universe`; research pool columns `wl_sel` (the label,
  `pre-liquid` for earlier days) and `liquid_inplay` (true for a name that held a reserved place that day) in
  `live/` and `live_l1/` (pool VERSION 4: every file rewritten once with the two columns).
- **To change it**: new `watchlist.selection` label, this section, the hash in `test_liquid_rule_is_labelled`, and
  tell the research threads.
