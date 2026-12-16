# Research loop round, 2026-12-16

Project-wide count: 497 ideas and about 30,216 settings tested (335 ideas / 2611 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| early_filer_long | main | FAIL | 866 | +0.00% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| early_filer_long | small | FAIL | 583 | -1.80% | - | nan | -0.13% | pass mark (+0.5%/trade net) |
| inventory_glut_short | main | FAIL | 1145 | -1.61% | - | nan | -0.42% | pass mark (+0.5%/trade net) |
| inventory_glut_short | small | FAIL | 421 | -0.54% | - | nan | -0.15% | pass mark (+0.5%/trade net) |

## Detail

### early_filer_long (main): FAIL
New data (SEC XBRL filing dates). Web research (Chambers and Penman 1984, 'Timeliness of Reporting and the Stock Price Reaction to Earnings Announcements'). Buy the next open after a company files its quarterly report 7 or 14+ days sooner after quarter end than it did a year earlier; hold 20 or 40 days. Reason: managers release good news early and hold bad news back. Different from the failed late-results short (8-K results timing, short side). Long-only.

By test year (trades, net/trade): 2021: 336 / -0.22%, 2022: 180 / -6.14%, 2023: 6 / -3.71%, 2024: 141 / +2.65%, 2025: 203 / +4.09%
3-slot ~£1k account: -3.2%/yr, -0.06%/week, worst fall -40%, 89 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.90% (251) · normal: -0.73% (471) · hot: -0.16% (141) |
| 20%+ movers (group heat) | cold: -2.82% (65) · normal: +1.30% (414) · hot: -0.91% (387) |
| Movers following through | fading: +0.84% (529) · running: -1.31% (337) |
| VIX | <20: +1.01% (527) · 20-30: -1.72% (290) · 30+: -0.68% (49) |
| S&P trend | up: +1.19% (651) · down: -3.59% (215) |
| S&P volatility vs normal | quiet: +2.11% (297) · normal: -1.46% (429) · stormy: +0.01% (140) |

### early_filer_long (small): FAIL
New data (SEC XBRL filing dates). Web research (Chambers and Penman 1984, 'Timeliness of Reporting and the Stock Price Reaction to Earnings Announcements'). Buy the next open after a company files its quarterly report 7 or 14+ days sooner after quarter end than it did a year earlier; hold 20 or 40 days. Reason: managers release good news early and hold bad news back. Different from the failed late-results short (8-K results timing, short side). Long-only.

By test year (trades, net/trade): 2021: 244 / -1.23%, 2022: 201 / -5.57%, 2023: 115 / +3.43%, 2024: 13 / -1.32%, 2025: 10 / -0.41%
3-slot ~£1k account: -6.7%/yr, -0.13%/week, worst fall -53%, 66 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.27% (175) · normal: -2.97% (303) · hot: +2.70% (97) |
| 20%+ movers (group heat) | cold: -1.86% (28*) · normal: +1.98% (329) · hot: -7.29% (226) |
| Movers following through | fading: -1.23% (285) · running: -2.34% (298) |
| VIX | <20: -0.74% (315) · 20-30: -3.76% (201) · 30+: -0.85% (67) |
| S&P trend | up: -0.78% (372) · down: -3.59% (211) |
| S&P volatility vs normal | quiet: -1.89% (252) · normal: -0.28% (235) · stormy: -5.25% (96) |

### inventory_glut_short (main): FAIL
New data (SEC XBRL fundamentals). Web research (Thomas and Zhang 2002, 'Inventory Changes and Future Returns'). Each month short the 10 or 30 stocks whose inventory grew 20+ points faster than sales over the year (inventory 10%+ of assets); hold 20 or 40 days. Reason: unsold stock piling up means demand is weaker than reported profits show. Needs a margin account.

By test year (trades, net/trade): 2021: 312 / -0.10%, 2022: 284 / +1.15%, 2023: 256 / -3.21%, 2024: 200 / -4.61%, 2025: 93 / -4.29%
3-slot ~£1k account: -19.5%/yr, -0.42%/week, worst fall -75%, 134 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.44% (469) · normal: -1.96% (592) · hot: +0.12% (79) |
| 20%+ movers (group heat) | cold: -1.97% (156) · normal: -1.55% (736) · hot: -1.56% (253) |
| Movers following through | fading: -0.38% (662) · running: -3.30% (483) |
| VIX | <20: -0.58% (695) · 20-30: -3.79% (351) · 30+: -1.16% (99) |
| S&P trend | up: -1.16% (905) · down: -3.33% (240) |
| S&P volatility vs normal | quiet: -1.11% (443) · normal: -2.31% (557) · stormy: -0.46% (145) |

### inventory_glut_short (small): FAIL
New data (SEC XBRL fundamentals). Web research (Thomas and Zhang 2002, 'Inventory Changes and Future Returns'). Each month short the 10 or 30 stocks whose inventory grew 20+ points faster than sales over the year (inventory 10%+ of assets); hold 20 or 40 days. Reason: unsold stock piling up means demand is weaker than reported profits show. Needs a margin account.

By test year (trades, net/trade): 2021: 77 / +0.17%, 2022: 72 / +0.27%, 2023: 93 / +0.29%, 2024: 86 / +1.03%, 2025: 93 / -4.05%
3-slot ~£1k account: -7.4%/yr, -0.15%/week, worst fall -53%, 115 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.99% (175) · normal: -0.43% (209) · hot: +1.83% (34) |
| 20%+ movers (group heat) | cold: -2.11% (47) · normal: +0.22% (266) · hot: -1.74% (108) |
| Movers following through | fading: -0.59% (245) · running: -0.47% (176) |
| VIX | <20: +0.89% (267) · 20-30: -5.50% (131) · 30+: +11.02% (23*) |
| S&P trend | up: +0.43% (347) · down: -5.09% (74) |
| S&P volatility vs normal | quiet: -1.40% (150) · normal: +0.43% (224) · stormy: -2.47% (47) |
