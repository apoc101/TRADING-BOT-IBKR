# Research loop round, 2026-12-09

Project-wide count: 367 ideas and about 29,713 settings tested (210 ideas / 2147 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| upsized_ipo_long | main | FAIL | 16 | -2.35% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| upsized_ipo_long | small | FAIL | 72 | -1.85% | - | nan | -0.10% | pass mark (+0.5%/trade net) |
| foreign_ipo_short | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| foreign_ipo_short | small | FAIL | 19 | +21.81% | -2.73% | 0.19 | +0.62% | too few out-of-sample trades |

## Detail

### upsized_ipo_long (main): FAIL
Crawler project's SEC form history. Buy 20 or 40 sessions after an IPO is upsized at pricing (S-1MEF or F-1MEF on a company with no trading record yet), once it trades enough for the liquidity tiers; hold 20 or 60 days. Reason: upsizing reveals excess demand, and strong-demand IPOs keep drifting as analyst coverage starts after the quiet period; risk: hot IPOs also mean-revert. Long-only.

By test year (trades, net/trade): 2022: 1 / -56.52%, 2023: 2 / -2.86%, 2024: 4 / +1.66%, 2025: 9 / +2.00%
3-slot ~£1k account: +1.3%/yr, +0.03%/week, worst fall -8%, 11 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -12.96% (2*) · normal: -3.20% (8*) · hot: +2.31% (6*) |
| Movers following through | fading: +18.80% (9*) · running: -29.55% (7*) |
| VIX | <20: -4.72% (13*) · 20-30: -12.96% (2*) · 30+: +49.62% (1*) |
| S&P trend | up: -4.72% (13*) · down: +7.90% (3*) |
| S&P volatility vs normal | quiet: -2.59% (12*) · normal: -18.72% (3*) · stormy: +49.62% (1*) |

### upsized_ipo_long (small): FAIL
Crawler project's SEC form history. Buy 20 or 40 sessions after an IPO is upsized at pricing (S-1MEF or F-1MEF on a company with no trading record yet), once it trades enough for the liquidity tiers; hold 20 or 60 days. Reason: upsizing reveals excess demand, and strong-demand IPOs keep drifting as analyst coverage starts after the quiet period; risk: hot IPOs also mean-revert. Long-only.

By test year (trades, net/trade): 2021: 45 / -0.81%, 2022: 3 / +10.36%, 2023: 3 / -17.63%, 2024: 10 / +3.49%, 2025: 11 / -9.96%
3-slot ~£1k account: -5.3%/yr, -0.10%/week, worst fall -57%, 50 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -5.46% (14*) · normal: -0.40% (36) · hot: -1.92% (22*) |
| Movers following through | fading: -4.18% (39) · running: +0.91% (33) |
| VIX | <20: -1.96% (43) · 20-30: -1.63% (26*) · 30+: -2.19% (3*) |
| S&P trend | up: -0.47% (65) · down: -14.60% (7*) |
| S&P volatility vs normal | quiet: -5.30% (35) · normal: +0.95% (32) · stormy: +4.45% (5*) |

### foreign_ipo_short (main): FAIL
Crawler project's SEC form history. Short 20 or 40 sessions after a foreign issuer's IPO prospectus (424B4 after an F-1, no trading record before); hold 20 or 60 days. Reason: small foreign IPOs are thinly floated and fade as early holders sell; risk: violent squeezes on tiny floats, costly borrow. Needs a margin account.


### foreign_ipo_short (small): FAIL
Crawler project's SEC form history. Short 20 or 40 sessions after a foreign issuer's IPO prospectus (424B4 after an F-1, no trading record before); hold 20 or 60 days. Reason: small foreign IPOs are thinly floated and fade as early holders sell; risk: violent squeezes on tiny floats, costly borrow. Needs a margin account.

By test year (trades, net/trade): 2022: 3 / +24.63%, 2023: 4 / +36.26%, 2024: 6 / +29.54%, 2025: 6 / +3.06%
3-slot ~£1k account: +38.0%/yr, +0.62%/week, worst fall -11%, 19 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +59.88% (3*) · normal: +1.64% (7*) · hot: +24.82% (9*) |
| Movers following through | fading: +16.54% (13*) · running: +33.25% (6*) |
| VIX | <20: +20.30% (13*) · 20-30: +39.23% (5*) · 30+: -45.52% (1*) |
| S&P trend | up: +20.59% (15*) · down: +26.42% (4*) |
| S&P volatility vs normal | quiet: +17.57% (6*) · normal: +26.19% (11*) · stormy: +10.51% (2*) |
