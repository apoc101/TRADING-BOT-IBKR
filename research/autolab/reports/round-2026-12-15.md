# Research loop round, 2026-12-15

Project-wide count: 485 ideas and about 30,168 settings tested (323 ideas / 2563 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| revenue_surprise_long | main | FAIL | 2897 | +2.13% | +2.65% | 0.01 | +0.08% | does not beat random stocks |
| revenue_surprise_long | small | FAIL | 1794 | +1.72% | +1.39% | 0.00 | +0.08% | not steady across years |
| shareholder_yield_long | main | FAIL | 979 | +1.89% | +0.97% | 0.03 | +0.05% | does not beat random stocks of the same volatility and liquidity |
| shareholder_yield_long | small | FAIL | 363 | +1.78% | +0.22% | 0.03 | +0.06% | does not beat random stocks |

## Detail

### revenue_surprise_long (main): FAIL
New data (SEC XBRL quarterly revenue). Web research (Jegadeesh and Livnat 2006, 'Revenue Surprises and Stock Returns'). Buy the next open after a quarterly report whose revenue beats the same quarter a year earlier by 2 or 3 standard deviations of past changes; hold 20 or 60 days. Reason: sales are harder to manage than earnings, and the market under-reacts to real demand surprises. Different data from the failed EPS surprise test. Long-only.

By test year (trades, net/trade): 2021: 844 / +0.80%, 2022: 483 / +0.23%, 2023: 364 / +3.79%, 2024: 534 / +5.68%, 2025: 672 / +1.48%
3-slot ~£1k account: +4.5%/yr, +0.08%/week, worst fall -19%, 60 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.09% (595) · normal: +1.75% (1544) · hot: +2.29% (754) |
| 20%+ movers (group heat) | cold: +3.13% (156) · normal: +4.60% (1253) · hot: -0.04% (1488) |
| Movers following through | fading: +2.91% (1751) · running: +0.94% (1146) |
| VIX | <20: +1.11% (1885) · 20-30: +3.59% (858) · 30+: +6.53% (154) |
| S&P trend | up: +1.90% (2267) · down: +2.98% (630) |
| S&P volatility vs normal | quiet: -0.61% (1019) · normal: +3.04% (1471) · stormy: +5.74% (407) |

### revenue_surprise_long (small): FAIL
New data (SEC XBRL quarterly revenue). Web research (Jegadeesh and Livnat 2006, 'Revenue Surprises and Stock Returns'). Buy the next open after a quarterly report whose revenue beats the same quarter a year earlier by 2 or 3 standard deviations of past changes; hold 20 or 60 days. Reason: sales are harder to manage than earnings, and the market under-reacts to real demand surprises. Different data from the failed EPS surprise test. Long-only.

By test year (trades, net/trade): 2021: 322 / -2.23%, 2022: 459 / -0.60%, 2023: 349 / +2.52%, 2024: 340 / +4.82%, 2025: 324 / +4.80%
3-slot ~£1k account: +4.5%/yr, +0.08%/week, worst fall -44%, 81 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (369) · normal: +1.15% (961) · hot: +3.69% (450) |
| 20%+ movers (group heat) | cold: +2.00% (81) · normal: +3.33% (708) · hot: +0.56% (1005) |
| Movers following through | fading: +2.06% (1010) · running: +1.28% (784) |
| VIX | <20: +1.17% (1090) · 20-30: +1.86% (588) · 30+: +6.11% (116) |
| S&P trend | up: +1.97% (1277) · down: +1.09% (517) |
| S&P volatility vs normal | quiet: -1.73% (567) · normal: +2.45% (945) · stormy: +6.21% (282) |

### shareholder_yield_long (main): FAIL
New data (SEC XBRL cash-flow statement). Web research (Boudoukh, Michaely, Richardson and Roberts 2007, 'On the Importance of Measuring Payout Yield'). Each month buy the 10 or 30 stocks with the highest (dividends + buybacks paid last year) / market value; hold 20 or 40 days. Reason: cash returned is a credible signal of value. Different from the failed share-count test (uses cash paid). Long-only.

By test year (trades, net/trade): 2021: 200 / +4.24%, 2022: 204 / -1.59%, 2023: 198 / +2.73%, 2024: 192 / +0.38%, 2025: 185 / +3.87%
3-slot ~£1k account: +2.5%/yr, +0.05%/week, worst fall -46%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.39% (396) · normal: +1.12% (500) · hot: +2.64% (79) |
| 20%+ movers (group heat) | cold: +1.23% (107) · normal: +1.14% (636) · hot: +4.21% (236) |
| Movers following through | fading: +2.43% (554) · running: +1.19% (425) |
| VIX | <20: +0.97% (609) · 20-30: +3.09% (291) · 30+: +4.60% (79) |
| S&P trend | up: +2.31% (800) · down: +0.03% (179) |
| S&P volatility vs normal | quiet: +3.69% (383) · normal: +1.35% (478) · stormy: -1.75% (118) |

### shareholder_yield_long (small): FAIL
New data (SEC XBRL cash-flow statement). Web research (Boudoukh, Michaely, Richardson and Roberts 2007, 'On the Importance of Measuring Payout Yield'). Each month buy the 10 or 30 stocks with the highest (dividends + buybacks paid last year) / market value; hold 20 or 40 days. Reason: cash returned is a credible signal of value. Different from the failed share-count test (uses cash paid). Long-only.

By test year (trades, net/trade): 2021: 73 / +2.80%, 2022: 74 / +0.63%, 2023: 73 / -3.62%, 2024: 74 / +7.08%, 2025: 69 / +1.99%
3-slot ~£1k account: +3.1%/yr, +0.06%/week, worst fall -56%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.80% (141) · normal: +0.79% (186) · hot: +6.03% (32) |
| 20%+ movers (group heat) | cold: +10.37% (43) · normal: -0.02% (238) · hot: +2.51% (82) |
| Movers following through | fading: +3.91% (210) · running: -1.14% (153) |
| VIX | <20: -1.05% (219) · 20-30: +7.04% (111) · 30+: +2.97% (33) |
| S&P trend | up: +1.37% (297) · down: +3.65% (66) |
| S&P volatility vs normal | quiet: -1.90% (134) · normal: +4.32% (185) · stormy: +2.36% (44) |
