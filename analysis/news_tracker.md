# News-type tracker (2026-12-23)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

209,434 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 82,641 | 6,825 | +0.03% | -0.08% | -0.11% | -0.66% | 45% |
| earnings | 25,652 | 5,388 | -0.02% | -0.11% | -0.11% | -0.66% | 45% |
| contract/deal | 21,236 | 3,955 | +0.25% | +0.09% | -0.18% | -0.76% | 45% |
| m&a | 9,113 | 2,933 | +0.34% | -0.01% | -0.27% | -1.19% | 45% |
| analyst up | 8,604 | 2,732 | +0.67% | +0.66% | -0.07% | -0.27% | 47% |
| ai/tech theme | 7,752 | 1,662 | +0.20% | -0.05% | -0.21% | -0.99% | 45% |
| fda/clinical | 6,090 | 1,797 | +0.08% | -0.31% | -0.30% | -1.17% | 44% |
| guidance up | 5,742 | 1,980 | +0.30% | +0.36% | -0.09% | -0.21% | 49% |
| offering | 4,377 | 2,075 | -1.17% | -1.53% | -0.77% | -2.08% | 42% |
| legal | 4,257 | 1,280 | -0.14% | -0.19% | +0.02% | -0.17% | 47% |
| buyback/dividend | 4,023 | 1,773 | +0.33% | +0.31% | -0.07% | -0.46% | 45% |
| analyst down | 3,822 | 1,723 | -0.86% | -0.84% | -0.08% | +0.00% | 50% |
| insider/stake | 2,957 | 1,756 | +0.36% | +0.53% | -0.13% | -1.17% | 39% |
| reverse split | 1,847 | 675 | -1.03% | -1.67% | -0.94% | -3.60% | 37% |
| crypto/treasury | 925 | 279 | +0.13% | -0.18% | -0.07% | -1.61% | 40% |
| listing/compliance | 549 | 395 | -0.16% | -1.60% | -0.93% | -3.73% | 39% |
| guidance down | 145 | 125 | -1.14% | -1.36% | -0.05% | -0.17% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | price | under $5 | x_d5 | 1103 | -6.34% | -6.25% | -2.08% |
| offering | size | under $300m | x_d5 | 1063 | -6.27% | -6.19% | -2.06% |
| offering | own_history | big movers before (5%+) | x_d5 | 584 | -6.40% | -6.17% | -2.08% |
| ai/tech theme | price | under $5 | x_d5 | 1528 | -4.61% | -4.53% | -0.99% |
| ai/tech theme | size | under $300m | x_d5 | 1299 | -4.47% | -4.37% | -0.94% |
| offering | run_up_20d | down 15%+ | x_d5 | 786 | -5.74% | -5.50% | -2.13% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1518 | -4.25% | -4.14% | -0.99% |
| offering | traded_value | under $3m/day | x_d5 | 1395 | -5.29% | -5.22% | -2.12% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 848 | -4.17% | -3.95% | -0.99% |
| contract/deal | price | under $5 | x_d5 | 3227 | -3.75% | -3.70% | -0.76% |
| contract/deal | size | under $300m | x_d5 | 2895 | -3.87% | -3.82% | -0.89% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1899 | -3.52% | -3.40% | -0.76% |
| m&a | price | under $5 | x_d5 | 1390 | -3.89% | -3.77% | -1.19% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 454 | -6.59% | -6.08% | -3.60% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3705 | -3.24% | -3.19% | -0.75% |
