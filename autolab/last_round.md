# Research loop round, 2026-12-06

Project-wide count: 259 ideas and about 29,256 settings tested (102 ideas / 1690 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v6 | main | FAIL | 2436 | +2.19% | -0.29% | 0.90 | +0.42% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v6 (main): FAIL
James 6 Dec 17:41: should picks be checked again at the open in case the pre-market picture has changed? v6 = v1 plus an open check, stated before the run: the day's picks are fixed before the open; a pick is skipped (not replaced) if the stock opens gapped 5% or 10%+ from the prior close in the trade's favour (the move has already happened), against it (something changed overnight), or either way. Borrow and halts cannot be tested on history. One idea.

By test year (trades, net/trade): 2021: 402 / +0.01%, 2022: 509 / +0.42%, 2023: 434 / +3.73%, 2024: 534 / +3.49%, 2025: 557 / +2.94%
3-slot ~£1k account: +24.5%/yr, +0.42%/week, worst fall -65%, 231 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.56% (434) · normal: +2.70% (906) · hot: +1.23% (1041) |
| 20%+ movers (group heat) | cold: +1.31% (756) · normal: +2.91% (1072) · hot: +2.01% (608) |
| Movers following through | fading: +2.78% (1229) · running: +1.59% (1207) |
| VIX | <20: +2.85% (1486) · 20-30: +0.65% (807) · 30+: +4.07% (143) |
| S&P trend | up: +2.52% (1906) · down: +1.00% (530) |
| S&P volatility vs normal | quiet: +2.56% (844) · normal: +2.03% (1261) · stormy: +1.88% (331) |
