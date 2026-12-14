# Research loop round, 2026-12-14

Project-wide count: 464 ideas and about 30,087 settings tested (302 ideas / 2482 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| gross_profitability_long | main | FAIL | 935 | +0.32% | - | nan | +0.02% | pass mark (+0.5%/trade net) |
| gross_profitability_long | small | FAIL | 1080 | -1.01% | - | nan | -0.34% | pass mark (+0.5%/trade net) |
| cash_runway_short | main | FAIL | 434 | -4.73% | - | nan | -0.16% | pass mark (+0.5%/trade net) |
| cash_runway_short | small | FAIL | 899 | -4.30% | - | nan | -0.48% | pass mark (+0.5%/trade net) |
| sp500_deletion_long | main | FAIL | 51 | +0.70% | +2.74% | 0.00 | -0.07% | too few out-of-sample trades |
| sp500_deletion_long | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |

## Detail

### gross_profitability_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Novy-Marx 2013, 'The Other Side of Value'). Each month buy the 10 or 30 stocks with the highest gross profit / total assets, using only filings already public; hold 20 or 40 days. Reason: profitable firms are under-priced relative to their future earnings. Long-only.

By test year (trades, net/trade): 2021: 196 / +1.69%, 2022: 195 / -3.94%, 2023: 193 / +0.62%, 2024: 181 / +3.97%, 2025: 170 / -0.59%
3-slot ~£1k account: +1.3%/yr, +0.02%/week, worst fall -58%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.97% (414) · normal: -0.37% (437) · hot: -3.36% (82) |
| 20%+ movers (group heat) | cold: +1.22% (102) · normal: +0.44% (619) · hot: -0.44% (214) |
| Movers following through | fading: +0.27% (506) · running: +0.38% (429) |
| VIX | <20: -0.63% (584) · 20-30: +2.99% (273) · 30+: -1.92% (78) |
| S&P trend | up: -0.20% (778) · down: +2.92% (157) |
| S&P volatility vs normal | quiet: +1.81% (353) · normal: -0.19% (476) · stormy: -2.35% (106) |

### gross_profitability_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Novy-Marx 2013, 'The Other Side of Value'). Each month buy the 10 or 30 stocks with the highest gross profit / total assets, using only filings already public; hold 20 or 40 days. Reason: profitable firms are under-priced relative to their future earnings. Long-only.

By test year (trades, net/trade): 2021: 312 / -0.72%, 2022: 201 / -4.98%, 2023: 193 / +0.17%, 2024: 200 / +0.04%, 2025: 174 / +0.56%
3-slot ~£1k account: -16.4%/yr, -0.34%/week, worst fall -76%, 102 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.24% (548) · normal: -1.65% (457) · hot: -5.23% (62) |
| 20%+ movers (group heat) | cold: +0.35% (118) · normal: -0.60% (696) · hot: -2.67% (266) |
| Movers following through | fading: -1.54% (638) · running: -0.23% (442) |
| VIX | <20: -2.27% (682) · 20-30: +2.04% (324) · 30+: -2.72% (74) |
| S&P trend | up: -1.35% (914) · down: +0.87% (166) |
| S&P volatility vs normal | quiet: -0.55% (461) · normal: -1.75% (508) · stormy: +0.51% (111) |

### cash_runway_short (main): FAIL
New data (SEC XBRL fundamentals). When a quarterly report shows a loss and cash covering under 1 or 2 quarters of it, short the next open, hold 20 or 40 days. Reason: firms about to run out of cash must sell stock at a discount soon (McLean, Pontiff and Watanabe 2009 on financing need; the project's dilution shorts reacted to the filing, this front-runs it). Needs a margin account.

By test year (trades, net/trade): 2021: 85 / -2.97%, 2022: 77 / +1.71%, 2023: 50 / -10.61%, 2024: 99 / -3.81%, 2025: 123 / -8.32%
3-slot ~£1k account: -8.0%/yr, -0.16%/week, worst fall -64%, 79 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -7.07% (133) · normal: -2.74% (211) · hot: -6.28% (76) |
| 20%+ movers (group heat) | cold: +0.50% (19*) · normal: -8.37% (151) · hot: -3.02% (264) |
| Movers following through | fading: -5.27% (268) · running: -3.86% (166) |
| VIX | <20: -5.19% (260) · 20-30: -3.51% (150) · 30+: -7.39% (24*) |
| S&P trend | up: -5.88% (328) · down: -1.15% (106) |
| S&P volatility vs normal | quiet: -7.72% (146) · normal: -1.99% (209) · stormy: -6.45% (79) |

### cash_runway_short (small): FAIL
New data (SEC XBRL fundamentals). When a quarterly report shows a loss and cash covering under 1 or 2 quarters of it, short the next open, hold 20 or 40 days. Reason: firms about to run out of cash must sell stock at a discount soon (McLean, Pontiff and Watanabe 2009 on financing need; the project's dilution shorts reacted to the filing, this front-runs it). Needs a margin account.

By test year (trades, net/trade): 2021: 280 / +0.63%, 2022: 99 / +1.57%, 2023: 198 / -4.53%, 2024: 106 / -1.34%, 2025: 216 / -14.64%
3-slot ~£1k account: -22.2%/yr, -0.48%/week, worst fall -78%, 107 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.93% (239) · normal: -6.78% (417) · hot: -2.42% (188) |
| 20%+ movers (group heat) | cold: +4.35% (25*) · normal: -5.93% (335) · hot: -3.69% (539) |
| Movers following through | fading: -5.04% (568) · running: -3.04% (331) |
| VIX | <20: -4.15% (645) · 20-30: -4.92% (221) · 30+: -3.24% (33) |
| S&P trend | up: -4.61% (754) · down: -2.68% (145) |
| S&P volatility vs normal | quiet: -3.32% (418) · normal: -4.29% (373) · stormy: -8.11% (108) |

### sp500_deletion_long (main): FAIL
New data (S&P 500 membership history). Buy the next open after a stock leaves the S&P 500 but keeps trading; hold 20 or 60 days. Reason: index funds must sell on the deletion date whatever the price, and the overshoot reverses (Chen, Noronha and Singal 2004). Long-only.

By test year (trades, net/trade): 2021: 13 / -0.16%, 2022: 5 / +5.92%, 2023: 11 / -6.90%, 2024: 13 / +7.62%, 2025: 9 / -1.64%
3-slot ~£1k account: -3.4%/yr, -0.07%/week, worst fall -28%, 40 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.08% (18*) · normal: +2.86% (26*) · hot: -11.14% (5*) |
| 20%+ movers (group heat) | cold: -1.49% (13*) · normal: +1.85% (25*) · hot: +0.68% (13*) |
| Movers following through | fading: +2.13% (34) · running: -2.16% (17*) |
| VIX | <20: +1.28% (39) · 20-30: +0.43% (9*) · 30+: -6.00% (3*) |
| S&P trend | up: +0.70% (45) · down: +0.67% (6*) |
| S&P volatility vs normal | quiet: -2.79% (16*) · normal: +4.60% (25*) · stormy: -3.48% (10*) |

### sp500_deletion_long (small): FAIL
New data (S&P 500 membership history). Buy the next open after a stock leaves the S&P 500 but keeps trading; hold 20 or 60 days. Reason: index funds must sell on the deletion date whatever the price, and the overshoot reverses (Chen, Noronha and Singal 2004). Long-only.

