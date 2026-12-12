# Hourly intraday pattern engine

A research engine that watches every finished trading hour, records which stocks moved and how, tags the
price, volume and chart patterns it sees, comes back later to check what happened next, and hands the
findings to the research loop ("Run autonomous strategy research", `research/autolab`) every hour.

It proposes only. It never places an order, never changes a rule and never promotes a strategy. A pattern
counts as an edge only after the research loop has rebuilt it on history and it has passed that loop's
gates (out-of-sample, luck test, IBKR Tiered fees).

| System | Job |
| --- | --- |
| Intraday pattern engine (this) | Finds and classifies price/volume patterns, measures what followed |
| Research loop (`research/autolab`) | Turns findings into strategy ideas and investigates them |
| The loop's gates (`controls.py`) | Decide whether an idea is a real edge |

## When it runs

- Anchored on the exchange clock. The first hour (09:30-10:30 New York) is analysed once the 15-minute-delayed
  feed shows all of it: 10:45 New York, which is **15:45 UK**. Then every hour: 11:45, 12:45 ... 15:45 New York,
  and once after the close for the last half hour and the close revisits.
- UK/US clock changes: for about three weeks a year (mid-March, late October) New York is 4 hours behind
  the UK instead of 5. The engine stays with the exchange, so those days start at 14:45 UK. Starting at
  15:45 UK on those days would only add an hour's wait.
- Holidays and half days come from Alpaca's market calendar (fallback: the NYSE holiday rules in `clock.py`).
- Hosting: one extra step inside the existing 15-minute trading pass (`paper-trader.yml`, started by the
  dashboard Worker) and one in the post-day analysis. The step exits at once, with no data request, until
  a window is due, and takes about 5 seconds when it is. No new scheduled job, so it adds roughly a minute
  or two of GitHub Actions time a day at most.
- Missed runs repair themselves: the work list is "every window with no submission file" plus "every row
  with a blank outcome", so the next pass catches up, including the previous day.
- By hand: workflow **Intraday patterns (run now)**. `days: 20` rebuilds the last 20 sessions (seed the
  knowledge base); blank inputs do whatever is due. Run it outside US market hours.

## Delayed data, handled explicitly

- Only finished 5- and 15-minute bars are used, stamped with the exchange's time. A request never reaches
  into the latest 15 minutes.
- Every submission carries the analysis period, when the data became visible and when it was generated.
- Every feature and tag for a window uses bars up to that window's end and nothing later. What happened
  next is measured separately when the row is revisited.
- These are observations of an hour that ended at least 15 minutes ago. They are never trading signals.

## What it records each hour

1. **Whole market scan** (about 5,000 US common stocks; funds, warrants, SPAC shells and TJX left out):
   each stock's move in the window, kept if it is at least $1 and traded $250k+ and 100+ prints in the hour.
2. **Bands**, up and down kept apart: 0-5%, 5-10%, 10-15%, 15%+.
3. **Rows** (`obs_<HHMM>.csv.gz`): every stock that moved 10%+, a random sample of the 5-10% band, and a
   random control group from the 0-5% band (`weight` says how many stocks each sampled row stands for).
   Each row has its move, speed, gap, relative volume, volume spikes, buying/selling pressure, VWAP
   position, range, distance from the day's high and low, how the move ended (sustained, reversed,
   consolidated) and its pattern tags.
4. **Precursor rows**: when a stock moves 10%+ in an hour, what it looked like one hour earlier is also
   recorded, using that earlier hour's data only. Compared with the control group this shows what set the
   big movers apart beforehand. It is a case-control comparison: it gives differences, not hit rates.
5. **Whole-market tables** with no sampling: where a stock stood after 15, 30 and 45 minutes against how
   the hour ended (`early.csv`), and each band against the next hour's move (`transitions.csv`).

## Pattern tags (`patterns.py`)

Chart: breakout / breakdown (volume-confirmed or not), failed breakout, false breakdown, bull and bear
flags, ascending and descending triangles, double top and bottom, head and shoulders (and inverse),
consolidation, higher highs and lows, lower highs and lows.
Price and volume: high relative volume, volume spike, advance or decline on fading volume, accumulation,
distribution, VWAP reclaim / loss / rejection / bounce, continuation, exhaustion, price-volume divergence,
volatility expansion and contraction.

The rules are fixed and simple on purpose. A tag is a description of a shape.

## The feedback loop

Every row is revisited 1 hour later, 2 hours later and at the close (`outcomes.csv`: move, best and worst
point). `knowledge.json` (and `.md`) then holds, per pattern, time of day and horizon: how many times
seen, on how many days, the average move, the move **against stocks that moved the same amount without the
pattern**, significance judged by day (rows from one day move together), how often it followed through,
and the result in the pattern's direction after an estimated 0.45% round trip. Each pattern is labelled:

- **new today**, **tracking** (too little evidence), **needs further investigation**, **established**, or
- **strategy candidate**: 100+ rows on 15+ days, t of 3+ (by day), more than +0.5% net in its direction and
  better than same-size movers. Only then is an idea written for the research loop. The bar is high because
  about 440 pattern, time-of-day and horizon combinations are watched at once: at t of 2, ten or so would
  pass by luck alone.

## Hand-off to the research loop, every hour

- `days/<date>/hourly/<HHMM>.json` (+ `.md`): the hourly submission with the ten sections James asked for
  (movers, strongest patterns, formations, repeats from earlier sessions, movers vs control group, early
  warnings, failed setups, strategy ideas, statistics, confidence and limits) and the four-way
  classification. `latest.json` / `latest.md` are the newest one.
- `autolab_inbox.jsonl`: strategy ideas, ids `H-<pattern>-<time of day>-<horizon>`, in the same shape as the
  other inboxes (entry, confirmation, stop, target, holding period, sample size, evidence, limits).
- **Queue** (`queue.json`): a submission stays listed until the research loop acknowledges it by publishing
  `autolab/intraday_ack.json` with `{"read_through": "<last id read>"}`. Unread items are re-listed in every
  later submission and flagged after 24 hours. Nothing is discarded.

## Order flow from the recorder (from 9 Dec 2026)

The order-flow recorder on the always-on server (docs/orderflow.md) streams, in real time, Level 1 for about 85
names (gappers, scanner movers, switcher candidates, news names) and every trade, quote change and the Level 2 book
for the hottest few. The engine runs on GitHub and cannot read the server's files, so:

1. **Server**: the 10-minute sync (`deploy/server/sync.sh`) runs `python -m tradebot.intraday.tape`. For every
   hourly window that ended 2+ minutes ago it writes one row per streamed stock to the trading log,
   `server/intraday_tape/<date>/<HHMM>.csv`, and the sync pushes it. Columns: minutes streamed, the hour's move from
   the mid, spread, quote imbalance (bid size against ask size), volume, and for names with every trade: buyer
   share, trade imbalance, block share, average print, busiest second, order-flow imbalance, and the Level 2 book
   imbalance. The `_last15` columns are the final 15 minutes of the hour. Only minutes that started before the
   hour ended are used. Built from `tradebot.orderflow.features` (owned by the recorder).
2. **Engine**: each hourly submission has an `11_order_flow` section: how many stocks were streamed, the
   movers' order flow, and the strongest buying and selling tapes. If the server's file has not arrived yet it
   says so, and the hour still joins the knowledge base later.
3. **Knowledge base**: `order_flow` tests each feature against what the same stock did the NEXT hour, across the
   streamed stocks: rank correlation within each hour, averaged by day (t by day), and the next-hour gap between
   the top and bottom thirds. The same evidence bar applies (15+ days, t of 3+, a gap above costs) before an
   `H-orderflow-...` idea goes to the research loop.

**Working with the research loop on the tape** (James, 9 Dec: "loop up with the hourly intraday thread"):
- `days/<date>/triggers_<HHMM>.csv`: one line per pattern that fired, with `symbol` and `trigger_ns` (the window's
  end, ns UTC) so the research loop can join the recorder's minute tape and book (`server/orderflow_pool/`) at the
  trigger, using minutes with `bar < trigger_ns`. `streamed` says whether the recorder had the stock that hour.
- The loop sends verdicts back in `autolab/intraday_ack.json`, field `tape_notes` (keyed by pattern name or H- id,
  for example tape-confirmed or tape-rejected, with counts). They appear in `knowledge.json` beside each pattern.
- Ideas with a 1-2 hour hold, and every order-flow idea, carry `needs_tape: true`: test them on the recorder's
  backfill of top movers' opening hour before anything else.

Limits: the streamed set is a watchlist of hot names, not the market, so there is no random control group for
order flow; trades and the book exist only for the 3 hottest names at a time; and no order-flow history exists
before 9 Dec 2026 apart from the backfill of top movers' first hour, so these can only be judged going forward.

## Where it stops, and how it fits earlier work

- Evidence here is live observation on delayed bars with no spread, borrow or fill model. Small caps
  trade far worse than their bars suggest.
- Many patterns are checked at once, so some will look good by luck. The research loop's luck bar exists
  for that.
- Already tested and failed on history (do not re-propose as new): smart-money/ICT patterns (0 of 21,312
  versions), EMA retests, opening range breakouts on stocks in play, VWAP dips. The extended-hours volume
  study found heavy pre-market volume predicts fades. The nightly movers lab explains the day's 15%+ daily
  movers and the Saturday review looks for weekly patterns; this engine is the intraday, hour-by-hour layer
  under them and shares its files with both.
