# Research loop round, 2026-12-17

Project-wide count: 509 ideas and about 30,260 settings tested (347 ideas / 2655 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| loss_debt_raise_short | main | FAIL | 360 | -0.57% | - | nan | -0.46% | pass mark (+0.5%/trade net) |
| loss_debt_raise_short | small | FAIL | 355 | -0.82% | - | nan | +0.08% | pass mark (+0.5%/trade net) |
| cash_rich_low_long | main | FAIL | 70 | +6.34% | +4.75% | 0.11 | +0.13% | too few out-of-sample trades |
| cash_rich_low_long | small | FAIL | 82 | +5.08% | +2.06% | 0.09 | +0.15% | too few out-of-sample trades |

## Detail

### loss_debt_raise_short (main): FAIL
SEC 8-K store (item 2.03, not tested before) + XBRL accounts. Short the next open after a company files a new debt obligation while its yearly net loss is 50% or 100%+ of its cash; hold 10 or 20 days. Reason: loss-makers borrowing on a thin cash pile usually issue convertibles that turn into stock sold into the market. Different from the failed cash-runway short (needs the financing event). Needs a margin account.

By test year (trades, net/trade): 2021: 100 / +2.56%, 2022: 70 / -1.80%, 2023: 42 / -0.25%, 2024: 59 / -1.85%, 2025: 89 / -2.41%
3-slot ~£1k account: -21.2%/yr, -0.46%/week, worst fall -73%, 178 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.67% (143) · normal: -0.50% (181) · hot: +2.03% (33) |
| 20%+ movers (group heat) | cold: -2.35% (54) · normal: -0.59% (188) · hot: +0.28% (118) |
| Movers following through | fading: +0.25% (207) · running: -1.67% (153) |
| VIX | <20: +0.28% (222) · 20-30: -1.22% (118) · 30+: -6.04% (20*) |
| S&P trend | up: -0.20% (283) · down: -1.93% (77) |
| S&P volatility vs normal | quiet: +0.72% (159) · normal: -1.01% (150) · stormy: -3.27% (51) |

### loss_debt_raise_short (small): FAIL
SEC 8-K store (item 2.03, not tested before) + XBRL accounts. Short the next open after a company files a new debt obligation while its yearly net loss is 50% or 100%+ of its cash; hold 10 or 20 days. Reason: loss-makers borrowing on a thin cash pile usually issue convertibles that turn into stock sold into the market. Different from the failed cash-runway short (needs the financing event). Needs a margin account.

By test year (trades, net/trade): 2021: 112 / -1.23%, 2022: 57 / +1.00%, 2023: 64 / -4.31%, 2024: 62 / -0.33%, 2025: 60 / +1.41%
3-slot ~£1k account: +4.4%/yr, +0.08%/week, worst fall -38%, 158 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.35% (139) · normal: -1.42% (161) · hot: +3.82% (46) |
| 20%+ movers (group heat) | cold: +2.34% (64) · normal: -2.74% (188) · hot: +0.71% (103) |
| Movers following through | fading: -0.41% (209) · running: -1.41% (146) |
| VIX | <20: +0.13% (241) · 20-30: -3.28% (100) · 30+: +0.32% (14*) |
| S&P trend | up: -0.87% (303) · down: -0.56% (52) |
| S&P volatility vs normal | quiet: +1.24% (159) · normal: -3.75% (158) · stormy: +2.71% (38) |

### cash_rich_low_long (main): FAIL
New data (SEC XBRL cash, liabilities, net income). Buy the next open after a profitable stock first closes at a 1-year low while cash minus half its liabilities is 30% or 50%+ of its market value; hold 20 or 40 days. Reason: a big cash cushion caps the downside of a selling climax. Different from the failed net-net and 52-week-low tests (needs both the cash cover and the fresh low). Long-only.

By test year (trades, net/trade): 2021: 3 / +2.56%, 2022: 25 / +13.60%, 2023: 11 / +10.19%, 2024: 11 / -2.79%, 2025: 20 / +0.74%
3-slot ~£1k account: +6.9%/yr, +0.13%/week, worst fall -34%, 44 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.11% (12*) · normal: +5.57% (43) · hot: +7.95% (15*) |
| 20%+ movers (group heat) | cold: +15.98% (25*) · normal: +2.63% (33) · hot: -3.52% (12*) |
| Movers following through | fading: +5.16% (47) · running: +8.75% (23*) |
| VIX | <20: +1.08% (26*) · 20-30: +2.63% (27*) · 30+: +20.28% (17*) |
| S&P trend | up: +2.76% (40) · down: +11.12% (30) |
| S&P volatility vs normal | quiet: +2.73% (11*) · normal: +2.74% (38) · stormy: +14.74% (21*) |

### cash_rich_low_long (small): FAIL
New data (SEC XBRL cash, liabilities, net income). Buy the next open after a profitable stock first closes at a 1-year low while cash minus half its liabilities is 30% or 50%+ of its market value; hold 20 or 40 days. Reason: a big cash cushion caps the downside of a selling climax. Different from the failed net-net and 52-week-low tests (needs both the cash cover and the fresh low). Long-only.

By test year (trades, net/trade): 2021: 6 / +0.30%, 2022: 34 / +7.36%, 2023: 15 / +4.95%, 2024: 18 / +1.60%, 2025: 9 / +6.78%
3-slot ~£1k account: +8.0%/yr, +0.15%/week, worst fall -20%, 49 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.05% (25*) · normal: +6.46% (40) · hot: +4.80% (17*) |
| 20%+ movers (group heat) | cold: +11.83% (18*) · normal: +2.84% (49) · hot: +4.27% (15*) |
| Movers following through | fading: +4.21% (54) · running: +6.74% (28*) |
| VIX | <20: +2.50% (33) · 20-30: +4.74% (23*) · 30+: +8.64% (26*) |
| S&P trend | up: +1.28% (41) · down: +8.87% (41) |
| S&P volatility vs normal | quiet: -4.18% (21*) · normal: +4.93% (37) · stormy: +13.41% (24*) |
