# Research loop round, 2026-12-10

Project-wide count: 391 ideas and about 29,797 settings tested (234 ideas / 2231 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| long_term_reversal_long | main | FAIL | 543 | +2.59% | +2.92% | 0.05 | +0.15% | not steady across years |
| long_term_reversal_long | small | FAIL | 771 | +1.04% | +1.47% | 0.01 | -0.22% | not steady across years |
| price_cross_long | main | FAIL | 45 | -2.59% | - | nan | -0.16% | pass mark (+0.5%/trade net) |
| price_cross_long | small | FAIL | 154 | -1.62% | - | nan | -0.26% | pass mark (+0.5%/trade net) |

## Detail

### long_term_reversal_long (main): FAIL
Web research (De Bondt and Thaler 1985, long-term reversal). Each month buy the 10 or 30 stocks with the worst return from 5 years to 1 year ago that have turned up over the last year; hold 20 or 60 days. Reason: multi-year losers overshoot and mean-revert once the selling ends; risk: value traps and delisting. Long-only.

By test year (trades, net/trade): 2022: 51 / +8.73%, 2023: 170 / -0.71%, 2024: 170 / +2.19%, 2025: 152 / +4.65%
3-slot ~£1k account: +8.1%/yr, +0.15%/week, worst fall -42%, 48 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.79% (280) · normal: +2.02% (225) · hot: -10.32% (38) |
| 20%+ movers (group heat) | cold: +9.36% (122) · normal: +0.43% (341) · hot: +1.46% (80) |
| Movers following through | fading: +4.57% (246) · running: +0.94% (297) |
| VIX | <20: -0.48% (411) · 20-30: +12.22% (118) · 30+: +11.23% (14*) |
| S&P trend | up: +1.64% (472) · down: +8.88% (71) |
| S&P volatility vs normal | quiet: +3.25% (220) · normal: +0.38% (279) · stormy: +13.24% (44) |

### long_term_reversal_long (small): FAIL
Web research (De Bondt and Thaler 1985, long-term reversal). Each month buy the 10 or 30 stocks with the worst return from 5 years to 1 year ago that have turned up over the last year; hold 20 or 60 days. Reason: multi-year losers overshoot and mean-revert once the selling ends; risk: value traps and delisting. Long-only.

By test year (trades, net/trade): 2022: 63 / +4.96%, 2023: 279 / -1.33%, 2024: 264 / -0.34%, 2025: 165 / +5.75%
3-slot ~£1k account: -10.8%/yr, -0.22%/week, worst fall -61%, 78 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.19% (430) · normal: +3.10% (300) · hot: -1.07% (41) |
| 20%+ movers (group heat) | cold: +4.46% (162) · normal: +0.35% (486) · hot: -0.73% (123) |
| Movers following through | fading: +1.36% (330) · running: +0.80% (441) |
| VIX | <20: -1.30% (555) · 20-30: +6.69% (201) · 30+: +11.96% (15*) |
| S&P trend | up: +0.15% (674) · down: +7.25% (97) |
| S&P volatility vs normal | quiet: +2.01% (274) · normal: -0.03% (445) · stormy: +5.06% (52) |

### price_cross_long (main): FAIL
Market-structure idea. Buy the next open after a stock's first close at or above $5 or $10 in 120 sessions (no split in that span) on 2x+ volume; hold 10 or 20 days. Reason: crossing $5/$10 opens the stock to margin lending, funds with price floors and screens, bringing new buyers; risk: the move that got it there fades. Long-only.

By test year (trades, net/trade): 2022: 3 / -9.91%, 2023: 9 / -10.90%, 2024: 10 / +2.75%, 2025: 23 / -0.70%
3-slot ~£1k account: -8.2%/yr, -0.16%/week, worst fall -48%, 37 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +13.18% (3*) · normal: -6.05% (24*) · hot: -0.60% (18*) |
| 20%+ movers (group heat) | cold: +15.05% (4*) · normal: -4.09% (19*) · hot: -4.50% (22*) |
| Movers following through | fading: +1.02% (20*) · running: -5.47% (25*) |
| VIX | <20: +0.27% (37) · 20-30: -15.80% (8*) · 30+: n/a (0) |
| S&P trend | up: -1.99% (42) · down: -10.93% (3*) |
| S&P volatility vs normal | quiet: +4.00% (21*) · normal: -6.69% (21*) · stormy: -20.03% (3*) |

### price_cross_long (small): FAIL
Market-structure idea. Buy the next open after a stock's first close at or above $5 or $10 in 120 sessions (no split in that span) on 2x+ volume; hold 10 or 20 days. Reason: crossing $5/$10 opens the stock to margin lending, funds with price floors and screens, bringing new buyers; risk: the move that got it there fades. Long-only.

By test year (trades, net/trade): 2021: 40 / +1.58%, 2022: 9 / +24.36%, 2023: 21 / -2.49%, 2024: 35 / -6.31%, 2025: 49 / -5.27%
3-slot ~£1k account: -12.8%/yr, -0.26%/week, worst fall -80%, 113 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.14% (25*) · normal: +1.67% (66) · hot: -5.76% (63) |
| 20%+ movers (group heat) | cold: -5.05% (12*) · normal: +1.59% (66) · hot: -3.86% (76) |
| Movers following through | fading: -3.92% (63) · running: -0.02% (91) |
| VIX | <20: -5.03% (100) · 20-30: -0.84% (48) · 30+: +49.02% (6*) |
| S&P trend | up: -3.60% (140) · down: +18.24% (14*) |
| S&P volatility vs normal | quiet: -2.85% (81) · normal: -4.80% (61) · stormy: +22.85% (12*) |
