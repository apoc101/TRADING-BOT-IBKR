# Research loop round, 2026-12-06

Project-wide count: 258 ideas and about 29,250 settings tested (101 ideas / 1684 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v5 | main | PROPOSE | 2612 | +2.32% | -0.32% | 0.98 | +0.61% | - |

## Detail

### strategy_switch_v5 (main): PROPOSE
James 6 Dec 17:00: 'does it take market conditions into account when selling?' v1 uses conditions only to open trades; each then runs its fixed hold. v5 = v1 plus a condition-aware exit, stated before the run: close an open trade at the close of the first later day whose market condition (VIX band, S&P trend, movers) switches its strategy off, either always ('all') or only if the trade is losing then ('losing'). Reason: a strategy that only pays in some conditions should not be held through the ones where it loses. Max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 530 / +0.66%, 2022: 511 / +1.47%, 2023: 441 / +3.02%, 2024: 547 / +3.24%, 2025: 583 / +3.18%
3-slot ~£1k account: +37.4%/yr, +0.61%/week, worst fall -73%, 288 trades taken.
Locked final year (2025-12-01 to 2026-12-04): 577 trades, +3.04% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (475) · normal: +2.57% (956) · hot: +1.66% (1116) |
| 20%+ movers (group heat) | cold: +1.64% (772) · normal: +3.08% (1174) · hot: +1.78% (666) |
| Movers following through | fading: +3.14% (1328) · running: +1.48% (1284) |
| VIX | <20: +2.91% (1589) · 20-30: +0.93% (879) · 30+: +4.31% (144) |
| S&P trend | up: +2.51% (2077) · down: +1.59% (535) |
| S&P volatility vs normal | quiet: +2.34% (943) · normal: +2.28% (1332) · stormy: +2.46% (337) |
