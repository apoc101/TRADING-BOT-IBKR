# Research loop round, 2026-12-08

Project-wide count: 303 ideas and about 29,509 settings tested (146 ideas / 1943 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| rare_events_long_book | main | FAIL | 1161 | +4.01% | +1.57% | 0.71 | +0.42% | could be luck (deflated Sharpe) |

## Detail

### rare_events_long_book (main): FAIL
Told to James 7 Dec 22:25: today's best results were rare, event-timed longs, each too thin to pass alone; pool them as one book, as the fade shorts were. Parts by a rule fixed before the run: every long idea in the ledger that cleared the pass mark and failed only on trade count (20% gap-and-hold, forward split, Russell climbers, 3x ETF panic dip, 3x ETF trend dip, rebound leaders in an uptrend, turnaround hire), each on its own walk-forward settings. Risk: the parts were picked knowing their test results, so the pooled average flatters; long-only, no borrow.

By test year (trades, net/trade): 2021: 217 / +6.44%, 2022: 225 / -1.37%, 2023: 220 / +4.56%, 2024: 268 / +5.18%, 2025: 231 / +5.08%
3-slot ~£1k account: +24.2%/yr, +0.42%/week, worst fall -38%, 208 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.21% (324) · normal: +2.19% (556) · hot: +6.55% (271) |
| 20%+ movers (group heat) | cold: +2.51% (375) · normal: +4.05% (515) · hot: +6.00% (271) |
| Movers following through | fading: +5.08% (587) · running: +2.91% (574) |
| VIX | <20: +4.61% (676) · 20-30: +2.70% (414) · 30+: +5.96% (71) |
| S&P trend | up: +4.58% (985) · down: +0.84% (176) |
| S&P volatility vs normal | quiet: +2.39% (238) · normal: +4.85% (597) · stormy: +3.65% (326) |
