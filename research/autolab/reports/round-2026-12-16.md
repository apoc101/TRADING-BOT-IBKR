# Research loop round, 2026-12-16

Project-wide count: 501 ideas and about 30,232 settings tested (339 ideas / 2627 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| debt_paydown_long | main | FAIL | 990 | +1.53% | +0.77% | 0.09 | +0.28% | does not beat random stocks |
| debt_paydown_long | small | FAIL | 661 | +0.21% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| industry_relative_dip_long | main | FAIL | 3899 | -0.01% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| industry_relative_dip_long | small | FAIL | 1044 | -0.91% | - | nan | -0.58% | pass mark (+0.5%/trade net) |

## Detail

### debt_paydown_long (main): FAIL
New data (SEC XBRL fundamentals). Each month buy the 10 or 30 stocks that cut long-term debt most (25%+ in a year, debt 10%+ of assets before) while operating cash flow stays positive; hold 20 or 40 days. Reason: deleveraging from operations lowers default risk and frees cash for owners, which the market prices slowly. Long-only.

By test year (trades, net/trade): 2021: 205 / +1.89%, 2022: 207 / -1.32%, 2023: 201 / +0.59%, 2024: 197 / +3.01%, 2025: 180 / +3.84%
3-slot ~£1k account: +15.7%/yr, +0.28%/week, worst fall -36%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.28% (434) · normal: +0.00% (472) · hot: +5.36% (76) |
| 20%+ movers (group heat) | cold: +2.90% (121) · normal: +1.07% (638) · hot: +2.08% (231) |
| Movers following through | fading: +1.71% (549) · running: +1.31% (441) |
| VIX | <20: +0.90% (626) · 20-30: +3.62% (285) · 30+: -0.96% (79) |
| S&P trend | up: +1.37% (810) · down: +2.26% (180) |
| S&P volatility vs normal | quiet: +3.02% (390) · normal: +0.65% (480) · stormy: +0.21% (120) |

### debt_paydown_long (small): FAIL
New data (SEC XBRL fundamentals). Each month buy the 10 or 30 stocks that cut long-term debt most (25%+ in a year, debt 10%+ of assets before) while operating cash flow stays positive; hold 20 or 40 days. Reason: deleveraging from operations lowers default risk and frees cash for owners, which the market prices slowly. Long-only.

By test year (trades, net/trade): 2021: 208 / +3.08%, 2022: 197 / -3.38%, 2023: 84 / +1.53%, 2024: 79 / +1.36%, 2025: 93 / -0.77%
3-slot ~£1k account: +1.8%/yr, +0.03%/week, worst fall -39%, 113 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.03% (325) · normal: -0.81% (286) · hot: -0.01% (35) |
| 20%+ movers (group heat) | cold: +0.31% (89) · normal: -0.59% (400) · hot: +2.01% (172) |
| Movers following through | fading: +1.61% (385) · running: -1.74% (276) |
| VIX | <20: -0.30% (362) · 20-30: +1.25% (225) · 30+: -0.48% (74) |
| S&P trend | up: +1.32% (504) · down: -3.34% (157) |
| S&P volatility vs normal | quiet: +3.28% (214) · normal: -0.29% (347) · stormy: -4.62% (100) |

### industry_relative_dip_long (main): FAIL
New data (SEC SIC codes + accounts). Web research (Da, Liu and Schaumburg 2014, 'A Closer Look at the Short-Term Return Reversal'). Buy the next open when a profitable stock falls 10% or 15%+ over 10 sessions while its industry is flat or up; hold 5 or 10 days. Reason: a drop that is not the industry's is more likely an overreaction to stock-specific noise. Different from the failed plain dip and reversal tests (needs the industry to hold up and the firm to be profitable). Long-only.

By test year (trades, net/trade): 2021: 709 / -0.62%, 2022: 739 / +0.39%, 2023: 549 / +0.91%, 2024: 845 / -0.39%, 2025: 1057 / -0.06%
3-slot ~£1k account: +1.7%/yr, +0.03%/week, worst fall -43%, 335 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.76% (751) · normal: -0.15% (1790) · hot: -0.08% (1328) |
| 20%+ movers (group heat) | cold: +1.22% (452) · normal: -0.13% (1919) · hot: -0.22% (1528) |
| Movers following through | fading: -0.99% (1870) · running: +0.89% (2029) |
| VIX | <20: -0.81% (2551) · 20-30: +0.91% (1179) · 30+: +5.69% (169) |
| S&P trend | up: -0.43% (3152) · down: +1.75% (747) |
| S&P volatility vs normal | quiet: +0.22% (1376) · normal: -0.36% (1975) · stormy: +0.66% (548) |

### industry_relative_dip_long (small): FAIL
New data (SEC SIC codes + accounts). Web research (Da, Liu and Schaumburg 2014, 'A Closer Look at the Short-Term Return Reversal'). Buy the next open when a profitable stock falls 10% or 15%+ over 10 sessions while its industry is flat or up; hold 5 or 10 days. Reason: a drop that is not the industry's is more likely an overreaction to stock-specific noise. Different from the failed plain dip and reversal tests (needs the industry to hold up and the firm to be profitable). Long-only.

By test year (trades, net/trade): 2021: 174 / -1.76%, 2022: 278 / -1.26%, 2023: 196 / +0.19%, 2024: 184 / -1.11%, 2025: 212 / -0.59%
3-slot ~£1k account: -26.1%/yr, -0.58%/week, worst fall -81%, 282 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.67% (156) · normal: -0.47% (413) · hot: -0.66% (455) |
| 20%+ movers (group heat) | cold: +0.13% (139) · normal: -0.13% (547) · hot: -2.49% (358) |
| Movers following through | fading: -1.25% (501) · running: -0.59% (543) |
| VIX | <20: -1.83% (635) · 20-30: +0.17% (364) · 30+: +3.37% (45) |
| S&P trend | up: -1.59% (770) · down: +1.01% (274) |
| S&P volatility vs normal | quiet: -1.13% (346) · normal: -0.65% (521) · stormy: -1.24% (177) |
