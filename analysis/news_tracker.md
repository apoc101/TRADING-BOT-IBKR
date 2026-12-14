# News-type tracker (2026-12-14)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

198,583 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 77,711 | 6,618 | +0.04% | -0.06% | -0.08% | -0.56% | 46% |
| earnings | 25,220 | 5,393 | -0.03% | -0.12% | -0.10% | -0.64% | 46% |
| contract/deal | 20,303 | 3,827 | +0.24% | +0.09% | -0.15% | -0.69% | 46% |
| m&a | 8,494 | 2,789 | +0.32% | +0.00% | -0.26% | -1.05% | 45% |
| analyst up | 8,268 | 2,688 | +0.68% | +0.66% | -0.06% | -0.25% | 48% |
| ai/tech theme | 7,376 | 1,643 | +0.22% | -0.08% | -0.18% | -0.98% | 45% |
| fda/clinical | 5,738 | 1,741 | +0.08% | -0.30% | -0.25% | -0.98% | 45% |
| guidance up | 5,612 | 1,967 | +0.31% | +0.38% | -0.08% | -0.20% | 49% |
| offering | 4,014 | 1,946 | -1.10% | -1.38% | -0.62% | -1.75% | 43% |
| legal | 3,841 | 1,253 | -0.13% | -0.21% | +0.04% | -0.10% | 48% |
| buyback/dividend | 3,761 | 1,697 | +0.36% | +0.29% | -0.00% | -0.34% | 46% |
| analyst down | 3,613 | 1,675 | -0.84% | -0.83% | -0.06% | +0.07% | 50% |
| insider/stake | 2,498 | 1,525 | +0.28% | +0.39% | -0.17% | -1.08% | 40% |
| reverse split | 1,762 | 628 | -0.92% | -1.39% | -0.84% | -3.46% | 37% |
| crypto/treasury | 880 | 273 | +0.14% | -0.17% | +0.05% | -1.61% | 40% |
| listing/compliance | 491 | 354 | +0.03% | -1.80% | -0.94% | -3.45% | 40% |
| guidance down | 136 | 117 | -1.15% | -1.34% | -0.10% | -0.22% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| ai/tech theme | price | under $5 | x_d5 | 1383 | -4.71% | -4.62% | -0.98% |
| offering | own_history | big movers before (5%+) | x_d5 | 487 | -5.54% | -5.26% | -1.75% |
| offering | size | under $300m | x_d5 | 934 | -5.19% | -5.08% | -1.64% |
| offering | price | under $5 | x_d5 | 960 | -5.31% | -5.18% | -1.75% |
| ai/tech theme | size | under $300m | x_d5 | 1172 | -4.40% | -4.29% | -0.89% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1377 | -4.26% | -4.14% | -0.98% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 768 | -4.26% | -4.02% | -0.98% |
| contract/deal | price | under $5 | x_d5 | 3024 | -3.53% | -3.48% | -0.69% |
| contract/deal | size | under $300m | x_d5 | 2719 | -3.55% | -3.48% | -0.81% |
| offering | traded_value | under $3m/day | x_d5 | 1227 | -4.50% | -4.40% | -1.79% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1763 | -3.34% | -3.22% | -0.69% |
| offering | run_up_20d | down 15%+ | x_d5 | 677 | -4.57% | -4.25% | -1.79% |
| m&a | price | under $5 | x_d5 | 1242 | -3.59% | -3.46% | -1.05% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 408 | -6.36% | -5.77% | -3.46% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3484 | -3.04% | -2.98% | -0.68% |
