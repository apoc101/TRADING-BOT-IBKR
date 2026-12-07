# News-type tracker (2026-12-07)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

192,008 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 74,908 | 6,637 | +0.03% | -0.06% | -0.06% | -0.55% | 46% |
| earnings | 25,128 | 5,562 | -0.03% | -0.12% | -0.10% | -0.64% | 45% |
| contract/deal | 19,699 | 3,808 | +0.22% | +0.08% | -0.13% | -0.67% | 46% |
| m&a | 8,195 | 2,716 | +0.26% | -0.03% | -0.23% | -1.08% | 45% |
| analyst up | 7,954 | 2,630 | +0.67% | +0.66% | -0.03% | -0.25% | 48% |
| ai/tech theme | 7,106 | 1,617 | +0.20% | -0.07% | -0.17% | -0.98% | 45% |
| guidance up | 5,486 | 1,943 | +0.31% | +0.38% | -0.08% | -0.21% | 49% |
| fda/clinical | 5,458 | 1,707 | +0.07% | -0.25% | -0.21% | -0.92% | 45% |
| offering | 3,845 | 1,901 | -1.07% | -1.35% | -0.52% | -1.67% | 43% |
| buyback/dividend | 3,626 | 1,652 | +0.31% | +0.27% | -0.02% | -0.31% | 46% |
| legal | 3,589 | 1,220 | -0.15% | -0.19% | +0.06% | -0.02% | 48% |
| analyst down | 3,456 | 1,633 | -0.82% | -0.80% | -0.05% | +0.13% | 51% |
| insider/stake | 2,296 | 1,428 | +0.20% | +0.37% | -0.15% | -1.07% | 40% |
| reverse split | 1,733 | 609 | -0.90% | -1.40% | -0.73% | -3.35% | 37% |
| crypto/treasury | 842 | 262 | +0.15% | -0.07% | -0.00% | -1.73% | 40% |
| listing/compliance | 455 | 330 | -0.03% | -1.84% | -0.77% | -3.10% | 41% |
| guidance down | 133 | 114 | -1.17% | -1.43% | -0.05% | -0.20% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1312 | -4.69% | -4.59% | -0.98% |
| offering | size | under $300m | x_d5 | 871 | -5.05% | -4.94% | -1.53% |
| ai/tech theme | size | under $300m | x_d5 | 1121 | -4.33% | -4.21% | -0.89% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 722 | -4.47% | -4.25% | -0.98% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1306 | -4.31% | -4.19% | -0.98% |
| offering | price | under $5 | x_d5 | 906 | -5.02% | -4.88% | -1.67% |
| offering | own_history | big movers before (5%+) | x_d5 | 455 | -5.09% | -4.78% | -1.67% |
| contract/deal | price | under $5 | x_d5 | 2861 | -3.34% | -3.28% | -0.67% |
| contract/deal | size | under $300m | x_d5 | 2589 | -3.40% | -3.33% | -0.79% |
| offering | traded_value | under $3m/day | x_d5 | 1142 | -4.33% | -4.22% | -1.70% |
| m&a | price | under $5 | x_d5 | 1161 | -3.58% | -3.43% | -1.08% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1671 | -3.08% | -2.94% | -0.67% |
| offering | run_up_20d | down 15%+ | x_d5 | 636 | -4.29% | -3.92% | -1.70% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3306 | -2.91% | -2.86% | -0.67% |
| m&a | size | under $300m | x_d5 | 1220 | -3.38% | -3.26% | -1.07% |
