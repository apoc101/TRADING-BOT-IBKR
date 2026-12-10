# News-type tracker (2026-12-10)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

195,999 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 76,635 | 6,685 | +0.04% | -0.06% | -0.08% | -0.54% | 46% |
| earnings | 25,225 | 5,480 | -0.03% | -0.11% | -0.10% | -0.63% | 46% |
| contract/deal | 20,117 | 3,833 | +0.23% | +0.09% | -0.15% | -0.67% | 46% |
| m&a | 8,373 | 2,766 | +0.31% | -0.01% | -0.25% | -1.06% | 45% |
| analyst up | 8,128 | 2,656 | +0.67% | +0.67% | -0.05% | -0.23% | 48% |
| ai/tech theme | 7,295 | 1,638 | +0.23% | -0.07% | -0.17% | -0.97% | 45% |
| fda/clinical | 5,615 | 1,735 | +0.07% | -0.28% | -0.24% | -0.97% | 45% |
| guidance up | 5,555 | 1,953 | +0.31% | +0.39% | -0.07% | -0.19% | 50% |
| offering | 3,927 | 1,923 | -1.11% | -1.37% | -0.60% | -1.66% | 43% |
| legal | 3,725 | 1,237 | -0.15% | -0.21% | +0.04% | -0.02% | 48% |
| buyback/dividend | 3,721 | 1,683 | +0.33% | +0.28% | -0.01% | -0.36% | 46% |
| analyst down | 3,550 | 1,661 | -0.84% | -0.81% | -0.05% | +0.07% | 51% |
| insider/stake | 2,386 | 1,473 | +0.23% | +0.38% | -0.17% | -1.05% | 40% |
| reverse split | 1,746 | 618 | -0.93% | -1.38% | -0.80% | -3.37% | 37% |
| crypto/treasury | 868 | 271 | +0.14% | -0.08% | +0.07% | -1.66% | 40% |
| listing/compliance | 468 | 337 | -0.10% | -1.77% | -0.88% | -3.18% | 41% |
| guidance down | 133 | 114 | -1.17% | -1.38% | -0.07% | -0.23% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1351 | -4.76% | -4.67% | -0.97% |
| offering | size | under $300m | x_d5 | 885 | -5.10% | -4.98% | -1.54% |
| ai/tech theme | size | under $300m | x_d5 | 1149 | -4.39% | -4.28% | -0.89% |
| offering | price | under $5 | x_d5 | 918 | -5.11% | -4.98% | -1.66% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1342 | -4.34% | -4.22% | -0.98% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 749 | -4.36% | -4.13% | -0.97% |
| offering | own_history | big movers before (5%+) | x_d5 | 466 | -5.11% | -4.81% | -1.66% |
| contract/deal | price | under $5 | x_d5 | 2954 | -3.40% | -3.35% | -0.67% |
| contract/deal | size | under $300m | x_d5 | 2668 | -3.46% | -3.40% | -0.79% |
| offering | traded_value | under $3m/day | x_d5 | 1160 | -4.36% | -4.26% | -1.70% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1726 | -3.23% | -3.10% | -0.67% |
| m&a | price | under $5 | x_d5 | 1189 | -3.60% | -3.46% | -1.06% |
| offering | run_up_20d | down 15%+ | x_d5 | 648 | -4.41% | -4.05% | -1.70% |
| fda/clinical | price | under $5 | x_d5 | 1505 | -3.34% | -3.26% | -0.97% |
| crypto/treasury | size | under $300m | x_d5 | 173 | -4.71% | -3.95% | -1.68% |
