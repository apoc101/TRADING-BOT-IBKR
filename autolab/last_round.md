# Research loop round, 2026-12-07

Project-wide count: 274 ideas and about 29,338 settings tested (117 ideas / 1772 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v9 | main | FAIL | 2612 | +1.62% | -0.35% | 0.53 | +0.23% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v9 (main): FAIL
Tail protection for shorts (plan told to James 6 Dec 23:19; stakes can now reach 10%, and the worst shorts on history lost 140-260%). v9 = v1 plus a resting buy-stop on every short at 50% or 100% above the entry price, filled at the stop or at the open if the stock gaps through it. Stated before the run. Reason: caps the squeeze tail; risk: stops out shorts that would have come back. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 530 / -0.35%, 2022: 511 / +0.47%, 2023: 441 / +2.77%, 2024: 547 / +2.89%, 2025: 583 / +2.34%
3-slot ~£1k account: +12.4%/yr, +0.23%/week, worst fall -74%, 218 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.01% (475) · normal: +2.71% (956) · hot: +0.21% (1116) |
| 20%+ movers (group heat) | cold: +0.85% (772) · normal: +2.49% (1174) · hot: +0.98% (666) |
| Movers following through | fading: +2.44% (1328) · running: +0.76% (1284) |
| VIX | <20: +2.29% (1589) · 20-30: +0.01% (879) · 30+: +3.93% (144) |
| S&P trend | up: +1.81% (2077) · down: +0.87% (535) |
| S&P volatility vs normal | quiet: +1.56% (943) · normal: +1.71% (1332) · stormy: +1.43% (337) |
