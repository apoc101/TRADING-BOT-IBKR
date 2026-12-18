# Research loop round, 2026-12-18

Project-wide count: 527 ideas and about 30,454 settings tested (365 ideas / 2849 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| low_noa_long | main | FAIL | 704 | -0.84% | - | nan | -0.23% | pass mark (+0.5%/trade net) |
| low_noa_long | small | FAIL | 881 | -1.30% | - | nan | -0.31% | pass mark (+0.5%/trade net) |
| margin_trough_long | main | FAIL | 635 | +0.90% | +0.81% | 0.02 | +0.10% | not steady across years |
| margin_trough_long | small | FAIL | 677 | +0.38% | - | nan | -0.04% | pass mark (+0.5%/trade net) |

## Detail

### low_noa_long (main): FAIL
New data (SEC XBRL balance sheet, SIC codes). Web research (Hirshleifer, Hou, Teoh and Zhang 2004, 'Do investors overvalue firms with bloated balance sheets?'). Each month buy the 20 or 40 non-financial stocks with the lowest net operating assets relative to last year's total assets; hold 20 or 40 days. Reason: lean balance sheets mean earnings were backed by cash. Different from the failed accruals (one year's flow) and asset-growth (change in size) tests: this is the level built up over time. Long-only.

By test year (trades, net/trade): 2021: 136 / -3.62%, 2022: 130 / -6.88%, 2023: 131 / +0.94%, 2024: 122 / +4.48%, 2025: 185 / +0.66%
3-slot ~£1k account: -11.2%/yr, -0.23%/week, worst fall -71%, 98 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.37% (343) · normal: -2.39% (304) · hot: +0.09% (56) |
| 20%+ movers (group heat) | cold: -0.34% (63) · normal: -0.90% (467) · hot: -0.87% (174) |
| Movers following through | fading: -2.40% (409) · running: +1.32% (295) |
| VIX | <20: -0.73% (429) · 20-30: +1.89% (222) · 30+: -13.22% (53) |
| S&P trend | up: -0.96% (585) · down: -0.25% (119) |
| S&P volatility vs normal | quiet: -0.12% (252) · normal: -1.21% (364) · stormy: -1.38% (88) |

### low_noa_long (small): FAIL
New data (SEC XBRL balance sheet, SIC codes). Web research (Hirshleifer, Hou, Teoh and Zhang 2004, 'Do investors overvalue firms with bloated balance sheets?'). Each month buy the 20 or 40 non-financial stocks with the lowest net operating assets relative to last year's total assets; hold 20 or 40 days. Reason: lean balance sheets mean earnings were backed by cash. Different from the failed accruals (one year's flow) and asset-growth (change in size) tests: this is the level built up over time. Long-only.

By test year (trades, net/trade): 2021: 142 / -7.40%, 2022: 137 / -5.88%, 2023: 142 / -3.82%, 2024: 330 / +0.76%, 2025: 130 / +7.72%
3-slot ~£1k account: -15.0%/yr, -0.31%/week, worst fall -87%, 80 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.36% (437) · normal: -1.19% (369) · hot: -7.43% (65) |
| 20%+ movers (group heat) | cold: -1.99% (105) · normal: -0.80% (560) · hot: -2.27% (216) |
| Movers following through | fading: -0.84% (500) · running: -1.90% (381) |
| VIX | <20: -2.80% (591) · 20-30: +6.49% (241) · 30+: -21.52% (49) |
| S&P trend | up: -1.87% (764) · down: +2.41% (117) |
| S&P volatility vs normal | quiet: -1.17% (257) · normal: -1.70% (546) · stormy: +1.06% (78) |

### margin_trough_long (main): FAIL
New data (SEC XBRL operating income and revenue). Each month buy the 20 or 40 stocks whose annual operating margin is furthest (5+ points) below their own 3-year norm while revenue has held up; hold 20 or 40 days. Reason: a cost squeeze on a business with steady sales tends to unwind. Different from the failed margin-expansion test (that bought margins already rising). Long-only.

By test year (trades, net/trade): 2021: 125 / -0.86%, 2022: 126 / -0.37%, 2023: 127 / +1.52%, 2024: 134 / +2.29%, 2025: 123 / +1.84%
3-slot ~£1k account: +5.6%/yr, +0.10%/week, worst fall -44%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.20% (284) · normal: +0.57% (310) · hot: -5.22% (37) |
| 20%+ movers (group heat) | cold: -0.76% (86) · normal: +1.33% (393) · hot: +0.74% (156) |
| Movers following through | fading: +0.86% (365) · running: +0.96% (270) |
| VIX | <20: +0.98% (388) · 20-30: +1.75% (195) · 30+: -2.87% (52) |
| S&P trend | up: +1.16% (509) · down: -0.12% (126) |
| S&P volatility vs normal | quiet: +1.88% (249) · normal: +0.59% (307) · stormy: -0.96% (79) |

### margin_trough_long (small): FAIL
New data (SEC XBRL operating income and revenue). Each month buy the 20 or 40 stocks whose annual operating margin is furthest (5+ points) below their own 3-year norm while revenue has held up; hold 20 or 40 days. Reason: a cost squeeze on a business with steady sales tends to unwind. Different from the failed margin-expansion test (that bought margins already rising). Long-only.

By test year (trades, net/trade): 2021: 140 / +1.08%, 2022: 135 / -2.08%, 2023: 141 / -0.79%, 2024: 136 / +0.31%, 2025: 125 / +3.65%
3-slot ~£1k account: -2.1%/yr, -0.04%/week, worst fall -50%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (310) · normal: -0.11% (323) · hot: -3.56% (40) |
| 20%+ movers (group heat) | cold: +1.09% (79) · normal: +0.04% (432) · hot: +0.93% (166) |
| Movers following through | fading: +1.52% (370) · running: -0.99% (307) |
| VIX | <20: +0.70% (414) · 20-30: +0.60% (203) · 30+: -2.56% (60) |
| S&P trend | up: +0.81% (551) · down: -1.48% (126) |
| S&P volatility vs normal | quiet: +1.30% (266) · normal: -0.01% (331) · stormy: -1.06% (80) |
