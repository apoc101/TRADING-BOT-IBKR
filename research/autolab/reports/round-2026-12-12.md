# Research loop round, 2026-12-12

Project-wide count: 442 ideas and about 30,003 settings tested (280 ideas / 2398 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| crypto_laggard_long | main | FAIL | 36 | -3.56% | - | nan | -0.38% | pass mark (+0.5%/trade net) |
| crypto_laggard_long | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| dividend_stop_short | main | FAIL | 371 | -1.59% | - | nan | -0.21% | pass mark (+0.5%/trade net) |
| dividend_stop_short | small | FAIL | 267 | -3.78% | - | nan | -0.21% | pass mark (+0.5%/trade net) |

## Detail

### crypto_laggard_long (main): FAIL
Lead-lag research (Hou 2007; Cohen and Frazzini 2008: news spreads slowly to linked stocks). On a day a listed bitcoin fund (BITO, then IBIT) rises 6% or 10%+, buy the next open in stocks with a 60-session beta of 1+ and correlation 0.5+ to it that rose less than half of beta x the fund's move; hold 3 or 5 days. Reason: crypto-linked stocks (miners, treasuries, exchanges) catch up with bitcoin; risk: few trigger days since late 2021. Long-only.

By test year (trades, net/trade): 2023: 13 / -3.20%, 2024: 23 / -3.76%
3-slot ~£1k account: -18.0%/yr, -0.38%/week, worst fall -32%, 31 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.38% (9*) · normal: -4.04% (24*) · hot: +5.78% (3*) |
| 20%+ movers (group heat) | cold: +2.85% (8*) · normal: -5.01% (22*) · hot: -6.78% (6*) |
| Movers following through | fading: -4.92% (22*) · running: -1.41% (14*) |
| VIX | <20: -3.33% (31) · 20-30: -4.96% (5*) · 30+: n/a (0) |
| S&P trend | up: -3.55% (33) · down: -3.61% (3*) |
| S&P volatility vs normal | quiet: -0.85% (11*) · normal: -4.55% (23*) · stormy: -6.98% (2*) |

### crypto_laggard_long (small): FAIL
Lead-lag research (Hou 2007; Cohen and Frazzini 2008: news spreads slowly to linked stocks). On a day a listed bitcoin fund (BITO, then IBIT) rises 6% or 10%+, buy the next open in stocks with a 60-session beta of 1+ and correlation 0.5+ to it that rose less than half of beta x the fund's move; hold 3 or 5 days. Reason: crypto-linked stocks (miners, treasuries, exchanges) catch up with bitcoin; risk: few trigger days since late 2021. Long-only.


### dividend_stop_short (main): FAIL
Web research (Michaely, Thaler and Womack 1995, dividend omissions; the project's initiation test failed, this is the opposite event with a much bigger published drift). A payer with 3+ ex-dividend dates in the year before skips one (none for 110 sessions) or halves it (ex-dividend amount under half the last): short the next open, hold 20 or 60 days. Reason: stopping a dividend reveals cash trouble the market prices in slowly. Needs a margin account.

By test year (trades, net/trade): 2021: 71 / -2.34%, 2022: 53 / +0.31%, 2023: 68 / -1.50%, 2024: 82 / -0.95%, 2025: 97 / -2.67%
3-slot ~£1k account: -10.1%/yr, -0.21%/week, worst fall -50%, 137 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.61% (131) · normal: -0.62% (206) · hot: -3.50% (34) |
| 20%+ movers (group heat) | cold: -0.97% (48) · normal: -1.30% (203) · hot: -2.32% (120) |
| Movers following through | fading: -0.96% (207) · running: -2.38% (164) |
| VIX | <20: -0.99% (256) · 20-30: -2.01% (102) · 30+: -9.99% (13*) |
| S&P trend | up: -1.83% (304) · down: -0.47% (67) |
| S&P volatility vs normal | quiet: -2.98% (133) · normal: -0.26% (192) · stormy: -3.10% (46) |

### dividend_stop_short (small): FAIL
Web research (Michaely, Thaler and Womack 1995, dividend omissions; the project's initiation test failed, this is the opposite event with a much bigger published drift). A payer with 3+ ex-dividend dates in the year before skips one (none for 110 sessions) or halves it (ex-dividend amount under half the last): short the next open, hold 20 or 60 days. Reason: stopping a dividend reveals cash trouble the market prices in slowly. Needs a margin account.

By test year (trades, net/trade): 2021: 59 / -7.59%, 2022: 50 / -3.61%, 2023: 58 / -1.54%, 2024: 59 / -4.39%, 2025: 41 / -0.78%
3-slot ~£1k account: -10.4%/yr, -0.21%/week, worst fall -55%, 64 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.36% (128) · normal: -4.44% (115) · hot: -2.83% (24*) |
| 20%+ movers (group heat) | cold: -5.33% (47) · normal: -1.46% (147) · hot: -7.45% (73) |
| Movers following through | fading: -3.79% (149) · running: -3.76% (118) |
| VIX | <20: -2.13% (163) · 20-30: -5.79% (86) · 30+: -9.13% (18*) |
| S&P trend | up: -3.53% (213) · down: -4.75% (54) |
| S&P volatility vs normal | quiet: -3.06% (104) · normal: -5.02% (135) · stormy: -0.44% (28*) |
