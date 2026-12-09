# Research loop round, 2026-12-09

Project-wide count: 355 ideas and about 29,669 settings tested (198 ideas / 2103 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| earnings_premium_long | main | FAIL | 21879 | +0.41% | - | nan | +0.08% | pass mark (+0.5%/trade net) |
| earnings_premium_long | small | FAIL | 12499 | +0.50% | - | nan | -0.23% | pass mark (+0.5%/trade net) |
| late_results_short | main | FAIL | 304 | -0.90% | - | nan | -0.12% | pass mark (+0.5%/trade net) |
| late_results_short | small | FAIL | 449 | -0.23% | - | nan | -0.44% | pass mark (+0.5%/trade net) |

## Detail

### earnings_premium_long (main): FAIL
Literature (Frazzini and Lamont 2007): stocks earn a premium in the days before scheduled results. Buy the next open about 5 or 10 sessions before the next quarterly report is due (estimated from the last results 8-K, companies with 4+ of them); hold 5 or 10 days. Reason: attention and buying build into reports; risk: the date estimate is rough. Long-only.

By test year (trades, net/trade): 2021: 4255 / +0.76%, 2022: 4201 / -0.43%, 2023: 4048 / +0.36%, 2024: 4423 / +0.56%, 2025: 4952 / +0.75%
3-slot ~£1k account: +4.2%/yr, +0.08%/week, worst fall -39%, 340 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.38% (10014) · normal: +0.26% (10733) · hot: +2.34% (1119) |
| 20%+ movers (group heat) | cold: +0.55% (8110) · normal: +0.32% (9565) · hot: +0.37% (4204) |
| Movers following through | fading: +0.19% (10781) · running: +0.63% (11098) |
| VIX | <20: -0.19% (14214) · 20-30: +1.26% (6225) · 30+: +2.70% (1440) |
| S&P trend | up: +0.03% (17403) · down: +1.92% (4476) |
| S&P volatility vs normal | quiet: +0.43% (8510) · normal: +0.17% (11294) · stormy: +1.67% (2075) |

### earnings_premium_long (small): FAIL
Literature (Frazzini and Lamont 2007): stocks earn a premium in the days before scheduled results. Buy the next open about 5 or 10 sessions before the next quarterly report is due (estimated from the last results 8-K, companies with 4+ of them); hold 5 or 10 days. Reason: attention and buying build into reports; risk: the date estimate is rough. Long-only.

By test year (trades, net/trade): 2021: 2593 / +0.77%, 2022: 2514 / +0.54%, 2023: 2546 / -0.11%, 2024: 2520 / +0.86%, 2025: 2326 / +0.43%
3-slot ~£1k account: -11.1%/yr, -0.23%/week, worst fall -63%, 330 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.51% (6045) · normal: +0.40% (5979) · hot: +1.74% (449) |
| 20%+ movers (group heat) | cold: +0.64% (4964) · normal: +0.29% (5327) · hot: +0.68% (2208) |
| Movers following through | fading: +0.13% (6274) · running: +0.87% (6225) |
| VIX | <20: -0.41% (8101) · 20-30: +1.73% (3587) · 30+: +4.13% (811) |
| S&P trend | up: -0.08% (9989) · down: +2.79% (2510) |
| S&P volatility vs normal | quiet: +0.62% (4698) · normal: +0.31% (6847) · stormy: +1.26% (954) |

### late_results_short (main): FAIL
SEC 8-K store. Short the next open when a company with 4+ results filings has filed none for 80 or 100 sessions since its last (a normal quarter is about 63); hold 20 or 40 days. Reason: late results often hide accounting or funding trouble; risk: some companies just stop filing results as 8-Ks. Needs a margin account.

By test year (trades, net/trade): 2021: 78 / +3.23%, 2022: 83 / -4.13%, 2023: 41 / -1.29%, 2024: 52 / -2.40%, 2025: 50 / -0.09%
3-slot ~£1k account: -6.1%/yr, -0.12%/week, worst fall -45%, 108 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.72% (126) · normal: -1.18% (154) · hot: +0.39% (20*) |
| 20%+ movers (group heat) | cold: -4.66% (51) · normal: -1.00% (185) · hot: +2.21% (68) |
| Movers following through | fading: +0.04% (158) · running: -1.91% (146) |
| VIX | <20: -0.28% (142) · 20-30: +0.75% (122) · 30+: -8.09% (40) |
| S&P trend | up: +0.55% (228) · down: -5.22% (76) |
| S&P volatility vs normal | quiet: +2.39% (110) · normal: -1.97% (119) · stormy: -4.01% (75) |

### late_results_short (small): FAIL
SEC 8-K store. Short the next open when a company with 4+ results filings has filed none for 80 or 100 sessions since its last (a normal quarter is about 63); hold 20 or 40 days. Reason: late results often hide accounting or funding trouble; risk: some companies just stop filing results as 8-Ks. Needs a margin account.

By test year (trades, net/trade): 2021: 105 / +2.38%, 2022: 107 / -4.93%, 2023: 75 / +3.07%, 2024: 91 / -2.12%, 2025: 71 / +1.95%
3-slot ~£1k account: -20.6%/yr, -0.44%/week, worst fall -74%, 110 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.26% (195) · normal: -0.89% (225) · hot: -8.03% (24*) |
| 20%+ movers (group heat) | cold: -0.51% (77) · normal: +0.52% (260) · hot: -1.77% (112) |
| Movers following through | fading: +1.68% (270) · running: -3.10% (179) |
| VIX | <20: +0.29% (190) · 20-30: +1.78% (187) · 30+: -6.82% (72) |
| S&P trend | up: +0.58% (327) · down: -2.38% (122) |
| S&P volatility vs normal | quiet: +1.56% (175) · normal: +0.18% (175) · stormy: -4.10% (99) |
