# News-type tracker (2026-12-15)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

200,626 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 78,602 | 6,677 | +0.04% | -0.05% | -0.08% | -0.56% | 46% |
| earnings | 25,303 | 5,398 | -0.03% | -0.11% | -0.10% | -0.64% | 46% |
| contract/deal | 20,491 | 3,860 | +0.23% | +0.09% | -0.16% | -0.69% | 46% |
| m&a | 8,562 | 2,805 | +0.31% | -0.01% | -0.28% | -1.07% | 45% |
| analyst up | 8,339 | 2,695 | +0.67% | +0.67% | -0.05% | -0.24% | 48% |
| ai/tech theme | 7,463 | 1,659 | +0.21% | -0.07% | -0.18% | -0.95% | 45% |
| fda/clinical | 5,822 | 1,758 | +0.07% | -0.29% | -0.25% | -0.99% | 45% |
| guidance up | 5,635 | 1,974 | +0.31% | +0.38% | -0.08% | -0.18% | 49% |
| offering | 4,071 | 1,966 | -1.11% | -1.42% | -0.61% | -1.81% | 43% |
| legal | 3,915 | 1,259 | -0.14% | -0.21% | +0.04% | -0.10% | 48% |
| buyback/dividend | 3,835 | 1,726 | +0.35% | +0.30% | -0.02% | -0.34% | 46% |
| analyst down | 3,675 | 1,694 | -0.85% | -0.83% | -0.07% | +0.06% | 50% |
| insider/stake | 2,579 | 1,572 | +0.31% | +0.46% | -0.15% | -1.08% | 40% |
| reverse split | 1,769 | 632 | -0.92% | -1.46% | -0.86% | -3.51% | 37% |
| crypto/treasury | 888 | 275 | +0.14% | -0.18% | +0.00% | -1.60% | 40% |
| listing/compliance | 501 | 361 | +0.01% | -1.62% | -1.08% | -3.43% | 40% |
| guidance down | 135 | 116 | -1.15% | -1.34% | -0.10% | -0.22% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 498 | -5.86% | -5.60% | -1.81% |
| offering | price | under $5 | x_d5 | 976 | -5.53% | -5.40% | -1.81% |
| offering | size | under $300m | x_d5 | 951 | -5.41% | -5.30% | -1.73% |
| ai/tech theme | price | under $5 | x_d5 | 1402 | -4.55% | -4.46% | -0.95% |
| ai/tech theme | size | under $300m | x_d5 | 1185 | -4.34% | -4.23% | -0.88% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1394 | -4.11% | -3.98% | -0.95% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 777 | -4.18% | -3.94% | -0.95% |
| contract/deal | price | under $5 | x_d5 | 3059 | -3.52% | -3.47% | -0.69% |
| offering | traded_value | under $3m/day | x_d5 | 1247 | -4.67% | -4.57% | -1.85% |
| contract/deal | size | under $300m | x_d5 | 2746 | -3.56% | -3.50% | -0.82% |
| offering | run_up_20d | down 15%+ | x_d5 | 690 | -4.82% | -4.51% | -1.86% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1785 | -3.27% | -3.15% | -0.69% |
| m&a | price | under $5 | x_d5 | 1256 | -3.64% | -3.51% | -1.07% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 413 | -6.50% | -5.94% | -3.51% |
| fda/clinical | price | under $5 | x_d5 | 1547 | -3.36% | -3.28% | -0.99% |
