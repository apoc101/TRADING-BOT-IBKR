# Research loop round, 2026-12-18

Project-wide count: 531 ideas and about 30,466 settings tested (369 ideas / 2861 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| earnings_acceleration_long | main | FAIL | 2604 | +1.78% | +1.67% | 0.01 | -0.22% | does not beat random stocks |
| earnings_acceleration_long | small | FAIL | 1718 | +1.22% | +0.31% | 0.00 | -0.14% | could be luck (deflated Sharpe) |
| holder_selldown_short | main | FAIL | 367 | +0.18% | - | nan | +0.19% | pass mark (+0.5%/trade net) |
| holder_selldown_short | small | FAIL | 175 | -0.28% | - | nan | +0.09% | pass mark (+0.5%/trade net) |

## Detail

### earnings_acceleration_long (main): FAIL
New data (SEC XBRL quarterly EPS). Web research (He and Narayanamoorthy 2020, 'Earnings acceleration and stock returns'). Buy the next open after a quarterly report where EPS is up on the year and the year-on-year gain has grown since the previous quarter by 0.5% or 1% of the share price; hold 20 or 40 days. Reason: investors price growth but are slow to price a pick-up in growth. Different from the failed SUE drift (size of one surprise) and EPS streak (count of rises) tests: this is the change in the growth rate. Long-only.

By test year (trades, net/trade): 2021: 778 / -0.24%, 2022: 437 / +1.08%, 2023: 403 / +0.99%, 2024: 455 / +2.71%, 2025: 531 / +5.13%
3-slot ~£1k account: -10.8%/yr, -0.22%/week, worst fall -61%, 131 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.40% (731) · normal: +1.84% (1401) · hot: +2.03% (456) |
| 20%+ movers (group heat) | cold: +2.35% (122) · normal: +2.01% (1087) · hot: +1.56% (1395) |
| Movers following through | fading: +1.66% (1709) · running: +2.02% (895) |
| VIX | <20: +1.37% (1710) · 20-30: +2.23% (815) · 30+: +6.12% (79) |
| S&P trend | up: +1.69% (2131) · down: +2.19% (473) |
| S&P volatility vs normal | quiet: +0.34% (1039) · normal: +2.23% (1318) · stormy: +5.52% (247) |

### earnings_acceleration_long (small): FAIL
New data (SEC XBRL quarterly EPS). Web research (He and Narayanamoorthy 2020, 'Earnings acceleration and stock returns'). Buy the next open after a quarterly report where EPS is up on the year and the year-on-year gain has grown since the previous quarter by 0.5% or 1% of the share price; hold 20 or 40 days. Reason: investors price growth but are slow to price a pick-up in growth. Different from the failed SUE drift (size of one surprise) and EPS streak (count of rises) tests: this is the change in the growth rate. Long-only.

By test year (trades, net/trade): 2021: 577 / +0.07%, 2022: 367 / -0.80%, 2023: 248 / +1.53%, 2024: 261 / +1.94%, 2025: 265 / +5.49%
3-slot ~£1k account: -7.1%/yr, -0.14%/week, worst fall -46%, 133 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.30% (504) · normal: +0.64% (884) · hot: +2.70% (318) |
| 20%+ movers (group heat) | cold: +2.16% (73) · normal: +2.36% (630) · hot: +0.43% (1015) |
| Movers following through | fading: +1.62% (1087) · running: +0.51% (631) |
| VIX | <20: +1.15% (1092) · 20-30: +0.97% (578) · 30+: +5.68% (48) |
| S&P trend | up: +1.63% (1337) · down: -0.25% (381) |
| S&P volatility vs normal | quiet: +0.45% (694) · normal: +1.56% (882) · stormy: +2.82% (142) |

### holder_selldown_short (main): FAIL
Crawler project's SEC form history, a form not used before (424B7). Short the next open after a resale prospectus for shares sold by existing holders at a seasoned company; hold 20 or 40 days. Reason: buyout sponsors and founders pick their moment to sell, and pure secondary sales are followed by weak returns (Clarke, Dunbar and Kahle 2004). Different from the failed registration and follow-on tests (those were new shares sold by the company). Needs a margin account.

By test year (trades, net/trade): 2021: 103 / +1.29%, 2022: 48 / +5.04%, 2023: 58 / +0.72%, 2024: 71 / -2.19%, 2025: 87 / -2.24%
3-slot ~£1k account: +10.4%/yr, +0.19%/week, worst fall -26%, 143 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.70% (111) · normal: -0.29% (214) · hot: +1.22% (42) |
| 20%+ movers (group heat) | cold: +3.39% (38) · normal: +0.30% (190) · hot: -0.86% (139) |
| Movers following through | fading: +0.02% (204) · running: +0.38% (163) |
| VIX | <20: -0.82% (260) · 20-30: +3.59% (98) · 30+: -7.89% (9*) |
| S&P trend | up: -0.39% (320) · down: +4.04% (47) |
| S&P volatility vs normal | quiet: +0.25% (153) · normal: -0.03% (180) · stormy: +0.96% (34) |

### holder_selldown_short (small): FAIL
Crawler project's SEC form history, a form not used before (424B7). Short the next open after a resale prospectus for shares sold by existing holders at a seasoned company; hold 20 or 40 days. Reason: buyout sponsors and founders pick their moment to sell, and pure secondary sales are followed by weak returns (Clarke, Dunbar and Kahle 2004). Different from the failed registration and follow-on tests (those were new shares sold by the company). Needs a margin account.

By test year (trades, net/trade): 2021: 38 / -0.12%, 2022: 42 / -1.48%, 2023: 47 / -0.87%, 2024: 30 / -0.34%, 2025: 18 / +3.81%
3-slot ~£1k account: +4.7%/yr, +0.09%/week, worst fall -38%, 110 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.87% (38) · normal: -0.30% (99) · hot: +1.36% (38) |
| 20%+ movers (group heat) | cold: -1.25% (32) · normal: -0.99% (94) · hot: +1.72% (49) |
| Movers following through | fading: +0.20% (95) · running: -0.85% (80) |
| VIX | <20: -0.39% (107) · 20-30: +0.71% (64) · 30+: -13.14% (4*) |
| S&P trend | up: -0.14% (141) · down: -0.87% (34) |
| S&P volatility vs normal | quiet: -0.01% (72) · normal: -1.04% (89) · stormy: +3.16% (14*) |
