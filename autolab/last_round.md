# Research loop round, 2026-12-11

Project-wide count: 415 ideas and about 29,885 settings tested (258 ideas / 2319 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| earn_gapup_from_low_long | main | FAIL | 275 | +1.78% | +0.82% | 0.00 | -0.22% | too few out-of-sample trades |
| earn_gapup_from_low_long | small | FAIL | 222 | +4.78% | +4.64% | 0.00 | -0.21% | too few out-of-sample trades |
| close_spike_nonews_short | main | FAIL | 90 | +0.28% | - | nan | -0.05% | pass mark (+0.5%/trade net) |
| close_spike_nonews_short | small | FAIL | 97 | -0.13% | - | nan | -0.10% | pass mark (+0.5%/trade net) |

## Detail

### earn_gapup_from_low_long (main): FAIL
SEC 8-K store. On a results day (item 2.02) a stock trading within 10% of its 1-year low gaps up 5% or 10%+ and closes above the open: buy the next open, hold 20 or 60 days. Reason: a first good report from the lows starts a turnaround that analysts price slowly; risk: dead-cat bounce. Long-only.

By test year (trades, net/trade): 2021: 12 / -10.26%, 2022: 97 / +2.46%, 2023: 48 / +4.30%, 2024: 43 / -0.23%, 2025: 75 / +2.37%
3-slot ~£1k account: -10.8%/yr, -0.22%/week, worst fall -50%, 82 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: +2.82% (74) · hot: +1.40% (201) |
| 20%+ movers (group heat) | cold: +3.13% (51) · normal: +2.18% (125) · hot: +0.58% (99) |
| Movers following through | fading: +2.23% (124) · running: +1.41% (151) |
| VIX | <20: +1.11% (135) · 20-30: +1.55% (119) · 30+: +7.44% (21*) |
| S&P trend | up: +0.28% (166) · down: +4.06% (109) |
| S&P volatility vs normal | quiet: -0.84% (51) · normal: +2.10% (143) · stormy: +2.87% (81) |

### earn_gapup_from_low_long (small): FAIL
SEC 8-K store. On a results day (item 2.02) a stock trading within 10% of its 1-year low gaps up 5% or 10%+ and closes above the open: buy the next open, hold 20 or 60 days. Reason: a first good report from the lows starts a turnaround that analysts price slowly; risk: dead-cat bounce. Long-only.

By test year (trades, net/trade): 2021: 9 / -13.92%, 2022: 55 / +4.26%, 2023: 53 / +9.23%, 2024: 44 / -2.53%, 2025: 61 / +9.41%
3-slot ~£1k account: -10.4%/yr, -0.21%/week, worst fall -67%, 48 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: +7.06% (54) · hot: +4.05% (168) |
| 20%+ movers (group heat) | cold: +6.97% (30) · normal: +0.77% (103) · hot: +8.69% (89) |
| Movers following through | fading: +6.11% (101) · running: +3.67% (121) |
| VIX | <20: +3.07% (123) · 20-30: +7.57% (82) · 30+: +3.68% (17*) |
| S&P trend | up: +3.32% (145) · down: +7.53% (77) |
| S&P volatility vs normal | quiet: +14.69% (42) · normal: +2.80% (134) · stormy: +1.49% (46) |

### close_spike_nonews_short (main): FAIL
SEC 8-K store plus price. A stock jumps 20% or 40%+ on 5x volume and closes near the high with no 8-K that day or the day before (and not already a 20-day runner): short the next open, hold 3 or 10 days. Reason: news-less closing ramps in thin stocks are promotion or squeezes that give back; risk: news lands later. Needs a margin account.

By test year (trades, net/trade): 2021: 19 / +4.92%, 2022: 17 / +1.35%, 2023: 15 / +1.27%, 2024: 12 / -8.19%, 2025: 27 / -0.46%
3-slot ~£1k account: -2.4%/yr, -0.05%/week, worst fall -37%, 85 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +9.76% (4*) · normal: +3.60% (20*) · hot: -1.46% (65) |
| 20%+ movers (group heat) | cold: -2.87% (18*) · normal: +4.09% (39) · hot: -2.51% (33) |
| Movers following through | fading: +2.66% (34) · running: -1.17% (56) |
| VIX | <20: -0.04% (59) · 20-30: -0.65% (26*) · 30+: +8.84% (5*) |
| S&P trend | up: -0.11% (76) · down: +2.36% (14*) |
| S&P volatility vs normal | quiet: +1.10% (40) · normal: -1.17% (35) · stormy: +1.45% (15*) |

### close_spike_nonews_short (small): FAIL
SEC 8-K store plus price. A stock jumps 20% or 40%+ on 5x volume and closes near the high with no 8-K that day or the day before (and not already a 20-day runner): short the next open, hold 3 or 10 days. Reason: news-less closing ramps in thin stocks are promotion or squeezes that give back; risk: news lands later. Needs a margin account.

By test year (trades, net/trade): 2021: 39 / +4.30%, 2022: 12 / -2.20%, 2023: 14 / -5.37%, 2024: 11 / -2.35%, 2025: 21 / -2.50%
3-slot ~£1k account: -5.3%/yr, -0.10%/week, worst fall -50%, 91 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.41% (4*) · normal: +2.98% (14*) · hot: -1.55% (74) |
| 20%+ movers (group heat) | cold: -5.86% (17*) · normal: +0.64% (51) · hot: +1.88% (29*) |
| Movers following through | fading: -1.23% (44) · running: +0.79% (53) |
| VIX | <20: +0.83% (66) · 20-30: -3.06% (24*) · 30+: +0.87% (7*) |
| S&P trend | up: +0.11% (82) · down: -1.43% (15*) |
| S&P volatility vs normal | quiet: +0.26% (50) · normal: -1.01% (37) · stormy: +1.22% (10*) |
