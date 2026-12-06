# Research loop round, 2026-12-06

Project-wide count: 265 ideas and about 29,276 settings tested (108 ideas / 1710 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| crash_odds_capped_short | main | FAIL | 166 | +6.40% | -1.06% | 0.41 | +0.99% | too few out-of-sample trades |
| crash_odds_capped_short | small | FAIL | 166 | +5.03% | -2.51% | 0.23 | +0.72% | too few out-of-sample trades |
| insider_crowded_long | main | FAIL | 158 | -0.94% | - | nan | -0.04% | pass mark (+0.5%/trade net) |
| insider_crowded_long | small | FAIL | 99 | -2.03% | - | nan | -0.10% | pass mark (+0.5%/trade net) |

## Detail

### crash_odds_capped_short (main): FAIL
B042: the crash-odds near miss with a borrow cap stated before the run: short the top name a day by walk-forward crash odds if 5%+, $5+, $20m+ a day, but only if its estimated borrow fee (borrow_est, known that day) is 30%/yr or less; hold 7 or 10, no stop, borrow charged at the dearer of model and flat. Reason: the edge sits in hard-to-borrow names; this asks whether any survives in names a broker would actually lend. Needs a margin account.

By test year (trades, net/trade): 2021: 63 / +4.80%, 2022: 37 / +11.40%, 2023: 14 / +1.43%, 2024: 19 / +0.44%, 2025: 33 / +9.39%
3-slot ~£1k account: +66.6%/yr, +0.99%/week, worst fall -54%, 150 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.14% (31) · normal: +5.69% (52) · hot: +6.94% (83) |
| 20%+ movers (group heat) | cold: -3.55% (32) · normal: +8.45% (87) · hot: +9.38% (47) |
| Movers following through | fading: +3.95% (94) · running: +9.61% (72) |
| VIX | <20: +8.86% (90) · 20-30: +2.14% (65) · 30+: +11.42% (11*) |
| S&P trend | up: +6.48% (133) · down: +6.09% (33) |
| S&P volatility vs normal | quiet: +8.50% (58) · normal: +5.22% (84) · stormy: +5.46% (24*) |

### crash_odds_capped_short (small): FAIL
B042: the crash-odds near miss with a borrow cap stated before the run: short the top name a day by walk-forward crash odds if 5%+, $5+, $20m+ a day, but only if its estimated borrow fee (borrow_est, known that day) is 30%/yr or less; hold 7 or 10, no stop, borrow charged at the dearer of model and flat. Reason: the edge sits in hard-to-borrow names; this asks whether any survives in names a broker would actually lend. Needs a margin account.

By test year (trades, net/trade): 2021: 63 / +3.70%, 2022: 37 / +9.86%, 2023: 14 / -0.16%, 2024: 19 / -1.10%, 2025: 33 / +7.88%
3-slot ~£1k account: +45.3%/yr, +0.72%/week, worst fall -56%, 150 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.89% (31) · normal: +4.31% (52) · hot: +5.54% (83) |
| 20%+ movers (group heat) | cold: -4.98% (32) · normal: +7.09% (87) · hot: +8.03% (47) |
| Movers following through | fading: +2.58% (94) · running: +8.23% (72) |
| VIX | <20: +7.51% (90) · 20-30: +0.76% (65) · 30+: +9.92% (11*) |
| S&P trend | up: +5.15% (133) · down: +4.55% (33) |
| S&P volatility vs normal | quiet: +7.26% (58) · normal: +3.80% (84) · stormy: +3.95% (24*) |

### insider_crowded_long (main): FAIL
New: an insider open-market buy (SEC Form 4, no 10b5-1 plan) in a stock with short interest 10% or 20%+ of shares (FINRA, as published): buy the next open, hold 10 or 20 days. Reason: the people with the most information take the other side of a crowded short; covering adds fuel. Data from 2018. Long-only.

By test year (trades, net/trade): 2021: 61 / -0.87%, 2022: 78 / -2.67%, 2023: 19 / +5.92%
3-slot ~£1k account: -2.2%/yr, -0.04%/week, worst fall -43%, 69 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.56% (37) · normal: -0.45% (92) · hot: -6.75% (27*) |
| 20%+ movers (group heat) | cold: +2.28% (49) · normal: -2.84% (78) · hot: -1.27% (31) |
| Movers following through | fading: -1.96% (88) · running: +0.34% (70) |
| VIX | <20: -3.74% (47) · 20-30: +0.00% (87) · 30+: +1.10% (24*) |
| S&P trend | up: -2.55% (87) · down: +1.03% (71) |
| S&P volatility vs normal | quiet: -1.45% (50) · normal: +1.03% (65) · stormy: -3.34% (43) |

### insider_crowded_long (small): FAIL
New: an insider open-market buy (SEC Form 4, no 10b5-1 plan) in a stock with short interest 10% or 20%+ of shares (FINRA, as published): buy the next open, hold 10 or 20 days. Reason: the people with the most information take the other side of a crowded short; covering adds fuel. Data from 2018. Long-only.

By test year (trades, net/trade): 2021: 38 / -2.02%, 2022: 54 / -2.14%, 2023: 7 / -1.32%
3-slot ~£1k account: -4.8%/yr, -0.10%/week, worst fall -47%, 59 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.09% (25*) · normal: -1.56% (53) · hot: -5.16% (19*) |
| 20%+ movers (group heat) | cold: +3.78% (31) · normal: -5.57% (55) · hot: -0.91% (13*) |
| Movers following through | fading: -1.08% (55) · running: -3.22% (44) |
| VIX | <20: -3.78% (35) · 20-30: -2.74% (51) · 30+: +5.45% (13*) |
| S&P trend | up: -4.71% (57) · down: +1.60% (42) |
| S&P volatility vs normal | quiet: -3.92% (30) · normal: +1.76% (46) · stormy: -7.14% (23*) |
