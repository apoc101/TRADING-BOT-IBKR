# News-type tracker (2026-12-24)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

210,213 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 83,025 | 6,823 | +0.03% | -0.08% | -0.11% | -0.68% | 45% |
| earnings | 25,670 | 5,377 | -0.02% | -0.11% | -0.12% | -0.67% | 45% |
| contract/deal | 21,261 | 3,951 | +0.25% | +0.09% | -0.17% | -0.77% | 45% |
| m&a | 9,182 | 2,949 | +0.36% | +0.01% | -0.27% | -1.20% | 45% |
| analyst up | 8,605 | 2,724 | +0.67% | +0.66% | -0.07% | -0.28% | 47% |
| ai/tech theme | 7,764 | 1,662 | +0.21% | -0.05% | -0.21% | -1.01% | 45% |
| fda/clinical | 6,100 | 1,796 | +0.08% | -0.31% | -0.30% | -1.20% | 44% |
| guidance up | 5,741 | 1,977 | +0.30% | +0.36% | -0.08% | -0.21% | 49% |
| offering | 4,402 | 2,075 | -1.19% | -1.54% | -0.76% | -2.17% | 42% |
| legal | 4,362 | 1,292 | -0.14% | -0.18% | +0.03% | -0.17% | 47% |
| buyback/dividend | 4,033 | 1,775 | +0.33% | +0.32% | -0.07% | -0.46% | 45% |
| analyst down | 3,832 | 1,725 | -0.86% | -0.84% | -0.08% | -0.00% | 50% |
| insider/stake | 3,016 | 1,783 | +0.38% | +0.53% | -0.14% | -1.17% | 39% |
| reverse split | 1,864 | 687 | -1.05% | -1.70% | -0.97% | -3.72% | 36% |
| crypto/treasury | 927 | 280 | +0.13% | -0.18% | -0.07% | -1.65% | 40% |
| listing/compliance | 562 | 404 | -0.17% | -1.57% | -0.90% | -3.73% | 39% |
| guidance down | 146 | 126 | -1.14% | -1.36% | -0.05% | -0.16% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 598 | -6.75% | -6.54% | -2.17% |
| offering | price | under $5 | x_d5 | 1121 | -6.57% | -6.48% | -2.17% |
| offering | size | under $300m | x_d5 | 1080 | -6.45% | -6.37% | -2.16% |
| ai/tech theme | price | under $5 | x_d5 | 1548 | -4.64% | -4.55% | -1.01% |
| offering | run_up_20d | down 15%+ | x_d5 | 797 | -5.96% | -5.73% | -2.22% |
| ai/tech theme | size | under $300m | x_d5 | 1318 | -4.56% | -4.46% | -0.97% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1536 | -4.29% | -4.17% | -1.01% |
| offering | traded_value | under $3m/day | x_d5 | 1415 | -5.44% | -5.37% | -2.21% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 864 | -4.32% | -4.10% | -1.01% |
| contract/deal | price | under $5 | x_d5 | 3271 | -3.79% | -3.74% | -0.77% |
| contract/deal | size | under $300m | x_d5 | 2940 | -3.93% | -3.87% | -0.91% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 465 | -6.97% | -6.51% | -3.72% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1923 | -3.61% | -3.50% | -0.77% |
| m&a | price | under $5 | x_d5 | 1407 | -3.89% | -3.77% | -1.20% |
| legal | traded_value | under $3m/day | x_d5 | 437 | -2.99% | -2.68% | -0.17% |
