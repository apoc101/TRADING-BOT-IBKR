# Research loop round, 2026-12-18

Project-wide count: 535 ideas and about 30,482 settings tested (373 ideas / 2877 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| revenue_inflection_long | main | FAIL | 650 | +3.72% | +2.78% | 0.29 | +0.39% | does not beat random stocks |
| revenue_inflection_long | small | FAIL | 343 | +2.86% | +0.60% | 0.01 | +0.16% | could be luck (deflated Sharpe) |
| receivables_bloat_short | main | FAIL | 896 | -2.90% | - | nan | -0.77% | pass mark (+0.5%/trade net) |
| receivables_bloat_short | small | FAIL | 367 | -1.96% | - | nan | -0.50% | pass mark (+0.5%/trade net) |

## Detail

### revenue_inflection_long (main): FAIL
New data (SEC XBRL quarterly revenue). Buy the next open after a quarterly report where revenue is 2%+ above the same quarter a year earlier after 3 or 4 straight quarters below it; hold 20 or 60 days. Reason: a business that has stopped shrinking gets re-rated, and forecasts built on the old trend are too low. Different from the failed first-profit (earnings turning positive) and revenue surprise (size of one beat) tests: this is the turn in the sales trend. Long-only.

By test year (trades, net/trade): 2021: 289 / +1.47%, 2022: 46 / +5.16%, 2023: 55 / +6.40%, 2024: 144 / +3.63%, 2025: 116 / +7.59%
3-slot ~£1k account: +22.5%/yr, +0.39%/week, worst fall -15%, 58 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.04% (205) · normal: +5.10% (340) · hot: +2.52% (105) |
| 20%+ movers (group heat) | cold: +5.97% (23*) · normal: +3.91% (305) · hot: +3.38% (322) |
| Movers following through | fading: +3.35% (385) · running: +4.26% (265) |
| VIX | <20: +1.71% (455) · 20-30: +8.24% (167) · 30+: +9.37% (28*) |
| S&P trend | up: +3.13% (568) · down: +7.77% (82) |
| S&P volatility vs normal | quiet: +1.51% (267) · normal: +4.54% (302) · stormy: +7.96% (81) |

### revenue_inflection_long (small): FAIL
New data (SEC XBRL quarterly revenue). Buy the next open after a quarterly report where revenue is 2%+ above the same quarter a year earlier after 3 or 4 straight quarters below it; hold 20 or 60 days. Reason: a business that has stopped shrinking gets re-rated, and forecasts built on the old trend are too low. Different from the failed first-profit (earnings turning positive) and revenue surprise (size of one beat) tests: this is the turn in the sales trend. Long-only.

By test year (trades, net/trade): 2021: 175 / +1.31%, 2022: 25 / +3.33%, 2023: 30 / +2.19%, 2024: 51 / +0.73%, 2025: 62 / +9.12%
3-slot ~£1k account: +8.8%/yr, +0.16%/week, worst fall -35%, 54 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.20% (107) · normal: +5.87% (182) · hot: +0.87% (51) |
| 20%+ movers (group heat) | cold: +1.13% (6*) · normal: +0.73% (149) · hot: +4.60% (188) |
| Movers following through | fading: +3.07% (219) · running: +2.48% (124) |
| VIX | <20: +2.05% (244) · 20-30: +4.75% (87) · 30+: +5.60% (12*) |
| S&P trend | up: +2.36% (300) · down: +6.33% (43) |
| S&P volatility vs normal | quiet: +0.96% (134) · normal: +4.12% (174) · stormy: +3.88% (35) |

### receivables_bloat_short (main): FAIL
New data (SEC XBRL receivables, not used before). Web research (Abarbanell and Bushee 1997, 1998). Each month short the 10 or 30 non-financial stocks whose receivables grew 20+ points faster than sales over the year (receivables 10%+ of assets); hold 20 or 40 days. Reason: receivables running ahead of sales point to sales booked early or customers paying late. Same shape as the failed inventory test but a different account and cause. Needs a margin account.

By test year (trades, net/trade): 2021: 71 / +0.95%, 2022: 285 / +0.04%, 2023: 243 / -2.67%, 2024: 233 / -6.30%, 2025: 64 / -8.83%
3-slot ~£1k account: -33.1%/yr, -0.77%/week, worst fall -88%, 112 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.78% (388) · normal: -3.76% (431) · hot: -4.19% (76) |
| 20%+ movers (group heat) | cold: -2.30% (154) · normal: -2.39% (577) · hot: -5.27% (165) |
| Movers following through | fading: -2.80% (451) · running: -3.01% (445) |
| VIX | <20: -0.96% (536) · 20-30: -7.08% (283) · 30+: -1.09% (77) |
| S&P trend | up: -2.06% (663) · down: -5.29% (233) |
| S&P volatility vs normal | quiet: -2.03% (228) · normal: -3.08% (533) · stormy: -3.67% (135) |

### receivables_bloat_short (small): FAIL
New data (SEC XBRL receivables, not used before). Web research (Abarbanell and Bushee 1997, 1998). Each month short the 10 or 30 non-financial stocks whose receivables grew 20+ points faster than sales over the year (receivables 10%+ of assets); hold 20 or 40 days. Reason: receivables running ahead of sales point to sales booked early or customers paying late. Same shape as the failed inventory test but a different account and cause. Needs a margin account.

By test year (trades, net/trade): 2021: 73 / +0.65%, 2022: 77 / +2.50%, 2023: 73 / +4.75%, 2024: 76 / -8.92%, 2025: 68 / -9.21%
3-slot ~£1k account: -23.1%/yr, -0.50%/week, worst fall -79%, 84 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.88% (175) · normal: -2.11% (170) · hot: +3.18% (17*) |
| 20%+ movers (group heat) | cold: -2.10% (36) · normal: -0.84% (242) · hot: -4.93% (89) |
| Movers following through | fading: -2.56% (208) · running: -1.17% (159) |
| VIX | <20: -2.10% (249) · 20-30: -4.08% (96) · 30+: +8.93% (22*) |
| S&P trend | up: -2.61% (306) · down: +1.33% (61) |
| S&P volatility vs normal | quiet: +0.64% (142) · normal: -5.00% (184) · stormy: +2.72% (41) |
