# Research loop round, 2026-12-06

Project-wide count: 237 ideas and about 29,171 settings tested (80 ideas / 1605 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| spike_raise_short | main | FAIL | 46 | +1.01% | -1.37% | 0.00 | -0.01% | too few out-of-sample trades |
| spike_raise_short | small | FAIL | 84 | +0.40% | - | nan | -0.03% | pass mark (+0.5%/trade net) |
| short_ratio_low_long | main | FAIL | 2924 | -0.14% | - | nan | +0.02% | pass mark (+0.5%/trade net) |
| short_ratio_low_long | small | FAIL | 2776 | -0.24% | - | nan | -0.07% | pass mark (+0.5%/trade net) |

## Detail

### spike_raise_short (main): FAIL
Daily-review W2026-12-04-3 / news tracker N-offering, rebuilt from SEC 8-Ks back to 2015: a stock up 50% or 100%+ in 5 sessions files an 8-K for unregistered share sales (3.02), or 3.02 or a material agreement (1.01, often the underwriting deal); short the next open, hold 5 or 10. Companies sell stock into spikes. Needs a margin account.

By test year (trades, net/trade): 2022: 7 / -0.23%, 2023: 5 / -11.47%, 2024: 12 / +4.29%, 2025: 22 / +2.45%
3-slot ~£1k account: -0.3%/yr, -0.01%/week, worst fall -41%, 45 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.46% (5*) · normal: +11.75% (8*) · hot: -1.67% (33) |
| 20%+ movers (group heat) | cold: -5.08% (4*) · normal: -4.21% (22*) · hot: +7.96% (20*) |
| Movers following through | fading: +0.21% (16*) · running: +1.43% (30) |
| VIX | <20: +3.01% (34) · 20-30: -4.79% (9*) · 30+: -4.33% (3*) |
| S&P trend | up: +2.14% (39) · down: -5.30% (7*) |
| S&P volatility vs normal | quiet: +3.41% (18*) · normal: +1.75% (22*) · stormy: -8.91% (6*) |

### spike_raise_short (small): FAIL
Daily-review W2026-12-04-3 / news tracker N-offering, rebuilt from SEC 8-Ks back to 2015: a stock up 50% or 100%+ in 5 sessions files an 8-K for unregistered share sales (3.02), or 3.02 or a material agreement (1.01, often the underwriting deal); short the next open, hold 5 or 10. Companies sell stock into spikes. Needs a margin account.

By test year (trades, net/trade): 2021: 27 / +1.83%, 2022: 9 / -0.28%, 2023: 9 / +1.77%, 2024: 18 / -2.24%, 2025: 21 / +0.53%
3-slot ~£1k account: -1.5%/yr, -0.03%/week, worst fall -44%, 82 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.14% (4*) · normal: +6.46% (6*) · hot: -0.61% (70) |
| 20%+ movers (group heat) | cold: +2.04% (8*) · normal: -1.55% (37) · hot: +1.91% (39) |
| Movers following through | fading: +0.25% (30) · running: +0.48% (54) |
| VIX | <20: +0.40% (49) · 20-30: +1.94% (31) · 30+: -11.55% (4*) |
| S&P trend | up: +1.47% (73) · down: -6.69% (11*) |
| S&P volatility vs normal | quiet: +0.98% (40) · normal: +1.23% (35) · stormy: -5.39% (9*) |

### short_ratio_low_long (main): FAIL
New data (FINRA Reg SHO daily short volume, 2018 on): each week buy the 10 or 30 stocks whose short-sale share of volume over 5 days fell furthest below their own 60-day norm (short sellers, often informed, stepping away); hold 5 or 10 days. Long-only.

By test year (trades, net/trade): 2021: 432 / +0.06%, 2022: 1229 / -0.76%, 2023: 430 / +0.06%, 2024: 444 / +0.84%, 2025: 389 / +0.26%
3-slot ~£1k account: +1.1%/yr, +0.02%/week, worst fall -38%, 267 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.35% (1023) · normal: -0.23% (1568) · hot: +0.73% (322) |
| 20%+ movers (group heat) | cold: -0.04% (1112) · normal: -0.28% (1301) · hot: +0.02% (511) |
| Movers following through | fading: -0.43% (1452) · running: +0.15% (1472) |
| VIX | <20: -0.36% (1450) · 20-30: -0.61% (1173) · 30+: +2.77% (301) |
| S&P trend | up: -0.03% (1814) · down: -0.32% (1110) |
| S&P volatility vs normal | quiet: -0.06% (792) · normal: -0.35% (1562) · stormy: +0.32% (570) |

### short_ratio_low_long (small): FAIL
New data (FINRA Reg SHO daily short volume, 2018 on): each week buy the 10 or 30 stocks whose short-sale share of volume over 5 days fell furthest below their own 60-day norm (short sellers, often informed, stepping away); hold 5 or 10 days. Long-only.

By test year (trades, net/trade): 2021: 439 / +0.69%, 2022: 436 / -1.79%, 2023: 434 / -0.33%, 2024: 446 / -0.21%, 2025: 1021 / +0.04%
3-slot ~£1k account: -3.4%/yr, -0.07%/week, worst fall -56%, 267 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.12% (1115) · normal: -0.40% (1342) · hot: +0.35% (285) |
| 20%+ movers (group heat) | cold: -0.49% (754) · normal: -0.15% (1244) · hot: -0.15% (778) |
| Movers following through | fading: -0.16% (1381) · running: -0.33% (1395) |
| VIX | <20: -0.75% (1855) · 20-30: -0.19% (744) · 30+: +4.87% (177) |
| S&P trend | up: -0.35% (2208) · down: +0.18% (568) |
| S&P volatility vs normal | quiet: -0.05% (1005) · normal: -0.54% (1397) · stormy: +0.36% (374) |
