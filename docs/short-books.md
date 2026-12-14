# Short book paper runner

`python -m tradebot.shorts.run --state paper-log` paper-trades a tested short strategy on the **Alpaca paper
account**. It is the squeeze paper sleeve's order handling with the squeeze scan taken out, so any short book can
plug in by listing where its signals come from. Paper only: James's IBKR account is a cash account and cannot short,
and nothing here can reach it.

## The book it runs now: the small-cap fade book

`smallcap_fade_short_book` is the research loop's only idea still at PROPOSE (12 Dec 2026): +5.96% a trade over 535
test trades, +0.88% over 191 in the holdout, with deep falls and untested borrow. `config/shorts.yaml` lists its
three parts and the holding period research chose for each:

| Part | Signals from | Hold |
|---|---|---|
| Reverse split, $300m to $1bn | research signals of the day (`autolab/signals/latest.jsonl`) | 5 days |
| Dead-cat bounce, $300m to $1bn | research signals of the day | 10 days |
| Pre-market volume gap fade, $300m to $1bn | the pre-market scan (`shadow/switch_extfade.json`) | 3 days |

The runner never computes a signal. A research row counts only if it says "new signal" for the last close; the
pre-market list counts only if it is for today's session. A stale file gives no trades.

## What a pass does

1. Covers a short on its part's last day at the 15:45 New York pass, or records the disaster stop if it filled.
2. In the first hour after the open, shorts each new signal: 5% of the sleeve ($2,500 start, about GBP 2,000), at most
   3 open, a limit at the bid then a market order, never a made-up price.
3. Writes every signal and its decision to `shorts/days/<date>/events.jsonl`, the candidates to the shared
   `days/<date>/setups.jsonl`, and closed trades to `shorts/trades.csv` with IBKR Tiered fees and borrow deducted.

Reasons a signal is skipped, all logged: TJX, the kill switch, already held, 3 open, the rulebook's account limits,
not shortable or hard to borrow at Alpaca, a real IBKR borrow fee above 150% a year, or the strategy not being on the
paper step of the ladder in `config/strategies.yaml`.

Borrow is charged at the real IBKR fee carried on the research signal, else 50% a year.

## Differences from the tested rule

- **Entry**: research enters at the open; the runner enters at the first pass after it (09:31 New York).
- **Disaster stop**: the tested rule has no stop. The runner places a stop at double the entry price, as a hard limit
  and so the overseer's "every open trade has a live stop" check still holds. It should almost never fill.
- **Borrow**: Alpaca paper lends only easy-to-borrow shares. Many small caps will be skipped, so the paper record will
  be a subset of the research trades. The skips are the evidence of how much of the book is really shortable.
- **No random benchmark sleeve** yet (the squeeze sleeve had one).

## Safety

The overseer counts these shorts in its broker-against-records check, the stop check and the daily loss check
(`shorts/state.json`, `shorts/trades.csv`). A disaster stop on one 5% position loses 5% of the sleeve, which is above
the overseer's 4% daily limit, so it would switch new trades off for every bot until James has looked.

On the trading server the step runs with `--shadow` (decisions only) until the pass moves there.

## Adding another book

Add an entry to `config/strategies.yaml` on the `paper` step, then point `book:` in `config/shorts.yaml` at it with
its parts. One book runs at a time for now; running several needs the book-level caps switched on first
(`docs/situations.md`).
