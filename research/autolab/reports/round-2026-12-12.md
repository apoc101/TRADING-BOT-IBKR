# Research loop round, 2026-12-12

Project-wide count: 438 ideas and about 29,987 settings tested (276 ideas / 2382 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| friday_results_drift_long | main | FAIL | 1092 | +0.27% | - | nan | +0.02% | pass mark (+0.5%/trade net) |
| friday_results_drift_long | small | FAIL | 492 | +0.49% | - | nan | -0.36% | pass mark (+0.5%/trade net) |
| preannounce_drop_short | main | FAIL | 161 | -0.27% | - | nan | +0.04% | pass mark (+0.5%/trade net) |
| preannounce_drop_short | small | FAIL | 229 | -1.09% | - | nan | -0.27% | pass mark (+0.5%/trade net) |

## Detail

### friday_results_drift_long (main): FAIL
Web research (DellaVigna and Pollet 2009, 'Investor Inattention and Friday Earnings Announcements'). Results 8-K (item 2.02) known by a Friday close and the stock closed 5% or 10%+ up that Friday: buy Monday's open, hold 20 or 40 days. Reason: Friday news gets less attention, so the first reaction is smaller and more of the move comes later. Differs from the failed earnings-drift tests by using only low-attention days. Long-only.

By test year (trades, net/trade): 2021: 92 / -5.51%, 2022: 251 / -4.92%, 2023: 217 / +3.46%, 2024: 255 / +3.27%, 2025: 277 / +1.63%
3-slot ~£1k account: +1.3%/yr, +0.02%/week, worst fall -46%, 77 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.83% (41) · normal: +0.58% (546) · hot: -0.37% (495) |
| 20%+ movers (group heat) | cold: +3.03% (67) · normal: +1.03% (567) · hot: -1.08% (458) |
| Movers following through | fading: +1.38% (571) · running: -0.95% (521) |
| VIX | <20: +0.41% (640) · 20-30: +0.59% (425) · 30+: -8.02% (27*) |
| S&P trend | up: +1.20% (807) · down: -2.37% (285) |
| S&P volatility vs normal | quiet: +0.71% (353) · normal: -1.01% (561) · stormy: +3.44% (178) |

### friday_results_drift_long (small): FAIL
Web research (DellaVigna and Pollet 2009, 'Investor Inattention and Friday Earnings Announcements'). Results 8-K (item 2.02) known by a Friday close and the stock closed 5% or 10%+ up that Friday: buy Monday's open, hold 20 or 40 days. Reason: Friday news gets less attention, so the first reaction is smaller and more of the move comes later. Differs from the failed earnings-drift tests by using only low-attention days. Long-only.

By test year (trades, net/trade): 2021: 87 / +1.36%, 2022: 117 / -0.24%, 2023: 107 / +0.75%, 2024: 87 / +0.65%, 2025: 94 / +0.14%
3-slot ~£1k account: -17.0%/yr, -0.36%/week, worst fall -66%, 108 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.32% (15*) · normal: -0.59% (182) · hot: +1.43% (279) |
| 20%+ movers (group heat) | cold: +1.93% (10*) · normal: +1.48% (224) · hot: -0.43% (258) |
| Movers following through | fading: -0.71% (248) · running: +1.70% (244) |
| VIX | <20: +0.86% (291) · 20-30: -0.82% (187) · 30+: +10.23% (14*) |
| S&P trend | up: +0.63% (351) · down: +0.12% (141) |
| S&P volatility vs normal | quiet: -1.17% (157) · normal: +1.65% (254) · stormy: +0.04% (81) |

### preannounce_drop_short (main): FAIL
Academic research (Soffer, Thiagarajan and Walther 2000; Kasznik and Lev 1995 on pre-announcements). An out-of-cycle results 8-K (item 2.02 filed 15-45 sessions after the previous one, 5+ results filings so far) and the stock closed 5% or 10%+ down that day: short the next open, hold 10 or 20 days. Reason: companies warn early only when the news is bad and lasting, and the market under-reacts. Needs a margin account.

By test year (trades, net/trade): 2021: 36 / -0.64%, 2022: 30 / +3.62%, 2023: 24 / -0.72%, 2024: 26 / +2.85%, 2025: 45 / -4.13%
3-slot ~£1k account: +2.2%/yr, +0.04%/week, worst fall -45%, 100 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.94% (8*) · normal: +0.04% (75) · hot: -0.40% (75) |
| 20%+ movers (group heat) | cold: -0.40% (22*) · normal: -1.76% (87) · hot: +2.28% (52) |
| Movers following through | fading: -0.29% (95) · running: -0.24% (66) |
| VIX | <20: +1.74% (77) · 20-30: -1.68% (74) · 30+: -5.24% (10*) |
| S&P trend | up: +1.94% (114) · down: -5.63% (47) |
| S&P volatility vs normal | quiet: +1.43% (52) · normal: +0.55% (75) · stormy: -4.67% (34) |

### preannounce_drop_short (small): FAIL
Academic research (Soffer, Thiagarajan and Walther 2000; Kasznik and Lev 1995 on pre-announcements). An out-of-cycle results 8-K (item 2.02 filed 15-45 sessions after the previous one, 5+ results filings so far) and the stock closed 5% or 10%+ down that day: short the next open, hold 10 or 20 days. Reason: companies warn early only when the news is bad and lasting, and the market under-reacts. Needs a margin account.

By test year (trades, net/trade): 2021: 32 / -6.82%, 2022: 45 / -3.17%, 2023: 41 / +0.95%, 2024: 46 / +3.55%, 2025: 65 / -1.39%
3-slot ~£1k account: -13.1%/yr, -0.27%/week, worst fall -60%, 110 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.41% (3*) · normal: -2.45% (111) · hot: +0.23% (115) |
| 20%+ movers (group heat) | cold: -1.49% (19*) · normal: -0.86% (125) · hot: -1.34% (85) |
| Movers following through | fading: -1.59% (116) · running: -0.57% (113) |
| VIX | <20: +1.21% (132) · 20-30: -2.29% (66) · 30+: -8.30% (31) |
| S&P trend | up: +0.56% (162) · down: -5.07% (67) |
| S&P volatility vs normal | quiet: -1.82% (75) · normal: +0.99% (104) · stormy: -4.31% (50) |
