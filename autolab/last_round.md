# Research loop round, 2026-12-07

Project-wide count: 276 ideas and about 29,344 settings tested (119 ideas / 1778 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| strategy_switch_v11 | main | FAIL | 2294 | +2.31% | -0.26% | 0.82 | +0.25% | could be luck (deflated Sharpe) |

## Detail

### strategy_switch_v11 (main): FAIL
New condition layers for the switch table (plan told to James 6 Dec 23:19; lesson from v4-v10: add information, not timing rules). v11 = v1 with ONE more layer in each market condition, stated before the run: the stock's own recent volatility against its normal (calm, normal, hot), whether big movers are following through (fading, running), or the stock's short interest (low, mid, high); or the S&P's own volatility in place of the trend. Walk-forward picks one each year. Reason: a part may pay only in hot stocks or crowded shorts; risk: thinner cells, noisier table. One idea.

By test year (trades, net/trade): 2021: 388 / +1.09%, 2022: 409 / +0.47%, 2023: 374 / +5.02%, 2024: 545 / +3.12%, 2025: 578 / +1.91%
3-slot ~£1k account: +14.1%/yr, +0.25%/week, worst fall -70%, 210 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.85% (353) · normal: +2.33% (812) · hot: +1.60% (1068) |
| 20%+ movers (group heat) | cold: +1.90% (591) · normal: +3.07% (1145) · hot: +1.18% (558) |
| Movers following through | fading: +2.42% (1201) · running: +2.18% (1093) |
| VIX | <20: +2.95% (1437) · 20-30: +0.72% (733) · 30+: +4.26% (124) |
| S&P trend | up: +2.48% (1859) · down: +1.59% (435) |
| S&P volatility vs normal | quiet: +2.59% (798) · normal: +2.32% (1202) · stormy: +1.49% (294) |
