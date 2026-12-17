# News-type tracker (2026-12-16)

Descriptive only: the news history starts 29 Apr 2026, inside the research loop's locked holdout. Excess = move minus SPY over the same window. 'shrunk' pulls each cell toward its tag's average (empirical Bayes); moves are capped at +/-50% in averages; cells under 30 events are never called out. A standout goes to the research loop as a pre-stated idea, not into a rule.

202,283 stock-days with news since 2026-04-29.

## By news type (excess over SPY)

| Tag | Events | Stocks | Gap at open | First day | Next day | 5 days | 5d up share |
|---|---|---|---|---|---|---|---|
| filing/other news | 79,328 | 6,659 | +0.03% | -0.07% | -0.09% | -0.58% | 46% |
| earnings | 25,350 | 5,360 | -0.03% | -0.11% | -0.10% | -0.64% | 45% |
| contract/deal | 20,647 | 3,873 | +0.24% | +0.08% | -0.17% | -0.70% | 46% |
| m&a | 8,648 | 2,822 | +0.31% | -0.01% | -0.27% | -1.07% | 45% |
| analyst up | 8,400 | 2,706 | +0.67% | +0.66% | -0.06% | -0.24% | 48% |
| ai/tech theme | 7,531 | 1,667 | +0.22% | -0.06% | -0.19% | -0.97% | 45% |
| fda/clinical | 5,880 | 1,764 | +0.07% | -0.30% | -0.27% | -0.99% | 45% |
| guidance up | 5,660 | 1,972 | +0.30% | +0.37% | -0.08% | -0.18% | 50% |
| offering | 4,102 | 1,973 | -1.12% | -1.42% | -0.65% | -1.85% | 43% |
| legal | 3,969 | 1,259 | -0.13% | -0.21% | +0.01% | -0.13% | 48% |
| buyback/dividend | 3,893 | 1,756 | +0.34% | +0.29% | -0.03% | -0.35% | 46% |
| analyst down | 3,706 | 1,699 | -0.85% | -0.84% | -0.07% | +0.06% | 50% |
| insider/stake | 2,670 | 1,625 | +0.34% | +0.45% | -0.14% | -1.11% | 40% |
| reverse split | 1,783 | 641 | -0.93% | -1.43% | -0.86% | -3.54% | 37% |
| crypto/treasury | 893 | 275 | +0.13% | -0.20% | -0.04% | -1.62% | 40% |
| listing/compliance | 506 | 364 | -0.01% | -1.64% | -1.12% | -3.51% | 40% |
| guidance down | 137 | 118 | -1.14% | -1.33% | -0.10% | -0.22% | 48% |

## Which stocks move most (cells with 30+ events, furthest from their tag's average after shrinkage)

| Tag | Trait | Band | Measure | Events | Mean | Shrunk | Tag average |
|---|---|---|---|---|---|---|---|
| offering | own_history | big movers before (5%+) | x_d5 | 508 | -6.08% | -5.84% | -1.85% |
| offering | price | under $5 | x_d5 | 988 | -5.65% | -5.53% | -1.85% |
| offering | size | under $300m | x_d5 | 960 | -5.54% | -5.44% | -1.78% |
| ai/tech theme | price | under $5 | x_d5 | 1424 | -4.58% | -4.48% | -0.97% |
| ai/tech theme | size | under $300m | x_d5 | 1208 | -4.37% | -4.26% | -0.91% |
| ai/tech theme | traded_value | under $3m/day | x_d5 | 1415 | -4.15% | -4.03% | -0.97% |
| ai/tech theme | own_history | big movers before (5%+) | x_d5 | 788 | -4.23% | -4.00% | -0.97% |
| contract/deal | price | under $5 | x_d5 | 3092 | -3.60% | -3.55% | -0.70% |
| offering | traded_value | under $3m/day | x_d5 | 1258 | -4.79% | -4.70% | -1.89% |
| offering | run_up_20d | down 15%+ | x_d5 | 700 | -4.99% | -4.69% | -1.89% |
| contract/deal | size | under $300m | x_d5 | 2777 | -3.65% | -3.59% | -0.83% |
| reverse split | spy_trend | SPY below 20-day avg | x_d5 | 418 | -6.61% | -6.07% | -3.54% |
| contract/deal | own_history | big movers before (5%+) | x_d5 | 1804 | -3.35% | -3.23% | -0.70% |
| m&a | price | under $5 | x_d5 | 1272 | -3.65% | -3.52% | -1.07% |
| contract/deal | traded_value | under $3m/day | x_d5 | 3566 | -3.09% | -3.04% | -0.70% |
