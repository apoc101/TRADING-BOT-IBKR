# Research loop round, 2026-12-07

Project-wide count: 282 ideas and about 29,392 settings tested (125 ideas / 1826 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| lev_etf_panic_long | main | FAIL | 94 | +0.77% | +0.43% | 0.00 | -0.14% | too few out-of-sample trades |
| lev_etf_panic_long | small | FAIL | 85 | +0.17% | - | nan | -0.07% | pass mark (+0.5%/trade net) |
| washout_leaders_long | main | FAIL | 346 | +1.90% | +0.39% | 0.03 | +0.14% | not steady across years |
| washout_leaders_long | small | FAIL | 366 | +12.47% | +0.50% | 0.01 | -0.02% | not steady across years |
| si_breakout_long | main | FAIL | 603 | +0.65% | +0.39% | 0.01 | -0.11% | not steady across years |
| si_breakout_long | small | FAIL | 303 | -0.62% | - | nan | -0.23% | pass mark (+0.5%/trade net) |

## Detail

### lev_etf_panic_long (main): FAIL
Fresh idea for the 2%/week gap (James 6 Dec 23:54: more high-% longs; rulebook allows 3x ETFs). Buy a 3x long US-equity ETF (fixed list of 26) after it has fallen 15% or 25%+ in 3 or 5 sessions and closes off its low; hold 3 or 5 days. Reason: forced de-leveraging flushes rebound; risk: 3x funds keep falling in a real bear market. Long-only, no borrow, cash account.

By test year (trades, net/trade): 2021: 8 / +2.27%, 2022: 31 / -0.15%, 2023: 2 / -3.25%, 2024: 19 / +2.52%, 2025: 34 / +0.51%
3-slot ~£1k account: -6.9%/yr, -0.14%/week, worst fall -54%, 69 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.72% (3*) · normal: -3.32% (52) · hot: +6.35% (34) |
| 20%+ movers (group heat) | cold: +3.66% (35) · normal: -1.33% (50) · hot: +1.17% (9*) |
| Movers following through | fading: -0.12% (72) · running: +3.67% (22*) |
| VIX | <20: -6.45% (22*) · 20-30: -0.08% (41) · 30+: +7.02% (31) |
| S&P trend | up: -0.65% (51) · down: +2.46% (43) |
| S&P volatility vs normal | quiet: -0.12% (6*) · normal: -2.66% (38) · stormy: +3.48% (50) |

### lev_etf_panic_long (small): FAIL
Fresh idea for the 2%/week gap (James 6 Dec 23:54: more high-% longs; rulebook allows 3x ETFs). Buy a 3x long US-equity ETF (fixed list of 26) after it has fallen 15% or 25%+ in 3 or 5 sessions and closes off its low; hold 3 or 5 days. Reason: forced de-leveraging flushes rebound; risk: 3x funds keep falling in a real bear market. Long-only, no borrow, cash account.

By test year (trades, net/trade): 2022: 54 / +1.10%, 2023: 9 / -3.50%, 2024: 6 / +5.60%, 2025: 16 / -2.96%
3-slot ~£1k account: -3.7%/yr, -0.07%/week, worst fall -22%, 65 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.58% (8*) · normal: -0.37% (46) · hot: +0.54% (30) |
| 20%+ movers (group heat) | cold: +0.49% (48) · normal: -0.42% (33) · hot: +1.18% (4*) |
| Movers following through | fading: +1.72% (69) · running: -6.53% (16*) |
| VIX | <20: -2.78% (7*) · 20-30: -1.01% (51) · 30+: +3.17% (27*) |
| S&P trend | up: -0.98% (24*) · down: +0.62% (61) |
| S&P volatility vs normal | quiet: -3.59% (7*) · normal: -1.32% (39) · stormy: +2.34% (39) |

### washout_leaders_long (main): FAIL
Fresh idea for the 2%/week gap. When the S&P 500 closes back above its 20-day average for the first time after a 7% or 10%+ fall from its high, buy the 20 or 50 stocks with the best 6-month gain; hold 20 or 40 days. Reason: leaders lead rebounds (momentum works best after the panic ends); risk: few trigger days, false restarts in bear markets. Long-only.

By test year (trades, net/trade): 2022: 223 / -2.83%, 2023: 66 / +9.64%, 2024: 28 / +11.94%, 2025: 29 / +10.87%
3-slot ~£1k account: +7.4%/yr, +0.14%/week, worst fall -32%, 24 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.01% (113) · normal: +0.73% (212) · hot: +13.03% (21*) |
| 20%+ movers (group heat) | cold: +3.21% (189) · normal: -0.26% (114) · hot: +1.81% (43) |
| Movers following through | fading: +5.68% (89) · running: +0.59% (257) |
| VIX | <20: +11.98% (74) · 20-30: -0.72% (246) · 30+: -2.12% (26*) |
| S&P trend | up: +11.83% (144) · down: -5.19% (202) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +1.34% (150) · stormy: +2.32% (196) |

### washout_leaders_long (small): FAIL
Fresh idea for the 2%/week gap. When the S&P 500 closes back above its 20-day average for the first time after a 7% or 10%+ fall from its high, buy the 20 or 50 stocks with the best 6-month gain; hold 20 or 40 days. Reason: leaders lead rebounds (momentum works best after the panic ends); risk: few trigger days, false restarts in bear markets. Long-only.

By test year (trades, net/trade): 2022: 229 / -1.97%, 2023: 72 / +9.80%, 2024: 33 / +9.20%, 2025: 32 / +125.19%
3-slot ~£1k account: -0.8%/yr, -0.02%/week, worst fall -38%, 24 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.08% (115) · normal: +18.25% (203) · hot: +0.96% (48) |
| 20%+ movers (group heat) | cold: +26.50% (191) · normal: -1.82% (123) · hot: -5.25% (52) |
| Movers following through | fading: +48.35% (91) · running: +0.60% (275) |
| VIX | <20: +7.12% (85) · 20-30: +15.09% (256) · 30+: +3.82% (25*) |
| S&P trend | up: +11.48% (155) · down: +13.20% (211) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +3.71% (160) · stormy: +19.28% (206) |

### si_breakout_long (main): FAIL
Fresh idea for the 2%/week gap, using the short-interest data. A crowded short (10% or 20%+ of shares short, as last published) closes above its prior 60-day high on 2x or 3x volume: buy and hold 5 or 10 days. Reason: shorts under water are forced to cover; risk: breakouts in heavily shorted stocks are often faded. Long-only.

By test year (trades, net/trade): 2021: 189 / +2.55%, 2022: 38 / -2.04%, 2023: 80 / +1.22%, 2024: 130 / +1.84%, 2025: 166 / -2.11%
3-slot ~£1k account: -5.3%/yr, -0.11%/week, worst fall -68%, 227 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.99% (86) · normal: -0.57% (268) · hot: +1.83% (245) |
| 20%+ movers (group heat) | cold: +5.87% (75) · normal: -0.91% (259) · hot: +0.70% (269) |
| Movers following through | fading: -0.86% (261) · running: +1.80% (342) |
| VIX | <20: -0.70% (418) · 20-30: +4.55% (170) · 30+: -5.89% (15*) |
| S&P trend | up: +0.71% (563) · down: -0.23% (40) |
| S&P volatility vs normal | quiet: +2.24% (312) · normal: -0.32% (261) · stormy: -7.43% (30) |

### si_breakout_long (small): FAIL
Fresh idea for the 2%/week gap, using the short-interest data. A crowded short (10% or 20%+ of shares short, as last published) closes above its prior 60-day high on 2x or 3x volume: buy and hold 5 or 10 days. Reason: shorts under water are forced to cover; risk: breakouts in heavily shorted stocks are often faded. Long-only.

By test year (trades, net/trade): 2021: 60 / -3.99%, 2022: 24 / -1.54%, 2023: 64 / +1.62%, 2024: 68 / +0.77%, 2025: 87 / -0.77%
3-slot ~£1k account: -11.5%/yr, -0.23%/week, worst fall -58%, 220 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.49% (36) · normal: -1.22% (121) · hot: +0.34% (146) |
| 20%+ movers (group heat) | cold: +2.76% (39) · normal: +0.61% (144) · hot: -3.19% (120) |
| Movers following through | fading: +1.89% (136) · running: -2.66% (167) |
| VIX | <20: -0.73% (218) · 20-30: +1.17% (71) · 30+: -7.95% (14*) |
| S&P trend | up: -0.64% (278) · down: -0.37% (25*) |
| S&P volatility vs normal | quiet: -0.13% (161) · normal: -1.47% (129) · stormy: +1.77% (13*) |
