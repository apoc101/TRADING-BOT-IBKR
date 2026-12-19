# Research loop round, 2026-12-19

Project-wide count: 549 ideas and about 30,530 settings tested (387 ideas / 2925 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| offering_gapdown_short | main | FAIL | 205 | +2.24% | -0.48% | 0.04 | +0.34% | too few out-of-sample trades |
| offering_gapdown_short | small | FAIL | 220 | +1.11% | -1.15% | 0.04 | +0.23% | too few out-of-sample trades |

## Detail

### offering_gapdown_short (main): FAIL
B152, weekly pattern study W2026-12-11-1. Short the next open after a priced share offering (424B4/424B5) or unregistered share sale (8-K 3.02) on which the stock closed 10%+ down, $5+; hold 1, 3 or 5 days. Reason: new supply and discounted holders sell into bounces. Different from the failed registration-spike short (that needed a run-up first) and dilution short (no price condition). Needs a margin account.

By test year (trades, net/trade): 2021: 67 / +2.33%, 2022: 30 / +4.74%, 2023: 20 / -0.88%, 2024: 29 / +1.51%, 2025: 59 / +2.27%
3-slot ~£1k account: +19.1%/yr, +0.34%/week, worst fall -20%, 184 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.33% (21*) · normal: +1.30% (103) · hot: +1.85% (81) |
| 20%+ movers (group heat) | cold: -2.10% (26*) · normal: +2.28% (85) · hot: +3.40% (94) |
| Movers following through | fading: +2.13% (128) · running: +2.42% (77) |
| VIX | <20: +2.19% (122) · 20-30: +1.84% (69) · 30+: +4.60% (14*) |
| S&P trend | up: +2.54% (172) · down: +0.66% (33) |
| S&P volatility vs normal | quiet: +2.42% (88) · normal: +2.68% (104) · stormy: -2.54% (13*) |

### offering_gapdown_short (small): FAIL
B152, weekly pattern study W2026-12-11-1. Short the next open after a priced share offering (424B4/424B5) or unregistered share sale (8-K 3.02) on which the stock closed 10%+ down, $5+; hold 1, 3 or 5 days. Reason: new supply and discounted holders sell into bounces. Different from the failed registration-spike short (that needed a run-up first) and dilution short (no price condition). Needs a margin account.

By test year (trades, net/trade): 2021: 64 / -0.47%, 2022: 33 / +1.93%, 2023: 31 / -1.10%, 2024: 48 / -1.31%, 2025: 44 / +6.98%
3-slot ~£1k account: +12.5%/yr, +0.23%/week, worst fall -44%, 197 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.22% (18*) · normal: +0.00% (101) · hot: +1.83% (101) |
| 20%+ movers (group heat) | cold: -0.84% (29*) · normal: +0.25% (106) · hot: +2.84% (85) |
| Movers following through | fading: +0.71% (124) · running: +1.62% (96) |
| VIX | <20: +1.23% (143) · 20-30: +2.00% (67) · 30+: -6.64% (10*) |
| S&P trend | up: +1.29% (187) · down: +0.10% (33) |
| S&P volatility vs normal | quiet: +0.37% (102) · normal: +2.53% (102) · stormy: -3.27% (16*) |
