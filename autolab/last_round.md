# Research loop round, 2026-12-10

Project-wide count: 387 ideas and about 29,781 settings tested (230 ideas / 2215 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| overnight_momentum_long | main | FAIL | 1592 | -1.37% | - | nan | -0.33% | pass mark (+0.5%/trade net) |
| overnight_momentum_long | small | FAIL | 1382 | -0.44% | - | nan | -0.71% | pass mark (+0.5%/trade net) |
| smooth_momentum_long | main | FAIL | 599 | +1.56% | -0.14% | 0.09 | +0.13% | could be luck (deflated Sharpe) |
| smooth_momentum_long | small | FAIL | 698 | +1.89% | -0.37% | 0.28 | +0.30% | could be luck (deflated Sharpe) |

## Detail

### overnight_momentum_long (main): FAIL
Web research (Lou, Polk and Skouras 2019, 'A tug of war'). Each week buy the 10 or 30 stocks with the biggest summed overnight (close-to-open) gains over the last 20 sessions; hold 5 or 20 days. Reason: overnight returns persist because the same clienteles keep buying at the open; risk: the intraday leg reverses and eats it. Long-only.

By test year (trades, net/trade): 2021: 649 / -3.18%, 2022: 241 / -2.96%, 2023: 234 / +1.84%, 2024: 240 / +1.59%, 2025: 228 / -0.95%
3-slot ~£1k account: -15.8%/yr, -0.33%/week, worst fall -84%, 155 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.65% (325) · normal: -0.31% (619) · hot: -1.54% (548) |
| 20%+ movers (group heat) | cold: +1.17% (484) · normal: -1.36% (748) · hot: -4.81% (360) |
| Movers following through | fading: -1.72% (782) · running: -1.03% (810) |
| VIX | <20: -2.32% (1015) · 20-30: +1.33% (490) · 30+: -5.44% (87) |
| S&P trend | up: -1.48% (1336) · down: -0.80% (256) |
| S&P volatility vs normal | quiet: -2.52% (695) · normal: +0.46% (729) · stormy: -4.56% (168) |

### overnight_momentum_long (small): FAIL
Web research (Lou, Polk and Skouras 2019, 'A tug of war'). Each week buy the 10 or 30 stocks with the biggest summed overnight (close-to-open) gains over the last 20 sessions; hold 5 or 20 days. Reason: overnight returns persist because the same clienteles keep buying at the open; risk: the intraday leg reverses and eats it. Long-only.

By test year (trades, net/trade): 2021: 272 / -2.11%, 2022: 255 / -3.08%, 2023: 261 / -0.70%, 2024: 276 / +2.64%, 2025: 318 / +0.64%
3-slot ~£1k account: -30.9%/yr, -0.71%/week, worst fall -90%, 132 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.62% (254) · normal: +1.36% (499) · hot: +0.10% (514) |
| 20%+ movers (group heat) | cold: -0.46% (420) · normal: -1.30% (642) · hot: +1.31% (320) |
| Movers following through | fading: -1.41% (680) · running: +0.49% (702) |
| VIX | <20: -0.42% (888) · 20-30: -0.85% (401) · 30+: +1.12% (93) |
| S&P trend | up: -0.22% (1086) · down: -1.25% (296) |
| S&P volatility vs normal | quiet: -0.55% (506) · normal: +0.03% (694) · stormy: -1.94% (182) |

### smooth_momentum_long (main): FAIL
Web research (Da, Gurun and Warachka 2014, 'frog in the pan'). Each month, among the 100 best 12-1 month performers, buy the 10 or 30 with the highest share of up days; hold 20 or 40 days. Reason: gains made in many small steps go unnoticed and keep going, unlike jumpy ones; risk: momentum crashes in sharp rebounds. Long-only.

By test year (trades, net/trade): 2021: 106 / -0.04%, 2022: 233 / +0.04%, 2023: 79 / +1.89%, 2024: 85 / +7.97%, 2025: 96 / +1.06%
3-slot ~£1k account: +6.8%/yr, +0.13%/week, worst fall -47%, 126 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.61% (174) · normal: +1.13% (363) · hot: +3.97% (62) |
| 20%+ movers (group heat) | cold: +3.83% (145) · normal: +0.86% (387) · hot: +0.65% (67) |
| Movers following through | fading: +0.93% (288) · running: +2.14% (311) |
| VIX | <20: +0.44% (320) · 20-30: +2.33% (209) · 30+: +4.39% (70) |
| S&P trend | up: +1.41% (423) · down: +1.91% (176) |
| S&P volatility vs normal | quiet: +0.80% (167) · normal: +1.84% (310) · stormy: +1.87% (122) |

### smooth_momentum_long (small): FAIL
Web research (Da, Gurun and Warachka 2014, 'frog in the pan'). Each month, among the 100 best 12-1 month performers, buy the 10 or 30 with the highest share of up days; hold 20 or 40 days. Reason: gains made in many small steps go unnoticed and keep going, unlike jumpy ones; risk: momentum crashes in sharp rebounds. Long-only.

By test year (trades, net/trade): 2021: 231 / +0.95%, 2022: 236 / -1.75%, 2023: 78 / +8.56%, 2024: 84 / +8.20%, 2025: 69 / +2.22%
3-slot ~£1k account: +16.6%/yr, +0.30%/week, worst fall -35%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.35% (278) · normal: +2.19% (382) · hot: +2.69% (38) |
| 20%+ movers (group heat) | cold: +4.06% (180) · normal: +0.43% (440) · hot: +5.10% (78) |
| Movers following through | fading: +1.82% (351) · running: +1.96% (347) |
| VIX | <20: +1.33% (386) · 20-30: +4.44% (231) · 30+: -2.77% (81) |
| S&P trend | up: +1.94% (531) · down: +1.70% (167) |
| S&P volatility vs normal | quiet: +4.02% (245) · normal: +1.06% (352) · stormy: -0.41% (101) |
