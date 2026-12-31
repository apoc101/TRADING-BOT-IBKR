# News-type tracker (2026-12-31)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

211,818 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 83,867 | 6,452 | +0.02% | -0.08% | -0.11% | -0.72% | 45% |
| earnings | 25,662 | 5,289 | -0.03% | -0.10% | -0.12% | -0.69% | 45% |
| contract/deal | 21,264 | 3,811 | +0.25% | +0.08% | -0.18% | -0.77% | 45% |
| m&a | 9,308 | 2,945 | +0.35% | -0.01% | -0.29% | -1.21% | 44% |
| analyst up | 8,572 | 2,675 | +0.67% | +0.66% | -0.07% | -0.32% | 47% |
| ai/tech theme | 7,843 | 1,647 | +0.22% | -0.06% | -0.22% | -1.11% | 44% |
| fda/clinical | 6,125 | 1,768 | +0.07% | -0.33% | -0.31% | -1.22% | 44% |
| guidance up | 5,720 | 1,950 | +0.30% | +0.36% | -0.09% | -0.21% | 49% |
| legal | 4,591 | 1,306 | -0.15% | -0.19% | +0.00% | -0.21% | 46% |
| offering | 4,479 | 2,065 | -1.18% | -1.53% | -0.81% | -2.20% | 42% |
| buyback/dividend | 4,076 | 1,773 | +0.34% | +0.34% | -0.07% | -0.46% | 45% |
| analyst down | 3,803 | 1,691 | -0.86% | -0.84% | -0.08% | -0.04% | 50% |
| insider/stake | 3,183 | 1,843 | +0.37% | +0.58% | -0.12% | -1.26% | 39% |
| reverse split | 1,896 | 697 | -1.09% | -1.71% | -0.99% | -3.71% | 36% |
| crypto/treasury | 937 | 279 | +0.13% | -0.19% | -0.06% | -1.64% | 40% |
| listing/compliance | 581 | 416 | -0.18% | -1.59% | -0.91% | -3.34% | 39% |
| guidance down | 143 | 123 | -1.14% | -1.35% | -0.05% | -0.14% | 50% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 663 | -6.62% | -6.42% | -2.20% |
| offering | price | under $5 | x_d5 | 1219 | -6.42% | -6.34% | -2.20% |
| offering | size | under $300m | x_d5 | 1184 | -6.24% | -6.17% | -2.23% |
| ai/tech theme | price | under $5 | x_d5 | 1630 | -4.88% | -4.80% | -1.11% |
| ai/tech theme | size | under $300m | x_d5 | 1377 | -4.75% | -4.65% | -1.10% |
| offering | run_up_20d | down 15%+ | x_d5 | 855 | -5.95% | -5.73% | -2.26% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1599 | -4.51% | -4.41% | -1.12% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 916 | -4.59% | -4.40% | -1.11% |
| offering | traded_value | under $3m/day | x_d5 | 1536 | -5.29% | -5.23% | -2.25% |
| contract/deal | price | under $5 | x_d5 | 3388 | -3.77% | -3.72% | -0.77% |
| contract/deal | size | under $300m | x_d5 | 3049 | -3.90% | -3.85% | -0.91% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1986 | -3.68% | -3.58% | -0.77% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 465 | -6.97% | -6.50% | -3.71% |
| filing/other news | own_history | big movers before (5%+) | x_d5 | 7664 | -3.36% | -3.33% | -0.72% |
| m&a | price | under $5 | x_d5 | 1530 | -3.90% | -3.79% | -1.21% |
