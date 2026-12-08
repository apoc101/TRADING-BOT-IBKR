# Research loop round, 2026-12-08

Project-wide count: 304 ideas and about 29,510 settings tested (147 ideas / 1944 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v12 | main | PROPOSE | 2742 | +2.34% | -0.25% | 0.97 | +0.53% | - |

## Detail

### strategy_switch_v12 (main): PROPOSE
The 'more high-% longs' lever for the 2%/week gap (James 6 Dec 23:54), stated before the run: v12 = v1 with the 9 rare-event long parts of rare_events_long_book added to its pool (33 parts), switched on and ranked by the same table, still at most 3 new trades a day. Reason: the account sits three-quarters idle and the pool is short of longs; risk: thin new parts add noise to the table, and they were picked knowing their test results. One idea.

By test year (trades, net/trade): 2021: 561 / +1.31%, 2022: 532 / -0.64%, 2023: 470 / +4.28%, 2024: 582 / +4.45%, 2025: 597 / +2.38%
3-slot ~£1k account: +31.3%/yr, +0.53%/week, worst fall -69%, 220 trades taken.
Locked final year (2025-12-01 to 2026-12-07): 629 trades, +3.11% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.79% (502) · normal: +2.66% (1054) · hot: +1.41% (1121) |
| 20%+ movers (group heat) | cold: +1.67% (821) · normal: +3.20% (1250) · hot: +1.55% (671) |
| Movers following through | fading: +2.89% (1405) · running: +1.76% (1337) |
| VIX | <20: +3.17% (1674) · 20-30: +0.77% (915) · 30+: +2.68% (153) |
| S&P trend | up: +2.80% (2188) · down: +0.53% (554) |
| S&P volatility vs normal | quiet: +2.83% (990) · normal: +2.48% (1401) · stormy: +0.39% (351) |
