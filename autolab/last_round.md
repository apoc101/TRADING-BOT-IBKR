# Research loop round, 2026-12-13

Project-wide count: 454 ideas and about 30,051 settings tested (292 ideas / 2446 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| post_exdiv_rebound_long | main | FAIL | 1472 | -0.12% | - | nan | -0.08% | pass mark (+0.5%/trade net) |
| post_exdiv_rebound_long | small | FAIL | 438 | -0.44% | - | nan | -0.36% | pass mark (+0.5%/trade net) |
| short_into_rally_short | main | FAIL | 235 | +2.28% | +0.02% | 0.05 | +0.09% | too few out-of-sample trades |
| short_into_rally_short | small | FAIL | 437 | +0.29% | - | nan | -0.10% | pass mark (+0.5%/trade net) |

## Detail

### post_exdiv_rebound_long (main): FAIL
Market-structure research (dividend-capture selling after the ex-date; Hartzmark and Solomon 2013 on dividend-driven price pressure). On an ex-dividend date with a dividend of 1% or 2%+ of the price where the stock still closed down after adjusting for the dividend, buy the next open, hold 3 or 5 days. Reason: capture traders dump the shares once the dividend is locked in and the price recovers. Different event window from the failed pre-dividend test. Long-only.

By test year (trades, net/trade): 2021: 207 / -0.31%, 2022: 313 / -0.07%, 2023: 317 / -0.30%, 2024: 301 / -0.05%, 2025: 334 / +0.07%
3-slot ~£1k account: -4.3%/yr, -0.08%/week, worst fall -40%, 490 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.36% (520) · normal: -0.10% (818) · hot: +0.75% (129) |
| 20%+ movers (group heat) | cold: -0.06% (231) · normal: -0.38% (851) · hot: +0.44% (390) |
| Movers following through | fading: +0.03% (783) · running: -0.28% (689) |
| VIX | <20: -0.35% (869) · 20-30: -0.10% (484) · 30+: +1.53% (119) |
| S&P trend | up: -0.18% (1109) · down: +0.09% (363) |
| S&P volatility vs normal | quiet: -0.35% (567) · normal: -0.05% (678) · stormy: +0.26% (227) |

### post_exdiv_rebound_long (small): FAIL
Market-structure research (dividend-capture selling after the ex-date; Hartzmark and Solomon 2013 on dividend-driven price pressure). On an ex-dividend date with a dividend of 1% or 2%+ of the price where the stock still closed down after adjusting for the dividend, buy the next open, hold 3 or 5 days. Reason: capture traders dump the shares once the dividend is locked in and the price recovers. Different event window from the failed pre-dividend test. Long-only.

By test year (trades, net/trade): 2021: 74 / +0.06%, 2022: 103 / -0.23%, 2023: 93 / -1.29%, 2024: 80 / +0.01%, 2025: 88 / -0.62%
3-slot ~£1k account: -17.1%/yr, -0.36%/week, worst fall -64%, 312 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.71% (164) · normal: -0.43% (224) · hot: +0.81% (47) |
| 20%+ movers (group heat) | cold: -0.59% (75) · normal: -0.69% (239) · hot: +0.11% (124) |
| Movers following through | fading: -0.57% (236) · running: -0.30% (202) |
| VIX | <20: -0.85% (263) · 20-30: -0.30% (139) · 30+: +1.98% (36) |
| S&P trend | up: -0.62% (327) · down: +0.08% (111) |
| S&P volatility vs normal | quiet: -0.71% (170) · normal: -0.30% (202) · stormy: -0.22% (66) |

### short_into_rally_short (main): FAIL
Web research (Diether, Lee and Werner 2009, 'Short-Sale Strategies and Return Predictability'). A stock up 20% or 40%+ in 5 sessions while the short-sale share of its volume runs 15+ points above its 60-day norm: short the next open, hold 5 or 10 days. Reason: informed short sellers lean against rallies they judge overdone. Uses FINRA daily short volume. Needs a margin account.

By test year (trades, net/trade): 2021: 81 / +3.48%, 2022: 74 / +3.29%, 2023: 14 / -0.03%, 2024: 17 / -6.26%, 2025: 49 / +2.41%
3-slot ~£1k account: +4.7%/yr, +0.09%/week, worst fall -41%, 151 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.36% (15*) · normal: +2.51% (105) · hot: +2.22% (98) |
| 20%+ movers (group heat) | cold: -1.06% (21*) · normal: +0.93% (103) · hot: +4.17% (111) |
| Movers following through | fading: +3.02% (72) · running: +1.96% (163) |
| VIX | <20: +3.83% (115) · 20-30: +0.48% (106) · 30+: +3.23% (14*) |
| S&P trend | up: +2.56% (177) · down: +1.44% (58) |
| S&P volatility vs normal | quiet: +3.41% (70) · normal: +0.83% (101) · stormy: +3.35% (64) |

### short_into_rally_short (small): FAIL
Web research (Diether, Lee and Werner 2009, 'Short-Sale Strategies and Return Predictability'). A stock up 20% or 40%+ in 5 sessions while the short-sale share of its volume runs 15+ points above its 60-day norm: short the next open, hold 5 or 10 days. Reason: informed short sellers lean against rallies they judge overdone. Uses FINRA daily short volume. Needs a margin account.

By test year (trades, net/trade): 2021: 139 / +4.78%, 2022: 110 / -0.40%, 2023: 64 / -4.19%, 2024: 61 / +1.49%, 2025: 63 / -5.06%
3-slot ~£1k account: -5.2%/yr, -0.10%/week, worst fall -78%, 227 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.14% (48) · normal: -0.62% (195) · hot: -1.03% (150) |
| 20%+ movers (group heat) | cold: -11.05% (37) · normal: -0.42% (221) · hot: +3.51% (179) |
| Movers following through | fading: -1.08% (173) · running: +1.18% (264) |
| VIX | <20: +0.91% (233) · 20-30: +0.79% (165) · 30+: -5.55% (39) |
| S&P trend | up: +1.82% (321) · down: -3.96% (116) |
| S&P volatility vs normal | quiet: +2.19% (161) · normal: -0.38% (172) · stormy: -1.56% (104) |
