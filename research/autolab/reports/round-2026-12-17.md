# Research loop round, 2026-12-17

Project-wide count: 513 ideas and about 30,312 settings tested (351 ideas / 2707 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| growth_dip_long | main | FAIL | 554 | +0.19% | - | nan | -0.17% | pass mark (+0.5%/trade net) |
| growth_dip_long | small | FAIL | 393 | -0.76% | - | nan | -0.24% | pass mark (+0.5%/trade net) |
| dividend_capture_long | main | FAIL | 12392 | -0.14% | - | nan | -0.08% | pass mark (+0.5%/trade net) |
| dividend_capture_long | small | FAIL | 1244 | -0.28% | - | nan | -0.15% | pass mark (+0.5%/trade net) |

## Detail

### growth_dip_long (main): FAIL
New data (SEC XBRL quarterly revenue and gross profit). Each month buy the 10 or 20 stocks with the fastest revenue growth (30%+ vs a year earlier, gross profit positive) among those 40%+ below their 1-year high; hold 20 or 40 days. Reason: growth stocks get sold as a group in de-ratings while the business keeps growing. Different from the failed revenue-surprise (no price fall needed) and cash-rich low (cash cover, fresh low) tests. Long-only.

By test year (trades, net/trade): 2021: 136 / -2.92%, 2022: 98 / -7.46%, 2023: 132 / +3.86%, 2024: 54 / +3.38%, 2025: 134 / +4.03%
3-slot ~£1k account: -8.6%/yr, -0.17%/week, worst fall -81%, 142 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.32% (296) · normal: -1.67% (219) · hot: +2.02% (39) |
| 20%+ movers (group heat) | cold: +1.27% (63) · normal: +0.63% (365) · hot: -1.64% (126) |
| Movers following through | fading: -1.06% (345) · running: +2.25% (209) |
| VIX | <20: -2.81% (319) · 20-30: +4.70% (193) · 30+: +2.19% (42) |
| S&P trend | up: -1.34% (431) · down: +5.55% (123) |
| S&P volatility vs normal | quiet: -3.92% (196) · normal: +2.41% (278) · stormy: +2.54% (80) |

### growth_dip_long (small): FAIL
New data (SEC XBRL quarterly revenue and gross profit). Each month buy the 10 or 20 stocks with the fastest revenue growth (30%+ vs a year earlier, gross profit positive) among those 40%+ below their 1-year high; hold 20 or 40 days. Reason: growth stocks get sold as a group in de-ratings while the business keeps growing. Different from the failed revenue-surprise (no price fall needed) and cash-rich low (cash cover, fresh low) tests. Long-only.

By test year (trades, net/trade): 2021: 96 / -1.88%, 2022: 100 / -5.09%, 2023: 91 / +0.85%, 2024: 37 / +5.99%, 2025: 69 / +1.30%
3-slot ~£1k account: -11.9%/yr, -0.24%/week, worst fall -72%, 138 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.37% (212) · normal: +0.08% (156) · hot: -0.90% (25*) |
| 20%+ movers (group heat) | cold: +0.93% (54) · normal: -1.74% (257) · hot: +1.18% (82) |
| Movers following through | fading: -1.64% (246) · running: +0.70% (147) |
| VIX | <20: -4.00% (219) · 20-30: +2.86% (142) · 30+: +5.26% (32) |
| S&P trend | up: -1.78% (299) · down: +2.45% (94) |
| S&P volatility vs normal | quiet: -2.87% (146) · normal: +0.90% (187) · stormy: -0.82% (60) |

### dividend_capture_long (main): FAIL
Backlog B075 (James 7 Dec, Alphanume Strategy Lab). Buy the open of the last day before an ex-dividend date in stocks whose price recovered the dividend within 5 sessions at 60% or 80%+ of their 4+ earlier ex-dates; hold 3 or 5 days (prices adjusted for the dividend, so the payout counts). Reason: names that reliably make up the ex-date drop pay the dividend nearly free. Different from the failed dividend-month (weeks before, no recovery filter) and post-ex rebound tests. Ignores US withholding tax. Long-only.

By test year (trades, net/trade): 2021: 2278 / -0.15%, 2022: 2453 / -0.22%, 2023: 2442 / +0.15%, 2024: 2617 / -0.34%, 2025: 2602 / -0.12%
3-slot ~£1k account: -4.1%/yr, -0.08%/week, worst fall -41%, 631 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.25% (4597) · normal: -0.10% (6658) · hot: +0.06% (1137) |
| 20%+ movers (group heat) | cold: +0.35% (1742) · normal: -0.32% (6760) · hot: -0.05% (3890) |
| Movers following through | fading: -0.23% (6229) · running: -0.04% (6163) |
| VIX | <20: -0.37% (8107) · 20-30: +0.05% (3637) · 30+: +1.74% (648) |
| S&P trend | up: -0.21% (9769) · down: +0.14% (2623) |
| S&P volatility vs normal | quiet: -0.25% (4620) · normal: -0.02% (5975) · stormy: -0.25% (1797) |

### dividend_capture_long (small): FAIL
Backlog B075 (James 7 Dec, Alphanume Strategy Lab). Buy the open of the last day before an ex-dividend date in stocks whose price recovered the dividend within 5 sessions at 60% or 80%+ of their 4+ earlier ex-dates; hold 3 or 5 days (prices adjusted for the dividend, so the payout counts). Reason: names that reliably make up the ex-date drop pay the dividend nearly free. Different from the failed dividend-month (weeks before, no recovery filter) and post-ex rebound tests. Ignores US withholding tax. Long-only.

By test year (trades, net/trade): 2021: 290 / +0.14%, 2022: 287 / -0.55%, 2023: 262 / +0.08%, 2024: 246 / -0.79%, 2025: 159 / -0.38%
3-slot ~£1k account: -7.6%/yr, -0.15%/week, worst fall -42%, 488 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.08% (451) · normal: -0.46% (680) · hot: -0.00% (111) |
| 20%+ movers (group heat) | cold: +0.02% (230) · normal: -0.44% (663) · hot: -0.19% (351) |
| Movers following through | fading: -0.06% (616) · running: -0.51% (628) |
| VIX | <20: -0.61% (819) · 20-30: +0.14% (365) · 30+: +1.60% (60) |
| S&P trend | up: -0.35% (969) · down: -0.06% (275) |
| S&P volatility vs normal | quiet: -0.43% (448) · normal: -0.05% (618) · stormy: -0.73% (178) |
