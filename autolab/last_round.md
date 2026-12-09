# Research loop round, 2026-12-09

Project-wide count: 351 ideas and about 29,653 settings tested (194 ideas / 2087 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| high52_proximity_long | main | FAIL | 2008 | +0.09% | - | nan | +0.13% | pass mark (+0.5%/trade net) |
| high52_proximity_long | small | FAIL | 2144 | -0.20% | - | nan | -0.20% | pass mark (+0.5%/trade net) |
| newsless_reversal_long | main | FAIL | 5852 | +0.09% | - | nan | -0.32% | pass mark (+0.5%/trade net) |
| newsless_reversal_long | small | FAIL | 6589 | -0.39% | - | nan | -0.31% | pass mark (+0.5%/trade net) |

## Detail

### high52_proximity_long (main): FAIL
Mainstream momentum, not tested yet in the loop. Each week buy the 10 or 30 stocks closest to their 52-week high; hold 20 or 40 days. Reason: investors anchor on the 52-week high and under-react to news that pushes a stock through it (George and Hwang 2004); risk: crowded, and it crashes in sharp rebounds. Long-only.

By test year (trades, net/trade): 2021: 432 / -0.86%, 2022: 372 / -2.51%, 2023: 405 / +0.95%, 2024: 434 / +1.77%, 2025: 365 / +0.93%
3-slot ~£1k account: +7.1%/yr, +0.13%/week, worst fall -32%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.75% (981) · normal: -0.15% (844) · hot: -2.31% (183) |
| 20%+ movers (group heat) | cold: +0.53% (640) · normal: +0.38% (929) · hot: -1.15% (439) |
| Movers following through | fading: +0.54% (1021) · running: -0.37% (987) |
| VIX | <20: +0.58% (1311) · 20-30: -0.70% (587) · 30+: -1.49% (110) |
| S&P trend | up: +0.73% (1614) · down: -2.51% (394) |
| S&P volatility vs normal | quiet: +1.09% (764) · normal: -0.33% (1003) · stormy: -1.30% (241) |

### high52_proximity_long (small): FAIL
Mainstream momentum, not tested yet in the loop. Each week buy the 10 or 30 stocks closest to their 52-week high; hold 20 or 40 days. Reason: investors anchor on the 52-week high and under-react to news that pushes a stock through it (George and Hwang 2004); risk: crowded, and it crashes in sharp rebounds. Long-only.

By test year (trades, net/trade): 2021: 412 / -0.63%, 2022: 613 / -1.45%, 2023: 371 / +0.20%, 2024: 409 / +1.47%, 2025: 339 / +0.14%
3-slot ~£1k account: -9.7%/yr, -0.20%/week, worst fall -66%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.57% (819) · normal: -0.69% (1056) · hot: -0.59% (269) |
| 20%+ movers (group heat) | cold: +0.10% (717) · normal: -0.63% (988) · hot: +0.29% (439) |
| Movers following through | fading: -0.56% (1062) · running: +0.15% (1082) |
| VIX | <20: -0.45% (1272) · 20-30: -0.50% (733) · 30+: +3.70% (139) |
| S&P trend | up: -0.29% (1595) · down: +0.06% (549) |
| S&P volatility vs normal | quiet: +0.78% (746) · normal: -0.75% (1102) · stormy: -0.61% (296) |

### newsless_reversal_long (main): FAIL
Each week buy the 10 or 30 worst 5-day performers that filed no 8-K in those 5 days; hold 5 or 10 days. Reason: drops without company news are liquidity-driven and tend to reverse (news-driven drops drift); risk: news outside SEC filings (analyst, sector) is not seen. Long-only.

By test year (trades, net/trade): 2021: 468 / -1.80%, 2022: 1346 / -1.29%, 2023: 1389 / +1.28%, 2024: 1390 / +0.45%, 2025: 1259 / +0.57%
3-slot ~£1k account: -15.6%/yr, -0.32%/week, worst fall -81%, 263 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.13% (1390) · normal: +0.11% (3319) · hot: +0.46% (977) |
| 20%+ movers (group heat) | cold: +0.53% (2009) · normal: +0.32% (2615) · hot: -1.11% (1228) |
| Movers following through | fading: -0.35% (2832) · running: +0.50% (3020) |
| VIX | <20: -0.66% (3790) · 20-30: +0.95% (1658) · 30+: +3.60% (404) |
| S&P trend | up: -0.20% (4420) · down: +1.00% (1432) |
| S&P volatility vs normal | quiet: +0.03% (1967) · normal: +0.18% (3042) · stormy: -0.08% (843) |

### newsless_reversal_long (small): FAIL
Each week buy the 10 or 30 worst 5-day performers that filed no 8-K in those 5 days; hold 5 or 10 days. Reason: drops without company news are liquidity-driven and tend to reverse (news-driven drops drift); risk: news outside SEC filings (analyst, sector) is not seen. Long-only.

By test year (trades, net/trade): 2021: 1353 / +0.10%, 2022: 1335 / -2.29%, 2023: 1334 / -0.11%, 2024: 1358 / +0.16%, 2025: 1209 / +0.23%
3-slot ~£1k account: -14.7%/yr, -0.31%/week, worst fall -77%, 264 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.34% (1762) · normal: -0.17% (3436) · hot: -0.05% (922) |
| 20%+ movers (group heat) | cold: -0.13% (2177) · normal: -0.51% (2994) · hot: -0.54% (1418) |
| Movers following through | fading: -0.91% (3253) · running: +0.11% (3336) |
| VIX | <20: -1.01% (4236) · 20-30: +0.64% (1945) · 30+: +1.11% (408) |
| S&P trend | up: -0.39% (5178) · down: -0.41% (1411) |
| S&P volatility vs normal | quiet: -0.30% (2458) · normal: -0.21% (3297) · stormy: -1.39% (834) |
