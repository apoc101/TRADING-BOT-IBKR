# Research loop round, 2026-12-10

Project-wide count: 381 ideas and about 29,757 settings tested (224 ideas / 2191 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| shelf_takedown_absorbed_long | main | FAIL | 1503 | +0.62% | +0.27% | 0.00 | -0.13% | does not beat random stocks |
| shelf_takedown_absorbed_long | small | FAIL | 546 | -0.60% | - | nan | -0.22% | pass mark (+0.5%/trade net) |

## Detail

### shelf_takedown_absorbed_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a shelf takedown (424B5) at a seasoned company whose stock closed flat-or-up (0% or +2%) on the filing day; hold 10 or 20 days. Reason: an offering absorbed without a price hit shows real demand, and the overhang is gone once it prices; risk: at-the-market programs keep selling. Long-only.

By test year (trades, net/trade): 2021: 382 / +0.97%, 2022: 226 / -1.52%, 2023: 223 / +0.15%, 2024: 317 / +0.90%, 2025: 355 / +1.65%
3-slot ~£1k account: -6.4%/yr, -0.13%/week, worst fall -60%, 175 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.29% (497) · normal: +0.22% (801) · hot: +0.55% (205) |
| 20%+ movers (group heat) | cold: +0.74% (271) · normal: +0.26% (756) · hot: +1.11% (476) |
| Movers following through | fading: +0.77% (769) · running: +0.46% (734) |
| VIX | <20: +0.26% (1011) · 20-30: +1.13% (453) · 30+: +3.98% (39) |
| S&P trend | up: +0.71% (1272) · down: +0.13% (231) |
| S&P volatility vs normal | quiet: +0.39% (585) · normal: +1.00% (743) · stormy: -0.27% (175) |

### shelf_takedown_absorbed_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a shelf takedown (424B5) at a seasoned company whose stock closed flat-or-up (0% or +2%) on the filing day; hold 10 or 20 days. Reason: an offering absorbed without a price hit shows real demand, and the overhang is gone once it prices; risk: at-the-market programs keep selling. Long-only.

By test year (trades, net/trade): 2021: 159 / -2.33%, 2022: 83 / -1.81%, 2023: 90 / -0.60%, 2024: 118 / +1.30%, 2025: 96 / +0.95%
3-slot ~£1k account: -10.9%/yr, -0.22%/week, worst fall -65%, 182 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.53% (160) · normal: -0.53% (270) · hot: -0.87% (116) |
| 20%+ movers (group heat) | cold: +1.33% (99) · normal: -0.14% (280) · hot: -2.53% (167) |
| Movers following through | fading: -0.59% (291) · running: -0.62% (255) |
| VIX | <20: -0.05% (366) · 20-30: -2.56% (164) · 30+: +6.72% (16*) |
| S&P trend | up: -0.80% (474) · down: +0.67% (72) |
| S&P volatility vs normal | quiet: -1.83% (234) · normal: -0.27% (260) · stormy: +3.26% (52) |
