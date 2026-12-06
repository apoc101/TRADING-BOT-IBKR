# Research loop round, 2026-12-06

Project-wide count: 241 ideas and about 29,191 settings tested (84 ideas / 1625 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| insider_cluster_long | main | FAIL | 316 | -0.31% | - | nan | +0.19% | pass mark (+0.5%/trade net) |
| insider_cluster_long | small | FAIL | 181 | -3.13% | - | nan | -0.59% | pass mark (+0.5%/trade net) |
| rsplit_weak_mkt_short | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| rsplit_weak_mkt_short | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |

## Detail

### insider_cluster_long (main): FAIL
Insider CLUSTER buying (SEC Form 4, open-market buys, no 10b5-1 plans): 3 or 5+ buy filings within 10 or 20 sessions, buy the session after the cluster completes, hold 20 or 40. Several insiders buying together is a stronger signal than one (Alldredge & Blank 2019). Long-only.

By test year (trades, net/trade): 2021: 124 / +1.04%, 2022: 162 / -1.98%, 2023: 30 / +3.13%
3-slot ~£1k account: +10.4%/yr, +0.19%/week, worst fall -26%, 76 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.42% (65) · normal: +0.24% (154) · hot: -2.68% (87) |
| 20%+ movers (group heat) | cold: +0.71% (117) · normal: -0.54% (141) · hot: -1.82% (58) |
| Movers following through | fading: -0.17% (172) · running: -0.48% (144) |
| VIX | <20: -2.53% (81) · 20-30: +0.16% (197) · 30+: +1.98% (38) |
| S&P trend | up: +0.28% (172) · down: -1.03% (144) |
| S&P volatility vs normal | quiet: +0.71% (88) · normal: -0.10% (138) · stormy: -1.64% (90) |

### insider_cluster_long (small): FAIL
Insider CLUSTER buying (SEC Form 4, open-market buys, no 10b5-1 plans): 3 or 5+ buy filings within 10 or 20 sessions, buy the session after the cluster completes, hold 20 or 40. Several insiders buying together is a stronger signal than one (Alldredge & Blank 2019). Long-only.

By test year (trades, net/trade): 2021: 67 / -2.37%, 2022: 73 / -5.06%, 2023: 41 / -0.94%
3-slot ~£1k account: -26.3%/yr, -0.59%/week, worst fall -63%, 63 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.10% (36) · normal: -3.67% (85) · hot: -3.93% (49) |
| 20%+ movers (group heat) | cold: -3.00% (80) · normal: -3.43% (74) · hot: -2.70% (27*) |
| Movers following through | fading: -3.24% (104) · running: -2.98% (77) |
| VIX | <20: -4.73% (55) · 20-30: -2.41% (109) · 30+: -2.62% (17*) |
| S&P trend | up: -3.47% (103) · down: -2.68% (78) |
| S&P volatility vs normal | quiet: -2.96% (73) · normal: -2.01% (63) · stormy: -5.00% (45) |

### rsplit_weak_mkt_short (main): FAIL
News tracker N-reverse_split-spy_trend (pre-stated conditional trial): short on the day a reverse split takes effect only while SPY is below its 20-day average; hold 5 or 10. Needs a margin account.


### rsplit_weak_mkt_short (small): FAIL
News tracker N-reverse_split-spy_trend (pre-stated conditional trial): short on the day a reverse split takes effect only while SPY is below its 20-day average; hold 5 or 10. Needs a margin account.

