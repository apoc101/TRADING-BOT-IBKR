# Research loop round, 2026-12-23

Project-wide count: 664 ideas and about 31,670 settings tested (407 ideas / 3021 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| convert_issue_rebound_long | main | FAIL | 366 | +0.32% | - | nan | -0.27% | pass mark (+0.5%/trade net) |
| convert_issue_rebound_long | small | FAIL | 150 | -1.54% | - | nan | -0.34% | pass mark (+0.5%/trade net) |

## Detail

### convert_issue_rebound_long (main): FAIL
SEC 8-K store. Web research (de Jong, Dutordoir, van Genuchten and Verwijmeren 2012, 'Convertible arbitrage price pressure and short-sale constraints', Financial Analysts Journal). Buy the next open after an 8-K that reports a new agreement, a new debt obligation and an unregistered equity sale together (items 1.01, 2.03 and 3.02, no deal closing), the usual filing when a convertible note placement closes; hold 10 or 20 days. Reason: much of the fall around a convertible issue is hedge funds shorting the shares against the notes, and that selling ends once the deal is placed; risk: the filing pattern also catches other financings, and the company did just add debt. Different from the failed dilution and debt-raise shorts (those shorted single items; this buys the three together). Long-only.

By test year (trades, net/trade): 2021: 93 / -1.88%, 2022: 45 / -2.50%, 2023: 44 / +0.85%, 2024: 80 / +2.60%, 2025: 104 / +1.52%
3-slot ~£1k account: -13.1%/yr, -0.27%/week, worst fall -70%, 140 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.41% (92) · normal: +0.03% (211) · hot: -0.31% (63) |
| 20%+ movers (group heat) | cold: +0.22% (42) · normal: -0.16% (184) · hot: +0.97% (140) |
| Movers following through | fading: -0.02% (212) · running: +0.78% (154) |
| VIX | <20: +0.64% (251) · 20-30: -1.20% (104) · 30+: +7.29% (11*) |
| S&P trend | up: +0.56% (314) · down: -1.14% (52) |
| S&P volatility vs normal | quiet: +1.33% (168) · normal: -0.01% (167) · stormy: -3.38% (31) |

### convert_issue_rebound_long (small): FAIL
SEC 8-K store. Web research (de Jong, Dutordoir, van Genuchten and Verwijmeren 2012, 'Convertible arbitrage price pressure and short-sale constraints', Financial Analysts Journal). Buy the next open after an 8-K that reports a new agreement, a new debt obligation and an unregistered equity sale together (items 1.01, 2.03 and 3.02, no deal closing), the usual filing when a convertible note placement closes; hold 10 or 20 days. Reason: much of the fall around a convertible issue is hedge funds shorting the shares against the notes, and that selling ends once the deal is placed; risk: the filing pattern also catches other financings, and the company did just add debt. Different from the failed dilution and debt-raise shorts (those shorted single items; this buys the three together). Long-only.

By test year (trades, net/trade): 2021: 36 / +3.38%, 2022: 25 / +2.11%, 2023: 31 / +3.17%, 2024: 28 / -3.66%, 2025: 30 / -13.39%
3-slot ~£1k account: -16.0%/yr, -0.34%/week, worst fall -76%, 114 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.24% (36) · normal: -1.70% (63) · hot: -3.31% (51) |
| 20%+ movers (group heat) | cold: +1.74% (27*) · normal: +0.42% (77) · hot: -6.77% (46) |
| Movers following through | fading: +0.90% (81) · running: -4.41% (69) |
| VIX | <20: -6.00% (89) · 20-30: +3.40% (54) · 30+: +16.95% (7*) |
| S&P trend | up: -3.46% (123) · down: +7.18% (27*) |
| S&P volatility vs normal | quiet: -3.12% (64) · normal: -0.96% (64) · stormy: +1.34% (22*) |
