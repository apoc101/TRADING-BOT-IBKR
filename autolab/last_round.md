# Research loop round, 2026-12-12

Project-wide count: 434 ideas and about 29,971 settings tested (272 ideas / 2366 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| residual_momentum_long | main | FAIL | 693 | +1.04% | +0.62% | 0.01 | +0.04% | not steady across years |
| residual_momentum_long | small | FAIL | 1089 | +1.03% | -0.08% | 0.01 | -0.09% | does not beat random stocks of the same volatility and liquidity |

## Detail

### residual_momentum_long (main): FAIL
Web research (Blitz, Huij and Martens 2011, residual momentum). Each month buy the 10 or 30 stocks with the best 12-1 month stock-specific return (after removing the part explained by the S&P 500), scaled by its volatility; hold 20 or 40 days. Reason: investors under-react to firm-specific news, and stripping out market moves avoids the momentum crashes that hit plain momentum after sharp rebounds. First test on the panel with delisted stocks. Long-only.

By test year (trades, net/trade): 2021: 83 / -4.72%, 2022: 237 / -0.46%, 2023: 89 / +2.27%, 2024: 76 / +5.70%, 2025: 208 / +2.81%
3-slot ~£1k account: +2.2%/yr, +0.04%/week, worst fall -58%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.83% (219) · normal: +0.23% (395) · hot: +0.13% (79) |
| 20%+ movers (group heat) | cold: +0.58% (102) · normal: +1.40% (434) · hot: +0.33% (157) |
| Movers following through | fading: +1.05% (423) · running: +1.03% (270) |
| VIX | <20: +0.01% (398) · 20-30: +3.84% (230) · 30+: -2.56% (65) |
| S&P trend | up: +0.43% (498) · down: +2.59% (195) |
| S&P volatility vs normal | quiet: +2.83% (206) · normal: -0.75% (353) · stormy: +2.99% (134) |

### residual_momentum_long (small): FAIL
Web research (Blitz, Huij and Martens 2011, residual momentum). Each month buy the 10 or 30 stocks with the best 12-1 month stock-specific return (after removing the part explained by the S&P 500), scaled by its volatility; hold 20 or 40 days. Reason: investors under-react to firm-specific news, and stripping out market moves avoids the momentum crashes that hit plain momentum after sharp rebounds. First test on the panel with delisted stocks. Long-only.

By test year (trades, net/trade): 2021: 326 / +1.43%, 2022: 232 / -0.69%, 2023: 242 / +2.67%, 2024: 76 / +2.13%, 2025: 213 / +0.03%
3-slot ~£1k account: -4.4%/yr, -0.09%/week, worst fall -61%, 102 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.03% (476) · normal: +0.30% (551) · hot: -0.17% (62) |
| 20%+ movers (group heat) | cold: +7.23% (109) · normal: +1.26% (725) · hot: -2.27% (255) |
| Movers following through | fading: +1.69% (668) · running: -0.03% (421) |
| VIX | <20: -1.06% (666) · 20-30: +5.15% (326) · 30+: +1.53% (97) |
| S&P trend | up: +0.73% (880) · down: +2.27% (209) |
| S&P volatility vs normal | quiet: +0.86% (482) · normal: +1.20% (478) · stormy: +1.02% (129) |
