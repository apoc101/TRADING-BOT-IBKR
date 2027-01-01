# The research round (instructions for the scheduled Claude session)

The loop is run by a scheduled Claude session in the project thread "Run autonomous strategy research".
Every 3 hours, every day (James, 5 Dec: keep testing until something passes). Each round:

1. Update the repo: fetch `main`; restart branch `claude/project-thread-7pm02p` from it if the last PR merged.
   `python research/autolab/run.py` restores the ledger from project files if the clone is behind.
2. Decide what to test from evidence, in this order:
   a. Run `python research/autolab/run.py` once first (no new ideas yet): it refreshes `reports/context.md`
      (market regime, which signals the market is producing now, paper-trading results, crawler news labels)
      and `reports/forward.md` (how every past idea has done on new data since it was tested).
   b. Read `FAILED_ALREADY.md`, `reports/scoreboard.md`, the vault notes listed in context.md (02 Backtests,
      03 Decisions, 06 Research) and anything new in project files `backtesting-data/`.
   c. Look for ideas on the web: published anomalies (SSRN, Quantpedia, Alpha Architect), practitioner blogs
      and day-trading forums (Reddit, Elite Trader, Trade2Win). A forum post is a source of ideas, never
      evidence. Only take rules that are specific enough to code. Log every candidate in
      `ledger/idea_backlog.jsonl` with its link and a status: queued, tested (family name), duplicate of
      <failed idea>, untestable (why), or handed to pipeline thread (needs news data).
   d. Side mix (James, 4 Dec): cover long-only, short-only AND combined long+short ideas (paired or market-neutral
      books), but at least one idea a round must be LONG-ONLY: James trades a cash account, a margin account is
      only under consideration, so long-only edges are what he can use first. Shorts and long+short are tested
      and reported as "needs a margin account". A long+short book is one idea judged on the combined book
      (add a portfolio-level simulator the first time one is tested; the stat arb long/short book already failed).
   e. Pick 2 to 3 (at most 3 a round, at most ~24 settings each). Prefer: a reason behind it, a large move
      per trade, signals the market is producing now, and anything James asked for. Never a renamed copy of
      a failed idea, never a tweak of a near miss to push it over the line. An idea limited to one market
      regime is allowed but is a new idea with its own name and its own count in the ledger.
3. Add each as a `Family` in `families.py` (signal uses data up to that day's close only) with a test for
   anything tricky. Run `python -m pytest tests/test_autolab.py -q`, then `python research/autolab/run.py`.
4. Do not edit `controls.py` gates, `PASS`, `HOLDOUT_START` or ledger lines to change a verdict. Harness
   bugs are fixed in their own commit, with affected ledger lines moved to `ledger/void/` and explained.
5. `run.py` publishes results to branch `paper-log`, folder `autolab/` (the nightly reviewer, dashboard and
   emails read it from there). Check the log line "publish: results pushed".
6. Commit ledger + reports + code, push the branch, open or update one PR per round.
7. Report in the thread only when there is something James needs: a PROPOSE or WATCH verdict, anything genuinely useful (for example a near miss that keeps
   working on new data, or a finding that changes how a live bot should be run), a near miss in
   the forward log reaching 30 closed trades, or the daily summary (10 PM UK round). Otherwise update the checklist only.
   Send PROPOSE/WATCH results and the path `autolab/reports/latest.json` to the thread
   "Build out the multi-bot pipeline" (it owns the nightly reviewer and the news lab; do not edit
   `src/tradebot/newslab` or `src/tradebot/analyst` from here).
8. Never place orders, never change live configs under `config/`, never use GitHub Actions for compute.
   Promotion to paper or live is James's decision.

Data timing: reuse the cached or shared price panel (`data.build_panel`, up to 7 days old). Download new bars,
and any 5-minute intraday data, only outside US market hours (before 2:30 PM or after 9:15 PM UK on weekdays,
any time at weekends): the paper bots share the Alpaca key and its 200-requests-a-minute limit.

## Added 5 Dec 2026 (James's decisions that day)

- **Cadence stays every 3 hours** (James overruled the audit's "3 rounds a day").
- **Idea quality** (audit, approved): each new idea needs a stock-specific reason or new data behind it. No more
  variants of "short a stretched small cap" or price-only dip longs. Pooled event books count as one idea.
- **Idea inbox**: before choosing ideas, merge new lines from `/mnt/project-files/daily-review/autolab_inbox.jsonl`
  (ids `W<date>-<n>`, from the weekly pattern study) into `ledger/idea_backlog.jsonl`, keeping the W id as the
  source, and test them like any backlog item. Set their `status` when tested: that thread checks it every Saturday.
- **Scenarios**: every test reports results by the fixed bands in `scenarios.py` (reports/scenarios.md). Read it
  before choosing ideas. A conditional rule ("only when VIX is 30+") must be written down before testing, is its
  own idea in the luck bar and must pass the walk-forward. Never pick the band after seeing the table.
- **Price data**: `build_panel()` now appends new days by itself (2-3 minutes, at most every 3 hours, never while
  the US market is open) and re-downloads only stocks whose adjusted history changed. A full download happens
  once a month. Only the newest panel set is kept in project files. `extended.build()` tops up the same way.
- **Mirror**: `run.py` mirrors the ledger to project files at the end; if you edit `shadow.json` or the backlog by
  hand after the run, call `controls.mirror_ledger()` again before finishing (other threads read the mirror).
- **Proposals**: `smallcap_fade_short_book` (small) is PROPOSE since 5 Dec; James has not approved anything.
  Never re-run it or its parts.
- **News tracker inbox** (pipeline thread, PR 49): once that PR is merged, also merge new lines from branch
  `paper-log`, file `news_tracker/autolab_inbox.jsonl` (ids `N-...`, same fields plus a `stats` block) into the
  backlog each round, and set `status` when tested. Dedupe against tested ideas (offerings ~ dilution shorts,
  reverse splits ~ reverse_split_short / the fade book). Its news history starts 29 Apr 2026, INSIDE the locked
  holdout: gate an N- idea only if it can be rebuilt from a pre-holdout source (SEC 8-K items 2015 on, insider
  data, price/volume). If it can't, mark it `forward-only` and track it in the forward log; never judge it on
  holdout-period data.
- **Short-side data** (movers lab, on main since PR 39): `src/tradebot/data/shortdata.py` gives FINRA short interest
  (use `public_date`, never `settlement_date`), daily short volume (2017 on) and IBKR borrow fees; the per-stock
  borrow estimate is `research/movers/crash_short_borrow.fee_model`. For short ideas, report net with the per-stock
  estimate AND with the flat tier borrow; the gates use the more expensive of the two (the fee model is fitted on
  today's fees, which can flatter or punish the past).

### Benchmark account (James, 5 Dec 2026, 10 PM)
- James's current target to beat on history: GBP 36,800, the movers lab's crash short on GBP 2,000 from 1 Jan 2023 plus GBP 250 on the first trading day of each month (GBP 13,750 paid in) to 4 Dec 2026, 5% of equity a position, max 5 open, Tiered, per-stock borrow. Its last year is already-seen data; at end Nov 2025 it stood at GBP 15,694 on GBP 10,500 paid in.
- For every PROPOSE, WATCH or near miss, run `python research/autolab/deposit_sim.py <family>` (same schedule, test years only so the holdout stays shut) and quote the end-Nov-2025 value next to GBP 15,694. It does not change any verdict. Results go to reports/deposit_sim.json.
- Note: the gate's own account check (3 slots, a third each) is far harsher than 5% stakes; quote both.

## Added 7 Dec 2026: hourly intraday pattern engine (James's spec, thread "Build the hourly intraday pattern engine")

The engine (`src/tradebot/intraday`, docs/intraday-patterns.md) analyses every finished trading hour and files its
findings on branch `paper-log`, folder `intraday_patterns/`, once an hour. It proposes nothing itself. Each round:

1. Read `intraday_patterns/queue.json`: `pending` lists the hourly submissions not yet read
   (`days/<date>/hourly/<HHMM>.json`, with a `.md` beside each). Read them, newest `latest.md` first, then
   `knowledge.md` (per-pattern results by time of day, band tables, early-warning table, precursor table).
2. Merge new lines of `intraday_patterns/autolab_inbox.jsonl` (ids `H-...`) into `ledger/idea_backlog.jsonl` and set
   their `status` when tested, as for the W- and N- inboxes. You may also raise your own ideas from the tables
   (for example a band or early-signal cell that keeps repeating); log them in the backlog with the source.
3. Acknowledge: write `reports/intraday_ack.json` as `{"read_through": "<id of the last submission read>", "at": "<UTC time>"}`
   (ids look like `2026-12-07T1030`). `publish.py` pushes it; the engine then drops those from its queue. Until
   then they are kept and re-listed, and flagged after 24 hours.
4. Evidence rules: everything in that folder is live observation on 15-minute-delayed bars with no spread or
   fill model, and many patterns are watched at once. Nothing counts until it is rebuilt on intraday history
   (`intraday.py`, the gapper 5-minute cache; download more only outside US hours) and passes the gates. The
   knowledge base starts 30 Oct 2026, INSIDE the locked holdout: never judge an H- idea on those days; rebuild it
   on 2017-Nov 2025 or mark it `forward-only`.
5. Do not re-run failed work under a new name: smart-money/ICT patterns, EMA retests, stocks-in-play ORB, VWAP dips
   and end-of-day reversal are in FAILED_ALREADY.md. An H- idea that is one of these with a new label is a duplicate.

## Order-flow track (James, 9 Dec 2026: standing part of every round)

James asked for order-flow research as a standing track in every round, with the same pass/fail gates and trial
counting as everything else. The recorder is built by the thread "Build a live order-flow recorder" (docs/orderflow.md,
readers `tradebot.orderflow.features.load/build`). Records and research only.

- **Data**: (1) history backfill, top 5 movers a day since Jan 2025, 09:30-10:30 NY trades + quotes, no L2,
  `history/<date>/` in R2 bucket `orderflow` with `features.parquet`; (2) live sessions from 8 Dec 2026,
  `<date>/features.parquet` (1-min bars: trade_imb, ofi_norm, depth_imb5/10, block_share, speed, spread_bps,
  l1_imb, labels fwd_1/5/15), the book on 3 hot names (TotalView from 9 Dec); (3) end-of-day 1-min TRADES and
  BID_ASK bars `eod/<date>/bars.parquet`. Status and the pooled first-pass study mirror to branch `paper-log`
  folder `server/` (backfill_status.json, backfill_study.md/.json); read with `gh api`, no server access.
- **Each round**: read `server/backfill_status.json` and `server/backfill_study.*`. When a pooled feature file
  is reachable from the cloud session, test at most one tape idea a round (counts toward the 2-3), as a Family
  prefixed `tape_` logged in the same ledgers.
- **What to test first**: trade-only signals on the backfill (buy/sell pressure, block prints, tape speed) against
  the next 5-15 minutes, judged by date, net of Tiered fees plus half the quoted spread each way. Book signals
  (depth imbalance, OFI with L2) only once about 6-8 weeks of live sessions exist. Treat order flow as entry/exit
  timing on top of the switcher's picks, not as a standalone universe.
- **Gates**: the usual ones where they apply: +0.5%/trade net, 300+ out-of-sample trades, beats random (random
  minutes on the same name-days), deflated Sharpe over all tape trials, locked holdout from 2025-12-01 (the live
  recordings are all inside it). The backfill covers only 2025, so "4 of 5 years positive" becomes "3 of 4
  quarters of 2025 positive", with walk-forward folds by month. A tape idea that clears these is WATCH until it
  also works on 30+ live recorded sessions.

### Daily 4 AM order-book read (James, 10 Dec 2026: every 4 AM UK round after a US market day; 11 Dec: stays DAILY, not weekly)

The 4 AM UK round after each US trading day (normally Tue-Sat; skip when the previous New York session was a
holiday) repeats the first book read of 10 Dec, on top of its usual 2-3 ideas:

1. `pip install pyarrow`, then fetch from branch `paper-log` (`gh api ... -H "Accept: application/vnd.github.raw"`):
   `server/orderflow_pool/live/<date>.parquet` (hot names, Level 2), `server/orderflow_pool/live_l1/<date>.parquet`
   (all streamed names, Level 1 + watch reasons), new `server/orderflow_pool/backfill/` files and
   `server/backfill_status.json`. If the newest session's files are missing, say so and use what exists.
   Read `research/autolab/tape/data_gaps.json` (sessions with missing recorder data, e.g. 10 Dec: nothing before
   12:06 NY) and state every gap in the summary; leave gapped hours out of the signals they affect.
   From recorder PR 118: prefer `server/orderflow_pool/gaps/<date>.json` (gaps[], rth_coverage_pct) when it exists;
   pool rows carry `sel` (selection version; judge only rows from one version together) and `hot_slot`
   (catalyst / nonews / flex:* / fill / score). Spreads for costs: `server/orderflow_pool/spreads/<date>.parquet`
   and `spread_bands.json` (part x price band x dollar-volume band).
2. Run `python3 -I research/autolab/tape/book_read.py --since 2026-12-09` (all live sessions so far, pooled, Level 1
   and Level 2 together, reads judged by date, net of half the spread each way). Note what changed since the
   previous read: leads that strengthened, faded or flipped. James 11 Dec: every read also compares the newest
   session with ALL earlier recorded sessions (`repeat` per signal: corr by date, dates with the same sign, newest
   vs earlier pooled) and calls out patterns that repeat day after day versus one-day flukes. Reads only what the
   recorder already saved (paper-log); no GitHub Actions. Purpose (James 11 Dec): general day-trading strategy
   development, not only timing switcher picks; a lead can become a stand-alone intraday strategy.
3. Cross-reference: the hourly engine's `intraday_patterns/days/<date>/triggers_*.csv` (bars before trigger_ns only),
   crawler news names (watch reason), and the gap-pick backfill. Write verdicts to `reports/intraday_ack.json`
   `tape_notes` and move `read_through`.
4. Queue every new candidate pattern as a pre-stated `T` entry in `ledger/idea_backlog.jsonl` (counted as a trial).
   Gate trade-only `T` ideas on the gap-pick backfill once it has a few hundred name-days; book ideas wait for
   ~6-8 weeks of sessions. Early reads are descriptive: one week cannot pass the gates.
5. Save the table as project file `autolab/tape/book-read-<date>.md` and the json as
   `reports/tape/book_read_<date>.json`, then post James a clear plain-English summary by about 06:50 UK (book read,
   overnight rounds, anything else useful), with the md file attached. Flag anything strong at once.
6. Update `tape/findings.json` (one entry per finding, stable id, plain-English title James reads directly; status
   lead/testing/passed/failed/watch; include failures). `publish.py` turns it into paper-log
   `autolab/tape_learnings.json` for the dashboard Server page ("what the bot learned").

## Added 11 Dec 2026: audit fixes (James approved the audit "Tape review and research system")

Priorities: rounds work on the fix list first (delisted-stock panel, void-rule re-runs, real borrow for shorts,
measurement); add a new idea only when there is a stated reason behind it (a mechanism, a source, or something a
previous result showed), not to fill a quota. Refresh the cross-thread ideas index (project files `research-index/`)
every round. Always pass `--only <families>` to `run.py` (`--only none` for a round with no new idea): a bare run
tests every untested tier.

- **Once per panel date.** The forward log, context, scenario report and switcher tables run only when the price
  panel gains a day (`reports/daily_state.json`; `--force-daily` overrides). The forward log also writes the
  signals-of-the-day file `reports/signals/<date>.jsonl` + project files `autolab/signals/<date>.jsonl` (one row per
  idea, stock and signal day over 45 days: new signal / open / closed today / closed, net, params). The nightly
  review and the pipeline read it instead of recomputing ideas.
- **Delisted stocks.** `delisted.py list` builds `delisted_symbols.csv` from the FINRA short-volume files (stocks that
  stopped trading 2022 on and Alpaca's asset list drops); `delisted.py add` fetches them, outside US hours only.
  `data.symbols()` includes the list. After it lands, re-run the PROPOSE rows and near misses under the void rule
  and record corrected verdicts in `ledger/amendments.jsonl` (append-only; never edit old ledger lines).
- **Shorts on real borrow.** Where IBKR fee history exists (Dec 2021 on, via `shortdata.borrow()`), short tests
  charge the real fee; outside it, report the estimate separately and do not let pre-2022 estimated-fee years
  decide a short verdict.
- **Family holdout lock.** A new Family that varies an existing one names it as `parent`. A variation whose parent
  (or any ancestor) has already seen the locked holdout is judged FORWARD-ONLY. Its trials count with the family.
- **Forward-only pass rule.** A forward-only idea (variation of a holdout-seen family, crawler-only or tape-only
  data, or history inside the holdout) becomes WATCH only when, on forward data recorded after it was written:
  30+ closed trades (tape ideas: 30+ live sessions), mean net >= +0.5%/trade after Tiered fees, real borrow and the
  recorder's half-spread for its price/liquidity band, t >= 2 by trade, better than a matched random benchmark
  (same days, side, hold, price and dollar-volume band), and worst fall <= 25% at 5% stakes. PROPOSE needs the
  same on 60+ trades.
- **Conditional rules.** An "only when X" rule over k bands counts as k trials.
- **Recorded spreads (report only, from 12 Dec):** every judged idea also reports `oos_net_recorded_spread` and
  `recorded_spread_coverage`: each side charged the recorder's measured half-spread (paper-log
  server/orderflow_pool/spread_bands.json, cells with 10+ name-days) for the trade's price and dollar-volume band.
  First reads (4 recorded days): small names cost 1.5-3% a side at the open, $50+/$100m+ names under 0.1%. Make
  it a gate only after ~20 recorded days, with James's OK.
- **New gates (controls.py, from 11 Dec):** `matched` = beats 95% of random stocks from the same 20-day volatility x
  dollar-volume fifth on the same day; `worst_fall` = at 5% stakes (20 slots) the account's worst fall is no deeper
  than 25%. Both are stricter only; ideas judged before 11 Dec keep their ledger verdict, and re-runs under the void
  rule record the new verdict in `ledger/amendments.jsonl`.

## Added 12 Dec 2026: where each round's output goes (James chose "small PRs + data branch")

- Ledger and reports: run `python research/autolab/push_data.py "<round>: <ideas and verdicts>"` at the end of every
  round. It commits `research/autolab/ledger/` and `research/autolab/reports/` to branch `autolab-data`.
- Code (new Family entries, fixes): keep working on `claude/project-thread-7pm02p`, then copy the changed code files onto a
  fresh branch from main (`claude/autolab-<topic>-<date>`) and open one small PR. Never open a PR from the work branch
  itself (it carries ledger/report files that belong on `autolab-data`). One open code PR at a time; add to it until merged.

## Added 12 Dec 2026 (late): research data upgrade (James approved; 4 rounds a day: 4 AM, 10 AM, 4 PM, 10 PM UK)

- Every round, first step: `python research/autolab/refdata.py snapshot` (once a day; saves the broker's full listed and
  inactive universe to reports/universe/<date>.csv.gz, carried to autolab-data by push_data.py). Use
  `refdata.universe_history()` to catch names that disappear, then add them through delisted.py.
- New point-in-time data in `refdata.py` (branch research-data, from the hand-run backfill parts facts,sic,sp500):
  `fact(mkt, concept, period)` (XBRL fundamentals incl. EntityCommonStockSharesOutstanding and EntityPublicFloat; aliases
  "revenue", "long_debt"), `sector(mkt, digits)`, `sp500(mkt)`, `russell_rank(mkt)` (approximate). Prefer new ideas
  that use them (quality, cash burn before dilution, accruals, sector-relative, index events). Facts count from the
  session after filing.
- SSR: `refdata.ssr(mkt)` marks sessions under SEC Rule 201. Short families now report `ssr_entry_share` and
  `oos_net_no_ssr` (report only; gates unchanged). Name any short near miss whose result leans on SSR entries.
- Halts: forward only. The recorder exports paper-log server/orderflow_pool/halts/<date>.csv from 9 Dec 2026 (date,
  symbol, halted_at, resumed_at UTC, halt_code, reason, news_halt, source). Use it for forward-log and signal checks;
  multi-year halt history needs a crawler hand-off (Nasdaq Trader historical halts), not built.

## Added 21 Dec: GitHub sweep inbox

- Thread "Mine quant repos for testable ideas" (James, 21 Dec) writes `/mnt/project-files/github-sweep/autolab_inbox.jsonl`
  (ids `G<date>-<n>`, same fields as the W-/N-/H- inboxes plus `code`, `nearest_tested`). Merge new lines into
  `ledger/idea_backlog.jsonl` EVERY round and set `status` when tested, as for the other three inboxes.
- That thread hands over code in `/mnt/project-files/github-sweep/code/<G id>.py` (signal function + Family entry).
  Paste it into `families.py`, credit the source repo, and run every gated test here: one ledger, one trial count.
  It does no gated runs of its own and never touches the gates, the holdout or the cache.

## Added 23 Dec: GitHub job minutes, and a public repo

GitHub stopped starting jobs on 23 Dec at about 16:07 UTC (the account's free minutes for the month were used up).
James made the bot repo public that evening and jobs have started again since about 22:20 UTC. What stays:

- At most ONE push a day to the open code PR branch (the 10 PM round), never one per round: each push starts the
  Tests job. Commit code on the work branch in the other rounds (no PR, so no job) and push ledger and reports
  with push_data.py as usual; neither starts a job. December 2026 cost before this rule: about 125 minutes of
  Tests runs from this loop's branches, plus 180 from one stalled download.
- A data download on GitHub still needs James's pick each time, a time budget, a give-up rule and a save step
  that always runs. Prefer fetching from the always-on server where the source allows it.
- The repo is PUBLIC: keep results (verdicts, returns, trade counts, symbols) out of commit messages and PR text.
  Say what changed in the code; results go to the ledger, the reports and project memory.
- The ledger, reports and the three data branches are moving to a private data repo (setting: config/data_repo.txt,
  helper src/tradebot/data/datarepo.py). Until that switch is confirmed, write to the bot repo as before.
- Research code never names a remote or a repository: read and write the data branches through
  `research/autolab/datasrc.py` (fetch, show, ls, api_raw, api_ls, remote). At the start of a round in a fresh clone
  run `python research/autolab/datasrc.py` to pull ledger/ and reports/ from the results branch (run.py does it by
  itself when the ledger is missing). Both folders are in .gitignore: results travel with push_data.py only. For
  the by-hand reads of paper-log in this file, use `datasrc.api_raw("paper-log", path)` or the repo named by
  `datasrc.repo_name()` in a gh api path.
- The four idea inboxes are checked with `python research/autolab/inbox_check.py` at the start of every round
  (it prints the lines not yet in the backlog and writes nothing). Merge each new line into
  `ledger/idea_backlog.jsonl` by hand, keeping the inbox id in the backlog line, and set its status when tested.
- Signals built on stale short-volume data are marked provisional in the signals file; say so in the daily
  summary rather than work around it.

## Added 26 Dec: data freshness

`python research/autolab/freshness.py` (also run by the nightly jobs) writes `reports/data_freshness.json`: the newest
day held in each research data store, and the ideas that read a store past its limit. Such an idea makes no
forward-log signals after the store's newest day, so read this before judging a quiet idea or a near miss. The
filings stores (8-K, insider, other forms, share counts) are only refreshed by the "Research backfill" job on
GitHub, which needs James's pick each time.

## Added 27 Dec: the cross-thread ideas index stays current

`daily_finish.py` (the last step of the nightly jobs) now rebuilds project files `research-index/ideas_index.md` and
`.json` with `research/index/ideas_index.py`, just before publishing. The index had last been built on 11 Dec, so other
threads searching it before proposing an idea were missing everything tested since. It is a read-only summary of the
ledgers. After a hand-run test outside the nightly, refresh it with `python3 -I research/index/ideas_index.py`.
The index also reads the other threads' ledgers named in `ledger/external.json` (added 28 Dec), so add a new outside
ledger there and it appears in the index and its search as well as in the trial count.

## Added 1 Jan 2027: pooled ideas in the forward log show their open positions

A pooled idea (a book or a switcher version: any family that builds its own trade list) counts its still-open
positions, marked at the latest close, inside `closed_trades` and `net` in `reports/forward.json`. Those two keys are
unchanged because other threads read them. Each pooled row now also carries `open_marked`, `closed_only` and
`net_closed_only` (`shadow._open_split`), and `forward.md` prints them beside the count. When summarising the forward
log, use `closed_only` / `net_closed_only` for pooled rows, and remember that the switcher versions share most of
their trades, so one open position can move ten rows at once. Reporting only: no gate, ledger or holdout change.
