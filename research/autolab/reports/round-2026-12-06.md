# Research loop round, 2026-12-06

Project-wide count: 245 ideas and about 29,205 settings tested (88 ideas / 1639 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v4 | main | FAIL | 2622 | +1.83% | -0.50% | 0.90 | +0.75% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v4 (main): FAIL
James 6 Dec: optimise the switcher, step 3: make it adapt in real time. Stated before the run, each for a reason: (1) the switch table is rebuilt every MONTH from trades that had already closed (v1 rebuilt it once a year, and its 30-day gap let a few 40-60 day trades count before they had finished); this is how the live table is built each round; (2) strategy momentum, from the research on factor momentum (recent winners among strategies keep winning): a strategy whose trades closed in the last 12 months lost money on average is off, or not (grid); (3) a strategy needs 10 earlier trades in a market condition to be on there, or not (grid); (4) a stock already held is not entered again, long or short, until it has closed (fixes v1 holding SA long and short at once). Max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 639 / +1.33%, 2022: 485 / +0.90%, 2023: 354 / +2.50%, 2024: 546 / +2.66%, 2025: 598 / +1.96%
3-slot ~£1k account: +47.6%/yr, +0.75%/week, worst fall -54%, 265 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.12% (507) · normal: +2.03% (960) · hot: +1.03% (1089) |
| 20%+ movers (group heat) | cold: +1.23% (656) · normal: +2.69% (1221) · hot: +0.95% (745) |
| Movers following through | fading: +2.40% (1388) · running: +1.19% (1234) |
| VIX | <20: +2.16% (1535) · 20-30: +0.75% (945) · 30+: +5.42% (142) |
| S&P trend | up: +1.92% (2117) · down: +1.44% (505) |
| S&P volatility vs normal | quiet: +2.05% (966) · normal: +1.65% (1322) · stormy: +1.89% (334) |
