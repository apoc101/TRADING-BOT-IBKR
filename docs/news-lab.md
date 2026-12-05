# News lab: the learning dataset

The first piece of the learning loop between the crawler and the trading bots. It turns every stored
crawler signal into a row of **what was known** and **what the price did next**, so news types, market
mood and later a bot-side news score can be tested on evidence. Report-only: nothing here feeds a
trading rule yet.

## How a row is built

- **Clock starts when the crawler first saw the signal** (`first_seen_at`), not at the event's own time.
- **Entry**: the open of the first 15-minute bar that starts after that, in regular hours. News seen
  outside hours, or in the last 30 minutes, enters at the next session's first bar. If the stock did not
  trade within 30 minutes of that point the row is kept but left unmeasured.
- **Known at the time**: news label, source, trust, confirmed, the crawler's weight, warnings, company
  size, float bucket, 7-day context, insider net, days to earnings, weak flag (roundup or name-only match),
  the stock's average daily dollar volume, and market mood from SPY bars closed before the entry (gap on
  the day, 5-day change, distance from the 20-day average, 10-day volatility).
- **Afterwards**: return to +1 hour, the close, and the closes 1, 3 and 5 sessions later (`r_*`), and
  the same against SPY over the same window (`x_*`). Best and worst point of the entry day.
- **Cost**: IBKR Tiered fees on the usual trade size plus spread, as its own column (`cost_pct`).
- **`tradable`**: inside the bot's universe ($1bn+ company, $5+, $10m a day traded).

## Where it lives (branch `paper-log`)

- `analysis/news_events.csv`: the dataset, one row per signal id
- `analysis/news_lab.json` and `news_lab.md`: the summary by news type

`python -m tradebot.newslab.run --state paper-log` runs in the "Post-day analysis" workflow before the
analyst, and the nightly report includes the summary. Rows are recomputed each night until their 5-day
outcome is in.

## Reading the summary

One event per stock, day and news type, so a burst of repeats is not counted as many results. Weak
signals are left out. A news type needs 30 events (`news_lab.min_events_to_judge` in
`config/analyst.yaml`) before its average is treated as evidence; the `shrunk` figure pulls small samples
toward zero for the same reason.

## Known limits

- Crawler signals start on 2 Dec 2026, so the dataset is days old. Flexible models overfit on our earlier
  tests; this needs hundreds of events per news type first.
- Prices are unadjusted; a split inside the 5-day window would distort that row.
- Alpaca's free feed holds back the latest 15 minutes, and its market mood here is SPY only (no VIX).

## Next

1. Deepen the history with past SEC filings matched to prices, in the same row format.
2. A bot-side news score trained on this dataset, walk-forward only, against a matched random stock,
   logged in shadow.
3. News-led setups tested the same way before any reaches paper trading.

## News-type tracker (added 5 Dec 2026)

James asked for a tracker of how stocks move after each kind of news, allowing that the same news moves
some stocks more than others. `tradebot.newslab.tracker` runs nightly in the post-day analysis, after the
shadow strategies, and reuses their price download. It is descriptive and records only.

- **News in:** the crawler's signals, plus Alpaca news headlines naming up to 5 stocks (longer lists are
  round-ups). Alpaca's history starts 29 Apr 2026.
- **Tags:** `tradebot.newslab.tags` is one tagger shared with the live daily review, using its tag names.
  It has three fixes: inducement grants and results-date notices are no longer news, a bare "award" is no
  longer a contract, and analyst and guidance news carry a direction (up or down).
- **Rows:** one per stock, reaction day and tag. News before 16:00 New York reacts that session; later
  news reacts the next one.
- **Moves:** each move is raw and as excess over SPY.
  - gap: the open against the previous close (only when the news came before the open)
  - day: the reaction-day close against the previous close
  - d1: the next close against the reaction-day close
  - d5: the close five sessions later against the reaction-day close
- **Splits:** each tag is broken down by traits known the evening before. These are size (crawler market
  cap, else SEC shares times price), traded value, price, 20-day run-up, SPY trend, before or during
  hours, and the stock's own past reactions to the same tag. Cell averages are shrunk toward the tag's
  average (empirical Bayes) and capped at +/-50% per event. A cell is only called out at 30+ events.
- **Output** (on `paper-log`):
  - `news_tracker/events/<day>.csv.gz` (finished rows, no headline text, about 35 KB a day)
  - `news_tracker/pending.csv.gz`
  - `news_tracker/state.json`
  - `analysis/news_tracker.json` and `.md`
  - plus a report section, a `NEWS TRACKER` headline and the dashboard key `news_tracker`.
- **Hand-off to the research loop:** once a pattern has held for months, it is written to
  `news_tracker/autolab_inbox.jsonl` (paper-log) as a pre-stated idea, in the same format as the daily
  review's inbox. Each one is sent once. To be sent, a cell needs all of these:
  - 60+ events;
  - after shrinkage, at least 1.5 points from its news type's average;
  - at least 1 point from the same kind of stock after any news, so plain small-cap drift doesn't count;
  - at least 1% from zero;
  - the same direction in 3 of every 4 months, over at least 4 months;
  - a tradable measure (next day or 5 days from the reaction-day close).

  At most one cell is sent per news type and measure. The research loop runs it through its gates.
- **History:** the one-off workflow "News tracker seed" rebuilds it from 29 Apr (about 40 minutes of
  Actions time; run it once by hand).

Still to add (from the research loop): market scenario bands (`research/autolab/scenarios.py`),
pre-market volume (autolab extended-hours data), sector, and 8-K items once there is a live SEC feed.
The history sits inside the research loop's locked holdout, so a strong cell goes to the research loop
as a pre-stated idea. It is never used as a rule.
