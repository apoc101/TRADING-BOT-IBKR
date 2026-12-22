# News-type tracker (2026-12-22)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

208,104 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 81,972 | 6,752 | +0.03% | -0.07% | -0.11% | -0.65% | 46% |
| earnings | 25,621 | 5,388 | -0.02% | -0.11% | -0.11% | -0.65% | 45% |
| contract/deal | 21,132 | 3,927 | +0.25% | +0.08% | -0.18% | -0.74% | 45% |
| m&a | 9,017 | 2,908 | +0.32% | -0.01% | -0.26% | -1.20% | 45% |
| analyst up | 8,589 | 2,730 | +0.67% | +0.66% | -0.07% | -0.26% | 47% |
| ai/tech theme | 7,720 | 1,669 | +0.21% | -0.04% | -0.21% | -0.97% | 45% |
| fda/clinical | 6,058 | 1,788 | +0.09% | -0.29% | -0.30% | -1.14% | 44% |
| guidance up | 5,730 | 1,981 | +0.30% | +0.37% | -0.08% | -0.20% | 49% |
| offering | 4,311 | 2,051 | -1.18% | -1.51% | -0.76% | -2.01% | 42% |
| legal | 4,204 | 1,275 | -0.14% | -0.18% | +0.03% | -0.15% | 47% |
| buyback/dividend | 3,994 | 1,765 | +0.33% | +0.32% | -0.07% | -0.44% | 45% |
| analyst down | 3,800 | 1,717 | -0.86% | -0.85% | -0.08% | -0.00% | 50% |
| insider/stake | 2,902 | 1,739 | +0.35% | +0.54% | -0.11% | -1.24% | 39% |
| reverse split | 1,831 | 665 | -0.98% | -1.56% | -0.94% | -3.59% | 37% |
| crypto/treasury | 922 | 279 | +0.13% | -0.19% | -0.09% | -1.61% | 40% |
| listing/compliance | 530 | 384 | -0.09% | -1.66% | -1.23% | -3.85% | 39% |
| guidance down | 145 | 125 | -1.14% | -1.35% | -0.08% | -0.17% | 49% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | size | under $300m | x_d5 | 1039 | -6.19% | -6.11% | -1.98% |
| offering | own_history | big movers before (5%+) | x_d5 | 570 | -6.30% | -6.07% | -2.01% |
| offering | price | under $5 | x_d5 | 1078 | -6.17% | -6.07% | -2.01% |
| ai/tech theme | price | under $5 | x_d5 | 1507 | -4.56% | -4.48% | -0.97% |
| ai/tech theme | size | under $300m | x_d5 | 1280 | -4.40% | -4.29% | -0.92% |
| offering | run_up_20d | down 15%+ | x_d5 | 765 | -5.65% | -5.40% | -2.06% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1494 | -4.19% | -4.07% | -0.98% |
| offering | traded_value | under $3m/day | x_d5 | 1365 | -5.17% | -5.10% | -2.05% |
| contract/deal | price | under $5 | x_d5 | 3195 | -3.72% | -3.67% | -0.74% |
| contract/deal | size | under $300m | x_d5 | 2869 | -3.82% | -3.77% | -0.88% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 836 | -4.08% | -3.85% | -0.97% |
| m&a | price | under $5 | x_d5 | 1363 | -4.01% | -3.90% | -1.20% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1880 | -3.47% | -3.35% | -0.74% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 439 | -6.66% | -6.14% | -3.59% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3673 | -3.20% | -3.15% | -0.74% |
