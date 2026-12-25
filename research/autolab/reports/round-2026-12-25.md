# Research loop round, 2026-12-25

Project-wide count: 686 ideas and about 31,764 settings tested (429 ideas / 3115 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| daily_return_info_long | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| daily_return_info_long | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| daily_return_info_short | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| daily_return_info_short | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |

## Detail

### daily_return_info_long (main): FAIL
Web research (Cakici, Fieberg, Neszveda, Bianchi and Zaremba, January 2026, 'A unified framework for anomalies based on daily returns'). Each month end buy the 10 or 30 stocks with the highest expected return read from the shape of their last 21 daily returns: when in the month the moves came and how extreme they were, mapped to the next month by an elastic net re-fitted once a year on earlier months only; hold 20 days. Reason given: the order of recent moves carries short-term price pressure, their extremes carry lottery demand, and one model of both beats each known rule. Long-only.


### daily_return_info_long (small): FAIL
Web research (Cakici, Fieberg, Neszveda, Bianchi and Zaremba, January 2026, 'A unified framework for anomalies based on daily returns'). Each month end buy the 10 or 30 stocks with the highest expected return read from the shape of their last 21 daily returns: when in the month the moves came and how extreme they were, mapped to the next month by an elastic net re-fitted once a year on earlier months only; hold 20 days. Reason given: the order of recent moves carries short-term price pressure, their extremes carry lottery demand, and one model of both beats each known rule. Long-only.


### daily_return_info_short (main): FAIL
Web research (same paper and model as daily_return_info_long, other end). Each month end short the 10 or 30 stocks with the lowest expected return from the shape of their last 21 daily returns; hold 20 days. Needs margin.


### daily_return_info_short (small): FAIL
Web research (same paper and model as daily_return_info_long, other end). Each month end short the 10 or 30 stocks with the lowest expected return from the shape of their last 21 daily returns; hold 20 days. Needs margin.

