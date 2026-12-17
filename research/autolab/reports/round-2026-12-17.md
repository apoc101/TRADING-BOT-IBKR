# Research loop round, 2026-12-17

Project-wide count: 517 ideas and about 30,414 settings tested (355 ideas / 2809 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| sp500_candidate_long | main | FAIL | 400 | +1.18% | +0.75% | 0.02 | +0.07% | not steady across years |
| sp500_candidate_long | small | FAIL | 320 | +1.49% | +1.08% | 0.01 | +0.05% | not steady across years |
| dividend_raise_long | main | FAIL | 1237 | +1.82% | +0.92% | 0.09 | +0.17% | does not beat random stocks of the same volatility and liquidity |
| dividend_raise_long | small | FAIL | 1013 | +0.74% | -0.07% | 0.02 | +0.02% | not steady across years |

## Detail

### sp500_candidate_long (main): FAIL
New data (S&P 500 membership history, SEC shares and net income). About a month before each quarterly index change, buy the 10 or 20 biggest profitable stocks not yet in the S&P 500; hold 30 or 45 days. Reason: additions are drawn from this short list and index funds must buy them. Different from the failed addition short and deletion long (those trade after the change). Membership list ends 18 Aug 2026. Long-only.

By test year (trades, net/trade): 2021: 80 / +2.47%, 2022: 80 / -2.18%, 2023: 80 / +0.14%, 2024: 80 / +7.03%, 2025: 80 / -1.58%
3-slot ~£1k account: +3.5%/yr, +0.07%/week, worst fall -27%, 60 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.73% (156) · normal: +1.54% (200) · hot: +1.09% (44) |
| 20%+ movers (group heat) | cold: +0.62% (40) · normal: +0.24% (260) · hot: +3.83% (100) |
| Movers following through | fading: +1.43% (220) · running: +0.86% (180) |
| VIX | <20: -0.12% (240) · 20-30: +3.91% (120) · 30+: +0.73% (40) |
| S&P trend | up: +1.52% (320) · down: -0.21% (80) |
| S&P volatility vs normal | quiet: +0.91% (140) · normal: +1.62% (220) · stormy: -0.35% (40) |

### sp500_candidate_long (small): FAIL
New data (S&P 500 membership history, SEC shares and net income). About a month before each quarterly index change, buy the 10 or 20 biggest profitable stocks not yet in the S&P 500; hold 30 or 45 days. Reason: additions are drawn from this short list and index funds must buy them. Different from the failed addition short and deletion long (those trade after the change). Membership list ends 18 Aug 2026. Long-only.

By test year (trades, net/trade): 2021: 80 / +2.68%, 2022: 40 / -2.04%, 2023: 40 / -2.37%, 2024: 80 / +4.00%, 2025: 80 / +1.49%
3-slot ~£1k account: +2.7%/yr, +0.05%/week, worst fall -34%, 60 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.08% (130) · normal: +0.91% (172) · hot: +3.06% (15*) |
| 20%+ movers (group heat) | cold: -0.63% (20*) · normal: -0.29% (200) · hot: +5.48% (100) |
| Movers following through | fading: +2.37% (210) · running: -0.18% (110) |
| VIX | <20: -0.00% (200) · 20-30: +2.15% (90) · 30+: +9.49% (30) |
| S&P trend | up: +2.16% (270) · down: -2.13% (50) |
| S&P volatility vs normal | quiet: +1.16% (110) · normal: +2.16% (180) · stormy: -1.27% (30) |

### dividend_raise_long (main): FAIL
New data (SEC XBRL dividends paid and net income). Each month buy the 20 or 40 profitable stocks with the biggest affordable dividend increase (annual dividends up 10%+ on a year earlier, payout 60% or less of profit); hold 20 or 40 days. Reason: a raise the company can afford signals confidence in earnings. Different from the failed initiation, dividend-month, capture and payout-yield tests (this is the change in the dividend). Long-only.

By test year (trades, net/trade): 2021: 265 / +3.87%, 2022: 250 / -1.79%, 2023: 249 / +1.05%, 2024: 242 / +4.18%, 2025: 231 / +1.72%
3-slot ~£1k account: +9.3%/yr, +0.17%/week, worst fall -29%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.47% (503) · normal: +1.54% (650) · hot: +0.07% (84) |
| 20%+ movers (group heat) | cold: +1.86% (152) · normal: +1.82% (786) · hot: +1.80% (299) |
| Movers following through | fading: +2.14% (679) · running: +1.43% (558) |
| VIX | <20: +1.71% (754) · 20-30: +1.98% (378) · 30+: +1.98% (105) |
| S&P trend | up: +1.90% (1020) · down: +1.42% (217) |
| S&P volatility vs normal | quiet: +3.38% (481) · normal: +0.92% (615) · stormy: +0.39% (141) |

### dividend_raise_long (small): FAIL
New data (SEC XBRL dividends paid and net income). Each month buy the 20 or 40 profitable stocks with the biggest affordable dividend increase (annual dividends up 10%+ on a year earlier, payout 60% or less of profit); hold 20 or 40 days. Reason: a raise the company can afford signals confidence in earnings. Different from the failed initiation, dividend-month, capture and payout-yield tests (this is the change in the dividend). Long-only.

By test year (trades, net/trade): 2021: 159 / +4.27%, 2022: 206 / -0.83%, 2023: 251 / -1.26%, 2024: 228 / +2.32%, 2025: 169 / +0.15%
3-slot ~£1k account: +1.1%/yr, +0.02%/week, worst fall -36%, 111 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.69% (398) · normal: +0.96% (559) · hot: -0.94% (55) |
| 20%+ movers (group heat) | cold: -0.19% (111) · normal: -0.05% (663) · hot: +3.37% (239) |
| Movers following through | fading: +1.07% (540) · running: +0.36% (473) |
| VIX | <20: -0.02% (631) · 20-30: +1.92% (303) · 30+: +2.25% (79) |
| S&P trend | up: +0.86% (824) · down: +0.20% (189) |
| S&P volatility vs normal | quiet: +0.88% (362) · normal: +0.75% (538) · stormy: +0.25% (113) |
