# News-type tracker (2026-12-28)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

209,970 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 82,921 | 6,622 | +0.03% | -0.08% | -0.12% | -0.69% | 45% |
| earnings | 25,626 | 5,328 | -0.03% | -0.11% | -0.12% | -0.68% | 45% |
| contract/deal | 21,202 | 3,884 | +0.25% | +0.08% | -0.17% | -0.77% | 45% |
| m&a | 9,185 | 2,926 | +0.35% | +0.01% | -0.28% | -1.20% | 45% |
| analyst up | 8,581 | 2,695 | +0.67% | +0.66% | -0.07% | -0.29% | 47% |
| ai/tech theme | 7,766 | 1,649 | +0.21% | -0.04% | -0.20% | -1.04% | 44% |
| fda/clinical | 6,099 | 1,773 | +0.09% | -0.31% | -0.31% | -1.20% | 44% |
| guidance up | 5,723 | 1,959 | +0.30% | +0.36% | -0.08% | -0.21% | 49% |
| legal | 4,426 | 1,299 | -0.15% | -0.19% | +0.02% | -0.22% | 47% |
| offering | 4,386 | 2,051 | -1.21% | -1.57% | -0.80% | -2.21% | 42% |
| buyback/dividend | 4,005 | 1,757 | +0.33% | +0.32% | -0.07% | -0.45% | 45% |
| analyst down | 3,812 | 1,707 | -0.86% | -0.84% | -0.08% | -0.01% | 50% |
| insider/stake | 3,024 | 1,779 | +0.38% | +0.54% | -0.16% | -1.22% | 39% |
| reverse split | 1,866 | 687 | -1.05% | -1.70% | -1.02% | -3.73% | 36% |
| crypto/treasury | 929 | 278 | +0.12% | -0.18% | -0.07% | -1.65% | 40% |
| listing/compliance | 561 | 403 | -0.20% | -1.62% | -0.98% | -3.88% | 39% |
| guidance down | 145 | 125 | -1.14% | -1.36% | -0.05% | -0.16% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 606 | -6.88% | -6.67% | -2.21% |
| offering | price | under $5 | x_d5 | 1136 | -6.70% | -6.61% | -2.21% |
| offering | size | under $300m | x_d5 | 1096 | -6.54% | -6.46% | -2.21% |
| ai/tech theme | price | under $5 | x_d5 | 1562 | -4.72% | -4.63% | -1.04% |
| offering | run_up_20d | down 15%+ | x_d5 | 808 | -6.03% | -5.80% | -2.27% |
| ai/tech theme | size | under $300m | x_d5 | 1328 | -4.63% | -4.53% | -1.00% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1547 | -4.37% | -4.26% | -1.04% |
| offering | traded_value | under $3m/day | x_d5 | 1435 | -5.52% | -5.45% | -2.26% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 871 | -4.36% | -4.14% | -1.04% |
| contract/deal | size | under $300m | x_d5 | 2959 | -3.92% | -3.86% | -0.90% |
| contract/deal | price | under $5 | x_d5 | 3288 | -3.77% | -3.72% | -0.77% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 465 | -6.97% | -6.51% | -3.73% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1936 | -3.63% | -3.52% | -0.77% |
| legal | traded_value | under $3m/day | x_d5 | 445 | -3.17% | -2.87% | -0.22% |
| m&a | price | under $5 | x_d5 | 1429 | -3.91% | -3.79% | -1.20% |
