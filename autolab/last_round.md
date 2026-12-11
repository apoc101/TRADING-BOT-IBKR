# Research loop round, 2026-12-11

Project-wide count: 419 ideas and about 29,901 settings tested (262 ideas / 2335 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| low_turnover_momentum_long | main | FAIL | 758 | +0.16% | - | nan | +0.40% | pass mark (+0.5%/trade net) |
| low_turnover_momentum_long | small | FAIL | 1250 | +0.16% | - | nan | -0.02% | pass mark (+0.5%/trade net) |
| intraday_reversal_long | main | FAIL | 4144 | -0.57% | - | nan | -0.44% | pass mark (+0.5%/trade net) |
| intraday_reversal_long | small | FAIL | 2030 | -2.20% | - | nan | -0.85% | pass mark (+0.5%/trade net) |

## Detail

### low_turnover_momentum_long (main): FAIL
Web research (Lee and Swaminathan 2000, volume and momentum). Each month, among the 100 best 12-1 month performers, buy the 10 or 30 whose recent trading volume is lowest against their own norm; hold 20 or 40 days. Reason: winners nobody is chasing yet have further to run; risk: momentum crashes. Long-only.

By test year (trades, net/trade): 2021: 237 / -6.29%, 2022: 94 / +1.45%, 2023: 252 / +1.64%, 2024: 99 / +4.92%, 2025: 76 / +7.59%
3-slot ~£1k account: +22.8%/yr, +0.40%/week, worst fall -42%, 99 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.89% (503) · normal: +2.55% (242) · hot: -3.83% (13*) |
| 20%+ movers (group heat) | cold: +6.94% (153) · normal: -0.74% (527) · hot: -7.05% (78) |
| Movers following through | fading: -1.01% (341) · running: +1.12% (417) |
| VIX | <20: -0.29% (518) · 20-30: +7.85% (172) · 30+: -15.82% (68) |
| S&P trend | up: -1.02% (666) · down: +8.69% (92) |
| S&P volatility vs normal | quiet: -1.88% (380) · normal: +1.36% (325) · stormy: +7.49% (53) |

### low_turnover_momentum_long (small): FAIL
Web research (Lee and Swaminathan 2000, volume and momentum). Each month, among the 100 best 12-1 month performers, buy the 10 or 30 whose recent trading volume is lowest against their own norm; hold 20 or 40 days. Reason: winners nobody is chasing yet have further to run; risk: momentum crashes. Long-only.

By test year (trades, net/trade): 2021: 251 / -1.21%, 2022: 254 / +0.00%, 2023: 262 / +1.78%, 2024: 249 / +0.44%, 2025: 234 / -0.31%
3-slot ~£1k account: -1.2%/yr, -0.02%/week, worst fall -55%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.38% (795) · normal: +0.97% (426) · hot: +3.11% (29*) |
| 20%+ movers (group heat) | cold: +3.84% (276) · normal: -0.12% (810) · hot: -4.64% (164) |
| Movers following through | fading: -0.87% (590) · running: +1.08% (660) |
| VIX | <20: -0.80% (798) · 20-30: +3.38% (344) · 30+: -2.98% (108) |
| S&P trend | up: -0.65% (1017) · down: +3.70% (233) |
| S&P volatility vs normal | quiet: +1.25% (493) · normal: -1.23% (605) · stormy: +2.16% (152) |

### intraday_reversal_long (main): FAIL
Web research (Lou, Polk and Skouras 2019, the intraday leg). Each week buy the 10 or 30 stocks with the worst summed open-to-close returns over 20 sessions while their overnight returns were positive; hold 5 or 20 days. Reason: intraday selling by arbitrageurs reverses; risk: the overnight leg of this paper already failed here. Long-only.

By test year (trades, net/trade): 2021: 818 / -2.62%, 2022: 887 / -1.60%, 2023: 838 / +0.88%, 2024: 822 / +0.98%, 2025: 779 / -0.42%
3-slot ~£1k account: -20.4%/yr, -0.44%/week, worst fall -85%, 149 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.10% (1333) · normal: -0.60% (2096) · hot: -0.92% (552) |
| 20%+ movers (group heat) | cold: -0.06% (1385) · normal: -0.99% (1933) · hot: -0.43% (826) |
| Movers following through | fading: -0.89% (2076) · running: -0.24% (2068) |
| VIX | <20: -1.14% (2594) · 20-30: -0.45% (1238) · 30+: +3.78% (312) |
| S&P trend | up: -0.89% (3191) · down: +0.53% (953) |
| S&P volatility vs normal | quiet: -0.93% (1513) · normal: -0.13% (2061) · stormy: -1.17% (570) |

### intraday_reversal_long (small): FAIL
Web research (Lou, Polk and Skouras 2019, the intraday leg). Each week buy the 10 or 30 stocks with the worst summed open-to-close returns over 20 sessions while their overnight returns were positive; hold 5 or 20 days. Reason: intraday selling by arbitrageurs reverses; risk: the overnight leg of this paper already failed here. Long-only.

By test year (trades, net/trade): 2021: 287 / -6.70%, 2022: 322 / -1.63%, 2023: 300 / -1.80%, 2024: 394 / -1.18%, 2025: 727 / -1.38%
3-slot ~£1k account: -35.9%/yr, -0.85%/week, worst fall -90%, 68 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.28% (680) · normal: -1.32% (878) · hot: -1.76% (293) |
| 20%+ movers (group heat) | cold: -1.08% (544) · normal: -2.68% (912) · hot: -2.48% (574) |
| Movers following through | fading: -2.89% (1031) · running: -1.48% (999) |
| VIX | <20: -2.79% (1364) · 20-30: -2.23% (528) · 30+: +3.82% (138) |
| S&P trend | up: -2.86% (1623) · down: +0.46% (407) |
| S&P volatility vs normal | quiet: -1.96% (708) · normal: -2.49% (1059) · stormy: -1.65% (263) |
