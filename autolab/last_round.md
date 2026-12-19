# Research loop round, 2026-12-19

Project-wide count: 547 ideas and about 30,524 settings tested (385 ideas / 2919 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| organisation_capital_long | main | FAIL | 938 | +1.08% | +0.86% | 0.00 | +0.39% | does not beat random stocks |
| organisation_capital_long | small | FAIL | 1202 | -0.27% | - | nan | -0.26% | pass mark (+0.5%/trade net) |
| goodwill_bloat_short | main | FAIL | 949 | -0.82% | - | nan | -0.11% | pass mark (+0.5%/trade net) |
| goodwill_bloat_short | small | FAIL | 444 | -0.74% | - | nan | -0.25% | pass mark (+0.5%/trade net) |

## Detail

### organisation_capital_long (main): FAIL
New data (SEC XBRL selling, general and administrative expense, added 18 Dec). Web research (Eisfeldt and Papanikolaou 2013, 'Organization capital and the cross-section of expected returns'). Each month buy the 10 or 30 non-financial stocks with the most built-up SG&A spending relative to assets, measured against their own industry; hold 20 or 40 days. Reason: spending on people, systems and brand is an asset the balance sheet leaves out. Long-only.

By test year (trades, net/trade): 2021: 201 / +2.12%, 2022: 193 / -4.19%, 2023: 197 / +1.94%, 2024: 178 / +2.83%, 2025: 169 / +3.05%
3-slot ~£1k account: +22.2%/yr, +0.39%/week, worst fall -49%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.70% (456) · normal: -0.13% (413) · hot: +5.67% (64) |
| 20%+ movers (group heat) | cold: -2.21% (98) · normal: +0.89% (632) · hot: +3.24% (208) |
| Movers following through | fading: +1.94% (503) · running: +0.09% (435) |
| VIX | <20: +0.31% (588) · 20-30: +3.03% (270) · 30+: +0.24% (80) |
| S&P trend | up: +0.96% (779) · down: +1.69% (159) |
| S&P volatility vs normal | quiet: +3.95% (348) · normal: -0.66% (484) · stormy: -0.35% (106) |

### organisation_capital_long (small): FAIL
New data (SEC XBRL selling, general and administrative expense, added 18 Dec). Web research (Eisfeldt and Papanikolaou 2013, 'Organization capital and the cross-section of expected returns'). Each month buy the 10 or 30 non-financial stocks with the most built-up SG&A spending relative to assets, measured against their own industry; hold 20 or 40 days. Reason: spending on people, systems and brand is an asset the balance sheet leaves out. Long-only.

By test year (trades, net/trade): 2021: 315 / -0.42%, 2022: 200 / -2.39%, 2023: 261 / +0.86%, 2024: 241 / -0.80%, 2025: 185 / +1.36%
3-slot ~£1k account: -12.7%/yr, -0.26%/week, worst fall -71%, 120 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.20% (628) · normal: -0.49% (495) · hot: +1.23% (73) |
| 20%+ movers (group heat) | cold: +0.53% (117) · normal: -0.01% (795) · hot: -1.29% (290) |
| Movers following through | fading: -0.78% (712) · running: +0.48% (490) |
| VIX | <20: -0.90% (757) · 20-30: +1.21% (371) · 30+: -1.25% (74) |
| S&P trend | up: -0.41% (1025) · down: +0.54% (177) |
| S&P volatility vs normal | quiet: -0.01% (474) · normal: -0.44% (623) · stormy: -0.42% (105) |

### goodwill_bloat_short (main): FAIL
New data (SEC XBRL goodwill, added 18 Dec). Web research (Li and Sloan 2017, 'Has goodwill accounting gone bad?'). Each month short the 10 or 30 non-financial stocks with the most goodwill relative to assets (20%+) and operating income under 3% of assets; hold 20 or 40 days. Reason: goodwill that no longer earns its keep is written down late and the shares lag until it is. Different from the failed impairment test (that waited for the write-down filing). Needs a margin account.

By test year (trades, net/trade): 2021: 105 / +0.76%, 2022: 285 / +2.34%, 2023: 203 / -1.76%, 2024: 186 / -4.43%, 2025: 170 / -2.02%
3-slot ~£1k account: -5.6%/yr, -0.11%/week, worst fall -60%, 114 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.55% (435) · normal: -0.18% (433) · hot: -0.56% (75) |
| 20%+ movers (group heat) | cold: -0.68% (148) · normal: -1.44% (604) · hot: +0.96% (197) |
| Movers following through | fading: +0.01% (502) · running: -1.75% (447) |
| VIX | <20: +0.56% (584) · 20-30: -2.94% (290) · 30+: -3.37% (75) |
| S&P trend | up: -0.11% (713) · down: -2.96% (236) |
| S&P volatility vs normal | quiet: -0.59% (326) · normal: -1.00% (466) · stormy: -0.79% (157) |

### goodwill_bloat_short (small): FAIL
New data (SEC XBRL goodwill, added 18 Dec). Web research (Li and Sloan 2017, 'Has goodwill accounting gone bad?'). Each month short the 10 or 30 non-financial stocks with the most goodwill relative to assets (20%+) and operating income under 3% of assets; hold 20 or 40 days. Reason: goodwill that no longer earns its keep is written down late and the shares lag until it is. Different from the failed impairment test (that waited for the write-down filing). Needs a margin account.

By test year (trades, net/trade): 2021: 105 / +0.39%, 2022: 98 / +4.25%, 2023: 87 / -4.49%, 2024: 63 / -3.17%, 2025: 91 / -2.13%
3-slot ~£1k account: -12.2%/yr, -0.25%/week, worst fall -74%, 133 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.04% (244) · normal: -0.71% (169) · hot: -1.08% (20*) |
| 20%+ movers (group heat) | cold: +0.12% (55) · normal: -0.73% (278) · hot: -1.19% (111) |
| Movers following through | fading: +0.77% (270) · running: -3.08% (174) |
| VIX | <20: +0.51% (263) · 20-30: -1.95% (146) · 30+: -5.01% (35) |
| S&P trend | up: -0.74% (349) · down: -0.74% (95) |
| S&P volatility vs normal | quiet: -0.89% (170) · normal: -1.54% (211) · stormy: +2.37% (63) |
