# Research loop round, 2026-12-11

Project-wide count: 407 ideas and about 29,853 settings tested (250 ideas / 2287 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| rs_crash_day_long | main | FAIL | 534 | -2.46% | - | nan | -0.23% | pass mark (+0.5%/trade net) |
| rs_crash_day_long | small | FAIL | 384 | +1.24% | +2.94% | 0.00 | -0.03% | not steady across years |
| down_resilience_long | main | FAIL | 1123 | -1.29% | - | nan | +0.05% | pass mark (+0.5%/trade net) |
| down_resilience_long | small | FAIL | 1252 | -1.39% | - | nan | -0.56% | pass mark (+0.5%/trade net) |

## Detail

### rs_crash_day_long (main): FAIL
Relative-strength idea. On a day the S&P 500 ETF falls 2% or 3%+, buy the next open in stocks that closed up 3%+ on 1.5x volume; hold 10 or 20 days. Reason: buying against a rout shows strong demand, and those names lead the rebound; risk: one-off news. Long-only.

By test year (trades, net/trade): 2021: 155 / -5.28%, 2022: 211 / +0.94%, 2023: 8 / -9.22%, 2024: 47 / -2.42%, 2025: 113 / -4.49%
3-slot ~£1k account: -11.4%/yr, -0.23%/week, worst fall -55%, 60 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.38% (87) · normal: -2.93% (291) · hot: -0.21% (141) |
| 20%+ movers (group heat) | cold: +1.90% (177) · normal: -0.80% (197) · hot: -9.32% (160) |
| Movers following through | fading: +0.27% (250) · running: -4.86% (284) |
| VIX | <20: +2.86% (21*) · 20-30: -2.94% (225) · 30+: -2.47% (288) |
| S&P trend | up: -6.30% (242) · down: +0.73% (292) |
| S&P volatility vs normal | quiet: -9.97% (146) · normal: +0.01% (170) · stormy: +0.65% (218) |

### rs_crash_day_long (small): FAIL
Relative-strength idea. On a day the S&P 500 ETF falls 2% or 3%+, buy the next open in stocks that closed up 3%+ on 1.5x volume; hold 10 or 20 days. Reason: buying against a rout shows strong demand, and those names lead the rebound; risk: one-off news. Long-only.

By test year (trades, net/trade): 2021: 94 / -2.84%, 2022: 188 / +3.20%, 2023: 8 / -1.75%, 2024: 39 / +1.23%, 2025: 55 / +1.97%
3-slot ~£1k account: -1.3%/yr, -0.03%/week, worst fall -42%, 63 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (75) · normal: +1.17% (200) · hot: +2.35% (99) |
| 20%+ movers (group heat) | cold: +3.20% (118) · normal: +0.73% (170) · hot: -0.26% (96) |
| Movers following through | fading: +0.75% (190) · running: +1.73% (194) |
| VIX | <20: -11.92% (10*) · 20-30: +1.74% (176) · 30+: +1.46% (198) |
| S&P trend | up: -0.25% (159) · down: +2.29% (225) |
| S&P volatility vs normal | quiet: -1.51% (79) · normal: +0.86% (140) · stormy: +2.88% (165) |

### down_resilience_long (main): FAIL
Web research (downside beta, Ang, Chen and Xing 2006, tested here in its defensive form). Each month buy the 10 or 30 stocks that held up best on the market's down days over the last 120 sessions; hold 20 or 40 days. Reason: steady defensive demand; risk: the opposite (high downside beta earns more) is the paper's finding. Long-only.

By test year (trades, net/trade): 2021: 244 / -4.71%, 2022: 226 / -2.92%, 2023: 222 / -3.08%, 2024: 228 / +3.18%, 2025: 203 / +1.57%
3-slot ~£1k account: +2.9%/yr, +0.05%/week, worst fall -65%, 84 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.13% (506) · normal: +0.30% (469) · hot: -5.95% (133) |
| 20%+ movers (group heat) | cold: +0.75% (256) · normal: -1.53% (732) · hot: -3.88% (135) |
| Movers following through | fading: -1.52% (550) · running: -1.07% (573) |
| VIX | <20: -2.20% (733) · 20-30: +4.67% (299) · 30+: -13.56% (91) |
| S&P trend | up: -1.54% (922) · down: -0.16% (201) |
| S&P volatility vs normal | quiet: -0.58% (435) · normal: -1.82% (564) · stormy: -1.38% (124) |

### down_resilience_long (small): FAIL
Web research (downside beta, Ang, Chen and Xing 2006, tested here in its defensive form). Each month buy the 10 or 30 stocks that held up best on the market's down days over the last 120 sessions; hold 20 or 40 days. Reason: steady defensive demand; risk: the opposite (high downside beta earns more) is the paper's finding. Long-only.

By test year (trades, net/trade): 2021: 248 / -5.82%, 2022: 246 / -3.27%, 2023: 294 / -3.26%, 2024: 244 / -0.15%, 2025: 220 / +6.83%
3-slot ~£1k account: -25.2%/yr, -0.56%/week, worst fall -84%, 88 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.69% (606) · normal: +4.42% (462) · hot: -3.55% (150) |
| 20%+ movers (group heat) | cold: -0.97% (284) · normal: -0.66% (815) · hot: -6.08% (153) |
| Movers following through | fading: -0.63% (599) · running: -2.09% (653) |
| VIX | <20: -5.19% (785) · 20-30: +7.64% (372) · 30+: -5.34% (95) |
| S&P trend | up: -4.42% (1023) · down: +12.16% (229) |
| S&P volatility vs normal | quiet: -2.36% (492) · normal: -4.85% (622) · stormy: +17.66% (138) |
