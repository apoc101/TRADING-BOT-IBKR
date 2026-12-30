# News-type tracker (2026-12-30)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

211,116 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 83,511 | 6,477 | +0.02% | -0.08% | -0.12% | -0.71% | 45% |
| earnings | 25,628 | 5,284 | -0.02% | -0.10% | -0.12% | -0.69% | 45% |
| contract/deal | 21,247 | 3,830 | +0.25% | +0.08% | -0.18% | -0.78% | 45% |
| m&a | 9,264 | 2,933 | +0.35% | -0.00% | -0.28% | -1.20% | 44% |
| analyst up | 8,583 | 2,688 | +0.67% | +0.66% | -0.07% | -0.31% | 47% |
| ai/tech theme | 7,816 | 1,645 | +0.21% | -0.06% | -0.21% | -1.09% | 44% |
| fda/clinical | 6,122 | 1,773 | +0.08% | -0.32% | -0.30% | -1.21% | 44% |
| guidance up | 5,719 | 1,949 | +0.30% | +0.36% | -0.08% | -0.22% | 49% |
| legal | 4,527 | 1,305 | -0.15% | -0.20% | +0.01% | -0.20% | 46% |
| offering | 4,433 | 2,055 | -1.19% | -1.54% | -0.80% | -2.24% | 42% |
| buyback/dividend | 4,053 | 1,767 | +0.33% | +0.32% | -0.07% | -0.46% | 45% |
| analyst down | 3,801 | 1,692 | -0.86% | -0.84% | -0.08% | -0.03% | 50% |
| insider/stake | 3,139 | 1,822 | +0.39% | +0.57% | -0.15% | -1.27% | 39% |
| reverse split | 1,884 | 697 | -1.07% | -1.69% | -0.99% | -3.70% | 36% |
| crypto/treasury | 936 | 279 | +0.13% | -0.19% | -0.07% | -1.62% | 40% |
| listing/compliance | 574 | 414 | -0.18% | -1.61% | -0.94% | -3.37% | 39% |
| guidance down | 144 | 124 | -1.14% | -1.36% | -0.05% | -0.14% | 50% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 643 | -6.89% | -6.70% | -2.24% |
| offering | price | under $5 | x_d5 | 1196 | -6.59% | -6.50% | -2.24% |
| offering | size | under $300m | x_d5 | 1161 | -6.40% | -6.33% | -2.26% |
| ai/tech theme | price | under $5 | x_d5 | 1606 | -4.85% | -4.77% | -1.09% |
| offering | run_up_20d | down 15%+ | x_d5 | 840 | -6.13% | -5.91% | -2.29% |
| ai/tech theme | size | under $300m | x_d5 | 1356 | -4.72% | -4.62% | -1.08% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1578 | -4.49% | -4.38% | -1.10% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 899 | -4.52% | -4.32% | -1.09% |
| offering | traded_value | under $3m/day | x_d5 | 1507 | -5.41% | -5.35% | -2.28% |
| contract/deal | size | under $300m | x_d5 | 3015 | -3.95% | -3.89% | -0.91% |
| contract/deal | price | under $5 | x_d5 | 3355 | -3.78% | -3.74% | -0.78% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1964 | -3.70% | -3.59% | -0.78% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 465 | -6.97% | -6.50% | -3.70% |
| filing/other news | own_history | big movers before (5%+) | x_d5 | 7535 | -3.35% | -3.32% | -0.71% |
| m&a | price | under $5 | x_d5 | 1498 | -3.85% | -3.73% | -1.20% |
