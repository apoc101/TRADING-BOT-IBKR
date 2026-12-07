# Research loop round, 2026-12-07

Project-wide count: 275 ideas and about 29,340 settings tested (118 ideas / 1774 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v10 | main | FAIL | 2558 | +2.20% | -0.28% | 0.95 | +0.46% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v10 (main): FAIL
Real borrow in the switcher (plan told to James 6 Dec 23:19; Monday's first pick BNAI cannot be borrowed). v10 = v1 with every short dropped if its estimated borrow fee (model on IBKR fees, data known that day) is above 30% or 100% a year; the next-best candidate takes the slot. Stated before the run. Asks how much of the switcher survives on shorts a broker would lend. One idea.

By test year (trades, net/trade): 2021: 513 / +0.73%, 2022: 510 / +0.53%, 2023: 433 / +3.48%, 2024: 531 / +3.48%, 2025: 571 / +2.84%
3-slot ~£1k account: +27.2%/yr, +0.46%/week, worst fall -61%, 239 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.24% (479) · normal: +2.63% (987) · hot: +1.44% (1034) |
| 20%+ movers (group heat) | cold: +1.20% (759) · normal: +3.27% (1143) · hot: +1.48% (656) |
| Movers following through | fading: +2.91% (1297) · running: +1.47% (1261) |
| VIX | <20: +2.80% (1552) · 20-30: +0.81% (862) · 30+: +4.05% (144) |
| S&P trend | up: +2.50% (2027) · down: +1.05% (531) |
| S&P volatility vs normal | quiet: +2.26% (921) · normal: +2.27% (1307) · stormy: +1.75% (330) |
