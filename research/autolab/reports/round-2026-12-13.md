# Research loop round, 2026-12-13

Project-wide count: 458 ideas and about 30,067 settings tested (296 ideas / 2462 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| daytime_reversal_long | main | FAIL | 583 | +0.00% | - | nan | -0.04% | pass mark (+0.5%/trade net) |
| daytime_reversal_long | small | FAIL | 1007 | -0.73% | - | nan | -0.15% | pass mark (+0.5%/trade net) |
| daytime_reversal_short | main | FAIL | 579 | -0.87% | - | nan | -0.17% | pass mark (+0.5%/trade net) |
| daytime_reversal_short | small | FAIL | 564 | -1.22% | - | nan | -0.96% | pass mark (+0.5%/trade net) |

## Detail

### daytime_reversal_long (main): FAIL
Web research (Akbas, Boehmer, Jiang and Koch 2022, 'The Intraday Reversal Effect: Overnight Returns, Daytime Reversals'). Each month buy the 10 or 30 stocks with the most days in the past month where an overnight gain was reversed during the day (minus the opposite days); hold 20 or 40 days. Reason: day traders lean against informed overnight buying and lose. Different measure from the failed overnight momentum test (counts of reversal days, not return sums). Long-only.

By test year (trades, net/trade): 2021: 118 / +0.28%, 2022: 119 / -0.47%, 2023: 118 / +0.30%, 2024: 118 / -0.16%, 2025: 110 / +0.09%
3-slot ~£1k account: -1.8%/yr, -0.04%/week, worst fall -58%, 147 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.06% (266) · normal: +0.41% (248) · hot: +1.66% (50) |
| 20%+ movers (group heat) | cold: -2.14% (68) · normal: -0.34% (377) · hot: +2.00% (138) |
| Movers following through | fading: -0.04% (337) · running: +0.07% (246) |
| VIX | <20: -1.38% (367) · 20-30: +1.79% (167) · 30+: +4.28% (49) |
| S&P trend | up: -0.40% (473) · down: +1.75% (110) |
| S&P volatility vs normal | quiet: +0.11% (225) · normal: -0.39% (288) · stormy: +1.27% (70) |

### daytime_reversal_long (small): FAIL
Web research (Akbas, Boehmer, Jiang and Koch 2022, 'The Intraday Reversal Effect: Overnight Returns, Daytime Reversals'). Each month buy the 10 or 30 stocks with the most days in the past month where an overnight gain was reversed during the day (minus the opposite days); hold 20 or 40 days. Reason: day traders lean against informed overnight buying and lose. Different measure from the failed overnight momentum test (counts of reversal days, not return sums). Long-only.

By test year (trades, net/trade): 2021: 116 / -7.16%, 2022: 113 / -3.52%, 2023: 118 / -1.50%, 2024: 343 / +2.37%, 2025: 317 / -0.45%
3-slot ~£1k account: -7.5%/yr, -0.15%/week, worst fall -61%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.77% (492) · normal: +0.09% (384) · hot: -1.89% (78) |
| 20%+ movers (group heat) | cold: +1.68% (105) · normal: -0.47% (632) · hot: -2.28% (270) |
| Movers following through | fading: -1.03% (633) · running: -0.21% (374) |
| VIX | <20: -1.23% (681) · 20-30: +1.98% (277) · 30+: -9.04% (49) |
| S&P trend | up: -0.90% (865) · down: +0.31% (142) |
| S&P volatility vs normal | quiet: -1.58% (339) · normal: -0.67% (565) · stormy: +1.75% (103) |

### daytime_reversal_short (main): FAIL
Same paper, other side, stated before the run and counted as its own trial: each month short the 10 or 30 stocks with the most days where an overnight loss was reversed upward during the day; hold 20 or 40 days. Needs a margin account.

By test year (trades, net/trade): 2021: 116 / +2.44%, 2022: 119 / +3.20%, 2023: 117 / -3.43%, 2024: 117 / -3.69%, 2025: 110 / -3.05%
3-slot ~£1k account: -8.4%/yr, -0.17%/week, worst fall -61%, 108 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.60% (280) · normal: -0.27% (251) · hot: +0.22% (28*) |
| 20%+ movers (group heat) | cold: -1.34% (69) · normal: -0.76% (372) · hot: -0.93% (138) |
| Movers following through | fading: -0.08% (333) · running: -1.95% (246) |
| VIX | <20: -1.37% (365) · 20-30: -1.01% (167) · 30+: +3.50% (47) |
| S&P trend | up: -1.04% (469) · down: -0.18% (110) |
| S&P volatility vs normal | quiet: -2.18% (226) · normal: -0.08% (283) · stormy: +0.12% (70) |

### daytime_reversal_short (small): FAIL
Same paper, other side, stated before the run and counted as its own trial: each month short the 10 or 30 stocks with the most days where an overnight loss was reversed upward during the day; hold 20 or 40 days. Needs a margin account.

By test year (trades, net/trade): 2021: 113 / -1.88%, 2022: 115 / -0.02%, 2023: 111 / -1.01%, 2024: 116 / -6.68%, 2025: 109 / +3.77%
3-slot ~£1k account: -39.3%/yr, -0.96%/week, worst fall -106%, 82 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.48% (258) · normal: -4.11% (212) · hot: +1.31% (37) |
| 20%+ movers (group heat) | cold: -6.68% (66) · normal: -1.39% (363) · hot: +1.89% (135) |
| Movers following through | fading: +0.35% (327) · running: -3.39% (237) |
| VIX | <20: -0.78% (355) · 20-30: -3.46% (161) · 30+: +2.96% (48) |
| S&P trend | up: -1.80% (459) · down: +1.28% (105) |
| S&P volatility vs normal | quiet: +0.54% (216) · normal: -3.30% (281) · stormy: +1.80% (67) |
