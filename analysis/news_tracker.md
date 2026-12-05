# News-type tracker (2026-12-04)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

190,613 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 74,214 | 6,695 | +0.03% | -0.05% | -0.06% | -0.56% | 46% |
| earnings | 25,162 | 5,634 | -0.04% | -0.12% | -0.09% | -0.64% | 45% |
| contract/deal | 19,589 | 3,817 | +0.22% | +0.09% | -0.12% | -0.68% | 46% |
| m&a | 8,126 | 2,712 | +0.25% | -0.02% | -0.24% | -1.07% | 45% |
| analyst up | 7,914 | 2,634 | +0.67% | +0.66% | -0.02% | -0.27% | 47% |
| ai/tech theme | 7,065 | 1,623 | +0.20% | -0.05% | -0.18% | -1.01% | 44% |
| guidance up | 5,462 | 1,946 | +0.30% | +0.39% | -0.07% | -0.21% | 49% |
| fda/clinical | 5,405 | 1,705 | +0.07% | -0.23% | -0.21% | -0.92% | 45% |
| offering | 3,782 | 1,871 | -1.02% | -1.24% | -0.46% | -1.69% | 43% |
| buyback/dividend | 3,620 | 1,661 | +0.31% | +0.28% | -0.02% | -0.32% | 46% |
| legal | 3,514 | 1,204 | -0.16% | -0.16% | +0.10% | -0.01% | 48% |
| analyst down | 3,436 | 1,635 | -0.82% | -0.79% | -0.05% | +0.13% | 51% |
| insider/stake | 2,220 | 1,370 | +0.15% | +0.40% | -0.13% | -1.06% | 40% |
| reverse split | 1,716 | 601 | -0.87% | -1.35% | -0.69% | -3.39% | 37% |
| crypto/treasury | 819 | 257 | +0.14% | +0.01% | -0.00% | -1.67% | 40% |
| listing/compliance | 435 | 316 | -0.05% | -1.74% | -0.59% | -3.08% | 42% |
| guidance down | 135 | 115 | -1.17% | -1.43% | -0.04% | -0.20% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1299 | -4.82% | -4.73% | -1.01% |
| ai/tech theme | size | under $300m | x_d5 | 1111 | -4.49% | -4.38% | -0.93% |
| offering | size | under $300m | x_d5 | 864 | -5.11% | -5.00% | -1.56% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 717 | -4.54% | -4.31% | -1.01% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1296 | -4.39% | -4.27% | -1.01% |
| offering | price | under $5 | x_d5 | 898 | -5.07% | -4.93% | -1.69% |
| offering | own_history | big movers before (5%+) | x_d5 | 453 | -5.12% | -4.81% | -1.69% |
| contract/deal | price | under $5 | x_d5 | 2839 | -3.34% | -3.28% | -0.68% |
| offering | traded_value | under $3m/day | x_d5 | 1134 | -4.37% | -4.27% | -1.72% |
| contract/deal | size | under $300m | x_d5 | 2574 | -3.39% | -3.32% | -0.80% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 386 | -6.31% | -5.71% | -3.39% |
| m&a | price | under $5 | x_d5 | 1155 | -3.54% | -3.39% | -1.07% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1660 | -3.10% | -2.96% | -0.68% |
| offering | run_up_20d | down 15%+ | x_d5 | 629 | -4.30% | -3.93% | -1.72% |
| m&a | size | under $300m | x_d5 | 1215 | -3.35% | -3.22% | -1.07% |
