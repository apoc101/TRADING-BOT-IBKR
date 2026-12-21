# Research loop round, 2026-12-21

Project-wide count: 643 ideas and about 31,528 settings tested (391 ideas / 2969 settings by this loop, 184 / 1865 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| trend_factor_long | main | FAIL | 567 | -0.74% | - | nan | -0.49% | pass mark (+0.5%/trade net) |
| trend_factor_long | small | FAIL | 573 | -2.29% | - | nan | -0.69% | pass mark (+0.5%/trade net) |

## Detail

### trend_factor_long (main): FAIL
GitHub sweep G2026-12-21-1 (OpenSourceAP/CrossSection signal TrendFactor; Han, Zhou and Zhu 2016, 'A trend factor'). Each month end, regress the cross-section of monthly returns on moving averages of the close (3 to 200 sessions, over today's close), average the last 12 monthly slopes and buy the 10 or 30 stocks with the highest forecast; hold 20 or 40 days. Reason: it blends short-term reversal, momentum and long-term trend into one signal that published tests found far stronger than each alone (1.6%/month long-short); risk: the slopes chase whatever worked last year. Long-only.

By test year (trades, net/trade): 2021: 118 / -1.90%, 2022: 117 / -0.57%, 2023: 116 / +1.44%, 2024: 115 / +1.41%, 2025: 101 / -4.53%
3-slot ~£1k account: -22.7%/yr, -0.49%/week, worst fall -84%, 139 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.21% (140) · normal: +1.32% (230) · hot: -1.39% (197) |
| 20%+ movers (group heat) | cold: +5.77% (80) · normal: -1.24% (362) · hot: -3.44% (125) |
| Movers following through | fading: -1.43% (274) · running: -0.09% (293) |
| VIX | <20: -3.68% (365) · 20-30: +5.76% (162) · 30+: -0.26% (40) |
| S&P trend | up: -2.92% (453) · down: +7.93% (114) |
| S&P volatility vs normal | quiet: -2.17% (201) · normal: -1.04% (299) · stormy: +4.90% (67) |

### trend_factor_long (small): FAIL
GitHub sweep G2026-12-21-1 (OpenSourceAP/CrossSection signal TrendFactor; Han, Zhou and Zhu 2016, 'A trend factor'). Each month end, regress the cross-section of monthly returns on moving averages of the close (3 to 200 sessions, over today's close), average the last 12 monthly slopes and buy the 10 or 30 stocks with the highest forecast; hold 20 or 40 days. Reason: it blends short-term reversal, momentum and long-term trend into one signal that published tests found far stronger than each alone (1.6%/month long-short); risk: the slopes chase whatever worked last year. Long-only.

By test year (trades, net/trade): 2021: 119 / +1.51%, 2022: 115 / -8.01%, 2023: 116 / -1.72%, 2024: 114 / -1.13%, 2025: 109 / -2.22%
3-slot ~£1k account: -30.1%/yr, -0.69%/week, worst fall -90%, 114 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.90% (197) · normal: -1.87% (211) · hot: -2.11% (165) |
| 20%+ movers (group heat) | cold: +1.92% (80) · normal: -3.66% (365) · hot: -1.02% (128) |
| Movers following through | fading: -1.70% (284) · running: -2.87% (289) |
| VIX | <20: -3.01% (369) · 20-30: -1.10% (166) · 30+: -0.49% (38) |
| S&P trend | up: -3.17% (458) · down: +1.22% (115) |
| S&P volatility vs normal | quiet: -2.88% (203) · normal: -2.14% (302) · stormy: -1.20% (68) |
