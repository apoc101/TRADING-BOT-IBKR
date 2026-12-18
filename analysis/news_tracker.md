# News-type tracker (2026-12-18)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

205,367 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 80,688 | 6,797 | +0.03% | -0.07% | -0.10% | -0.60% | 46% |
| earnings | 25,523 | 5,403 | -0.02% | -0.10% | -0.11% | -0.64% | 45% |
| contract/deal | 20,926 | 3,925 | +0.24% | +0.08% | -0.18% | -0.72% | 46% |
| m&a | 8,819 | 2,870 | +0.30% | -0.02% | -0.26% | -1.13% | 45% |
| analyst up | 8,529 | 2,730 | +0.67% | +0.66% | -0.06% | -0.23% | 48% |
| ai/tech theme | 7,630 | 1,671 | +0.22% | -0.04% | -0.19% | -0.96% | 45% |
| fda/clinical | 5,972 | 1,780 | +0.06% | -0.31% | -0.29% | -1.02% | 45% |
| guidance up | 5,698 | 1,984 | +0.30% | +0.37% | -0.08% | -0.18% | 49% |
| offering | 4,206 | 2,020 | -1.15% | -1.46% | -0.70% | -1.89% | 43% |
| legal | 4,083 | 1,268 | -0.13% | -0.19% | +0.05% | -0.12% | 48% |
| buyback/dividend | 3,939 | 1,764 | +0.33% | +0.29% | -0.06% | -0.37% | 46% |
| analyst down | 3,774 | 1,714 | -0.86% | -0.84% | -0.07% | +0.03% | 50% |
| insider/stake | 2,768 | 1,679 | +0.36% | +0.50% | -0.10% | -1.16% | 40% |
| reverse split | 1,800 | 648 | -1.00% | -1.56% | -0.93% | -3.60% | 37% |
| crypto/treasury | 903 | 276 | +0.14% | -0.17% | -0.05% | -1.63% | 40% |
| listing/compliance | 512 | 368 | -0.02% | -1.71% | -1.09% | -3.59% | 40% |
| guidance down | 140 | 121 | -1.14% | -1.34% | -0.08% | -0.17% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 531 | -6.06% | -5.82% | -1.89% |
| offering | size | under $300m | x_d5 | 985 | -5.83% | -5.74% | -1.85% |
| offering | price | under $5 | x_d5 | 1016 | -5.89% | -5.78% | -1.89% |
| ai/tech theme | price | under $5 | x_d5 | 1458 | -4.50% | -4.41% | -0.96% |
| ai/tech theme | size | under $300m | x_d5 | 1237 | -4.36% | -4.25% | -0.90% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1447 | -4.11% | -4.00% | -0.96% |
| offering | run_up_20d | down 15%+ | x_d5 | 720 | -5.21% | -4.93% | -1.94% |
| offering | traded_value | under $3m/day | x_d5 | 1294 | -4.93% | -4.85% | -1.93% |
| contract/deal | price | under $5 | x_d5 | 3135 | -3.64% | -3.59% | -0.72% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 808 | -4.01% | -3.77% | -0.96% |
| contract/deal | size | under $300m | x_d5 | 2813 | -3.70% | -3.64% | -0.85% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 428 | -6.79% | -6.28% | -3.60% |
| m&a | price | under $5 | x_d5 | 1303 | -3.85% | -3.73% | -1.13% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1828 | -3.35% | -3.23% | -0.72% |
| fda/clinical | price | under $5 | x_d5 | 1613 | -3.44% | -3.36% | -1.02% |
