# Research loop round, 2026-12-22

Project-wide count: 658 ideas and about 31,654 settings tested (401 ideas / 3005 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| newsy_month_industry_long | main | FAIL | 1261 | +1.44% | +1.02% | 0.02 | +0.06% | not steady across years |
| newsy_month_industry_long | small | FAIL | 1267 | +0.97% | +0.11% | 0.00 | -0.02% | not steady across years |
| sbc_heavy_short | main | FAIL | 457 | -2.02% | - | nan | -0.39% | pass mark (+0.5%/trade net) |
| sbc_heavy_short | small | FAIL | 564 | -3.35% | - | nan | -0.18% | pass mark (+0.5%/trade net) |

## Detail

### newsy_month_industry_long (main): FAIL
SIC industries. Web research (Guo 2025, 'Earnings extrapolation and predictable stock market returns', Review of Financial Studies; Guo and Wachter 2026, 'Correlation neglect in asset prices', NBER 35753). Each month buy 10 or 30 stocks from the three industries the earnings calendar favours: going into the first month of a quarter (January, April, July, October), the industries that did WORST against the market in the last four such months; going into any other month, the ones that did best in them. Hold 20 days. Reason: investors read the later results in a season as fresh news although they repeat the first month's, so first-month moves carry on and then reverse when the next season opens. Different from the failed industry-momentum test (that ranked on the last six months of every kind and never reversed). Long-only.

By test year (trades, net/trade): 2021: 276 / -1.03%, 2022: 110 / -1.14%, 2023: 313 / +2.18%, 2024: 280 / +2.73%, 2025: 282 / +2.76%
3-slot ~£1k account: +2.9%/yr, +0.06%/week, worst fall -51%, 142 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.46% (589) · normal: +1.60% (593) · hot: +1.16% (69) |
| 20%+ movers (group heat) | cold: +2.83% (128) · normal: +0.93% (859) · hot: +2.40% (274) |
| Movers following through | fading: +0.95% (756) · running: +2.16% (505) |
| VIX | <20: +0.66% (891) · 20-30: +2.60% (293) · 30+: +6.07% (77) |
| S&P trend | up: +1.34% (1104) · down: +2.12% (157) |
| S&P volatility vs normal | quiet: +0.79% (595) · normal: +2.56% (569) · stormy: -1.15% (97) |

### newsy_month_industry_long (small): FAIL
SIC industries. Web research (Guo 2025, 'Earnings extrapolation and predictable stock market returns', Review of Financial Studies; Guo and Wachter 2026, 'Correlation neglect in asset prices', NBER 35753). Each month buy 10 or 30 stocks from the three industries the earnings calendar favours: going into the first month of a quarter (January, April, July, October), the industries that did WORST against the market in the last four such months; going into any other month, the ones that did best in them. Hold 20 days. Reason: investors read the later results in a season as fresh news although they repeat the first month's, so first-month moves carry on and then reverse when the next season opens. Different from the failed industry-momentum test (that ranked on the last six months of every kind and never reversed). Long-only.

By test year (trades, net/trade): 2021: 256 / -2.43%, 2022: 264 / -0.67%, 2023: 300 / +2.06%, 2024: 254 / +2.71%, 2025: 193 / +3.77%
3-slot ~£1k account: -1.1%/yr, -0.02%/week, worst fall -62%, 147 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.19% (562) · normal: +1.76% (613) · hot: -2.84% (51) |
| 20%+ movers (group heat) | cold: +1.33% (173) · normal: +0.78% (854) · hot: +1.41% (240) |
| Movers following through | fading: +0.20% (701) · running: +1.93% (566) |
| VIX | <20: +0.02% (852) · 20-30: +2.37% (317) · 30+: +4.76% (98) |
| S&P trend | up: +0.64% (1048) · down: +2.58% (219) |
| S&P volatility vs normal | quiet: +0.93% (538) · normal: +1.38% (601) · stormy: -0.78% (128) |

### sbc_heavy_short (main): FAIL
Company accounts (SEC XBRL stock-based compensation, not used by any earlier test). Web research (Mohanram, White and Zhao 2020, 'Stock-based compensation, financial analysts, and equity overvaluation', Review of Accounting Studies). Each month short the 10 or 30 non-financial stocks whose share pay is highest relative to revenue against their own industry; hold 20 or 40 days. Reason: analysts leave share pay out of the profit they value, so heavy payers are priced too high. Risk: these are growth names that ran hard in 2023-25. Needs a margin account.

By test year (trades, net/trade): 2021: 103 / +0.25%, 2022: 95 / +2.01%, 2023: 86 / -2.63%, 2024: 80 / -5.96%, 2025: 93 / -4.68%
3-slot ~£1k account: -18.5%/yr, -0.39%/week, worst fall -82%, 131 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.69% (237) · normal: -0.88% (190) · hot: -4.50% (29*) |
| 20%+ movers (group heat) | cold: +0.58% (54) · normal: -2.99% (283) · hot: -0.89% (120) |
| Movers following through | fading: -0.68% (290) · running: -4.35% (167) |
| VIX | <20: +0.89% (272) · 20-30: -7.29% (152) · 30+: -1.66% (33) |
| S&P trend | up: -0.44% (364) · down: -8.20% (93) |
| S&P volatility vs normal | quiet: -1.75% (162) · normal: -0.97% (233) · stormy: -6.66% (62) |

### sbc_heavy_short (small): FAIL
Company accounts (SEC XBRL stock-based compensation, not used by any earlier test). Web research (Mohanram, White and Zhao 2020, 'Stock-based compensation, financial analysts, and equity overvaluation', Review of Accounting Studies). Each month short the 10 or 30 non-financial stocks whose share pay is highest relative to revenue against their own industry; hold 20 or 40 days. Reason: analysts leave share pay out of the profit they value, so heavy payers are priced too high. Risk: these are growth names that ran hard in 2023-25. Needs a margin account.

By test year (trades, net/trade): 2021: 71 / +6.05%, 2022: 68 / -1.87%, 2023: 73 / -0.25%, 2024: 70 / +0.85%, 2025: 282 / -7.92%
3-slot ~£1k account: -9.2%/yr, -0.18%/week, worst fall -73%, 99 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.44% (264) · normal: -1.19% (262) · hot: +0.17% (32) |
| 20%+ movers (group heat) | cold: -3.01% (38) · normal: -4.21% (345) · hot: -1.78% (181) |
| Movers following through | fading: -3.98% (390) · running: -1.94% (174) |
| VIX | <20: -2.40% (348) · 20-30: -6.42% (191) · 30+: +6.83% (25*) |
| S&P trend | up: -1.87% (453) · down: -9.37% (111) |
| S&P volatility vs normal | quiet: -3.62% (214) · normal: -0.87% (263) · stormy: -10.17% (87) |
