# Research loop round, 2026-12-11

Project-wide count: 411 ideas and about 29,869 settings tested (254 ideas / 2303 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| month_end_losers_long | main | FAIL | 1769 | -1.06% | - | nan | -0.41% | pass mark (+0.5%/trade net) |
| month_end_losers_long | small | FAIL | 1070 | -2.08% | - | nan | -0.58% | pass mark (+0.5%/trade net) |
| momentum_acceleration_long | main | FAIL | 430 | +1.77% | +0.98% | 0.00 | +0.58% | does not beat random stocks |
| momentum_acceleration_long | small | FAIL | 1149 | +1.39% | +0.06% | 0.00 | +0.22% | not steady across years |

## Detail

### month_end_losers_long (main): FAIL
Calendar flow idea. On the second-to-last session of each month buy the 10 or 30 worst performers of the month so far; hold 5 or 10 days. Reason: month-end fund selling and window dressing push losers down and new-month inflows lift them; risk: losers keep losing. Long-only.

By test year (trades, net/trade): 2021: 360 / -3.09%, 2022: 359 / -1.15%, 2023: 360 / -0.70%, 2024: 360 / -0.79%, 2025: 330 / +0.58%
3-slot ~£1k account: -19.1%/yr, -0.41%/week, worst fall -75%, 177 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.21% (673) · normal: -1.23% (709) · hot: -1.73% (324) |
| 20%+ movers (group heat) | cold: -0.10% (510) · normal: -1.69% (959) · hot: -0.66% (300) |
| Movers following through | fading: -2.57% (720) · running: -0.02% (1049) |
| VIX | <20: -0.65% (1170) · 20-30: -2.18% (539) · 30+: +1.10% (60) |
| S&P trend | up: -1.24% (1380) · down: -0.42% (389) |
| S&P volatility vs normal | quiet: -1.24% (600) · normal: +0.82% (930) · stormy: -7.92% (239) |

### month_end_losers_long (small): FAIL
Calendar flow idea. On the second-to-last session of each month buy the 10 or 30 worst performers of the month so far; hold 5 or 10 days. Reason: month-end fund selling and window dressing push losers down and new-month inflows lift them; risk: losers keep losing. Long-only.

By test year (trades, net/trade): 2021: 360 / -2.67%, 2022: 360 / -1.25%, 2023: 120 / -0.75%, 2024: 120 / -1.57%, 2025: 110 / -4.84%
3-slot ~£1k account: -26.0%/yr, -0.58%/week, worst fall -81%, 170 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.33% (361) · normal: -2.14% (444) · hot: -1.37% (157) |
| 20%+ movers (group heat) | cold: -0.03% (330) · normal: -2.28% (600) · hot: -6.02% (140) |
| Movers following through | fading: -3.04% (380) · running: -1.55% (690) |
| VIX | <20: -2.62% (570) · 20-30: -1.83% (440) · 30+: +1.20% (60) |
| S&P trend | up: -2.63% (740) · down: -0.85% (330) |
| S&P volatility vs normal | quiet: -3.12% (320) · normal: +0.64% (570) · stormy: -8.82% (180) |

### momentum_acceleration_long (main): FAIL
Web research (momentum acceleration). Each month buy the 10 or 30 stocks whose 6-month return beats their previous 6-month return by the most (and is positive); hold 20 or 40 days. Reason: accelerating trends attract more buyers; risk: blow-off tops. Long-only.

By test year (trades, net/trade): 2021: 90 / +7.98%, 2022: 86 / -3.36%, 2023: 84 / +0.75%, 2024: 89 / +1.76%, 2025: 81 / +1.35%
3-slot ~£1k account: +34.8%/yr, +0.58%/week, worst fall -65%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.15% (186) · normal: +3.62% (195) · hot: -14.64% (49) |
| 20%+ movers (group heat) | cold: +6.05% (97) · normal: +4.42% (269) · hot: -15.86% (64) |
| Movers following through | fading: +0.06% (214) · running: +3.46% (216) |
| VIX | <20: -1.33% (273) · 20-30: +11.70% (122) · 30+: -8.74% (35) |
| S&P trend | up: +0.73% (351) · down: +6.39% (79) |
| S&P volatility vs normal | quiet: +6.23% (163) · normal: -3.51% (221) · stormy: +11.29% (46) |

### momentum_acceleration_long (small): FAIL
Web research (momentum acceleration). Each month buy the 10 or 30 stocks whose 6-month return beats their previous 6-month return by the most (and is positive); hold 20 or 40 days. Reason: accelerating trends attract more buyers; risk: blow-off tops. Long-only.

By test year (trades, net/trade): 2021: 278 / -0.80%, 2022: 263 / -5.72%, 2023: 263 / -0.93%, 2024: 96 / +3.10%, 2025: 249 / +13.15%
3-slot ~£1k account: +12.0%/yr, +0.22%/week, worst fall -79%, 83 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.39% (578) · normal: +2.42% (481) · hot: +2.35% (90) |
| 20%+ movers (group heat) | cold: +0.83% (236) · normal: +2.09% (775) · hot: -1.57% (138) |
| Movers following through | fading: +4.53% (575) · running: -1.75% (574) |
| VIX | <20: -2.69% (694) · 20-30: +11.66% (347) · 30+: -5.36% (108) |
| S&P trend | up: -0.86% (911) · down: +10.02% (238) |
| S&P volatility vs normal | quiet: +0.96% (479) · normal: -2.37% (522) · stormy: +16.09% (148) |
