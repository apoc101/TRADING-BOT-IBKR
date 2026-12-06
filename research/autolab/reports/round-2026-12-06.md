# Research loop round, 2026-12-06

Project-wide count: 242 ideas and about 29,195 settings tested (85 ideas / 1629 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_book | main | PROPOSE | 2612 | +2.27% | -0.34% | 0.95 | +0.40% | - |

## Detail

### strategy_switch_book (main): PROPOSE
James 6 Dec: a bot that picks the strategy that suits the market now. 24 already-tested long and short strategies; each is switched on only in the market conditions (VIX band, S&P trend, small-cap movers temperature) where it paid in EARLIER years (band averages shrunk toward the strategy's own average), at most 3 trades a day, best expected first. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 530 / +0.78%, 2022: 511 / +0.50%, 2023: 441 / +3.71%, 2024: 547 / +3.58%, 2025: 583 / +2.87%
3-slot ~£1k account: +23.3%/yr, +0.40%/week, worst fall -70%, 231 trades taken.
Locked final year (2025-12-01 to 2026-12-04): 577 trades, +4.02% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.62% (475) · normal: +2.89% (956) · hot: +1.14% (1116) |
| 20%+ movers (group heat) | cold: +1.37% (772) · normal: +3.23% (1174) · hot: +1.63% (666) |
| Movers following through | fading: +3.02% (1328) · running: +1.49% (1284) |
| VIX | <20: +2.96% (1589) · 20-30: +0.73% (879) · 30+: +4.05% (144) |
| S&P trend | up: +2.57% (2077) · down: +1.11% (535) |
| S&P volatility vs normal | quiet: +2.70% (943) · normal: +2.10% (1332) · stormy: +1.74% (337) |
