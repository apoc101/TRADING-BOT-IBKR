# News-type tracker (2026-12-08)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

193,483 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 75,578 | 6,645 | +0.03% | -0.07% | -0.07% | -0.54% | 46% |
| earnings | 25,134 | 5,513 | -0.03% | -0.11% | -0.10% | -0.64% | 45% |
| contract/deal | 19,864 | 3,815 | +0.22% | +0.08% | -0.14% | -0.67% | 46% |
| m&a | 8,268 | 2,736 | +0.26% | -0.04% | -0.25% | -1.07% | 45% |
| analyst up | 8,008 | 2,637 | +0.67% | +0.66% | -0.04% | -0.24% | 48% |
| ai/tech theme | 7,164 | 1,621 | +0.21% | -0.06% | -0.17% | -0.95% | 45% |
| guidance up | 5,510 | 1,948 | +0.31% | +0.38% | -0.07% | -0.21% | 49% |
| fda/clinical | 5,501 | 1,711 | +0.05% | -0.27% | -0.24% | -0.94% | 45% |
| offering | 3,864 | 1,901 | -1.10% | -1.39% | -0.58% | -1.71% | 43% |
| buyback/dividend | 3,673 | 1,667 | +0.31% | +0.27% | -0.02% | -0.32% | 46% |
| legal | 3,625 | 1,223 | -0.15% | -0.21% | +0.04% | -0.02% | 48% |
| analyst down | 3,499 | 1,651 | -0.85% | -0.83% | -0.06% | +0.12% | 51% |
| insider/stake | 2,328 | 1,446 | +0.20% | +0.34% | -0.20% | -1.07% | 40% |
| reverse split | 1,738 | 613 | -0.91% | -1.40% | -0.79% | -3.35% | 37% |
| crypto/treasury | 853 | 267 | +0.16% | -0.09% | +0.04% | -1.70% | 40% |
| listing/compliance | 457 | 331 | -0.03% | -1.71% | -0.87% | -2.95% | 42% |
| guidance down | 135 | 116 | -1.17% | -1.43% | -0.05% | -0.24% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1325 | -4.63% | -4.53% | -0.95% |
| offering | size | under $300m | x_d5 | 878 | -5.16% | -5.05% | -1.58% |
| ai/tech theme | size | under $300m | x_d5 | 1131 | -4.27% | -4.15% | -0.87% |
| offering | price | under $5 | x_d5 | 915 | -5.13% | -4.99% | -1.71% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 734 | -4.36% | -4.13% | -0.95% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1318 | -4.24% | -4.11% | -0.96% |
| offering | own_history | big movers before (5%+) | x_d5 | 462 | -5.14% | -4.84% | -1.71% |
| contract/deal | price | under $5 | x_d5 | 2906 | -3.36% | -3.30% | -0.67% |
| contract/deal | size | under $300m | x_d5 | 2624 | -3.43% | -3.36% | -0.78% |
| offering | traded_value | under $3m/day | x_d5 | 1152 | -4.41% | -4.31% | -1.74% |
| m&a | price | under $5 | x_d5 | 1166 | -3.56% | -3.42% | -1.07% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1697 | -3.14% | -3.00% | -0.67% |
| offering | run_up_20d | down 15%+ | x_d5 | 644 | -4.42% | -4.06% | -1.74% |
| fda/clinical | price | under $5 | x_d5 | 1481 | -3.25% | -3.17% | -0.94% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3351 | -2.94% | -2.88% | -0.66% |
