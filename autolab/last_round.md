# Research loop round, 2026-12-25

Project-wide count: 690 ideas and about 31,780 settings tested (433 ideas / 3131 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| meeting_runup_long | main | FAIL | 1103 | -0.06% | - | nan | -0.12% | pass mark (+0.5%/trade net) |
| meeting_runup_long | small | FAIL | 450 | -1.11% | - | nan | -0.10% | pass mark (+0.5%/trade net) |
| friday_evening_8k_short | main | FAIL | 184 | -1.18% | - | nan | -0.07% | pass mark (+0.5%/trade net) |
| friday_evening_8k_short | small | FAIL | 216 | -1.04% | - | nan | -0.15% | pass mark (+0.5%/trade net) |

## Detail

### meeting_runup_long (main): FAIL
SEC 8-K store plus web research (Dimitrov and Jain 2011, 'It's showtime: do managers report better news before annual shareholder meetings?'). Buy a poor performer (12-month return in the worst 10% or 20% of its tier) 40 sessions before its annual meeting is due, the meeting being expected a year after last year's vote-results filing (8-K item 5.07); hold 20 or 40 days. Reason given: managers facing unhappy holders time good news ahead of the meeting. Long-only.

By test year (trades, net/trade): 2021: 138 / +0.89%, 2022: 120 / -12.18%, 2023: 250 / +0.32%, 2024: 292 / +1.26%, 2025: 303 / +2.73%
3-slot ~£1k account: -6.2%/yr, -0.12%/week, worst fall -52%, 118 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.28% (424) · normal: -1.74% (543) · hot: +5.61% (136) |
| 20%+ movers (group heat) | cold: +3.52% (208) · normal: -1.92% (665) · hot: +2.11% (230) |
| Movers following through | fading: -0.92% (621) · running: +1.05% (482) |
| VIX | <20: -1.72% (677) · 20-30: -0.71% (338) · 30+: +15.30% (88) |
| S&P trend | up: -0.97% (808) · down: +2.45% (295) |
| S&P volatility vs normal | quiet: +0.54% (294) · normal: -2.92% (545) · stormy: +5.19% (264) |

### meeting_runup_long (small): FAIL
SEC 8-K store plus web research (Dimitrov and Jain 2011, 'It's showtime: do managers report better news before annual shareholder meetings?'). Buy a poor performer (12-month return in the worst 10% or 20% of its tier) 40 sessions before its annual meeting is due, the meeting being expected a year after last year's vote-results filing (8-K item 5.07); hold 20 or 40 days. Reason given: managers facing unhappy holders time good news ahead of the meeting. Long-only.

By test year (trades, net/trade): 2021: 76 / -0.02%, 2022: 90 / -11.50%, 2023: 99 / -2.41%, 2024: 97 / +4.43%, 2025: 88 / +3.92%
3-slot ~£1k account: -5.3%/yr, -0.10%/week, worst fall -72%, 101 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.34% (170) · normal: -2.25% (234) · hot: +1.80% (46) |
| 20%+ movers (group heat) | cold: +6.25% (101) · normal: -4.97% (276) · hot: +3.28% (73) |
| Movers following through | fading: -2.88% (244) · running: +0.98% (206) |
| VIX | <20: -0.57% (267) · 20-30: -5.76% (138) · 30+: +9.90% (45) |
| S&P trend | up: -0.51% (315) · down: -2.53% (135) |
| S&P volatility vs normal | quiet: -0.75% (140) · normal: -1.08% (212) · stormy: -1.71% (98) |

### friday_evening_8k_short (main): FAIL
SEC 8-K store plus web research (Michaely, Rubin and Vedrashko 2016, 'Further evidence on the strategic timing of earnings news'). Short at Monday's open a company that filed an 8-K after Friday's close or over the weekend (results filings only, or any 8-K); hold 5 or 20 days. Reason given: the worst news is released when fewest are watching and prices keep drifting down. Uses the filing's time of day, which no earlier idea did. Needs margin.

By test year (trades, net/trade): 2021: 52 / -7.42%, 2022: 28 / +1.29%, 2023: 25 / -1.69%, 2024: 33 / -1.65%, 2025: 46 / +4.98%
3-slot ~£1k account: -3.7%/yr, -0.07%/week, worst fall -47%, 91 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.69% (84) · normal: -0.21% (77) · hot: +0.26% (22*) |
| 20%+ movers (group heat) | cold: -4.98% (17*) · normal: -3.51% (90) · hot: +2.38% (77) |
| Movers following through | fading: -0.83% (105) · running: -1.66% (79) |
| VIX | <20: -2.02% (110) · 20-30: +0.62% (67) · 30+: -5.27% (7*) |
| S&P trend | up: -1.46% (146) · down: -0.13% (38) |
| S&P volatility vs normal | quiet: -3.78% (62) · normal: +0.16% (98) · stormy: +0.04% (24*) |

### friday_evening_8k_short (small): FAIL
SEC 8-K store plus web research (Michaely, Rubin and Vedrashko 2016, 'Further evidence on the strategic timing of earnings news'). Short at Monday's open a company that filed an 8-K after Friday's close or over the weekend (results filings only, or any 8-K); hold 5 or 20 days. Reason given: the worst news is released when fewest are watching and prices keep drifting down. Uses the filing's time of day, which no earlier idea did. Needs margin.

By test year (trades, net/trade): 2021: 58 / -2.25%, 2022: 48 / +2.72%, 2023: 36 / -3.16%, 2024: 42 / -1.57%, 2025: 32 / -1.39%
3-slot ~£1k account: -7.3%/yr, -0.15%/week, worst fall -44%, 107 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.44% (68) · normal: +0.58% (115) · hot: -1.49% (23*) |
| 20%+ movers (group heat) | cold: -0.74% (23*) · normal: -2.35% (112) · hot: +0.70% (81) |
| Movers following through | fading: -0.56% (122) · running: -1.66% (94) |
| VIX | <20: -0.45% (119) · 20-30: -1.47% (84) · 30+: -3.62% (13*) |
| S&P trend | up: -1.22% (161) · down: -0.52% (55) |
| S&P volatility vs normal | quiet: -2.62% (86) · normal: +0.67% (99) · stormy: -2.10% (31) |
