# News-type tracker (2026-12-09)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

195,176 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 76,337 | 6,777 | +0.04% | -0.06% | -0.07% | -0.54% | 46% |
| earnings | 25,224 | 5,548 | -0.03% | -0.11% | -0.10% | -0.64% | 45% |
| contract/deal | 20,033 | 3,851 | +0.23% | +0.09% | -0.14% | -0.66% | 46% |
| m&a | 8,348 | 2,767 | +0.28% | -0.03% | -0.24% | -1.06% | 45% |
| analyst up | 8,078 | 2,651 | +0.67% | +0.66% | -0.04% | -0.23% | 48% |
| ai/tech theme | 7,237 | 1,633 | +0.21% | -0.06% | -0.16% | -0.96% | 45% |
| fda/clinical | 5,568 | 1,730 | +0.07% | -0.26% | -0.25% | -0.95% | 45% |
| guidance up | 5,536 | 1,959 | +0.31% | +0.39% | -0.07% | -0.20% | 49% |
| offering | 3,916 | 1,929 | -1.11% | -1.38% | -0.60% | -1.69% | 43% |
| buyback/dividend | 3,701 | 1,680 | +0.33% | +0.27% | -0.01% | -0.37% | 46% |
| legal | 3,667 | 1,227 | -0.14% | -0.20% | +0.04% | -0.01% | 48% |
| analyst down | 3,532 | 1,662 | -0.84% | -0.81% | -0.05% | +0.10% | 51% |
| insider/stake | 2,376 | 1,469 | +0.22% | +0.38% | -0.19% | -1.05% | 40% |
| reverse split | 1,743 | 616 | -0.91% | -1.40% | -0.82% | -3.35% | 37% |
| crypto/treasury | 859 | 267 | +0.16% | -0.07% | +0.06% | -1.71% | 40% |
| listing/compliance | 465 | 335 | -0.11% | -1.78% | -0.90% | -3.10% | 41% |
| guidance down | 136 | 117 | -1.17% | -1.40% | -0.05% | -0.23% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1338 | -4.69% | -4.60% | -0.96% |
| offering | size | under $300m | x_d5 | 882 | -5.13% | -5.02% | -1.56% |
| offering | price | under $5 | x_d5 | 916 | -5.14% | -5.00% | -1.69% |
| ai/tech theme | size | under $300m | x_d5 | 1139 | -4.29% | -4.17% | -0.87% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1328 | -4.28% | -4.16% | -0.96% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 741 | -4.34% | -4.11% | -0.96% |
| offering | own_history | big movers before (5%+) | x_d5 | 464 | -5.14% | -4.83% | -1.69% |
| contract/deal | price | under $5 | x_d5 | 2917 | -3.34% | -3.28% | -0.66% |
| offering | traded_value | under $3m/day | x_d5 | 1154 | -4.42% | -4.32% | -1.73% |
| contract/deal | size | under $300m | x_d5 | 2634 | -3.40% | -3.33% | -0.77% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1706 | -3.16% | -3.03% | -0.66% |
| m&a | price | under $5 | x_d5 | 1178 | -3.57% | -3.43% | -1.06% |
| offering | run_up_20d | down 15%+ | x_d5 | 646 | -4.43% | -4.08% | -1.73% |
| fda/clinical | price | under $5 | x_d5 | 1489 | -3.30% | -3.21% | -0.95% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3365 | -2.92% | -2.86% | -0.65% |
