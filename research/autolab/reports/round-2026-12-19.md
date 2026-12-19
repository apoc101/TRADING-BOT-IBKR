# Research loop round, 2026-12-19

Project-wide count: 551 ideas and about 30,566 settings tested (389 ideas / 2961 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| gap_hold_follow_long | main | FAIL | 93 | +4.68% | +0.91% | 0.01 | +0.50% | too few out-of-sample trades |
| gap_hold_follow_long | small | FAIL | 198 | +0.40% | - | nan | +0.10% | pass mark (+0.5%/trade net) |

## Detail

### gap_hold_follow_long (main): FAIL
B154, weekly pattern study W2026-12-18-1. gap_hold_long (big gap up that closes strong on 3x volume) taken only when the follow-through gauge is positive (last 5 sessions' 10%+ movers gained the day after). One pre-set condition, counted as its own idea. Reason: mover continuation flips week to week with market breadth. Long-only.

By test year (trades, net/trade): 2021: 14 / +21.84%, 2022: 28 / -3.26%, 2023: 16 / +3.69%, 2024: 17 / -0.04%, 2025: 18 / +8.99%
3-slot ~£1k account: +29.4%/yr, +0.50%/week, worst fall -18%, 69 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +48.23% (2*) · normal: +16.92% (5*) · hot: +3.11% (85) |
| 20%+ movers (group heat) | cold: +1.42% (7*) · normal: +2.95% (33) · hot: +6.18% (53) |
| Movers following through | fading: n/a (0) · running: +4.68% (93) |
| VIX | <20: +5.69% (45) · 20-30: +4.79% (43) · 30+: -5.42% (5*) |
| S&P trend | up: +6.51% (59) · down: +1.49% (34) |
| S&P volatility vs normal | quiet: +5.41% (27*) · normal: +6.92% (42) · stormy: -0.08% (24*) |

### gap_hold_follow_long (small): FAIL
B154, weekly pattern study W2026-12-18-1. gap_hold_long (big gap up that closes strong on 3x volume) taken only when the follow-through gauge is positive (last 5 sessions' 10%+ movers gained the day after). One pre-set condition, counted as its own idea. Reason: mover continuation flips week to week with market breadth. Long-only.

By test year (trades, net/trade): 2021: 53 / -2.78%, 2022: 55 / -0.06%, 2023: 49 / +5.23%, 2024: 19 / +1.91%, 2025: 22 / -2.83%
3-slot ~£1k account: +5.5%/yr, +0.10%/week, worst fall -41%, 128 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.47% (1*) · normal: +2.87% (18*) · hot: +0.57% (172) |
| 20%+ movers (group heat) | cold: +3.97% (13*) · normal: +0.86% (100) · hot: -0.68% (85) |
| Movers following through | fading: n/a (0) · running: +0.40% (198) |
| VIX | <20: -0.19% (100) · 20-30: +1.62% (90) · 30+: -5.90% (8*) |
| S&P trend | up: +0.06% (131) · down: +1.08% (67) |
| S&P volatility vs normal | quiet: +2.01% (73) · normal: +0.08% (88) · stormy: -1.99% (37) |
