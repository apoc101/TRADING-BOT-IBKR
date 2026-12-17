# Research loop round, 2026-12-17

Project-wide count: 523 ideas and about 30,438 settings tested (361 ideas / 2833 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| book_to_market_long | main | FAIL | 787 | +2.93% | +1.22% | 0.05 | +0.15% | could be luck (deflated Sharpe) |
| book_to_market_long | small | FAIL | 1387 | +1.46% | +0.16% | 0.02 | +0.14% | could be luck (deflated Sharpe) |
| eps_streak_long | main | FAIL | 604 | +1.60% | +1.19% | 0.01 | +0.06% | does not beat random stocks |
| eps_streak_long | small | FAIL | 418 | -0.26% | - | nan | -0.05% | pass mark (+0.5%/trade net) |
| eps_streak_break_short | main | FAIL | 467 | -2.83% | - | nan | -0.34% | pass mark (+0.5%/trade net) |
| eps_streak_break_short | small | FAIL | 194 | -3.39% | - | nan | -0.55% | pass mark (+0.5%/trade net) |

## Detail

### book_to_market_long (main): FAIL
New data (SEC XBRL stockholders' equity, shares). Web research (Fama and French 1992). Each month buy the 20 or 40 stocks with the highest book value to market value; hold 20 or 40 days. Reason: the classic value premium. Different from the failed earnings-yield and net-net tests (book value, not profit or liquidation value). Long-only.

By test year (trades, net/trade): 2021: 139 / +5.43%, 2022: 139 / -1.33%, 2023: 135 / +2.33%, 2024: 136 / +1.51%, 2025: 238 / +5.10%
3-slot ~£1k account: +8.1%/yr, +0.15%/week, worst fall -46%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.83% (318) · normal: +3.78% (400) · hot: -2.95% (59) |
| 20%+ movers (group heat) | cold: +0.97% (77) · normal: +1.73% (513) · hot: +6.80% (197) |
| Movers following through | fading: +4.09% (469) · running: +1.21% (318) |
| VIX | <20: +0.80% (516) · 20-30: +6.33% (221) · 30+: +9.76% (50) |
| S&P trend | up: +3.39% (649) · down: +0.74% (138) |
| S&P volatility vs normal | quiet: +6.54% (298) · normal: +1.29% (392) · stormy: -1.56% (97) |

### book_to_market_long (small): FAIL
New data (SEC XBRL stockholders' equity, shares). Web research (Fama and French 1992). Each month buy the 20 or 40 stocks with the highest book value to market value; hold 20 or 40 days. Reason: the classic value premium. Different from the failed earnings-yield and net-net tests (book value, not profit or liquidation value). Long-only.

By test year (trades, net/trade): 2021: 290 / +2.78%, 2022: 284 / -3.66%, 2023: 284 / +2.47%, 2024: 276 / +2.87%, 2025: 253 / +3.03%
3-slot ~£1k account: +7.5%/yr, +0.14%/week, worst fall -57%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (594) · normal: +1.05% (671) · hot: +3.91% (93) |
| 20%+ movers (group heat) | cold: -1.72% (165) · normal: +1.32% (910) · hot: +3.54% (312) |
| Movers following through | fading: +2.14% (763) · running: +0.63% (624) |
| VIX | <20: +1.12% (901) · 20-30: +0.91% (380) · 30+: +6.37% (106) |
| S&P trend | up: +2.01% (1146) · down: -1.17% (241) |
| S&P volatility vs normal | quiet: +3.50% (520) · normal: +0.55% (706) · stormy: -1.13% (161) |

### eps_streak_long (main): FAIL
New data (SEC XBRL quarterly EPS). Web research (Barth, Elliott and Finn 1999). Buy the next open after a report makes it exactly 4 or 6 straight quarters of EPS above the year-ago quarter; hold 20 or 40 days. Reason: strings of rising earnings earn a growing premium. Different from the failed earnings-surprise drift (size of one surprise) and first-profit tests. Long-only.

By test year (trades, net/trade): 2021: 94 / -0.08%, 2022: 183 / +0.21%, 2023: 68 / +0.85%, 2024: 126 / +4.63%, 2025: 133 / +2.22%
3-slot ~£1k account: +3.3%/yr, +0.06%/week, worst fall -26%, 112 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.75% (122) · normal: +2.10% (350) · hot: +0.14% (132) |
| 20%+ movers (group heat) | cold: +1.45% (58) · normal: +2.33% (273) · hot: +0.91% (273) |
| Movers following through | fading: +2.98% (335) · running: -0.11% (269) |
| VIX | <20: +0.41% (304) · 20-30: +2.82% (260) · 30+: +2.77% (40) |
| S&P trend | up: +1.67% (387) · down: +1.49% (217) |
| S&P volatility vs normal | quiet: -0.69% (165) · normal: +2.41% (313) · stormy: +2.61% (126) |

### eps_streak_long (small): FAIL
New data (SEC XBRL quarterly EPS). Web research (Barth, Elliott and Finn 1999). Buy the next open after a report makes it exactly 4 or 6 straight quarters of EPS above the year-ago quarter; hold 20 or 40 days. Reason: strings of rising earnings earn a growing premium. Different from the failed earnings-surprise drift (size of one surprise) and first-profit tests. Long-only.

By test year (trades, net/trade): 2021: 205 / -2.21%, 2022: 88 / +0.36%, 2023: 40 / +0.33%, 2024: 47 / +4.34%, 2025: 38 / +2.49%
3-slot ~£1k account: -2.5%/yr, -0.05%/week, worst fall -32%, 85 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.40% (101) · normal: -0.38% (244) · hot: +1.71% (73) |
| 20%+ movers (group heat) | cold: +1.75% (20*) · normal: +1.52% (152) · hot: -1.53% (246) |
| Movers following through | fading: +0.97% (246) · running: -2.04% (172) |
| VIX | <20: -1.01% (282) · 20-30: +0.69% (114) · 30+: +4.31% (22*) |
| S&P trend | up: -0.53% (321) · down: +0.62% (97) |
| S&P volatility vs normal | quiet: -3.10% (169) · normal: +1.07% (208) · stormy: +4.63% (41) |

### eps_streak_break_short (main): FAIL
New data (SEC XBRL quarterly EPS). Short the next open after a report shows EPS below the year-ago quarter following 4 or 6+ straight rises; hold 20 or 40 days. Reason: the premium for an earnings string is lost when it breaks and the re-rating takes weeks. Needs a margin account.

By test year (trades, net/trade): 2021: 39 / +0.31%, 2022: 97 / -2.10%, 2023: 144 / -2.76%, 2024: 70 / -5.20%, 2025: 117 / -3.16%
3-slot ~£1k account: -16.0%/yr, -0.34%/week, worst fall -65%, 104 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.54% (84) · normal: -2.19% (266) · hot: -4.51% (117) |
| 20%+ movers (group heat) | cold: -6.49% (34) · normal: -2.96% (220) · hot: -2.12% (213) |
| Movers following through | fading: -3.56% (243) · running: -2.04% (224) |
| VIX | <20: -1.92% (285) · 20-30: -4.24% (154) · 30+: -4.37% (28*) |
| S&P trend | up: -2.19% (329) · down: -4.36% (138) |
| S&P volatility vs normal | quiet: -1.21% (186) · normal: -3.81% (203) · stormy: -4.17% (78) |

### eps_streak_break_short (small): FAIL
New data (SEC XBRL quarterly EPS). Short the next open after a report shows EPS below the year-ago quarter following 4 or 6+ straight rises; hold 20 or 40 days. Reason: the premium for an earnings string is lost when it breaks and the re-rating takes weeks. Needs a margin account.

By test year (trades, net/trade): 2021: 17 / -7.81%, 2022: 50 / -1.39%, 2023: 69 / -5.07%, 2024: 33 / -1.05%, 2025: 25 / -2.84%
3-slot ~£1k account: -24.9%/yr, -0.55%/week, worst fall -74%, 71 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.39% (28*) · normal: -3.82% (130) · hot: -4.77% (36) |
| 20%+ movers (group heat) | cold: -0.49% (15*) · normal: -4.05% (72) · hot: -3.35% (107) |
| Movers following through | fading: -3.58% (112) · running: -3.12% (82) |
| VIX | <20: -4.54% (115) · 20-30: -1.26% (70) · 30+: -5.25% (9*) |
| S&P trend | up: -4.12% (134) · down: -1.75% (60) |
| S&P volatility vs normal | quiet: -5.10% (79) · normal: -1.78% (90) · stormy: -3.76% (25*) |
