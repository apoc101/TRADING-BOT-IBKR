# Research loop round, 2026-12-08

Project-wide count: 316 ideas and about 29,548 settings tested (159 ideas / 1982 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| turn_of_month_momentum_long | main | FAIL | 1630 | +0.72% | +0.10% | 0.01 | +0.04% | not steady across years |
| turn_of_month_momentum_long | small | FAIL | 1642 | +0.82% | +0.02% | 0.03 | +0.15% | could be luck (deflated Sharpe) |
| insider_sell_cluster_short | main | FAIL | 396 | +1.97% | +0.37% | 0.01 | +0.21% | not steady across years |
| insider_sell_cluster_short | small | FAIL | 153 | -0.41% | - | nan | -0.06% | pass mark (+0.5%/trade net) |

## Detail

### turn_of_month_momentum_long (main): FAIL
Fresh idea for the 2%/week gap. On the second-to-last trading day of each month, buy the 10 or 30 stocks with the best 6-month gain that sit within 5% of their 20-day high; hold 5 or 20 days. Reason: month-start inflows go to the leaders; risk: momentum crashes. Long-only, cash account.

By test year (trades, net/trade): 2021: 340 / -0.85%, 2022: 334 / +0.53%, 2023: 297 / +0.62%, 2024: 360 / -0.96%, 2025: 299 / +4.86%
3-slot ~£1k account: +2.1%/yr, +0.04%/week, worst fall -65%, 156 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.35% (761) · normal: -0.74% (729) · hot: -0.46% (140) |
| 20%+ movers (group heat) | cold: -0.82% (469) · normal: +1.18% (884) · hot: +1.87% (277) |
| Movers following through | fading: +0.94% (664) · running: +0.57% (966) |
| VIX | <20: +0.31% (1077) · 20-30: +1.23% (497) · 30+: +4.12% (56) |
| S&P trend | up: +0.32% (1265) · down: +2.11% (365) |
| S&P volatility vs normal | quiet: +0.59% (514) · normal: +0.94% (896) · stormy: +0.17% (220) |

### turn_of_month_momentum_long (small): FAIL
Fresh idea for the 2%/week gap. On the second-to-last trading day of each month, buy the 10 or 30 stocks with the best 6-month gain that sit within 5% of their 20-day high; hold 5 or 20 days. Reason: month-start inflows go to the leaders; risk: momentum crashes. Long-only, cash account.

By test year (trades, net/trade): 2021: 344 / +0.23%, 2022: 336 / +1.03%, 2023: 320 / +0.16%, 2024: 332 / +1.16%, 2025: 310 / +1.58%
3-slot ~£1k account: +8.3%/yr, +0.15%/week, worst fall -52%, 150 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.98% (795) · normal: +0.13% (719) · hot: -2.45% (128) |
| 20%+ movers (group heat) | cold: -0.35% (468) · normal: +0.86% (894) · hot: +2.66% (280) |
| Movers following through | fading: +0.31% (672) · running: +1.18% (970) |
| VIX | <20: +0.36% (1077) · 20-30: +0.82% (508) · 30+: +9.66% (57) |
| S&P trend | up: +0.48% (1273) · down: +2.00% (369) |
| S&P volatility vs normal | quiet: +1.18% (543) · normal: +0.44% (878) · stormy: +1.47% (221) |

### insider_sell_cluster_short (main): FAIL
Fresh idea, mirror of insider_cluster_long (which failed): 3 or 5 open-market insider sale filings (not 10b5-1 plans) within 10 sessions at a stock up 30%+ over 60 sessions; short the next session, hold 10 or 20 days. Reason: insiders cashing in after a run; risk: routine diversification selling. Insider data ends 31 Mar 2026. Needs a margin account.

By test year (trades, net/trade): 2021: 258 / +2.63%, 2022: 74 / +1.49%, 2023: 64 / -0.14%
3-slot ~£1k account: +11.4%/yr, +0.21%/week, worst fall -15%, 70 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.30% (166) · normal: +2.58% (173) · hot: +1.74% (52) |
| 20%+ movers (group heat) | cold: -0.63% (85) · normal: +2.10% (164) · hot: +3.32% (147) |
| Movers following through | fading: +1.96% (217) · running: +1.97% (179) |
| VIX | <20: +4.69% (176) · 20-30: +0.19% (197) · 30+: -3.66% (23*) |
| S&P trend | up: +2.32% (324) · down: +0.36% (72) |
| S&P volatility vs normal | quiet: +2.49% (261) · normal: +2.01% (110) · stormy: -3.66% (25*) |

### insider_sell_cluster_short (small): FAIL
Fresh idea, mirror of insider_cluster_long (which failed): 3 or 5 open-market insider sale filings (not 10b5-1 plans) within 10 sessions at a stock up 30%+ over 60 sessions; short the next session, hold 10 or 20 days. Reason: insiders cashing in after a run; risk: routine diversification selling. Insider data ends 31 Mar 2026. Needs a margin account.

By test year (trades, net/trade): 2021: 99 / -0.86%, 2022: 38 / +1.64%, 2023: 16 / -2.50%
3-slot ~£1k account: -2.9%/yr, -0.06%/week, worst fall -25%, 81 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.07% (68) · normal: -1.48% (70) · hot: +2.93% (14*) |
| 20%+ movers (group heat) | cold: -1.47% (25*) · normal: +1.23% (66) · hot: -1.73% (62) |
| Movers following through | fading: -0.24% (82) · running: -0.61% (71) |
| VIX | <20: +2.61% (62) · 20-30: -1.83% (86) · 30+: -13.50% (5*) |
| S&P trend | up: -0.40% (118) · down: -0.44% (35) |
| S&P volatility vs normal | quiet: -1.18% (92) · normal: +0.43% (50) · stormy: +2.22% (11*) |
