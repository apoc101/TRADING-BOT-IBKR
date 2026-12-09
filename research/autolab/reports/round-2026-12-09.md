# Research loop round, 2026-12-09

Project-wide count: 347 ideas and about 29,637 settings tested (190 ideas / 2071 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| borrow_squeeze_long | main | FAIL | 55 | -0.61% | - | nan | -0.29% | pass mark (+0.5%/trade net) |
| borrow_squeeze_long | small | FAIL | 78 | -3.30% | - | nan | -0.81% | pass mark (+0.5%/trade net) |
| ipo_first_results_long | main | FAIL | 18 | +0.35% | - | nan | +0.00% | pass mark (+0.5%/trade net) |
| ipo_first_results_long | small | FAIL | 71 | -5.32% | - | nan | -0.47% | pass mark (+0.5%/trade net) |

## Detail

### borrow_squeeze_long (main): FAIL
Real IBKR borrow history (movers lab, Dec 2021 on). Buy the next open after a stock's borrow fee, known the day before, jumps 3x or 5x within 5 sessions to 50%+ a year; hold 5 or 10 days. Reason: crowded shorts and vanishing lendable shares fuel squeezes; risk: fees jump because bad news is coming. Long-only. No signals before Dec 2021, so 2021 has no trades.

By test year (trades, net/trade): 2024: 21 / +9.50%, 2025: 34 / -6.86%
3-slot ~£1k account: -13.8%/yr, -0.29%/week, worst fall -64%, 55 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.44% (18*) · normal: -3.14% (13*) · hot: -0.04% (19*) |
| 20%+ movers (group heat) | cold: +20.84% (5*) · normal: +1.51% (27*) · hot: -7.76% (23*) |
| Movers following through | fading: -1.69% (26*) · running: +0.35% (29*) |
| VIX | <20: +0.87% (41) · 20-30: -4.64% (13*) · 30+: -9.00% (1*) |
| S&P trend | up: +0.17% (50) · down: -8.39% (5*) |
| S&P volatility vs normal | quiet: -5.11% (15*) · normal: +2.05% (33) · stormy: -3.53% (7*) |

### borrow_squeeze_long (small): FAIL
Real IBKR borrow history (movers lab, Dec 2021 on). Buy the next open after a stock's borrow fee, known the day before, jumps 3x or 5x within 5 sessions to 50%+ a year; hold 5 or 10 days. Reason: crowded shorts and vanishing lendable shares fuel squeezes; risk: fees jump because bad news is coming. Long-only. No signals before Dec 2021, so 2021 has no trades.

By test year (trades, net/trade): 2023: 18 / -4.64%, 2024: 33 / -2.56%, 2025: 27 / -3.32%
3-slot ~£1k account: -34.4%/yr, -0.81%/week, worst fall -73%, 75 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.70% (7*) · normal: +0.57% (27*) · hot: -4.22% (37) |
| 20%+ movers (group heat) | cold: -7.74% (14*) · normal: -0.59% (39) · hot: -5.04% (25*) |
| Movers following through | fading: -2.34% (33) · running: -4.01% (45) |
| VIX | <20: -4.10% (61) · 20-30: +1.41% (15*) · 30+: -14.36% (2*) |
| S&P trend | up: -4.38% (70) · down: +6.10% (8*) |
| S&P volatility vs normal | quiet: +0.47% (29*) · normal: -6.92% (41) · stormy: +1.54% (8*) |

### ipo_first_results_long (main): FAIL
Crawler project's SEC form history plus the 8-K store. Buy the next open after a newly listed company's first results 8-K (within 150 sessions of its IPO prospectus, Form 424B4) when the stock closes up that day; hold 10 or 20 days. Reason: the first report re-rates new issues and brings analyst coverage; risk: lock-up expiries fall in the same window. Long-only.

By test year (trades, net/trade): 2022: 5 / +2.39%, 2023: 2 / -5.99%, 2024: 4 / +4.36%, 2025: 7 / -1.58%
3-slot ~£1k account: +0.1%/yr, +0.00%/week, worst fall -12%, 18 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: -0.86% (5*) · hot: +8.99% (1*) |
| 20%+ movers (group heat) | cold: n/a (0) · normal: -0.76% (12*) · hot: +2.57% (6*) |
| Movers following through | fading: -0.22% (8*) · running: +0.80% (10*) |
| VIX | <20: -3.43% (10*) · 20-30: -1.25% (4*) · 30+: +11.41% (4*) |
| S&P trend | up: -1.89% (12*) · down: +4.83% (6*) |
| S&P volatility vs normal | quiet: -8.84% (4*) · normal: -1.44% (9*) · stormy: +10.92% (5*) |

### ipo_first_results_long (small): FAIL
Crawler project's SEC form history plus the 8-K store. Buy the next open after a newly listed company's first results 8-K (within 150 sessions of its IPO prospectus, Form 424B4) when the stock closes up that day; hold 10 or 20 days. Reason: the first report re-rates new issues and brings analyst coverage; risk: lock-up expiries fall in the same window. Long-only.

By test year (trades, net/trade): 2021: 42 / -5.25%, 2022: 4 / -2.68%, 2023: 7 / -1.07%, 2024: 9 / -10.88%, 2025: 9 / -4.57%
3-slot ~£1k account: -21.7%/yr, -0.47%/week, worst fall -73%, 47 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.41% (3*) · normal: +2.76% (3*) · hot: +0.94% (2*) |
| 20%+ movers (group heat) | cold: -1.08% (7*) · normal: -3.47% (45) · hot: -11.27% (19*) |
| Movers following through | fading: -4.84% (43) · running: -6.06% (28*) |
| VIX | <20: -7.94% (54) · 20-30: +0.51% (15*) · 30+: +21.77% (2*) |
| S&P trend | up: -5.37% (64) · down: -4.90% (7*) |
| S&P volatility vs normal | quiet: -10.89% (30) · normal: +0.63% (32) · stormy: -7.94% (9*) |
