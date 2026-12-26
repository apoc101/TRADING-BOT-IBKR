# Research loop round, 2026-12-26

Project-wide count: 704 ideas and about 31,884 settings tested (447 ideas / 3235 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| follow_through_noholiday_long | main | FAIL | 2728 | -0.24% | - | nan | -0.21% | pass mark (+0.5%/trade net) |
| follow_through_noholiday_long | small | FAIL | 2943 | -0.89% | - | nan | -0.16% | pass mark (+0.5%/trade net) |
| gap_hold_noholiday_long | main | FAIL | 143 | +2.14% | +0.43% | 0.00 | +0.23% | too few out-of-sample trades |
| gap_hold_noholiday_long | small | FAIL | 971 | -0.38% | - | nan | -0.54% | pass mark (+0.5%/trade net) |
| gap_hold_follow_noholiday_long | main | FAIL | 171 | -1.53% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| gap_hold_follow_noholiday_long | small | FAIL | 80 | +1.32% | +0.06% | 0.00 | +0.08% | too few out-of-sample trades |

## Detail

### follow_through_noholiday_long (main): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The follow_through_long rule with one pre-set condition: no entry in holiday tape. Reason given: thin holiday volume leaves movers without follow-on buyers. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 434 / -0.39%, 2022: 1067 / -0.70%, 2023: 358 / -0.03%, 2024: 391 / -0.08%, 2025: 478 / +0.66%
3-slot ~£1k account: -10.4%/yr, -0.21%/week, worst fall -63%, 322 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.41% (188) · normal: -0.06% (1279) · hot: -0.09% (1144) |
| 20%+ movers (group heat) | cold: +1.00% (306) · normal: -1.31% (1362) · hot: +0.79% (1060) |
| Movers following through | fading: +0.29% (154) · running: -0.27% (2574) |
| VIX | <20: -0.58% (1390) · 20-30: +0.89% (1168) · 30+: -5.18% (170) |
| S&P trend | up: -0.55% (1717) · down: +0.29% (1011) |
| S&P volatility vs normal | quiet: +0.07% (752) · normal: -0.27% (1198) · stormy: -0.48% (778) |

### follow_through_noholiday_long (small): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The follow_through_long rule with one pre-set condition: no entry in holiday tape. Reason given: thin holiday volume leaves movers without follow-on buyers. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 486 / -1.46%, 2022: 1105 / -1.39%, 2023: 479 / +0.11%, 2024: 473 / -0.00%, 2025: 400 / -1.06%
3-slot ~£1k account: -8.2%/yr, -0.16%/week, worst fall -69%, 335 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.46% (214) · normal: -0.88% (1465) · hot: -0.74% (1085) |
| 20%+ movers (group heat) | cold: +0.63% (369) · normal: -1.16% (1590) · hot: -1.02% (984) |
| Movers following through | fading: -0.72% (196) · running: -0.90% (2747) |
| VIX | <20: -0.49% (1549) · 20-30: -0.83% (1202) · 30+: -4.48% (192) |
| S&P trend | up: -0.96% (1826) · down: -0.78% (1117) |
| S&P volatility vs normal | quiet: -0.71% (868) · normal: -0.62% (1319) · stormy: -1.56% (756) |

### gap_hold_noholiday_long (main): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_long rule with one pre-set condition: no entry in holiday tape. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 23 / +5.84%, 2022: 34 / -0.76%, 2023: 27 / +1.29%, 2024: 33 / +3.80%, 2025: 26 / +1.46%
3-slot ~£1k account: +12.7%/yr, +0.23%/week, worst fall -28%, 106 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +46.33% (1*) · normal: +8.67% (5*) · hot: +1.80% (134) |
| 20%+ movers (group heat) | cold: +1.37% (10*) · normal: +1.95% (53) · hot: +2.37% (80) |
| Movers following through | fading: -0.50% (68) · running: +4.54% (75) |
| VIX | <20: +1.89% (79) · 20-30: +2.95% (55) · 30+: -0.52% (9*) |
| S&P trend | up: +1.97% (102) · down: +2.57% (41) |
| S&P volatility vs normal | quiet: -0.76% (56) · normal: +5.31% (58) · stormy: +1.42% (29*) |

### gap_hold_noholiday_long (small): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_long rule with one pre-set condition: no entry in holiday tape. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 226 / -2.96%, 2022: 130 / -1.89%, 2023: 194 / +0.98%, 2024: 295 / -0.27%, 2025: 126 / +3.46%
3-slot ~£1k account: -24.5%/yr, -0.54%/week, worst fall -84%, 188 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -7.90% (16*) · normal: +0.66% (192) · hot: -0.51% (729) |
| 20%+ movers (group heat) | cold: -1.15% (67) · normal: +0.44% (460) · hot: -1.11% (444) |
| Movers following through | fading: -1.42% (549) · running: +0.97% (422) |
| VIX | <20: -0.44% (678) · 20-30: -0.68% (258) · 30+: +2.99% (35) |
| S&P trend | up: -0.81% (809) · down: +1.76% (162) |
| S&P volatility vs normal | quiet: -0.70% (360) · normal: -0.53% (514) · stormy: +1.64% (97) |

### gap_hold_follow_noholiday_long (main): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_follow_long rule with one pre-set condition: no entry in holiday tape. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 106 / -3.58%, 2022: 27 / -3.00%, 2023: 15 / +4.62%, 2024: 14 / -0.15%, 2025: 9 / +14.48%
3-slot ~£1k account: -3.0%/yr, -0.06%/week, worst fall -54%, 100 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.05% (4*) · normal: -4.23% (40) · hot: -0.76% (120) |
| 20%+ movers (group heat) | cold: +1.50% (9*) · normal: -0.10% (63) · hot: -2.72% (99) |
| Movers following through | fading: n/a (0) · running: -1.53% (171) |
| VIX | <20: -2.76% (88) · 20-30: +0.51% (76) · 30+: -8.34% (7*) |
| S&P trend | up: -2.34% (138) · down: +1.84% (33) |
| S&P volatility vs normal | quiet: -3.30% (85) · normal: -0.00% (64) · stormy: +0.85% (22*) |

### gap_hold_follow_noholiday_long (small): FAIL
Weekly study inbox W2026-12-25-1 (holiday-tape band: the 2 sessions before and after a US market holiday or early close). The gap_hold_follow_long rule with one pre-set condition: no entry in holiday tape. Counts as new trials. Long-only.

By test year (trades, net/trade): 2021: 13 / -3.82%, 2022: 16 / -0.89%, 2023: 16 / +9.21%, 2024: 16 / +5.81%, 2025: 19 / -3.71%
3-slot ~£1k account: +4.0%/yr, +0.08%/week, worst fall -32%, 73 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.47% (1*) · normal: -10.54% (1*) · hot: +1.78% (77) |
| 20%+ movers (group heat) | cold: -5.48% (4*) · normal: +5.32% (40) · hot: -2.36% (36) |
| Movers following through | fading: n/a (0) · running: +1.32% (80) |
| VIX | <20: +3.66% (45) · 20-30: -1.15% (33) · 30+: -10.51% (2*) |
| S&P trend | up: +2.82% (53) · down: -1.61% (27*) |
| S&P volatility vs normal | quiet: +5.81% (27*) · normal: -0.17% (37) · stormy: -2.80% (16*) |
