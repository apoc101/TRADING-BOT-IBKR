# Research loop round, 2026-12-08

Project-wide count: 340 ideas and about 29,620 settings tested (183 ideas / 2054 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| offering_withdrawn_long | main | FAIL | 32 | -1.14% | - | nan | -0.10% | pass mark (+0.5%/trade net) |
| offering_withdrawn_long | small | FAIL | 19 | -2.93% | - | nan | -0.12% | pass mark (+0.5%/trade net) |
| stock_deal_acquirer_short | main | FAIL | 298 | -1.38% | - | nan | -0.15% | pass mark (+0.5%/trade net) |
| stock_deal_acquirer_short | small | FAIL | 186 | -3.32% | - | nan | -0.62% | pass mark (+0.5%/trade net) |

## Detail

### offering_withdrawn_long (main): FAIL
Crawler project's SEC form history. Buy the next open after the company withdraws a share registration (Form RW: a planned offering called off); hold 10 or 20 days. Reason: the new supply that hung over the stock is gone; risk: withdrawals also follow failed deals and weak demand. Long-only.

By test year (trades, net/trade): 2022: 5 / -9.48%, 2023: 5 / +2.14%, 2024: 12 / +6.12%, 2025: 10 / -7.33%
3-slot ~£1k account: -4.9%/yr, -0.10%/week, worst fall -27%, 31 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.23% (8*) · normal: +2.81% (21*) · hot: -23.27% (3*) |
| 20%+ movers (group heat) | cold: -4.50% (9*) · normal: -1.19% (13*) · hot: +1.94% (10*) |
| Movers following through | fading: -0.33% (15*) · running: -1.86% (17*) |
| VIX | <20: +0.51% (26*) · 20-30: -3.32% (5*) · 30+: -33.36% (1*) |
| S&P trend | up: +0.03% (29*) · down: -12.46% (3*) |
| S&P volatility vs normal | quiet: +0.56% (9*) · normal: -0.56% (21*) · stormy: -14.94% (2*) |

### offering_withdrawn_long (small): FAIL
Crawler project's SEC form history. Buy the next open after the company withdraws a share registration (Form RW: a planned offering called off); hold 10 or 20 days. Reason: the new supply that hung over the stock is gone; risk: withdrawals also follow failed deals and weak demand. Long-only.

By test year (trades, net/trade): 2022: 3 / -25.63%, 2023: 6 / -3.69%, 2024: 6 / -0.87%, 2025: 4 / +12.15%
3-slot ~£1k account: -6.2%/yr, -0.12%/week, worst fall -20%, 19 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.17% (7*) · normal: -3.21% (10*) · hot: -15.88% (2*) |
| 20%+ movers (group heat) | cold: -6.63% (3*) · normal: -0.48% (11*) · hot: -6.10% (5*) |
| Movers following through | fading: -1.23% (10*) · running: -4.82% (9*) |
| VIX | <20: +0.83% (14*) · 20-30: -4.90% (4*) · 30+: -47.76% (1*) |
| S&P trend | up: +0.46% (15*) · down: -15.66% (4*) |
| S&P volatility vs normal | quiet: +1.92% (9*) · normal: -5.78% (7*) · stormy: -10.84% (3*) |

### stock_deal_acquirer_short (main): FAIL
Crawler project's SEC form history. Short the next open after the company files an S-4/F-4 to issue shares for an acquisition; hold 20 or 60 days. Reason: merger-arbitrage funds short the acquirer and stock-paid deals tend to lag; risk: most acquirers are large and steady. Needs a margin account.

By test year (trades, net/trade): 2021: 89 / -2.35%, 2022: 56 / -0.03%, 2023: 39 / -1.02%, 2024: 54 / -0.88%, 2025: 60 / -1.88%
3-slot ~£1k account: -7.5%/yr, -0.15%/week, worst fall -41%, 142 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.56% (125) · normal: -2.30% (138) · hot: -0.62% (26*) |
| 20%+ movers (group heat) | cold: -0.79% (75) · normal: -1.30% (137) · hot: -2.01% (86) |
| Movers following through | fading: -0.67% (134) · running: -1.96% (164) |
| VIX | <20: -0.93% (185) · 20-30: -1.84% (95) · 30+: -3.52% (18*) |
| S&P trend | up: -1.40% (240) · down: -1.27% (58) |
| S&P volatility vs normal | quiet: -1.94% (132) · normal: -1.74% (125) · stormy: +1.52% (41) |

### stock_deal_acquirer_short (small): FAIL
Crawler project's SEC form history. Short the next open after the company files an S-4/F-4 to issue shares for an acquisition; hold 20 or 60 days. Reason: merger-arbitrage funds short the acquirer and stock-paid deals tend to lag; risk: most acquirers are large and steady. Needs a margin account.

By test year (trades, net/trade): 2021: 74 / -0.45%, 2022: 29 / -4.27%, 2023: 27 / -1.66%, 2024: 25 / -7.58%, 2025: 31 / -7.29%
3-slot ~£1k account: -27.5%/yr, -0.62%/week, worst fall -81%, 93 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.13% (64) · normal: -6.31% (87) · hot: +4.51% (10*) |
| 20%+ movers (group heat) | cold: -3.98% (53) · normal: -3.59% (98) · hot: -1.55% (35) |
| Movers following through | fading: -2.40% (105) · running: -4.52% (81) |
| VIX | <20: -2.34% (125) · 20-30: -4.79% (54) · 30+: -9.51% (7*) |
| S&P trend | up: -2.60% (156) · down: -7.08% (30) |
| S&P volatility vs normal | quiet: -1.29% (78) · normal: -5.23% (88) · stormy: -2.82% (20*) |
