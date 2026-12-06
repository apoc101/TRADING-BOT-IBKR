# Research loop round, 2026-12-06

Project-wide count: 233 ideas and about 29,147 settings tested (76 ideas / 1581 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| si_cover_long | main | FAIL | 193 | -2.03% | - | nan | -0.36% | pass mark (+0.5%/trade net) |
| si_cover_long | small | FAIL | 180 | -0.23% | - | nan | -0.26% | pass mark (+0.5%/trade net) |
| dtc_short | main | FAIL | 2231 | -0.51% | - | nan | -0.16% | pass mark (+0.5%/trade net) |
| dtc_short | small | FAIL | 2155 | -1.74% | - | nan | -0.70% | pass mark (+0.5%/trade net) |
| russell_climbers_long | main | FAIL | 180 | +1.62% | +2.26% | 0.00 | -0.01% | too few out-of-sample trades |
| russell_climbers_long | small | FAIL | 270 | -4.05% | - | nan | -0.13% | pass mark (+0.5%/trade net) |

## Detail

### si_cover_long (main): FAIL
Backlog B010, new data (FINRA short interest, known only from its publication date): buy a heavily shorted stock (5% or 10%+ of shares) whose short interest just fell by a third or a half, the biggest 10 or 30 drops that day; hold 10 or 20 days. Shorts covering removes the overhang. Long-only.

By test year (trades, net/trade): 2021: 58 / -3.46%, 2022: 17 / -2.84%, 2023: 56 / -0.29%, 2024: 29 / -0.53%, 2025: 33 / -3.39%
3-slot ~£1k account: -16.9%/yr, -0.36%/week, worst fall -66%, 138 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.86% (86) · normal: -2.27% (83) · hot: +6.14% (19*) |
| 20%+ movers (group heat) | cold: -0.20% (42) · normal: -2.86% (88) · hot: -2.11% (63) |
| Movers following through | fading: -2.20% (79) · running: -1.92% (114) |
| VIX | <20: -1.99% (114) · 20-30: -3.49% (66) · 30+: +4.91% (13*) |
| S&P trend | up: -1.98% (167) · down: -2.37% (26*) |
| S&P volatility vs normal | quiet: -1.92% (110) · normal: -0.22% (65) · stormy: -9.27% (18*) |

### si_cover_long (small): FAIL
Backlog B010, new data (FINRA short interest, known only from its publication date): buy a heavily shorted stock (5% or 10%+ of shares) whose short interest just fell by a third or a half, the biggest 10 or 30 drops that day; hold 10 or 20 days. Shorts covering removes the overhang. Long-only.

By test year (trades, net/trade): 2021: 76 / -0.21%, 2022: 40 / -3.68%, 2023: 13 / -4.75%, 2024: 25 / +6.91%, 2025: 26 / +0.38%
3-slot ~£1k account: -12.5%/yr, -0.26%/week, worst fall -71%, 132 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (95) · normal: -0.56% (67) · hot: -2.77% (13*) |
| 20%+ movers (group heat) | cold: -5.65% (32) · normal: -0.68% (88) · hot: +3.31% (60) |
| Movers following through | fading: -2.48% (92) · running: +2.12% (88) |
| VIX | <20: +0.52% (100) · 20-30: -2.48% (68) · 30+: +6.24% (12*) |
| S&P trend | up: +0.35% (145) · down: -2.63% (35) |
| S&P volatility vs normal | quiet: +0.95% (79) · normal: -0.15% (91) · stormy: -10.33% (10*) |

### dtc_short (main): FAIL
Backlog B010, new data: on short-interest publication days, short the 10 or 30 stocks with the most days to cover (5 or 10+); hold 10 or 20 days. Crowded shorts tend to be right. Needs a margin account.

By test year (trades, net/trade): 2021: 477 / +0.15%, 2022: 459 / +1.85%, 2023: 441 / -1.11%, 2024: 436 / -1.24%, 2025: 418 / -2.46%
3-slot ~£1k account: -8.0%/yr, -0.16%/week, worst fall -58%, 168 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.52% (954) · normal: -0.19% (1099) · hot: -2.91% (169) |
| 20%+ movers (group heat) | cold: -0.34% (609) · normal: -0.28% (1077) · hot: -1.15% (545) |
| Movers following through | fading: -0.05% (1046) · running: -0.91% (1185) |
| VIX | <20: -0.93% (1422) · 20-30: +0.88% (675) · 30+: -3.06% (134) |
| S&P trend | up: -0.66% (1718) · down: +0.00% (513) |
| S&P volatility vs normal | quiet: +0.29% (822) · normal: -0.69% (1138) · stormy: -2.17% (271) |

### dtc_short (small): FAIL
Backlog B010, new data: on short-interest publication days, short the 10 or 30 stocks with the most days to cover (5 or 10+); hold 10 or 20 days. Crowded shorts tend to be right. Needs a margin account.

By test year (trades, net/trade): 2021: 442 / -1.46%, 2022: 440 / +0.32%, 2023: 457 / -2.02%, 2024: 429 / -0.68%, 2025: 387 / -5.27%
3-slot ~£1k account: -30.5%/yr, -0.70%/week, worst fall -84%, 164 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.53% (986) · normal: -1.82% (1034) · hot: -3.01% (106) |
| 20%+ movers (group heat) | cold: -1.96% (610) · normal: -0.96% (1039) · hot: -3.08% (506) |
| Movers following through | fading: -0.79% (1017) · running: -2.59% (1138) |
| VIX | <20: -1.51% (1373) · 20-30: -1.60% (665) · 30+: -5.29% (117) |
| S&P trend | up: -1.89% (1671) · down: -1.23% (484) |
| S&P volatility vs normal | quiet: -1.30% (814) · normal: -1.76% (1089) · stormy: -3.07% (252) |

### russell_climbers_long (main): FAIL
Backlog B002: about 4 weeks before the June Russell reconstitution, buy the 30 or 60 small stocks with the biggest 12-month gain (likely index additions facing forced buying); sell on the day (20 sessions). Long-only.

By test year (trades, net/trade): 2021: 30 / +9.58%, 2022: 30 / -17.55%, 2023: 30 / +1.34%, 2024: 30 / -5.65%, 2025: 60 / +10.99%
3-slot ~£1k account: -0.3%/yr, -0.01%/week, worst fall -24%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.73% (100) · normal: -4.93% (68) · hot: +12.76% (12*) |
| 20%+ movers (group heat) | cold: -17.55% (30) · normal: +1.76% (90) · hot: +10.99% (60) |
| Movers following through | fading: +10.99% (60) · running: -3.07% (120) |
| VIX | <20: +5.45% (150) · 20-30: -17.55% (30) · 30+: n/a (0) |
| S&P trend | up: +5.45% (150) · down: -17.55% (30) |
| S&P volatility vs normal | quiet: +1.34% (30) · normal: +6.48% (120) · stormy: -17.55% (30) |

### russell_climbers_long (small): FAIL
Backlog B002: about 4 weeks before the June Russell reconstitution, buy the 30 or 60 small stocks with the biggest 12-month gain (likely index additions facing forced buying); sell on the day (20 sessions). Long-only.

By test year (trades, net/trade): 2021: 30 / -2.85%, 2022: 60 / -14.37%, 2023: 60 / +0.71%, 2024: 60 / -6.42%, 2025: 60 / +3.28%
3-slot ~£1k account: -6.5%/yr, -0.13%/week, worst fall -29%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.54% (143) · normal: -9.08% (111) · hot: -0.49% (16*) |
| 20%+ movers (group heat) | cold: -14.37% (60) · normal: -2.85% (150) · hot: +3.28% (60) |
| Movers following through | fading: +3.28% (60) · running: -6.14% (210) |
| VIX | <20: -1.10% (210) · 20-30: -14.37% (60) · 30+: n/a (0) |
| S&P trend | up: -1.10% (210) · down: -14.37% (60) |
| S&P volatility vs normal | quiet: +0.71% (60) · normal: -1.82% (150) · stormy: -14.37% (60) |
