# Research loop round, 2026-12-15

Project-wide count: 481 ideas and about 30,152 settings tested (319 ideas / 2547 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| net_net_long | main | FAIL | 127 | +4.24% | +1.51% | 0.00 | +0.47% | too few out-of-sample trades |
| net_net_long | small | FAIL | 149 | -2.59% | - | nan | -0.52% | pass mark (+0.5%/trade net) |
| earnings_yield_long | main | FAIL | 1013 | +2.13% | +1.02% | 0.09 | +0.12% | does not beat random stocks of the same volatility and liquidity |
| earnings_yield_long | small | FAIL | 1073 | +0.92% | -0.30% | 0.03 | +0.04% | could be luck (deflated Sharpe) |

## Detail

### net_net_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Graham's net-net; Oppenheimer 1986, 'Ben Graham's Net Current Asset Values: A Performance Update'). Each month buy up to 10 or 30 stocks whose current assets minus all liabilities exceed their market value, most discounted first; hold 20 or 40 days. Reason: the market prices them below liquidation value. Long-only.

By test year (trades, net/trade): 2022: 26 / -5.95%, 2023: 30 / +6.36%, 2024: 27 / +11.95%, 2025: 44 / +4.08%
3-slot ~£1k account: +27.5%/yr, +0.47%/week, worst fall -38%, 93 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.75% (55) · normal: +8.40% (61) · hot: -7.13% (9*) |
| 20%+ movers (group heat) | cold: +2.40% (14*) · normal: +1.66% (86) · hot: +13.42% (27*) |
| Movers following through | fading: +5.76% (73) · running: +2.18% (54) |
| VIX | <20: +2.40% (75) · 20-30: +7.75% (46) · 30+: +0.35% (6*) |
| S&P trend | up: +6.11% (95) · down: -1.30% (32) |
| S&P volatility vs normal | quiet: +3.79% (35) · normal: +6.16% (69) · stormy: -0.83% (23*) |

### net_net_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Graham's net-net; Oppenheimer 1986, 'Ben Graham's Net Current Asset Values: A Performance Update'). Each month buy up to 10 or 30 stocks whose current assets minus all liabilities exceed their market value, most discounted first; hold 20 or 40 days. Reason: the market prices them below liquidation value. Long-only.

By test year (trades, net/trade): 2022: 51 / -6.83%, 2023: 29 / +1.24%, 2024: 34 / +1.18%, 2025: 35 / -3.24%
3-slot ~£1k account: -23.8%/yr, -0.52%/week, worst fall -69%, 74 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.03% (76) · normal: -2.21% (58) · hot: -0.78% (11*) |
| 20%+ movers (group heat) | cold: -3.64% (25*) · normal: -0.79% (96) · hot: -7.79% (28*) |
| Movers following through | fading: -4.99% (79) · running: +0.12% (70) |
| VIX | <20: -4.45% (80) · 20-30: +0.54% (58) · 30+: -5.53% (11*) |
| S&P trend | up: -4.38% (102) · down: +1.31% (47) |
| S&P volatility vs normal | quiet: +2.75% (40) · normal: -8.01% (73) · stormy: +2.47% (36) |

### earnings_yield_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Basu 1977, low P/E). Each month buy the 10 or 30 profitable stocks with the highest annual net income / market value; hold 20 or 40 days. Reason: cheap earnings are under-priced because investors over-extrapolate weak growth. Long-only.

By test year (trades, net/trade): 2021: 212 / +4.60%, 2022: 207 / -1.14%, 2023: 205 / +2.87%, 2024: 204 / +2.15%, 2025: 185 / +2.14%
3-slot ~£1k account: +6.3%/yr, +0.12%/week, worst fall -44%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.53% (418) · normal: +1.80% (520) · hot: -3.32% (71) |
| 20%+ movers (group heat) | cold: +0.86% (136) · normal: +1.52% (622) · hot: +4.31% (255) |
| Movers following through | fading: +2.85% (591) · running: +1.14% (422) |
| VIX | <20: +1.52% (608) · 20-30: +4.45% (314) · 30+: -1.76% (91) |
| S&P trend | up: +2.32% (811) · down: +1.40% (202) |
| S&P volatility vs normal | quiet: +3.75% (400) · normal: +1.45% (485) · stormy: -0.33% (128) |

### earnings_yield_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Basu 1977, low P/E). Each month buy the 10 or 30 profitable stocks with the highest annual net income / market value; hold 20 or 40 days. Reason: cheap earnings are under-priced because investors over-extrapolate weak growth. Long-only.

By test year (trades, net/trade): 2021: 321 / +1.22%, 2022: 209 / -2.02%, 2023: 213 / +1.80%, 2024: 238 / +1.36%, 2025: 92 / +3.38%
3-slot ~£1k account: +2.3%/yr, +0.04%/week, worst fall -56%, 124 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.29% (506) · normal: +0.46% (497) · hot: -7.01% (58) |
| 20%+ movers (group heat) | cold: +0.65% (118) · normal: +0.90% (681) · hot: +1.09% (274) |
| Movers following through | fading: +1.14% (633) · running: +0.61% (440) |
| VIX | <20: +0.34% (661) · 20-30: +1.92% (321) · 30+: +1.61% (91) |
| S&P trend | up: +1.17% (904) · down: -0.40% (169) |
| S&P volatility vs normal | quiet: +0.78% (419) · normal: +1.29% (549) · stormy: -0.48% (105) |
