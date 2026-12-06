# Research loop round, 2026-12-06

Project-wide count: 261 ideas and about 29,264 settings tested (104 ideas / 1698 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v8 | main | FAIL | 2612 | +1.72% | -0.35% | 0.92 | +0.59% | could be luck (deflated Sharpe) |
| strategy_switch_v7 | main | PROPOSE | 2253 | +2.39% | -0.33% | 0.95 | +0.09% | - |

## Detail

### strategy_switch_v8 (main): FAIL
James 6 Dec 18:04: is there a benefit to cutting a long hold early when it far exceeds the expected return? v8 = v1 plus a profit-take, stated before the run: close at the first close where the gain is 2x or 3x the trade's expected net ('fixed'), or once that is reached trail it and close after giving back a quarter of the best gain ('trail'). Reason: frees slots sooner and banks outsized moves; risk: it cuts the few big winners that carry the average. One idea.

By test year (trades, net/trade): 2021: 530 / +1.10%, 2022: 511 / +0.58%, 2023: 441 / +2.08%, 2024: 547 / +3.05%, 2025: 583 / +1.77%
3-slot ~£1k account: +35.6%/yr, +0.59%/week, worst fall -66%, 357 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.93% (475) · normal: +1.65% (956) · hot: +1.40% (1116) |
| 20%+ movers (group heat) | cold: +0.64% (772) · normal: +2.53% (1174) · hot: +1.55% (666) |
| Movers following through | fading: +2.14% (1328) · running: +1.28% (1284) |
| VIX | <20: +2.30% (1589) · 20-30: +0.52% (879) · 30+: +2.64% (144) |
| S&P trend | up: +2.03% (2077) · down: +0.51% (535) |
| S&P volatility vs normal | quiet: +2.07% (943) · normal: +1.55% (1332) · stormy: +1.42% (337) |

### strategy_switch_v7 (main): PROPOSE
James 6 Dec 17:48: compare the signal price with a live price at the open, work out the opportunity again and let a different stock take the slot. v7 = v1 with every candidate's expected net adjusted by its move from the signal close to the open (in the trade's direction, times 0.5 or 1), then re-ranked; best 3 that still clear the bar are taken. Both directions stated before the run: 'minus' (a gap in the trade's favour has used up edge) and 'plus' (it confirms the trade). History uses the opening print. One idea.

By test year (trades, net/trade): 2021: 472 / +1.57%, 2022: 468 / -0.24%, 2023: 323 / +4.98%, 2024: 447 / +3.55%, 2025: 543 / +2.89%
3-slot ~£1k account: +5.0%/yr, +0.09%/week, worst fall -74%, 220 trades taken.
Locked final year (2025-12-01 to 2026-12-04): 558 trades, +3.81% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.39% (398) · normal: +2.21% (800) · hot: +1.62% (989) |
| 20%+ movers (group heat) | cold: +2.10% (636) · normal: +3.15% (996) · hot: +1.48% (621) |
| Movers following through | fading: +3.11% (1141) · running: +1.66% (1112) |
| VIX | <20: +3.13% (1292) · 20-30: +1.13% (818) · 30+: +3.00% (143) |
| S&P trend | up: +2.79% (1753) · down: +1.00% (500) |
| S&P volatility vs normal | quiet: +2.83% (793) · normal: +2.37% (1144) · stormy: +1.39% (316) |
