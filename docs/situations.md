# Situations and book risk

One description of "what is going on" for a stock, shared by research, backtests and the live bots, and one
measurement of what the whole book is exposed to. Both are **records only**: no rule reads them, nothing is
blocked or resized.

## Why

Three loops labelled the same stock three ways: the research loop's scenario bands (market backdrop), the hourly
pattern engine's tags (the chart) and the news tagger (the cause). A result "by condition" in research could not be
matched to what the bots saw live. `tradebot.situation` joins the three without redefining any of them.

## The label set (`src/tradebot/situation/labels.py`, version 1)

| Field | Meaning | Defined by |
|---|---|---|
| `event` | The kind of day the stock is having. First match wins: `halt_reopen`, `offering`, `reverse_split`, `earnings`, `news_gap_up/down`, `no_news_gap_up/down`, `news_mover_up/down`, `no_news_mover_up/down`, `news_no_move`, `quiet` | this module |
| `catalyst`, `direction` | Why: the news tag and whether the headline reads up or down | `tradebot.newslab.tags` |
| `move` | How far since the prior close, e.g. `up 10-15%` | the hourly engine's bands |
| `tape` | `bull`, `bear`, `mixed` or blank, from the hourly pattern tags | `tradebot.intraday.patterns` |
| `vix`, `spy_trend`, `spy_vol`, `movers`, `follow`, `stock_vol`, `cell` | The market and group backdrop | `research/autolab/scenarios.py` |
| `tier` | `main` ($1bn+), `small` ($300m to $1bn), `micro` | the research loop's tiers |
| `key` | One string to group by: the event, plus the catalyst where the event does not already name it | this module |

A gap or a move counts from 5%. The thresholds are fixed in advance and never tuned on results. Changing one raises
`VERSION`, so old and new records are not mixed. A rule that says "only trade in situation X" is a new idea: it is
stated before testing and must pass the research gates like any other.

## The conditions record (`record.py`)

`record.build()` makes one row from plain facts (gap, move, catalyst, halted, pattern tags, scenario bands). Live and
backtest both go through it:

- **Live**: `python -m tradebot.situation.run --state paper-log` after every 15-minute pass and after the close. It
  reads only files the bots already saved (setups, positions, the forward book, pre-market gappers, the hourly
  engine's observations, crawler signals since the prior close, the research loop's bands). It writes
  `situations/<date>.jsonl`, one line each time a stock's situation changes, and `situations/latest.json`.
- **Backtest**: `record.tag_trades(trades, news)` adds the same columns to a trades frame that already carries the
  scenario columns from `scenarios.tag()`. `record.by_situation()` gives net per trade by event (under 30 trades is
  marked thin).

`stock_vol` and `follow` come from the research loop's `autolab/scenarios.json` (`now`), published from 14 Dec 2026;
they are blank for a stock or a day the file does not cover.

## Book risk (`src/tradebot/risk/book.py`, `config/book_risk.yaml`)

Caps as a percent of the account: gross 100, long 80, short 40, one stock 10, one sector 30, one strategy 40, one
situation 30, micro caps 25, and 25 net for a group of stocks whose daily returns correlate above 0.7 over 60 days
(a long and a short in the same group offset).

`python -m tradebot.risk.run --state paper-log` measures four books each pass: the switcher's forward-test account,
every open forward-test position at one 5% stake each (a "full book" view), and the Alpaca and IBKR paper sleeves.
It writes `risk/book.json` and adds a line to `risk/breaches.jsonl` the first time a book is over a cap each day.
After the close `--clusters` rebuilds the moves-together groups (one daily-bars request for the open names).

- `book.check(positions, candidate)` returns the caps a new trade would break. This is the question the allocator
  will ask before a trade once `enforce` is on. Nobody reads `enforce` yet.
- `book.replay(trades, caps)` is the book-level test: it walks a list of historical trades through the caps and
  reports trades taken, final value, worst fall and peak exposure, to compare with no caps.

Limits to know: sector comes from the S&P 500 file, and for other stocks from SEC industry codes mapped to the
nearest sector (`tradebot.risk.sic`; it agrees with the S&P file on 81% of S&P names, so treat it as approximate).
The paper sleeves are measured against their own small starting balance, so one normal reclaim trade
shows as over the one-stock cap there.

## Where the reviewer shows it

The nightly report has a section "Situations and book risk", and headlines when the forward-test account is over a
cap or a held stock is in a named event (halt, offering, reverse split, results).

## Fill simulator (`src/tradebot/fillsim.py`)

What a decision would really have filled at, replayed on the order-flow recorder's bid and ask. Rules: buys and
covers pay the ask, sells and shorts get the bid; one take is at most 10% of the displayed size; a second take needs a
quote at least 5 seconds later; the order starts 1 second after the decision and gives up after 5 minutes; a resting
limit order fills only when a print trades through it, capped at 10% of that print; no quote, a halted quote or a
stock the recorder was not streaming means no fill, with the reason written down.

`python -m tradebot.fillsim --day-dir /srv/tradebot/orderflow/<date> --state paper-log` runs in the server's post-day
job (the quotes live on the server). It replays the switcher's picks at the open at the account's stake, and every
logged paper fill at its own time, and appends to `execution/sim_fills.csv`. The column `paper_vs_sim_pct` shows how
much kinder the paper broker was than the simulation. The reviewer's report summarises the last 45 days.

Only streamed names have quotes (about 55 to 68 a day), so many picks will read "no quotes recorded".
