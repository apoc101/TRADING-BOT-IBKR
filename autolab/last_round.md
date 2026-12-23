# Research loop round, 2026-12-23

Project-wide count: 678 ideas and about 31,738 settings tested (421 ideas / 3089 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| opportunistic_insider_buy_long | main | FAIL | 2172 | +0.56% | +0.24% | 0.04 | +0.20% | not steady across years |
| opportunistic_insider_buy_long | small | FAIL | 2006 | +0.42% | - | nan | +0.16% | pass mark (+0.5%/trade net) |
| insider_cluster_allyears_long | main | FAIL | 608 | +0.53% | +0.34% | 0.02 | +0.13% | not steady across years |
| insider_cluster_allyears_long | small | FAIL | 622 | -0.16% | - | nan | -0.27% | pass mark (+0.5%/trade net) |
| insider_crowded_allyears_long | main | FAIL | 555 | +0.01% | - | nan | -0.11% | pass mark (+0.5%/trade net) |
| insider_crowded_allyears_long | small | FAIL | 362 | -0.85% | - | nan | -0.50% | pass mark (+0.5%/trade net) |
| insider_big_bite_allyears_long | main | FAIL | 181 | +0.33% | - | nan | +0.05% | pass mark (+0.5%/trade net) |
| insider_big_bite_allyears_long | small | FAIL | 563 | -0.49% | - | nan | +0.33% | pass mark (+0.5%/trade net) |
| insider_after_offering_allyears_long | main | FAIL | 181 | +1.95% | +1.41% | 0.00 | -0.18% | too few out-of-sample trades |
| insider_after_offering_allyears_long | small | FAIL | 183 | +0.00% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| insider_sell_cluster_allyears_short | main | FAIL | 652 | +1.42% | -0.15% | 0.03 | -0.23% | not steady across years |
| insider_sell_cluster_allyears_short | small | FAIL | 290 | -0.72% | - | nan | -0.27% | pass mark (+0.5%/trade net) |

## Detail

### opportunistic_insider_buy_long (main): FAIL
GitHub sweep G2026-12-23-1 (bagoldbe/form4lab is_routine flag; Cohen, Malloy and Pomorski 2012). Buy the session after a company's first open-market insider purchase filing in 60 sessions (no 10b5-1 plan, value $0+ or $100k+) when its insiders are NOT routine buyers (no buy filings in that calendar month in each of the last 3 years); hold 5, 10 or 20 days. Reason: routine, calendar-driven insider buying carries no information; the published return is all in the opportunistic trades, which our earlier insider families mixed in. Company-level proxy for the per-insider rule. Long-only.

By test year (trades, net/trade): 2021: 438 / -0.46%, 2022: 487 / -0.96%, 2023: 383 / +2.28%, 2024: 353 / +1.52%, 2025: 511 / +0.94%
3-slot ~£1k account: +10.7%/yr, +0.20%/week, worst fall -40%, 179 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.14% (438) · normal: +0.19% (1071) · hot: +0.18% (630) |
| 20%+ movers (group heat) | cold: +1.96% (304) · normal: +0.28% (1064) · hot: +0.41% (804) |
| Movers following through | fading: +1.00% (1213) · running: +0.01% (959) |
| VIX | <20: +0.43% (1226) · 20-30: +0.09% (802) · 30+: +4.29% (144) |
| S&P trend | up: +0.69% (1648) · down: +0.18% (524) |
| S&P volatility vs normal | quiet: +0.07% (734) · normal: +1.12% (1036) · stormy: +0.02% (402) |

### opportunistic_insider_buy_long (small): FAIL
GitHub sweep G2026-12-23-1 (bagoldbe/form4lab is_routine flag; Cohen, Malloy and Pomorski 2012). Buy the session after a company's first open-market insider purchase filing in 60 sessions (no 10b5-1 plan, value $0+ or $100k+) when its insiders are NOT routine buyers (no buy filings in that calendar month in each of the last 3 years); hold 5, 10 or 20 days. Reason: routine, calendar-driven insider buying carries no information; the published return is all in the opportunistic trades, which our earlier insider families mixed in. Company-level proxy for the per-insider rule. Long-only.

By test year (trades, net/trade): 2021: 331 / -0.44%, 2022: 330 / -1.17%, 2023: 472 / +1.50%, 2024: 431 / +0.74%, 2025: 442 / +0.77%
3-slot ~£1k account: +8.8%/yr, +0.16%/week, worst fall -47%, 178 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.12% (447) · normal: +0.68% (971) · hot: +0.38% (532) |
| 20%+ movers (group heat) | cold: +1.08% (303) · normal: +0.56% (1052) · hot: -0.12% (651) |
| Movers following through | fading: +0.46% (1127) · running: +0.35% (879) |
| VIX | <20: +0.38% (1257) · 20-30: -0.53% (634) · 30+: +5.96% (115) |
| S&P trend | up: +0.64% (1601) · down: -0.45% (405) |
| S&P volatility vs normal | quiet: +0.11% (738) · normal: +1.14% (953) · stormy: -1.07% (315) |

### insider_cluster_allyears_long (main): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_cluster_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: 3 or 5+ open-market insider buy filings in 10 or 20 sessions; buy the session after the filing that completes the cluster; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 149 / +0.43%, 2022: 183 / -2.25%, 2023: 135 / +3.35%, 2024: 61 / -0.78%, 2025: 80 / +3.29%
3-slot ~£1k account: +6.8%/yr, +0.13%/week, worst fall -35%, 147 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.31% (123) · normal: +0.98% (291) · hot: -0.20% (178) |
| 20%+ movers (group heat) | cold: +0.67% (104) · normal: +0.32% (336) · hot: +0.86% (168) |
| Movers following through | fading: +1.92% (326) · running: -1.08% (282) |
| VIX | <20: -0.24% (298) · 20-30: +0.98% (263) · 30+: +2.85% (47) |
| S&P trend | up: +0.87% (425) · down: -0.26% (183) |
| S&P volatility vs normal | quiet: +1.18% (211) · normal: +0.38% (274) · stormy: -0.28% (123) |

### insider_cluster_allyears_long (small): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_cluster_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: 3 or 5+ open-market insider buy filings in 10 or 20 sessions; buy the session after the filing that completes the cluster; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 80 / -2.53%, 2022: 94 / -5.12%, 2023: 179 / +0.94%, 2024: 120 / +1.11%, 2025: 149 / +1.91%
3-slot ~£1k account: -13.2%/yr, -0.27%/week, worst fall -70%, 125 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.72% (122) · normal: -1.19% (288) · hot: -0.11% (179) |
| 20%+ movers (group heat) | cold: -0.93% (97) · normal: -1.37% (346) · hot: +2.61% (179) |
| Movers following through | fading: -1.51% (323) · running: +1.30% (299) |
| VIX | <20: -0.19% (388) · 20-30: +0.44% (210) · 30+: -4.89% (24*) |
| S&P trend | up: +0.74% (490) · down: -3.50% (132) |
| S&P volatility vs normal | quiet: -0.87% (219) · normal: +1.25% (302) · stormy: -2.81% (101) |

### insider_crowded_allyears_long (main): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_crowded_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: an open-market insider buy in a stock with short interest of 10%+ or 20%+ of its shares; hold 10 or 20 days. Long-only.

By test year (trades, net/trade): 2021: 85 / -1.58%, 2022: 91 / -2.38%, 2023: 111 / +2.13%, 2024: 113 / +2.04%, 2025: 155 / -0.71%
3-slot ~£1k account: -5.3%/yr, -0.11%/week, worst fall -46%, 157 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (115) · normal: -0.34% (304) · hot: -1.01% (134) |
| 20%+ movers (group heat) | cold: +2.16% (69) · normal: -1.06% (290) · hot: +0.84% (196) |
| Movers following through | fading: +1.08% (305) · running: -1.29% (250) |
| VIX | <20: -0.68% (345) · 20-30: +0.38% (172) · 30+: +4.61% (38) |
| S&P trend | up: -0.21% (446) · down: +0.93% (109) |
| S&P volatility vs normal | quiet: -1.05% (197) · normal: +1.33% (272) · stormy: -1.72% (86) |

### insider_crowded_allyears_long (small): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_crowded_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: an open-market insider buy in a stock with short interest of 10%+ or 20%+ of its shares; hold 10 or 20 days. Long-only.

By test year (trades, net/trade): 2021: 57 / -1.28%, 2022: 72 / -3.62%, 2023: 60 / -2.00%, 2024: 91 / -0.89%, 2025: 82 / +2.75%
3-slot ~£1k account: -23.0%/yr, -0.50%/week, worst fall -83%, 175 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (92) · normal: -1.27% (180) · hot: -0.08% (85) |
| 20%+ movers (group heat) | cold: +0.89% (50) · normal: -2.51% (188) · hot: +0.95% (124) |
| Movers following through | fading: -1.48% (182) · running: -0.22% (180) |
| VIX | <20: -0.36% (237) · 20-30: -1.88% (102) · 30+: -1.38% (23*) |
| S&P trend | up: -0.65% (286) · down: -1.61% (76) |
| S&P volatility vs normal | quiet: -1.05% (123) · normal: +0.67% (179) · stormy: -5.00% (60) |

### insider_big_bite_allyears_long (main): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_big_bite_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: buy the session after open-market insider buying worth 0.1%+ or 0.5%+ of the company's market value; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 53 / -1.11%, 2022: 44 / +2.20%, 2023: 24 / -1.29%, 2024: 26 / -1.57%, 2025: 34 / +2.76%
3-slot ~£1k account: +2.6%/yr, +0.05%/week, worst fall -39%, 106 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.47% (45) · normal: -2.50% (79) · hot: -1.84% (51) |
| 20%+ movers (group heat) | cold: -3.12% (23*) · normal: +1.80% (101) · hot: -0.88% (57) |
| Movers following through | fading: -0.30% (99) · running: +1.09% (82) |
| VIX | <20: +0.03% (93) · 20-30: +0.08% (73) · 30+: +3.48% (15*) |
| S&P trend | up: -0.39% (137) · down: +2.57% (44) |
| S&P volatility vs normal | quiet: +0.21% (73) · normal: -0.88% (80) · stormy: +4.11% (28*) |

### insider_big_bite_allyears_long (small): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_big_bite_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: buy the session after open-market insider buying worth 0.1%+ or 0.5%+ of the company's market value; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 131 / -5.75%, 2022: 123 / -1.17%, 2023: 109 / +3.42%, 2024: 100 / -1.55%, 2025: 100 / +4.01%
3-slot ~£1k account: +18.9%/yr, +0.33%/week, worst fall -43%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.02% (105) · normal: +1.28% (257) · hot: -0.16% (176) |
| 20%+ movers (group heat) | cold: +5.33% (89) · normal: -1.42% (294) · hot: -1.85% (180) |
| Movers following through | fading: -0.88% (314) · running: -0.00% (249) |
| VIX | <20: -1.61% (331) · 20-30: +0.84% (192) · 30+: +2.30% (40) |
| S&P trend | up: -1.72% (432) · down: +3.56% (131) |
| S&P volatility vs normal | quiet: -3.13% (196) · normal: +1.20% (269) · stormy: +0.15% (98) |

### insider_after_offering_allyears_long (main): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_after_offering_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: buy the session after an open-market insider buy that follows the company's own share offering (424B5) by 10 or 20 sessions; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 39 / +1.34%, 2022: 29 / -4.61%, 2023: 35 / +2.72%, 2024: 27 / -1.20%, 2025: 51 / +7.29%
3-slot ~£1k account: -8.7%/yr, -0.18%/week, worst fall -51%, 71 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.09% (46) · normal: +2.33% (100) · hot: +3.30% (35) |
| 20%+ movers (group heat) | cold: +1.39% (25*) · normal: +1.18% (104) · hot: +3.75% (52) |
| Movers following through | fading: +3.51% (113) · running: -0.64% (68) |
| VIX | <20: +1.46% (105) · 20-30: +3.22% (67) · 30+: -1.76% (9*) |
| S&P trend | up: +1.95% (142) · down: +1.93% (39) |
| S&P volatility vs normal | quiet: +1.92% (69) · normal: +1.94% (88) · stormy: +2.10% (24*) |

### insider_after_offering_allyears_long (small): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_after_offering_long. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: buy the session after an open-market insider buy that follows the company's own share offering (424B5) by 10 or 20 sessions; hold 20 or 40 days. Long-only.

By test year (trades, net/trade): 2021: 59 / -7.85%, 2022: 33 / +1.72%, 2023: 30 / -0.66%, 2024: 38 / +2.63%, 2025: 23 / +14.22%
3-slot ~£1k account: +1.8%/yr, +0.03%/week, worst fall -41%, 75 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.15% (39) · normal: -3.65% (87) · hot: +3.26% (55) |
| 20%+ movers (group heat) | cold: +8.55% (22*) · normal: -0.97% (112) · hot: -1.60% (49) |
| Movers following through | fading: +0.27% (106) · running: -0.37% (77) |
| VIX | <20: +0.28% (114) · 20-30: -1.89% (60) · 30+: +9.19% (9*) |
| S&P trend | up: -1.15% (152) · down: +5.65% (31) |
| S&P volatility vs normal | quiet: -4.33% (74) · normal: +3.41% (86) · stormy: +1.20% (23*) |

### insider_sell_cluster_allyears_short (main): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_sell_cluster_short. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: 3 or 5 open-market insider sale filings (no plan trades) in 10 sessions at a stock up 30%+ in 60 sessions; short the next session; hold 10 or 20 days.

By test year (trades, net/trade): 2021: 297 / +2.60%, 2022: 99 / +2.75%, 2023: 95 / -1.30%, 2024: 91 / +2.11%, 2025: 70 / -2.64%
3-slot ~£1k account: -11.3%/yr, -0.23%/week, worst fall -60%, 138 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.03% (268) · normal: +2.93% (269) · hot: +0.97% (108) |
| 20%+ movers (group heat) | cold: -3.53% (61) · normal: +1.56% (287) · hot: +2.29% (304) |
| Movers following through | fading: +2.07% (353) · running: +0.65% (299) |
| VIX | <20: +2.36% (382) · 20-30: +0.75% (238) · 30+: -4.69% (32) |
| S&P trend | up: +1.29% (556) · down: +2.19% (96) |
| S&P volatility vs normal | quiet: +0.65% (374) · normal: +3.24% (242) · stormy: -2.78% (36) |

### insider_sell_cluster_allyears_short (small): FAIL
CORRECTED RE-TEST (23 Dec 2026) of insider_sell_cluster_short. The first test kept only insider filings with an empty 10b5-1 plan box, and the box is filled in on every Form 4 from April 2023, so it saw no filings after March 2023 and had no trades in 2024 or 2025. Same rule, same settings, now with every year's filings (plan trades still left out). Rule: 3 or 5 open-market insider sale filings (no plan trades) in 10 sessions at a stock up 30%+ in 60 sessions; short the next session; hold 10 or 20 days.

By test year (trades, net/trade): 2021: 125 / -1.10%, 2022: 54 / +2.78%, 2023: 45 / -0.34%, 2024: 43 / -5.61%, 2025: 23 / +1.53%
3-slot ~£1k account: -13.1%/yr, -0.27%/week, worst fall -70%, 167 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.12% (128) · normal: -0.37% (122) · hot: -5.06% (37) |
| 20%+ movers (group heat) | cold: -1.46% (36) · normal: +1.11% (126) · hot: -2.31% (128) |
| Movers following through | fading: +0.03% (173) · running: -1.82% (117) |
| VIX | <20: -0.07% (165) · 20-30: -1.05% (119) · 30+: -11.95% (6*) |
| S&P trend | up: -1.13% (240) · down: +1.27% (50) |
| S&P volatility vs normal | quiet: -1.92% (148) · normal: +0.49% (127) · stormy: +0.93% (15*) |
