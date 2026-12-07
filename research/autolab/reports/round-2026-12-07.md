# Research loop round, 2026-12-07

Project-wide count: 298 ideas and about 29,492 settings tested (141 ideas / 1926 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| despac_short | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| despac_short | small | FAIL | 8 | -8.46% | - | nan | -0.13% | pass mark (+0.5%/trade net) |
| default_short | main | FAIL | 56 | -0.77% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| default_short | small | FAIL | 15 | +0.49% | - | nan | +0.01% | pass mark (+0.5%/trade net) |
| new_boss_turnaround_long | main | FAIL | 60 | +8.82% | +1.89% | 0.07 | +0.50% | too few out-of-sample trades |
| new_boss_turnaround_long | small | FAIL | 63 | +3.30% | +0.94% | 0.09 | +0.18% | too few out-of-sample trades |

## Detail

### despac_short (main): FAIL
From James's Alphanume repo (7 Dec, Event-Driven: De-SPACs), rebuilt on our SEC 8-K store. Short a stock when its de-SPAC completes (8-K item 5.06), at the next open or 5 sessions later; hold 5, 20 or 60 days. Reason: redemptions, PIPE and lock-up selling reprice an adversely selected listing; risk: tiny floats after redemptions squeeze, and borrow is scarce. Needs a margin account.


### despac_short (small): FAIL
From James's Alphanume repo (7 Dec, Event-Driven: De-SPACs), rebuilt on our SEC 8-K store. Short a stock when its de-SPAC completes (8-K item 5.06), at the next open or 5 sessions later; hold 5, 20 or 60 days. Reason: redemptions, PIPE and lock-up selling reprice an adversely selected listing; risk: tiny floats after redemptions squeeze, and borrow is scarce. Needs a margin account.

By test year (trades, net/trade): 2022: 6 / -8.13%, 2023: 1 / +1.45%, 2025: 1 / -20.37%
3-slot ~£1k account: -6.4%/yr, -0.13%/week, worst fall -16%, 8 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: -8.46% (8*) |
| 20%+ movers (group heat) | cold: -9.90% (2*) · normal: -5.77% (5*) · hot: -19.02% (1*) |
| Movers following through | fading: -20.21% (3*) · running: -1.41% (5*) |
| VIX | <20: -9.46% (2*) · 20-30: -18.85% (3*) · 30+: +2.60% (3*) |
| S&P trend | up: -13.84% (3*) · down: -5.23% (5*) |
| S&P volatility vs normal | quiet: -9.46% (2*) · normal: -21.24% (1*) · stormy: -5.50% (5*) |

### default_short (main): FAIL
From James's Alphanume repo (7 Dec, Event-Driven: corporate defaults), rebuilt on our SEC 8-K store. Short the next open after a debt-acceleration filing (8-K item 2.04), or that plus bankruptcy filings (1.03); hold 5 or 20 days. Reason: distress keeps repricing; risk: dead-cat squeezes, halts and scarce borrow. Needs a margin account.

By test year (trades, net/trade): 2021: 22 / -1.28%, 2022: 11 / -4.69%, 2023: 5 / +0.94%, 2024: 6 / +0.84%, 2025: 12 / +2.27%
3-slot ~£1k account: -2.9%/yr, -0.06%/week, worst fall -30%, 55 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.07% (24*) · normal: -0.90% (23*) · hot: +0.39% (9*) |
| 20%+ movers (group heat) | cold: -5.13% (16*) · normal: +1.37% (25*) · hot: +0.33% (15*) |
| Movers following through | fading: -0.45% (33) · running: -1.23% (23*) |
| VIX | <20: +1.29% (38) · 20-30: -4.05% (16*) · 30+: -13.56% (2*) |
| S&P trend | up: -0.28% (50) · down: -4.80% (6*) |
| S&P volatility vs normal | quiet: +0.36% (25*) · normal: -0.20% (26*) · stormy: -9.37% (5*) |

### default_short (small): FAIL
From James's Alphanume repo (7 Dec, Event-Driven: corporate defaults), rebuilt on our SEC 8-K store. Short the next open after a debt-acceleration filing (8-K item 2.04), or that plus bankruptcy filings (1.03); hold 5 or 20 days. Reason: distress keeps repricing; risk: dead-cat squeezes, halts and scarce borrow. Needs a margin account.

By test year (trades, net/trade): 2023: 4 / -1.43%, 2024: 4 / +0.93%, 2025: 7 / +1.34%
3-slot ~£1k account: +0.8%/yr, +0.01%/week, worst fall -4%, 15 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.33% (10*) · normal: -3.48% (4*) · hot: +7.99% (1*) |
| 20%+ movers (group heat) | cold: -4.02% (2*) · normal: +0.26% (8*) · hot: +2.66% (5*) |
| Movers following through | fading: -2.97% (5*) · running: +2.22% (10*) |
| VIX | <20: +1.24% (13*) · 20-30: -4.40% (2*) · 30+: n/a (0) |
| S&P trend | up: +0.61% (14*) · down: -1.20% (1*) |
| S&P volatility vs normal | quiet: +2.53% (4*) · normal: -0.25% (11*) · stormy: n/a (0) |

### new_boss_turnaround_long (main): FAIL
Fresh idea for the 2%/week gap. A packaged officer appointment (8-K item 5.02 with exhibits) at a stock down 30% or 50%+ over 60 sessions: buy and hold 20 or 40 days. Reason: boards replace management at the low and a credible hire resets expectations; risk: the change confirms deeper trouble. Long-only.

By test year (trades, net/trade): 2021: 13 / +13.17%, 2022: 28 / +2.22%, 2023: 5 / +18.72%, 2024: 6 / +26.39%, 2025: 8 / +5.50%
3-slot ~£1k account: +29.6%/yr, +0.50%/week, worst fall -32%, 36 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +16.11% (6*) · normal: +4.96% (29*) · hot: +12.74% (23*) |
| 20%+ movers (group heat) | cold: +10.05% (21*) · normal: +10.42% (31) · hot: -0.61% (8*) |
| Movers following through | fading: +14.14% (29*) · running: +3.84% (31) |
| VIX | <20: +5.61% (22*) · 20-30: +10.78% (27*) · 30+: +10.45% (11*) |
| S&P trend | up: +5.02% (35) · down: +14.14% (25*) |
| S&P volatility vs normal | quiet: +20.48% (11*) · normal: +13.35% (23*) · stormy: -0.11% (26*) |

### new_boss_turnaround_long (small): FAIL
Fresh idea for the 2%/week gap. A packaged officer appointment (8-K item 5.02 with exhibits) at a stock down 30% or 50%+ over 60 sessions: buy and hold 20 or 40 days. Reason: boards replace management at the low and a credible hire resets expectations; risk: the change confirms deeper trouble. Long-only.

By test year (trades, net/trade): 2021: 13 / +5.58%, 2022: 23 / -1.98%, 2023: 4 / +23.51%, 2024: 11 / +14.55%, 2025: 12 / -6.11%
3-slot ~£1k account: +9.9%/yr, +0.18%/week, worst fall -42%, 55 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.15% (16*) · normal: -2.62% (25*) · hot: +10.85% (22*) |
| 20%+ movers (group heat) | cold: -0.23% (19*) · normal: +9.22% (30) · hot: -4.62% (14*) |
| Movers following through | fading: +4.83% (34) · running: +1.50% (29*) |
| VIX | <20: +3.35% (32) · 20-30: +4.85% (24*) · 30+: -2.28% (7*) |
| S&P trend | up: +3.79% (42) · down: +2.32% (21*) |
| S&P volatility vs normal | quiet: -0.95% (10*) · normal: +7.33% (38) · stormy: -4.08% (15*) |
