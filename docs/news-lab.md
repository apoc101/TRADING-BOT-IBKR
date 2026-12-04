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
