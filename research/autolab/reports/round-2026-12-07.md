# Research loop round, 2026-12-07

Project-wide count: 288 ideas and about 29,440 settings tested (131 ideas / 1874 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| washout_leaders_bull_long | main | FAIL | 289 | +8.15% | +3.48% | 0.00 | +0.22% | too few out-of-sample trades |
| washout_leaders_bull_long | small | FAIL | 302 | +5.06% | +3.34% | 0.00 | +0.09% | not steady across years |
| lev_etf_trend_dip_long | main | FAIL | 102 | +4.30% | +1.07% | 0.09 | +0.28% | too few out-of-sample trades |
| lev_etf_trend_dip_long | small | FAIL | 148 | +1.60% | -0.07% | 0.03 | +0.13% | too few out-of-sample trades |
| leader_pullback_long | main | FAIL | 1114 | -0.91% | - | nan | +0.06% | pass mark (+0.5%/trade net) |
| leader_pullback_long | small | FAIL | 850 | -0.08% | - | nan | +0.04% | pass mark (+0.5%/trade net) |

## Detail

### washout_leaders_bull_long (main): FAIL
Conditional version of washout_leaders_long, stated before the run and counted as a new trial (told to James 7 Dec 10:15): the same rebound trigger (S&P back above its 20-day average after a 7% or 10%+ fall) but ONLY while the S&P is above its 200-day average; buy the 20 or 50 best 6-month gainers, hold 20 or 40 days. Reason: the idea lost only on bear-market false restarts in 2022. Long-only.

By test year (trades, net/trade): 2022: 50 / +6.91%, 2023: 118 / +6.40%, 2024: 71 / +12.00%, 2025: 50 / +8.03%
3-slot ~£1k account: +12.2%/yr, +0.22%/week, worst fall -11%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.02% (83) · normal: +7.03% (174) · hot: +17.16% (32) |
| 20%+ movers (group heat) | cold: +4.96% (150) · normal: +11.11% (89) · hot: +12.42% (50) |
| Movers following through | fading: +9.20% (100) · running: +7.58% (189) |
| VIX | <20: +10.10% (189) · 20-30: +4.45% (100) · 30+: n/a (0) |
| S&P trend | up: +8.15% (289) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +7.09% (139) · stormy: +9.12% (150) |

### washout_leaders_bull_long (small): FAIL
Conditional version of washout_leaders_long, stated before the run and counted as a new trial (told to James 7 Dec 10:15): the same rebound trigger (S&P back above its 20-day average after a 7% or 10%+ fall) but ONLY while the S&P is above its 200-day average; buy the 20 or 50 best 6-month gainers, hold 20 or 40 days. Reason: the idea lost only on bear-market false restarts in 2022. Long-only.

By test year (trades, net/trade): 2022: 50 / +4.82%, 2023: 124 / +6.51%, 2024: 78 / +6.93%, 2025: 50 / -1.23%
3-slot ~£1k account: +4.5%/yr, +0.09%/week, worst fall -19%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.99% (116) · normal: +4.11% (156) · hot: +2.49% (30) |
| 20%+ movers (group heat) | cold: +3.26% (150) · normal: +6.63% (102) · hot: +7.24% (50) |
| Movers following through | fading: +5.75% (100) · running: +4.71% (202) |
| VIX | <20: +6.20% (202) · 20-30: +2.76% (100) · 30+: n/a (0) |
| S&P trend | up: +5.06% (302) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +6.49% (152) · stormy: +3.61% (150) |

### lev_etf_trend_dip_long (main): FAIL
Fresh idea for the 2%/week gap. A 3x long US-equity ETF above its 200-day average closes lower 2 or 3 days running and is 8% or 15%+ below its 10-day high: buy, hold 3 or 5 days. Reason: dips inside an uptrend are bought, and 3x funds triple the bounce; risk: the dip is the start of a trend break. Long-only, no borrow, cash account.

By test year (trades, net/trade): 2021: 39 / +8.83%, 2022: 8 / -4.92%, 2023: 6 / -1.28%, 2024: 40 / +4.13%, 2025: 9 / -2.62%
3-slot ~£1k account: +15.6%/yr, +0.28%/week, worst fall -11%, 81 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.02% (27*) · normal: +2.93% (66) · hot: +6.21% (9*) |
| 20%+ movers (group heat) | cold: +3.14% (33) · normal: +3.10% (52) · hot: +10.23% (17*) |
| Movers following through | fading: +5.55% (78) · running: +0.26% (24*) |
| VIX | <20: +1.33% (49) · 20-30: +6.30% (43) · 30+: +10.29% (10*) |
| S&P trend | up: +4.28% (101) · down: +6.66% (1*) |
| S&P volatility vs normal | quiet: +7.23% (28*) · normal: +2.19% (64) · stormy: +9.64% (10*) |

### lev_etf_trend_dip_long (small): FAIL
Fresh idea for the 2%/week gap. A 3x long US-equity ETF above its 200-day average closes lower 2 or 3 days running and is 8% or 15%+ below its 10-day high: buy, hold 3 or 5 days. Reason: dips inside an uptrend are bought, and 3x funds triple the bounce; risk: the dip is the start of a trend break. Long-only, no borrow, cash account.

By test year (trades, net/trade): 2021: 71 / +2.69%, 2022: 9 / -4.29%, 2023: 21 / +0.91%, 2024: 36 / +1.45%, 2025: 11 / +1.14%
3-slot ~£1k account: +7.0%/yr, +0.13%/week, worst fall -18%, 124 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.87% (59) · normal: +1.28% (87) · hot: +7.14% (2*) |
| 20%+ movers (group heat) | cold: +1.94% (46) · normal: +0.92% (75) · hot: +2.89% (27*) |
| Movers following through | fading: +2.01% (101) · running: +0.72% (47) |
| VIX | <20: -0.06% (81) · 20-30: +4.08% (63) · 30+: -4.01% (4*) |
| S&P trend | up: +1.68% (143) · down: -0.82% (5*) |
| S&P volatility vs normal | quiet: +1.77% (71) · normal: +0.86% (70) · stormy: +7.26% (7*) |

### leader_pullback_long (main): FAIL
Fresh idea for the 2%/week gap. A big winner (up 50% or 100%+ in 6 months) pulls back 15%+ from its high and closes back above its rising 50-day average: buy the top 3 or 10 that day, hold 10 or 20 days. Reason: institutions add to leaders at the 50-day line; risk: failed leaders fall hard. Long-only.

By test year (trades, net/trade): 2021: 483 / -2.73%, 2022: 96 / +1.33%, 2023: 115 / +3.87%, 2024: 196 / +1.03%, 2025: 224 / -2.10%
3-slot ~£1k account: +3.0%/yr, +0.06%/week, worst fall -55%, 165 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.95% (354) · normal: -1.64% (632) · hot: -2.49% (128) |
| 20%+ movers (group heat) | cold: +0.47% (235) · normal: -1.71% (526) · hot: -0.65% (353) |
| Movers following through | fading: -2.61% (649) · running: +1.47% (465) |
| VIX | <20: -1.01% (722) · 20-30: -2.60% (343) · 30+: +12.42% (49) |
| S&P trend | up: -1.01% (993) · down: -0.07% (121) |
| S&P volatility vs normal | quiet: -1.06% (514) · normal: -0.14% (505) · stormy: -4.21% (95) |

### leader_pullback_long (small): FAIL
Fresh idea for the 2%/week gap. A big winner (up 50% or 100%+ in 6 months) pulls back 15%+ from its high and closes back above its rising 50-day average: buy the top 3 or 10 that day, hold 10 or 20 days. Reason: institutions add to leaders at the 50-day line; risk: failed leaders fall hard. Long-only.

By test year (trades, net/trade): 2021: 274 / +1.02%, 2022: 95 / -3.21%, 2023: 117 / -1.62%, 2024: 184 / -0.78%, 2025: 180 / +1.61%
3-slot ~£1k account: +1.9%/yr, +0.04%/week, worst fall -75%, 168 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.91% (328) · normal: -1.52% (430) · hot: -0.44% (92) |
| 20%+ movers (group heat) | cold: -0.69% (189) · normal: -2.54% (405) · hot: +4.25% (256) |
| Movers following through | fading: -0.03% (445) · running: -0.14% (405) |
| VIX | <20: -1.26% (561) · 20-30: +0.61% (255) · 30+: +14.07% (34) |
| S&P trend | up: +0.01% (738) · down: -0.71% (112) |
| S&P volatility vs normal | quiet: -0.35% (346) · normal: +0.03% (431) · stormy: +0.54% (73) |
