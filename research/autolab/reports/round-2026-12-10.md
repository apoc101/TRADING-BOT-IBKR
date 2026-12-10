# Research loop round, 2026-12-10

Project-wide count: 379 ideas and about 29,749 settings tested (222 ideas / 2183 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| pre_holiday_long | main | FAIL | 1410 | -0.29% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| pre_holiday_long | small | FAIL | 470 | -0.28% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| ipo_followon_short | main | FAIL | 15 | -3.75% | - | nan | -0.22% | pass mark (+0.5%/trade net) |
| ipo_followon_short | small | FAIL | 12 | -5.76% | - | nan | -0.16% | pass mark (+0.5%/trade net) |

## Detail

### pre_holiday_long (main): FAIL
Calendar anomaly, not tested on stocks in the loop (FOMC/turn-of-month/day-of-week failed on index ETFs). Buy the 10 or 30 least-traded stocks in the tier at the open of the last session before a US market holiday; hold 1 or 3 days. Reason: pre-holiday returns run several times normal and concentrate in small stocks (Ariel 1990, Kim and Park 1994); risk: tiny per-trade edge that fees eat. Long-only.

By test year (trades, net/trade): 2021: 240 / -0.16%, 2022: 300 / -1.12%, 2023: 300 / -0.02%, 2024: 300 / -0.18%, 2025: 270 / +0.08%
3-slot ~£1k account: -3.1%/yr, -0.06%/week, worst fall -22%, 141 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.31% (563) · normal: -0.44% (725) · hot: +0.78% (102) |
| 20%+ movers (group heat) | cold: -0.47% (390) · normal: -0.43% (750) · hot: +0.35% (270) |
| Movers following through | fading: -0.43% (630) · running: -0.18% (780) |
| VIX | <20: -0.20% (930) · 20-30: -0.67% (420) · 30+: +1.04% (60) |
| S&P trend | up: -0.16% (1110) · down: -0.76% (300) |
| S&P volatility vs normal | quiet: -0.27% (480) · normal: -0.26% (720) · stormy: -0.44% (210) |

### pre_holiday_long (small): FAIL
Calendar anomaly, not tested on stocks in the loop (FOMC/turn-of-month/day-of-week failed on index ETFs). Buy the 10 or 30 least-traded stocks in the tier at the open of the last session before a US market holiday; hold 1 or 3 days. Reason: pre-holiday returns run several times normal and concentrate in small stocks (Ariel 1990, Kim and Park 1994); risk: tiny per-trade edge that fees eat. Long-only.

By test year (trades, net/trade): 2021: 80 / -0.36%, 2022: 100 / -1.13%, 2023: 100 / +0.02%, 2024: 100 / +0.32%, 2025: 90 / -0.29%
3-slot ~£1k account: -3.0%/yr, -0.06%/week, worst fall -21%, 141 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.16% (192) · normal: -0.67% (237) · hot: +0.95% (29*) |
| 20%+ movers (group heat) | cold: -0.61% (130) · normal: -0.29% (250) · hot: +0.21% (90) |
| Movers following through | fading: -0.09% (210) · running: -0.44% (260) |
| VIX | <20: -0.10% (310) · 20-30: -0.82% (140) · 30+: +0.54% (20*) |
| S&P trend | up: -0.18% (370) · down: -0.69% (100) |
| S&P volatility vs normal | quiet: -0.43% (160) · normal: -0.14% (240) · stormy: -0.46% (70) |

### ipo_followon_short (main): FAIL
Crawler project's SEC form history. Short the session after a new S-1 or F-1 at a company that listed within the previous 120 sessions (an early follow-on or resale shelf); hold 20 or 40 days. Reason: fresh supply lands before the float has settled and IPO holders get a way out; risk: hot young stocks squeeze. Needs a margin account.

By test year (trades, net/trade): 2023: 3 / -6.85%, 2024: 4 / +18.98%, 2025: 8 / -13.95%
3-slot ~£1k account: -10.9%/yr, -0.22%/week, worst fall -45%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -24.31% (3*) · normal: -3.48% (8*) · hot: +11.13% (4*) |
| Movers following through | fading: -9.25% (8*) · running: +2.54% (7*) |
| VIX | <20: +8.20% (12*) · 20-30: -53.93% (2*) · 30+: -46.74% (1*) |
| S&P trend | up: +0.71% (13*) · down: -32.71% (2*) |
| S&P volatility vs normal | quiet: +5.69% (8*) · normal: -10.69% (5*) · stormy: -24.13% (2*) |

### ipo_followon_short (small): FAIL
Crawler project's SEC form history. Short the session after a new S-1 or F-1 at a company that listed within the previous 120 sessions (an early follow-on or resale shelf); hold 20 or 40 days. Reason: fresh supply lands before the float has settled and IPO holders get a way out; risk: hot young stocks squeeze. Needs a margin account.

By test year (trades, net/trade): 2022: 4 / +11.65%, 2024: 3 / -6.17%, 2025: 5 / -19.44%
3-slot ~£1k account: -8.1%/yr, -0.16%/week, worst fall -38%, 12 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.88% (1*) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +10.31% (4*) · normal: -4.40% (3*) · hot: -19.44% (5*) |
| Movers following through | fading: -7.42% (6*) · running: -4.11% (6*) |
| VIX | <20: -14.81% (7*) · 20-30: +6.90% (5*) · 30+: n/a (0) |
| S&P trend | up: -7.08% (10*) · down: +0.84% (2*) |
| S&P volatility vs normal | quiet: +13.68% (3*) · normal: -12.24% (9*) · stormy: n/a (0) |
