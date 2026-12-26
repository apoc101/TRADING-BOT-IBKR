# Research loop round, 2026-12-26

Project-wide count: 698 ideas and about 31,804 settings tested (441 ideas / 3155 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| earnings_season_long | main | FAIL | 379 | +0.39% | - | nan | +0.01% | pass mark (+0.5%/trade net) |
| earnings_season_long | small | FAIL | 449 | +0.68% | +0.22% | 0.01 | -0.09% | not steady across years |

## Detail

### earnings_season_long (main): FAIL
SEC company accounts and 8-K store plus web research (Chang, Hartzmark, Solomon and Soltes 2017, 'Being surprised by the unsurprising: earnings seasonality and stock returns'). Buy 5 sessions before a company is due to report the quarter that is usually its biggest of the year (average rank within the fiscal year 3.6+ or exactly 4 over the last five years); hold 10 or 20 days, through the report. Reason given: investors under-weight a seasonal pattern that is in plain sight, so the big quarter still surprises them. Long-only.

By test year (trades, net/trade): 2021: 83 / +2.43%, 2022: 70 / +0.28%, 2023: 71 / -0.99%, 2024: 75 / +2.98%, 2025: 80 / -2.84%
3-slot ~£1k account: +0.3%/yr, +0.01%/week, worst fall -31%, 117 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.31% (174) · normal: +0.51% (187) · hot: -0.06% (18*) |
| 20%+ movers (group heat) | cold: +2.25% (83) · normal: -0.46% (194) · hot: +0.47% (102) |
| Movers following through | fading: -0.78% (194) · running: +1.61% (185) |
| VIX | <20: -0.08% (223) · 20-30: +0.67% (131) · 30+: +3.07% (25*) |
| S&P trend | up: +0.40% (304) · down: +0.32% (75) |
| S&P volatility vs normal | quiet: +0.05% (124) · normal: +0.65% (212) · stormy: +0.07% (43) |

### earnings_season_long (small): FAIL
SEC company accounts and 8-K store plus web research (Chang, Hartzmark, Solomon and Soltes 2017, 'Being surprised by the unsurprising: earnings seasonality and stock returns'). Buy 5 sessions before a company is due to report the quarter that is usually its biggest of the year (average rank within the fiscal year 3.6+ or exactly 4 over the last five years); hold 10 or 20 days, through the report. Reason given: investors under-weight a seasonal pattern that is in plain sight, so the big quarter still surprises them. Long-only.

By test year (trades, net/trade): 2021: 107 / +1.67%, 2022: 95 / -0.57%, 2023: 99 / +1.23%, 2024: 80 / +0.94%, 2025: 68 / -0.28%
3-slot ~£1k account: -4.8%/yr, -0.09%/week, worst fall -48%, 142 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.99% (220) · normal: +0.13% (212) · hot: +3.39% (16*) |
| 20%+ movers (group heat) | cold: +1.86% (102) · normal: +1.27% (232) · hot: -1.58% (115) |
| Movers following through | fading: +1.02% (220) · running: +0.35% (229) |
| VIX | <20: +0.27% (255) · 20-30: +1.23% (158) · 30+: +1.10% (36) |
| S&P trend | up: +0.49% (342) · down: +1.28% (107) |
| S&P volatility vs normal | quiet: +0.34% (143) · normal: +0.32% (261) · stormy: +3.80% (45) |
