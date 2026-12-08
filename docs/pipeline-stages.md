# Pipeline stages (phase 2 of the pipeline plan)

Plan: https://claude.ai/artifact/WQmkqjbwJirnxQHSBgKbgU. James's direction (4 Dec 2026): the decision bot
is a strategy allocator. It weighs every candidate from every proven strategy against live prices,
news and market conditions, so the stages are built for several strategies at once.

```
crawler -> SETUP (each strategy) -> DECISION (shared checks, later the allocator) -> EXECUTOR -> reviewer, overseer
```

## Setup stage: one shared setups file

Each pass, every strategy writes its new candidates to `<state>/days/<date>/setups.jsonl`
(`tradebot.pipeline.setups`), in one format: strategy, sleeve, symbol, side (buy/short), score,
eligible, stop %, hold, ladder step and tested net % per trade from the registry, and `evidence`
(the strategy's own fields: reclaim bar and VWAP; squeeze run % and peak). Writing a setup never
places an order. The VWAP reclaim trader and the squeeze shorts both write here.

## Decision stage: shared checks

`tradebot.pipeline.decide` holds the checks that protect the account once, not copied per bot:
the TJX block, the kill switch, symbols held by another bot, and the rulebook account limits.
Each strategy lists its checks in order (`first_failure`), and the first failure is the logged reason.
The allocator (phase 4) will sit after these checks and can only choose between candidates that passed.

## Strategy registry

`config/strategies.yaml` (`tradebot.pipeline.registry`): per strategy, the sleeve, side, hold, ladder
step (research, shadow, paper, small_live, live), the backtest it was admitted on, and a risk budget
for the allocator. Changing it is a rule change: a PR James approves.

## Shadow strategies (added 5 Dec 2026)

So the allocator has more than two strategies to weigh, research near misses sit in the registry at
ladder `shadow`. They are recorded and never traded (`registry.may_trade` is false for them). Each
entry has a `research:` block naming the research Family (`research/autolab` or
`research/newsevents`), its size tier and its settings (explicit, or `ledger` for the walk-forward
pick in the research ledger). It also has `needs:` for what is missing before it can produce live
setups (`live_sec_feed`) or trade for real (`margin`). The order was agreed with the audit thread and
approved by James on 5 Dec: long-only first, because the account is cash only.

`tradebot.pipeline.shadow` runs nightly in the analyst workflow, after the borrow snapshot:

1. It downloads a ~55-session daily panel of every active US stock from Alpaca, adjusted plus the
   raw close (about 210 requests, 1-2 minutes).
2. It runs each Family's own `signal` code on the panel. Every signal on today's bar becomes a setup
   in `days/<date>/setups.jsonl`, with entry at the next open as in the backtest, `ladder: shadow`,
   and evidence (tier, settings, close, dollar volume, `easy_to_borrow` for shorts). There is at most
   one open setup per strategy and stock. TJX is recorded as not eligible and never followed.
3. Once a setup's holding period has passed, it is scored with the research engine's own simulator
   (`engine.simulate`: gap-aware stops, IBKR Tiered fees, spread, borrow).
4. Output on `paper-log`: `shadow/setups.csv`, one row per setup with columns strategy, family,
   tier, side, symbol, signal_date, hold, stop, params, status (open, closed, not entered, no data),
   entry_date, days, gross_pct, net_pct and scored_on. There is also `shadow/latest.json` (per
   strategy: status, waiting_for, since, setups, open, closed, net_pct, wins, today) and
   `latest.md`.

The step does nothing while the market is open, and runs once a night: the workflow fires at 20:20
and 21:20 UTC to cover summer and winter time. Strategies whose data or research code is missing
show as "waiting" and start by themselves once it arrives. The two from the research loop's PR 40
arrive when that PR merges. The insider and 8-K ideas need a live SEC feed, which is the next build.
Promotion from shadow to paper is a rule change: a PR plus James's OK.

## Strategy switcher forward test (added 6 Dec 2026)

James, 6 Dec 2026: run the research loop's strategy switcher (`strategy_switch_book`) in real time across the bots and
the dashboard, starting from the positions it would already hold. It is registered at `shadow`: records only, no orders.
Code: `src/tradebot/pipeline/switcher.py`.

How it works. The switcher has a pool of 24 tested strategies. Each one is ON only when its average result in earlier
years, in market conditions like today's (VIX band, S&P trend, how hot the movers are), is above +0.5% a trade.
Each day it takes at most 3 new trades: the signals from ON strategies with the best expected result, one per stock.

Who does what, each trading day:

1. **Research loop, every 3 hours**: publishes `autolab/switch_today.json` on paper-log: the conditions, and for each
   strategy its settings, on/off, expected net and (for the session in `as_of`) its own `signals`.
2. **After the close** (post-day analysis, step "Strategy switcher"): downloads about 480 sessions of daily bars for
   every stock with $1m+ a day traded, runs each strategy's own research signal code, and writes
   `shadow/switch_candidates.json`. It also marks every open position with the research simulator (next-open entry,
   stop, exit at the close of the last holding day, IBKR Tiered fees, spread, borrow) and closes the finished ones.
3. **09:00 New York** (the paper trader's first pre-market pass): fixes the day's picks with the newest research table,
   writes them to `days/<date>/setups.jsonl` and `shadow/switch_setups.csv`, and decides which ones the capped account
   takes. If no pre-market pass runs that day, the day has no picks; nothing is filled in afterwards.

Two records are kept side by side:

- **All signals**: every pick, no limit on open positions. Started with the 27 positions held at the 4 Dec 2026 close.
- **Account**: starts at £2,000 at the 4 Dec 2026 close; £250 is added at the start of each month from January 2027
  (James, 6 Dec). 5% of the account per position, 5 open at most, no second position in a stock it already holds.
  It starts EMPTY (James, 6 Dec 2026) and takes live picks from 7 Dec, up to 3 a day until 5 are open. It passes
  over picks when its slots are full, so the two records differ a lot. The other option (carrying in the 5 positions
  the capped research account held at the start, at £100 each valued at the 4 Dec close) is still supported:
  set `account.carry_in` to true in the start file.

Both starting books are in `config/switcher_start.json` (from the research loop). Positions held at the start are
marked `start` so picks made live can be judged on their own. The start file is re-applied each time the ledger is
read, so a correction to which positions the account carries in takes effect on the next run.

What the bot computes itself: the 18 price-based strategies (the first live check matched the research loop on 18 of
18). Crash-odds shorts come from the research loop's `signals`, used only when its table is for the same session.
Not linked yet, so they can be ON but add no picks: the squeeze short (needs the squeeze bot's entries), the
extended-hours gap fade (needs a pre-market volume scan). The insider and buyback book runs its two insider-buy
parts from the crawler's live Form 4 feed (see "Insiders book" below); its buyback part waits for share counts.

Borrow for shorts is charged at the dearer of the research loop's flat yearly rate, the strategy's own rate and the
latest IBKR fee from the shared short-side data. Every short is marked as needing a margin account.

Rules that keep the record honest (from the independent review on 6 Dec 2026):

- Picks are fixed only on the session right after the signal (`for_session` in the candidates file). A missed day is
  never filled in later.
- "One open trade per stock per strategy" uses a stored record of kept signals (`shadow/switch_chain.json`), started
  once from the year start, not a recompute of history each night.
- A stop hit on the latest bar closes the position that night, so it frees its account slot for the next morning.
- A night on which a strategy's code failed is redone by the next run, until that session's picks are fixed.

Outputs on paper-log: `shadow/switch.json` (dashboard page "Strategy switcher" and the nightly report),
`shadow/switch_setups.csv` (the ledger), `shadow/switch_candidates.json`, `shadow/switch_chain.json`, `shadow/switch.md`.
To start it or redo a failed night, run the workflow "Strategy switcher (run now)".

### Live price re-check (added 6 Dec 2026, records only)

James, 6 Dec 2026: a pick is chosen on the signal close, so by the open and through the day the live price may have
already made or undone the move, and that could change which candidates are best. The research loop has no
all-market intraday history to test this on, so it is logged forward. Nothing changes in the picks or the account:
those stay on version 1 (top 3 by expected net, entered at the open).

On the entry day, the pre-market passes, the first pass after the open and every 15-minute pass append one row per
candidate (every signal from a switched-on strategy, not only the top 3; never the watch list) to
`shadow/switch_intraday.csv` (`switcher.recheck`):

| Column | Meaning |
| --- | --- |
| `phase`, `bar`, `at` | `premarket`, `open` (first pass after the open) or `scan`; the 15-minute bar; New York time |
| `rank_v1`, `expected_net_pct`, `signal_close` | the version 1 order and its inputs |
| `live`, `live_at`, `live_age_min` | latest IEX trade (or the middle of the quote if there is no trade), and how old it is |
| `move_pct` | move since the signal close in the trade's direction: a short that has fallen is positive |
| `score_minus`, `rank_minus` | expected net minus the move (the move has used up some of the result), and the rank it gives |
| `score_plus`, `rank_plus` | expected net plus the move (the move is confirmation), and the rank it gives |
| `shortable`, `easy_to_borrow`, `tradable` | shorts only: the broker's flags at that moment (blank = lookup failed) |
| `halt_min_ago` | minutes since the news feed's latest trading halt in the stock today, if any |

A missing price is left blank, never guessed. The research loop reads this file to compare "would have swapped or
skipped" with what version 1 did; any rule that comes out of it is a new trial for its gates.

### Pre-market gap fade list (added 6 Dec 2026, records only, under cross-check)

The switcher part `ext_volume_gap_fade_short` shorts a stock that is gapping up before the open on extreme
out-of-hours volume. It is decided at 09:00 New York from pre-market data, so the nightly step cannot make its
picks. `pipeline/extfade.py` builds the bot's own list in two steps:

1. **Nightly** (`save_universe`): every stock in the two size tiers at the close, with its 14-session average
   volume in unadjusted shares and its raw close, goes to `shadow/switch_extfade_universe.json`.
2. **Pre-market, the pass from 09:15 New York** (`scan`): 15-minute consolidated bars (raw prices) for those stocks
   from 17:00 the evening before to 09:00. The free data plan holds consolidated bars back 15 minutes, so the
   08:45 bar is first available at 09:15. Out-of-hours volume (evening bars 17:00 to 19:59 plus today's 04:00 to
   08:59; the 16:00 hour is left out because it carries closing-auction prints) as a share of average volume, and
   the last pre-market price against the previous close, are checked against the research loop's settings for the
   tier. The list goes to `shadow/switch_extfade.json` (`signals`, a `near` watch list, the settings used) with one
   line a day in `shadow/switch_extfade_log.csv`. TJX and the other excluded symbols are never fetched.

It adds **no picks**: the day's picks are fixed at 09:01 and this list is made after that. Each night `compare`
sets the list beside the research loop's own for the same day (`ext_signals` in `autolab/switch_today.json`, once
it publishes one) and appends to `shadow/switch_extfade_check.csv`. Replayed against the research loop's stored
features for past sessions, the two lists matched (see the pull request). The part is switched on only after the
live lists have agreed for several days, and that needs a second pick step at 09:16.

A second check uses the crawler (9 Dec 2026). The scan also saves every universe stock that is 10%+ up before
09:00 (`gappers`). Each night, before the universe moves on, `crawler_check` compares that list with the crawler's
whole-market 09:00 list (`/api/bot/premarket?date=`, used once it says `complete: true`). Only stocks the scan
covered are compared. A stock within 2 points of the 10% line on either side counts as borderline, not a miss.
One row a day goes to `shadow/switch_extfade_crawler.csv` (both, bot_only, crawler_only, borderline, median gap
difference, same). The crawler's list arrives at about 09:35, after the open, so it can only check the scan; it
can't replace it.

One known difference that cannot be seen at 09:15: the research rule drops a stock with no open, or whose open is
more than 50% away from the pre-market price.

### Borrow check and kept history (pre-Monday audit, 6 Dec 2026)

James, 6 Dec 2026: for now the account skips a short that IBKR cannot lend, and flags that it skipped it.

- **Where the evidence comes from.** IBKR publishes a list of every US stock it has shares to lend, with the fee and
  the shares available. The nightly short-side top-up already downloads it. The switcher's nightly step stores the
  rows for its own universe in `shadow/switch_borrow.json` (`null` = IBKR's list does not show the stock).
- **At 09:00 New York** each short pick gets `borrowable` (IBKR: yes / no / not known), `ibkr_available`,
  `ibkr_fee_pct` and Alpaca's `shortable` flag at that moment, in the ledger, the day's setups and the dashboard.
- **The account** (`account.require_borrow` in `config/switcher_start.json`, on) does not take a short whose
  `borrowable` is no. The pick keeps its rank, stays in the all-signals record, and is listed as skipped with the
  reason. "Not known" is never treated as no. The skipped pick's slot is not given to a lower-ranked signal.
- Limits: the list is last night's, not live, and it is IBKR's general list, not James's own account. Tie it to the
  real account once that is live. `record.new_shorts_by_borrow` splits live short results by this flag.
- **Kept history.** `shadow/switch_days/<date>.json` is the day's decision as it stood when the picks were fixed
  (conditions, every strategy's on/off and expected result, picks, spare signals, watch list, account).
  `shadow/switch_equity.csv` has one row per session with the account's value at that close, for the comparison
  with the benchmark path.

### Changes after the audit (6 Dec 2026, evening; James: "flow through the rest of your recommended changes")

- **Late picks.** If no pre-market pass fixed the day's picks, a pass in the first 45 minutes after the open still
  does (`premarket.late_pick_minutes`), marked `late` in the ledger, the setups and `finalized_late` on the page.
  The inputs are last night's candidates and the entry is still scored at the official open, so nothing is known
  that was not known at 09:00. After that window the day has no picks, as before.
- **Overseer.** 50 minutes after the open it raises an alert (never a halt) if today's picks were not fixed, or if
  last night's step made no candidates for today.
- **Stand-ins.** When the account skips a short (no borrow, or one share costs more than the 5% stake: a short
  cannot be part of a share), the next spare signal the account can take stands in for it, in the account only
  (`substitute_for`). The all-signals record keeps the research rule's top 3 and never counts a stand-in.
- **Squeeze short linked.** `switcher.squeeze_signals` runs the live squeeze rule (`squeeze/rules.py`,
  `config/squeeze.yaml`) on the nightly panel, the same way the research family does. Checked on real data: the
  same signals as the research pool on 299 of 299 sessions, and the same stops. The stop is set from the run's
  high once the entry price is known. Candidates made by older code are redone until picks are fixed
  (`CAND_VERSION`).
- **Benchmark account.** `shadow/benchmark_setups.csv` runs the benchmark rule (crash-odds short, 3%+ odds, 5-day
  hold) forward on the switcher account's terms, and `switch_equity.csv` gains `benchmark_gbp`. Its signals need the
  crash-odds model, so the research loop must publish them as `benchmark` in `autolab/switch_today.json`:
  `{"signals": [...], "settings": {"min_odds": 0.03, "hold": 5, "stop": null}, "tier": "small",
  "borrow_flat_per_year": 0.5}` for the `as_of` session. Until then the page says it is waiting.
- **Confidence, logged only.** James, 6 Dec 2026: bigger positions only in the right conditions and on the bot's
  confidence, from a rigid, data-backed score per strategy. James, 6 Dec 2026 23:19: the forward-test ACCOUNT
  stakes by `stake_floor_pct` (`account.stake_rule` = `evidence_floor` in `config/switcher_start.json`; `flat`
  goes back to 5%), with the flat 5% (`stake_flat_gbp`) and the no-floor stake logged beside it. Still no orders. The
  research loop publishes a `confidence` block on every row of `autolab/switch_today.json`, and the bot logs it on
  each pick in `switch_setups.csv` (`switcher.sizing`), in percent:

  | Column | Meaning |
  | --- | --- |
  | `expected_net_pct`, `conf_past_trades` | the strategy's expected result today, and its past trades in today's conditions |
  | `conf_spread_pct` | how widely its trades varied on earlier years |
  | `conf_lower_bound_pct` | a cautious estimate: expected minus spread / sqrt(past trades + 30) |
  | `stake_gain_pct`, `stake_gain_gbp` | shadow stake by expected gain: 5% x expected / 2%, kept between 2.5% and 10% |
  | `stake_floor_pct`, `stake_floor_gbp` | the same, but never over 5% with fewer than 20 past trades (5% if the count is unknown): the account's stake |
  | `stake_flat_gbp` | the flat 5% stake, for comparison |
  | `conf_source` | `research` (from the block) or `bot` (no block yet: the two stakes worked out by the same rule) |
  | `ibkr_fee_pct`, `ibkr_available`, `shortable` | shorts: the borrow evidence when the pick was fixed |
  | `open_move_pct`, `open_spread_pct` | from the first pass after the open: the overnight move in the trade's direction and the quoted spread (IEX quotes only, so often wider than the whole market's) |

  Every candidate, not only the picks, carries `lower_bound_pct`, `stake_gain_pct`, `stake_floor_pct` and
  `spread_pct` in `switch_intraday.csv`. `stake_gbp` is what the account actually put on. This replaces the
  earlier high / normal rule, which did no better on history than a flat stake of the same average size.
- **10-slot account, recorded only.** James, 7 Dec 2026: the research loop found the 5-slot account uses about a
  quarter of its money and skips signals when full. A second account (`account.wide` in
  `config/switcher_start.json`) runs beside it: the same start (£2,000 at the 4 Dec close, empty, £250 a month
  from January 2027), picks (3 new a day at most), stake rule, borrow and share-price skips and fees at its own
  real stake, but up to 10 open. Ledger columns `account10`, `stake10_gbp`, `fee_extra10_pct`, `account10_why`;
  `account10` in `shadow/switch.json`; `value10_gbp`, `open10`, `closed10` in `switch_equity.csv`. A stand-in for
  a short with no borrow is recorded when either account that skipped the original can take it. The 5-slot
  account stays the main one.
- **Insiders book (`pipeline/insiderbook.py`, 9 Dec 2026):** the research loop's `insider_buyback_book_long` now
  gets picks from the crawler insider filings the bot stores under `crawler/days/`. Open-market buys (Form 4 code
  P) count on the first session on or after their New York filing date. A signal needs a buy filed today, $100k+
  of buys filed in the last 10 sessions, the main size tier and a market value of $1bn+ (SEC share count x today's
  close, as research measures it; else the crawler's figure). After a 30%+ fall over 20 sessions it is the dip
  version (hold 10, 15% stop), otherwise the plain one (hold 20). These are the settings each part's walk-forward
  chose for 2024 and 2025. Buys filed after the evening step count one session late. The buyback part (share count
  down 3%+ a year) still waits for live share counts. Buys that missed only on size are listed under `bot_near`.
- **Still not linked:** the buyback part of the insiders book. The pre-market gap fade has its own list under
  cross-check and adds no picks yet (see above).

## Proof that nothing changed

`tests/test_stage_replay.py` replays one pass with a fake broker (buy and benchmark, TJX, low score,
not eligible, already traded, held short, already seen, stale quote, daily-halt rejections) and
compares every logged decision with a golden record taken from the code before the split.
`tests/test_stage_gate_squeeze.py` does the same for the squeeze gate's reasons and their order,
and it passes on both the old and the new code.

## Next steps

- Executor: one broker adapter (orders, stops, fill records) shared by both bots, so IBKR is one
  new adapter rather than a rewrite.
- Record each pass's inputs when there are setups, so any stored day can be replayed end to end.
- A live SEC filings feed (Form 4 insider trades, 8-K items, shares outstanding) so the news shadow
  strategies can run.
- Condition features (trend, volatility, breadth, news tone) logged each pass, then the allocator.
- **Live borrow figures (6 Dec 2026).** At 2:01 PM UK the pre-market step asks the crawler's `/api/bot/borrow` (IBKR's
  public lending list, copied about hourly) for the day's short picks and spare signals, and lays the answer over the
  nightly list in `shadow/switch_borrow.json`. If the crawler is down, not set up, or its copy is over six hours old, the
  nightly list decides as before. Each pick records `borrow_source` (`crawler` or `nightly`) and `borrow_as_of`. The
  after-close step and "Strategy switcher (run now)" do the same for the provisional picks, so the page shows IBKR's fee,
  shares and the data's age before the picks are fixed. Share classes are spelled one way ("BRK B" = "BRK.B").
- **Borrow-fee skip.** The account passes on a short when IBKR's fee above the flat rate the tests assumed, over the
  hold (calendar days), is at least the expected gain (`account.skip_if_borrow_costs_more_than_edge`). The pick stays in
  the all-signals record with the reason, and the next spare signal may stand in, as for a stock with no shares.
- **Crawler handover, 8 Dec 2026.** `corporate_actions` is read again, about three times a day (it was paused on
  7 Dec while the crawler fixed a heavy query; `CRAWLER_CORPORATE_ACTIONS=0` switches it off), and never while the
  crawler's health says it has paused itself. `config/news_gaps.json` lists windows in which the crawler was not
  collecting (first entry: 7 Dec 2026 20:20 to 22:59 UTC, marked "pending backfill" while the crawler project
  tries to refill it; set its status to "backfilled" once re-checked and it stops counting); `news.in_gap(ts)` tells a backtest or review that a
  quiet period there is missing data, and the list is copied to `crawler/latest.json` as `incomplete_windows`.
  `seen_delay` in the same file gives, per day, how long after publication the crawler first saw wire releases
  (count, median, 90th percentile, share within 5 minutes), to confirm the faster polling from 7 Dec 23:00 UTC.
- **Crawler fields stored, used by no rule.** `crawler/latest.json` gains `corporate_actions` (every 3 hours) and
  `borrow_changes` (hourly; also appended once each to `crawler/borrow_changes.jsonl`). The crawler smoke test checks the
  three new endpoints against `worker/BOT_API.md`.
