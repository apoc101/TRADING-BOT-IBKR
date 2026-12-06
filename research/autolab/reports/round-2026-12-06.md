# Research loop round, 2026-12-06

Project-wide count: 244 ideas and about 29,201 settings tested (87 ideas / 1635 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v3 | main | FAIL | 1605 | +2.73% | -0.52% | 0.93 | +0.81% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v3 (main): FAIL
James 6 Dec: optimise the switcher, step 2. Reason: in v1/v2 low-return 20-40 day trades (insider and buyback longs) tie up slots that 5-10 day shorts would use better. v3 ranks and gates by expected net PER DAY HELD (shrunk band average / holding days must clear 0.1% or 0.2% a day), losing-record strategies off, max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 357 / +1.04%, 2022: 267 / +0.33%, 2023: 191 / +6.69%, 2024: 328 / +4.69%, 2025: 462 / +2.38%
3-slot ~£1k account: +52.1%/yr, +0.81%/week, worst fall -74%, 379 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.44% (301) · normal: +2.54% (478) · hot: +1.67% (763) |
| 20%+ movers (group heat) | cold: +2.73% (341) · normal: +3.33% (787) · hot: +1.72% (477) |
| Movers following through | fading: +3.11% (854) · running: +2.29% (751) |
| VIX | <20: +4.64% (878) · 20-30: -0.19% (624) · 30+: +4.07% (103) |
| S&P trend | up: +3.14% (1310) · down: +0.87% (295) |
| S&P volatility vs normal | quiet: +3.86% (586) · normal: +2.17% (773) · stormy: +1.76% (246) |
