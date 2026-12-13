# Research loop round, 2026-12-13

Project-wide count: 450 ideas and about 30,035 settings tested (288 ideas / 2430 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| amihud_illiquid_long | main | FAIL | 1499 | -1.49% | - | nan | -0.00% | pass mark (+0.5%/trade net) |
| amihud_illiquid_long | small | FAIL | 1416 | -3.54% | - | nan | -0.67% | pass mark (+0.5%/trade net) |
| price_delay_long | main | FAIL | 486 | -0.16% | - | nan | -0.30% | pass mark (+0.5%/trade net) |
| price_delay_long | small | FAIL | 1156 | -1.53% | - | nan | -0.56% | pass mark (+0.5%/trade net) |

## Detail

### amihud_illiquid_long (main): FAIL
Web research (Amihud 2002, 'Illiquidity and stock returns'). Each month buy the 10 or 30 stocks in the tier with the highest illiquidity (average |daily return| per dollar traded over 3 months); hold 20 or 40 days. Reason: holders of hard-to-trade stocks are paid a premium; the tier floor keeps them tradeable at $500. Long-only.

By test year (trades, net/trade): 2021: 289 / -10.96%, 2022: 284 / -1.01%, 2023: 316 / +1.37%, 2024: 310 / +3.18%, 2025: 300 / -0.68%
3-slot ~£1k account: -0.1%/yr, -0.00%/week, worst fall -70%, 114 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.80% (540) · normal: -0.88% (675) · hot: -5.39% (213) |
| 20%+ movers (group heat) | cold: +1.60% (181) · normal: -0.41% (946) · hot: -5.76% (372) |
| Movers following through | fading: -3.14% (864) · running: +0.75% (635) |
| VIX | <20: -2.56% (945) · 20-30: +3.07% (441) · 30+: -10.45% (113) |
| S&P trend | up: -2.81% (1223) · down: +4.33% (276) |
| S&P volatility vs normal | quiet: -3.53% (571) · normal: -0.65% (751) · stormy: +1.50% (177) |

### amihud_illiquid_long (small): FAIL
Web research (Amihud 2002, 'Illiquidity and stock returns'). Each month buy the 10 or 30 stocks in the tier with the highest illiquidity (average |daily return| per dollar traded over 3 months); hold 20 or 40 days. Reason: holders of hard-to-trade stocks are paid a premium; the tier floor keeps them tradeable at $500. Long-only.

By test year (trades, net/trade): 2021: 298 / -2.76%, 2022: 295 / -7.01%, 2023: 285 / -4.39%, 2024: 277 / -4.65%, 2025: 261 / +1.58%
3-slot ~£1k account: -29.6%/yr, -0.67%/week, worst fall -90%, 77 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.85% (491) · normal: +2.60% (605) · hot: -9.70% (207) |
| 20%+ movers (group heat) | cold: -1.91% (177) · normal: -1.93% (909) · hot: -8.85% (330) |
| Movers following through | fading: -3.97% (826) · running: -2.95% (590) |
| VIX | <20: -7.77% (879) · 20-30: +8.19% (420) · 30+: -13.94% (117) |
| S&P trend | up: -6.20% (1145) · down: +7.67% (271) |
| S&P volatility vs normal | quiet: -5.47% (558) · normal: -5.86% (683) · stormy: +11.66% (175) |

### price_delay_long (main): FAIL
Web research (Hou and Moskowitz 2005, 'Market Frictions, Price Delay, and the Cross-Section of Expected Stock Returns'). Each month buy the 10 or 30 stocks whose link to the S&P 500 shows up most with a 1-4 day lag (least attention); hold 20 or 40 days. Reason: neglected stocks absorb news slowly and earn a premium. Long-only.

By test year (trades, net/trade): 2021: 104 / +0.83%, 2022: 99 / -3.16%, 2023: 93 / +0.80%, 2024: 95 / +0.54%, 2025: 95 / +0.24%
3-slot ~£1k account: -14.2%/yr, -0.30%/week, worst fall -79%, 141 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.86% (261) · normal: -1.56% (175) · hot: -0.59% (50) |
| 20%+ movers (group heat) | cold: -2.29% (61) · normal: -1.37% (310) · hot: +4.22% (115) |
| Movers following through | fading: -0.34% (297) · running: +0.12% (189) |
| VIX | <20: -1.82% (303) · 20-30: +1.34% (151) · 30+: +8.48% (32) |
| S&P trend | up: -0.10% (395) · down: -0.44% (91) |
| S&P volatility vs normal | quiet: +0.49% (172) · normal: -0.02% (255) · stormy: -2.67% (59) |

### price_delay_long (small): FAIL
Web research (Hou and Moskowitz 2005, 'Market Frictions, Price Delay, and the Cross-Section of Expected Stock Returns'). Each month buy the 10 or 30 stocks whose link to the S&P 500 shows up most with a 1-4 day lag (least attention); hold 20 or 40 days. Reason: neglected stocks absorb news slowly and earn a premium. Long-only.

By test year (trades, net/trade): 2021: 239 / -7.84%, 2022: 241 / -4.11%, 2023: 238 / +0.70%, 2024: 229 / -3.65%, 2025: 209 / +8.46%
3-slot ~£1k account: -25.3%/yr, -0.56%/week, worst fall -83%, 73 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.16% (651) · normal: +2.52% (375) · hot: -10.02% (130) |
| 20%+ movers (group heat) | cold: -1.81% (152) · normal: -0.53% (743) · hot: -4.21% (261) |
| Movers following through | fading: -2.12% (658) · running: -0.74% (498) |
| VIX | <20: -4.65% (717) · 20-30: +7.32% (345) · 30+: -10.20% (94) |
| S&P trend | up: -4.39% (935) · down: +10.59% (221) |
| S&P volatility vs normal | quiet: -3.84% (439) · normal: -4.50% (574) · stormy: +17.51% (143) |
