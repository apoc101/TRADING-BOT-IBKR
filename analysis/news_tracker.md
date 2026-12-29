# News-type tracker (2026-12-29)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

210,662 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 83,290 | 6,580 | +0.02% | -0.08% | -0.12% | -0.71% | 45% |
| earnings | 25,638 | 5,318 | -0.02% | -0.10% | -0.12% | -0.69% | 45% |
| contract/deal | 21,230 | 3,863 | +0.25% | +0.08% | -0.18% | -0.78% | 45% |
| m&a | 9,229 | 2,928 | +0.35% | +0.01% | -0.28% | -1.20% | 45% |
| analyst up | 8,579 | 2,690 | +0.67% | +0.66% | -0.07% | -0.31% | 47% |
| ai/tech theme | 7,792 | 1,649 | +0.21% | -0.05% | -0.20% | -1.08% | 44% |
| fda/clinical | 6,118 | 1,776 | +0.08% | -0.31% | -0.30% | -1.21% | 44% |
| guidance up | 5,722 | 1,955 | +0.30% | +0.36% | -0.08% | -0.22% | 49% |
| legal | 4,473 | 1,304 | -0.15% | -0.19% | +0.02% | -0.21% | 47% |
| offering | 4,423 | 2,062 | -1.19% | -1.56% | -0.80% | -2.23% | 42% |
| buyback/dividend | 4,024 | 1,758 | +0.33% | +0.32% | -0.07% | -0.45% | 45% |
| analyst down | 3,805 | 1,701 | -0.86% | -0.84% | -0.08% | -0.03% | 50% |
| insider/stake | 3,086 | 1,807 | +0.38% | +0.57% | -0.14% | -1.22% | 39% |
| reverse split | 1,879 | 695 | -1.06% | -1.68% | -1.03% | -3.70% | 36% |
| crypto/treasury | 934 | 279 | +0.12% | -0.19% | -0.07% | -1.62% | 40% |
| listing/compliance | 572 | 411 | -0.19% | -1.62% | -0.96% | -3.67% | 39% |
| guidance down | 144 | 124 | -1.14% | -1.36% | -0.05% | -0.15% | 50% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 630 | -6.90% | -6.70% | -2.23% |
| offering | price | under $5 | x_d5 | 1178 | -6.60% | -6.52% | -2.23% |
| offering | size | under $300m | x_d5 | 1139 | -6.42% | -6.34% | -2.23% |
| ai/tech theme | price | under $5 | x_d5 | 1584 | -4.84% | -4.76% | -1.08% |
| offering | run_up_20d | down 15%+ | x_d5 | 829 | -6.16% | -5.93% | -2.28% |
| ai/tech theme | size | under $300m | x_d5 | 1340 | -4.72% | -4.62% | -1.05% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1561 | -4.48% | -4.38% | -1.08% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 885 | -4.53% | -4.33% | -1.08% |
| offering | traded_value | under $3m/day | x_d5 | 1484 | -5.43% | -5.36% | -2.27% |
| contract/deal | size | under $300m | x_d5 | 2990 | -3.96% | -3.90% | -0.91% |
| contract/deal | price | under $5 | x_d5 | 3325 | -3.81% | -3.76% | -0.78% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 465 | -6.97% | -6.50% | -3.70% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1952 | -3.69% | -3.58% | -0.78% |
| filing/other news | own_history | big movers before (5%+) | x_d5 | 7421 | -3.32% | -3.28% | -0.71% |
| m&a | price | under $5 | x_d5 | 1473 | -3.84% | -3.73% | -1.20% |
