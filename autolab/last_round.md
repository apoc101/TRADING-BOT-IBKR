# Research loop round, 2026-12-22

Project-wide count: 660 ideas and about 31,658 settings tested (403 ideas / 3009 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| offering_after_fall_short | main | FAIL | 321 | +0.16% | - | nan | +0.00% | pass mark (+0.5%/trade net) |
| offering_after_fall_short | small | FAIL | 245 | -0.15% | - | nan | -0.13% | pass mark (+0.5%/trade net) |

## Detail

### offering_after_fall_short (main): FAIL
B173, news tracker inbox N-offering-run_up_20d-down_15%plus-x_d1 (830 offering headlines since 29 Apr 2026 at stocks already down 15%+ in 20 days: -2.3% against the market the next day, same direction in 7 of 9 months; that history sits inside the locked final year, so it is tested here on SEC filings 2021-25). Short the next open after a priced share offering (424B4/424B5) or unregistered share sale (8-K 3.02) at a stock down 15%+ over the prior 20 sessions; hold 1 or 3 days. Reason: a company selling shares into a falling price is selling because it must. Filing dates carry no time, so entry is one to two sessions later than the tracker's. Different from the offering gap-down test (that needed a 10%+ fall on the offering day itself and $5+). Needs a margin account.

By test year (trades, net/trade): 2021: 104 / +0.88%, 2022: 65 / -0.50%, 2023: 31 / +0.88%, 2024: 32 / -0.69%, 2025: 89 / -0.13%
3-slot ~£1k account: +0.1%/yr, +0.00%/week, worst fall -35%, 252 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.48% (88) · normal: +0.67% (164) · hot: -0.22% (69) |
| 20%+ movers (group heat) | cold: -0.15% (57) · normal: -0.32% (159) · hot: +1.06% (105) |
| Movers following through | fading: +0.19% (207) · running: +0.12% (114) |
| VIX | <20: +1.07% (159) · 20-30: -0.50% (142) · 30+: -2.33% (20*) |
| S&P trend | up: +0.85% (233) · down: -1.66% (88) |
| S&P volatility vs normal | quiet: +0.83% (112) · normal: +0.31% (145) · stormy: -1.35% (64) |

### offering_after_fall_short (small): FAIL
B173, news tracker inbox N-offering-run_up_20d-down_15%plus-x_d1 (830 offering headlines since 29 Apr 2026 at stocks already down 15%+ in 20 days: -2.3% against the market the next day, same direction in 7 of 9 months; that history sits inside the locked final year, so it is tested here on SEC filings 2021-25). Short the next open after a priced share offering (424B4/424B5) or unregistered share sale (8-K 3.02) at a stock down 15%+ over the prior 20 sessions; hold 1 or 3 days. Reason: a company selling shares into a falling price is selling because it must. Filing dates carry no time, so entry is one to two sessions later than the tracker's. Different from the offering gap-down test (that needed a 10%+ fall on the offering day itself and $5+). Needs a margin account.

By test year (trades, net/trade): 2021: 72 / -3.71%, 2022: 57 / +0.01%, 2023: 44 / +0.32%, 2024: 31 / +0.15%, 2025: 41 / +5.12%
3-slot ~£1k account: -6.8%/yr, -0.13%/week, worst fall -64%, 229 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (63) · normal: -2.10% (121) · hot: +1.16% (61) |
| 20%+ movers (group heat) | cold: -4.50% (46) · normal: +0.45% (126) · hot: +1.54% (73) |
| Movers following through | fading: -0.24% (138) · running: -0.04% (107) |
| VIX | <20: -0.18% (139) · 20-30: +0.34% (91) · 30+: -2.91% (15*) |
| S&P trend | up: -0.29% (188) · down: +0.31% (57) |
| S&P volatility vs normal | quiet: +0.12% (92) · normal: -0.48% (112) · stormy: +0.12% (41) |
