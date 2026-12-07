# Research loop round, 2026-12-07

Project-wide count: 292 ideas and about 29,464 settings tested (135 ideas / 1898 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| earn_second_leg_long | main | FAIL | 353 | -1.96% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| earn_second_leg_long | small | FAIL | 278 | +0.26% | - | nan | +0.16% | pass mark (+0.5%/trade net) |
| bear_rally_fade_short | main | FAIL | 419 | -0.61% | - | nan | -0.49% | pass mark (+0.5%/trade net) |
| bear_rally_fade_short | small | FAIL | 293 | -1.21% | - | nan | -0.29% | pass mark (+0.5%/trade net) |

## Detail

### earn_second_leg_long (main): FAIL
Fresh idea for the 2%/week gap (post-earnings drift, entered on confirmation). A stock closed 8% or 15%+ up on its results day (8-K item 2.02); when it first closes above that day's high, 5 to 20 or 40 sessions later, buy and hold 20 or 40 days. Reason: good-news drift resumes once the post-earnings pause breaks upward; risk: the breakout is late and crowded. Long-only.

By test year (trades, net/trade): 2021: 96 / -4.00%, 2022: 111 / -6.24%, 2023: 31 / +6.62%, 2024: 57 / -2.65%, 2025: 58 / +5.70%
3-slot ~£1k account: -2.9%/yr, -0.06%/week, worst fall -56%, 65 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.63% (81) · normal: -5.07% (129) · hot: +0.75% (139) |
| 20%+ movers (group heat) | cold: -2.54% (50) · normal: -1.37% (173) · hot: -2.52% (130) |
| Movers following through | fading: -1.58% (148) · running: -2.23% (205) |
| VIX | <20: -0.51% (208) · 20-30: -3.68% (140) · 30+: -14.13% (5*) |
| S&P trend | up: -0.81% (251) · down: -4.80% (102) |
| S&P volatility vs normal | quiet: -0.72% (112) · normal: -2.02% (165) · stormy: -3.66% (76) |

### earn_second_leg_long (small): FAIL
Fresh idea for the 2%/week gap (post-earnings drift, entered on confirmation). A stock closed 8% or 15%+ up on its results day (8-K item 2.02); when it first closes above that day's high, 5 to 20 or 40 sessions later, buy and hold 20 or 40 days. Reason: good-news drift resumes once the post-earnings pause breaks upward; risk: the breakout is late and crowded. Long-only.

By test year (trades, net/trade): 2021: 80 / -0.58%, 2022: 83 / -5.92%, 2023: 43 / +3.48%, 2024: 41 / +2.01%, 2025: 31 / +12.24%
3-slot ~£1k account: +8.9%/yr, +0.16%/week, worst fall -47%, 67 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.27% (73) · normal: +1.33% (111) · hot: -1.55% (87) |
| 20%+ movers (group heat) | cold: +0.57% (42) · normal: -0.75% (158) · hot: +2.15% (78) |
| Movers following through | fading: +3.75% (100) · running: -1.70% (178) |
| VIX | <20: +0.89% (168) · 20-30: -0.68% (102) · 30+: -0.89% (8*) |
| S&P trend | up: +1.67% (201) · down: -3.41% (77) |
| S&P volatility vs normal | quiet: +4.62% (103) · normal: -2.01% (120) · stormy: -2.92% (55) |

### bear_rally_fade_short (main): FAIL
Fresh idea, a conditional short stated before the run: only while the S&P is below its 200-day average, short a stock that jumps 8% or 15%+ on 2x volume yet closes below its own falling 200-day average; hold 5 or 10 days. Reason: bear-market rallies in broken stocks are sold; risk: short squeezes at market lows. Needs a margin account.

By test year (trades, net/trade): 2022: 195 / -2.59%, 2023: 11 / -9.50%, 2025: 213 / +1.66%
3-slot ~£1k account: -22.7%/yr, -0.49%/week, worst fall -58%, 98 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +14.68% (3*) · normal: -0.96% (91) · hot: -0.65% (325) |
| 20%+ movers (group heat) | cold: +0.50% (63) · normal: -2.71% (113) · hot: +0.08% (243) |
| Movers following through | fading: +0.97% (240) · running: -2.72% (179) |
| VIX | <20: +1.47% (8*) · 20-30: -2.96% (215) · 30+: +1.89% (196) |
| S&P trend | up: n/a (0) · down: -0.61% (419) |
| S&P volatility vs normal | quiet: -8.24% (2*) · normal: -2.14% (105) · stormy: -0.04% (312) |

### bear_rally_fade_short (small): FAIL
Fresh idea, a conditional short stated before the run: only while the S&P is below its 200-day average, short a stock that jumps 8% or 15%+ on 2x volume yet closes below its own falling 200-day average; hold 5 or 10 days. Reason: bear-market rallies in broken stocks are sold; risk: short squeezes at market lows. Needs a margin account.

By test year (trades, net/trade): 2022: 169 / -0.68%, 2023: 8 / -11.26%, 2025: 116 / -1.30%
3-slot ~£1k account: -14.1%/yr, -0.29%/week, worst fall -49%, 101 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.65% (1*) · normal: +0.22% (77) · hot: -1.66% (215) |
| 20%+ movers (group heat) | cold: -3.10% (70) · normal: -1.03% (104) · hot: -0.26% (119) |
| Movers following through | fading: -0.95% (138) · running: -1.45% (155) |
| VIX | <20: +3.01% (15*) · 20-30: -1.77% (174) · 30+: -0.89% (104) |
| S&P trend | up: n/a (0) · down: -1.21% (293) |
| S&P volatility vs normal | quiet: n/a (0) · normal: -1.58% (102) · stormy: -1.02% (191) |
