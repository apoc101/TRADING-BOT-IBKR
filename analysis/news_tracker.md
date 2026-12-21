# News-type tracker (2026-12-21)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

206,896 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 81,393 | 6,773 | +0.03% | -0.07% | -0.10% | -0.63% | 46% |
| earnings | 25,593 | 5,405 | -0.02% | -0.11% | -0.11% | -0.65% | 45% |
| contract/deal | 21,042 | 3,925 | +0.24% | +0.08% | -0.17% | -0.73% | 45% |
| m&a | 8,948 | 2,895 | +0.31% | -0.02% | -0.26% | -1.17% | 45% |
| analyst up | 8,570 | 2,727 | +0.67% | +0.66% | -0.07% | -0.23% | 48% |
| ai/tech theme | 7,681 | 1,671 | +0.23% | -0.03% | -0.19% | -0.97% | 45% |
| fda/clinical | 6,021 | 1,793 | +0.08% | -0.29% | -0.30% | -1.07% | 44% |
| guidance up | 5,718 | 1,983 | +0.30% | +0.37% | -0.08% | -0.20% | 49% |
| offering | 4,282 | 2,048 | -1.15% | -1.48% | -0.72% | -1.94% | 42% |
| legal | 4,148 | 1,273 | -0.13% | -0.17% | +0.04% | -0.11% | 47% |
| buyback/dividend | 3,951 | 1,756 | +0.32% | +0.30% | -0.06% | -0.41% | 45% |
| analyst down | 3,777 | 1,712 | -0.86% | -0.85% | -0.07% | +0.01% | 50% |
| insider/stake | 2,824 | 1,702 | +0.33% | +0.52% | -0.10% | -1.26% | 39% |
| reverse split | 1,819 | 657 | -0.98% | -1.60% | -0.92% | -3.61% | 37% |
| crypto/treasury | 911 | 275 | +0.14% | -0.18% | -0.05% | -1.60% | 40% |
| listing/compliance | 522 | 377 | -0.28% | -1.83% | -1.12% | -3.82% | 40% |
| guidance down | 142 | 122 | -1.14% | -1.34% | -0.08% | -0.17% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 549 | -6.29% | -6.06% | -1.94% |
| offering | size | under $300m | x_d5 | 1014 | -6.02% | -5.94% | -1.92% |
| offering | price | under $5 | x_d5 | 1048 | -6.05% | -5.95% | -1.94% |
| ai/tech theme | price | under $5 | x_d5 | 1478 | -4.53% | -4.44% | -0.97% |
| ai/tech theme | size | under $300m | x_d5 | 1254 | -4.42% | -4.31% | -0.92% |
| offering | run_up_20d | down 15%+ | x_d5 | 742 | -5.41% | -5.15% | -1.99% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1464 | -4.18% | -4.07% | -0.97% |
| offering | traded_value | under $3m/day | x_d5 | 1333 | -5.06% | -4.99% | -1.98% |
| contract/deal | price | under $5 | x_d5 | 3161 | -3.66% | -3.61% | -0.73% |
| contract/deal | size | under $300m | x_d5 | 2836 | -3.76% | -3.70% | -0.86% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 819 | -4.01% | -3.77% | -0.97% |
| m&a | price | under $5 | x_d5 | 1338 | -3.94% | -3.82% | -1.17% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 435 | -6.75% | -6.24% | -3.61% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1850 | -3.43% | -3.31% | -0.73% |
| filing/other news | own_history | big movers before (5%+) | x_d5 | 6868 | -3.05% | -3.01% | -0.63% |
