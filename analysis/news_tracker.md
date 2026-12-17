# News-type tracker (2026-12-17)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

203,794 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 79,979 | 6,718 | +0.03% | -0.07% | -0.09% | -0.59% | 46% |
| earnings | 25,444 | 5,383 | -0.03% | -0.11% | -0.11% | -0.64% | 45% |
| contract/deal | 20,809 | 3,899 | +0.24% | +0.08% | -0.17% | -0.71% | 46% |
| m&a | 8,726 | 2,839 | +0.30% | -0.02% | -0.25% | -1.11% | 45% |
| analyst up | 8,454 | 2,713 | +0.67% | +0.66% | -0.06% | -0.24% | 48% |
| ai/tech theme | 7,590 | 1,669 | +0.23% | -0.03% | -0.18% | -0.96% | 45% |
| fda/clinical | 5,929 | 1,767 | +0.06% | -0.30% | -0.28% | -1.00% | 45% |
| guidance up | 5,672 | 1,978 | +0.30% | +0.37% | -0.09% | -0.18% | 49% |
| offering | 4,162 | 2,001 | -1.14% | -1.45% | -0.68% | -1.87% | 43% |
| legal | 4,029 | 1,262 | -0.12% | -0.19% | +0.04% | -0.13% | 48% |
| buyback/dividend | 3,911 | 1,753 | +0.33% | +0.28% | -0.05% | -0.37% | 46% |
| analyst down | 3,738 | 1,706 | -0.86% | -0.84% | -0.07% | +0.04% | 50% |
| insider/stake | 2,707 | 1,647 | +0.34% | +0.49% | -0.11% | -1.14% | 40% |
| reverse split | 1,796 | 645 | -1.00% | -1.55% | -0.88% | -3.56% | 37% |
| crypto/treasury | 902 | 276 | +0.14% | -0.17% | -0.03% | -1.61% | 40% |
| listing/compliance | 507 | 364 | -0.02% | -1.64% | -1.09% | -3.50% | 40% |
| guidance down | 138 | 119 | -1.14% | -1.34% | -0.09% | -0.22% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 521 | -6.08% | -5.83% | -1.87% |
| offering | price | under $5 | x_d5 | 1003 | -5.81% | -5.69% | -1.87% |
| offering | size | under $300m | x_d5 | 974 | -5.71% | -5.62% | -1.82% |
| ai/tech theme | price | under $5 | x_d5 | 1444 | -4.55% | -4.46% | -0.96% |
| ai/tech theme | size | under $300m | x_d5 | 1225 | -4.38% | -4.26% | -0.91% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1436 | -4.12% | -4.00% | -0.96% |
| offering | run_up_20d | down 15%+ | x_d5 | 710 | -5.11% | -4.82% | -1.92% |
| offering | traded_value | under $3m/day | x_d5 | 1277 | -4.88% | -4.79% | -1.91% |
| contract/deal | price | under $5 | x_d5 | 3120 | -3.62% | -3.56% | -0.71% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 800 | -4.03% | -3.79% | -0.96% |
| contract/deal | size | under $300m | x_d5 | 2799 | -3.68% | -3.62% | -0.84% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 421 | -6.67% | -6.14% | -3.56% |
| m&a | price | under $5 | x_d5 | 1286 | -3.78% | -3.66% | -1.11% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1817 | -3.32% | -3.20% | -0.71% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3592 | -3.08% | -3.04% | -0.71% |
