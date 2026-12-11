# News-type tracker (2026-12-11)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

197,213 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 77,094 | 6,750 | +0.04% | -0.06% | -0.08% | -0.56% | 46% |
| earnings | 25,281 | 5,497 | -0.03% | -0.11% | -0.10% | -0.64% | 46% |
| contract/deal | 20,209 | 3,855 | +0.23% | +0.08% | -0.15% | -0.68% | 46% |
| m&a | 8,450 | 2,790 | +0.32% | +0.01% | -0.25% | -1.05% | 45% |
| analyst up | 8,188 | 2,673 | +0.68% | +0.65% | -0.06% | -0.24% | 48% |
| ai/tech theme | 7,331 | 1,647 | +0.22% | -0.07% | -0.17% | -0.99% | 45% |
| fda/clinical | 5,656 | 1,745 | +0.08% | -0.28% | -0.26% | -0.98% | 45% |
| guidance up | 5,579 | 1,959 | +0.31% | +0.39% | -0.07% | -0.20% | 49% |
| offering | 3,976 | 1,950 | -1.10% | -1.39% | -0.61% | -1.71% | 43% |
| legal | 3,770 | 1,249 | -0.15% | -0.21% | +0.04% | -0.08% | 48% |
| buyback/dividend | 3,748 | 1,698 | +0.34% | +0.28% | -0.00% | -0.36% | 46% |
| analyst down | 3,575 | 1,674 | -0.84% | -0.82% | -0.05% | +0.05% | 50% |
| insider/stake | 2,424 | 1,488 | +0.23% | +0.37% | -0.18% | -1.08% | 40% |
| reverse split | 1,755 | 623 | -0.93% | -1.38% | -0.81% | -3.38% | 37% |
| crypto/treasury | 872 | 272 | +0.14% | -0.12% | +0.04% | -1.63% | 40% |
| listing/compliance | 472 | 340 | -0.11% | -1.77% | -0.82% | -3.22% | 41% |
| guidance down | 135 | 116 | -1.15% | -1.33% | -0.07% | -0.22% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1366 | -4.77% | -4.68% | -0.99% |
| offering | size | under $300m | x_d5 | 900 | -5.17% | -5.06% | -1.59% |
| ai/tech theme | size | under $300m | x_d5 | 1161 | -4.44% | -4.32% | -0.90% |
| offering | price | under $5 | x_d5 | 929 | -5.21% | -5.08% | -1.71% |
| offering | own_history | big movers before (5%+) | x_d5 | 472 | -5.32% | -5.03% | -1.71% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1356 | -4.35% | -4.23% | -0.99% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 757 | -4.36% | -4.13% | -0.99% |
| contract/deal | price | under $5 | x_d5 | 2982 | -3.49% | -3.43% | -0.68% |
| contract/deal | size | under $300m | x_d5 | 2687 | -3.51% | -3.44% | -0.80% |
| offering | traded_value | under $3m/day | x_d5 | 1179 | -4.45% | -4.35% | -1.75% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1739 | -3.31% | -3.19% | -0.68% |
| offering | run_up_20d | down 15%+ | x_d5 | 654 | -4.49% | -4.15% | -1.75% |
| m&a | price | under $5 | x_d5 | 1205 | -3.58% | -3.44% | -1.05% |
| fda/clinical | price | under $5 | x_d5 | 1516 | -3.36% | -3.28% | -0.98% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3437 | -3.02% | -2.97% | -0.67% |
