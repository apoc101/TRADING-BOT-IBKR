# Research loop round, 2026-12-16

Project-wide count: 493 ideas and about 30,200 settings tested (331 ideas / 2595 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| first_profit_long | main | FAIL | 316 | +2.77% | +1.06% | 0.01 | +0.03% | could be luck (deflated Sharpe) |
| first_profit_long | small | FAIL | 277 | +4.39% | +0.48% | 0.00 | +0.25% | too few out-of-sample trades |
| zombie_short | main | FAIL | 906 | -1.65% | - | nan | -0.68% | pass mark (+0.5%/trade net) |
| zombie_short | small | FAIL | 343 | -3.16% | - | nan | -0.82% | pass mark (+0.5%/trade net) |

## Detail

### first_profit_long (main): FAIL
New data (SEC XBRL quarterly net income). Buy the next open after a quarterly report shows a profit following 4 or 8+ straight quarterly losses; hold 20 or 60 days. Reason: crossing into profit opens the stock to funds and screens that require earnings, and that buying arrives slowly. Different from the failed earnings-gap and turnaround-hire tests (uses the accounts, not a price gap or a filing type). Long-only.

By test year (trades, net/trade): 2021: 98 / +0.07%, 2022: 39 / +1.42%, 2023: 47 / +5.83%, 2024: 60 / +4.04%, 2025: 72 / +4.12%
3-slot ~£1k account: +1.4%/yr, +0.03%/week, worst fall -35%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.37% (89) · normal: +2.80% (161) · hot: +2.67% (64) |
| 20%+ movers (group heat) | cold: -3.90% (12*) · normal: +4.89% (131) · hot: +1.62% (173) |
| Movers following through | fading: +1.90% (195) · running: +4.16% (121) |
| VIX | <20: +2.25% (225) · 20-30: +3.58% (77) · 30+: +6.67% (14*) |
| S&P trend | up: +2.52% (267) · down: +4.12% (49) |
| S&P volatility vs normal | quiet: -0.62% (120) · normal: +5.14% (155) · stormy: +3.71% (41) |

### first_profit_long (small): FAIL
New data (SEC XBRL quarterly net income). Buy the next open after a quarterly report shows a profit following 4 or 8+ straight quarterly losses; hold 20 or 60 days. Reason: crossing into profit opens the stock to funds and screens that require earnings, and that buying arrives slowly. Different from the failed earnings-gap and turnaround-hire tests (uses the accounts, not a price gap or a filing type). Long-only.

By test year (trades, net/trade): 2021: 87 / -0.91%, 2022: 45 / +9.30%, 2023: 43 / +4.02%, 2024: 51 / +4.25%, 2025: 51 / +9.57%
3-slot ~£1k account: +13.7%/yr, +0.25%/week, worst fall -41%, 52 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.69% (82) · normal: +5.73% (133) · hot: +6.84% (53) |
| 20%+ movers (group heat) | cold: +0.89% (7*) · normal: +0.80% (95) · hot: +6.49% (175) |
| Movers following through | fading: +3.21% (159) · running: +5.99% (118) |
| VIX | <20: +1.38% (179) · 20-30: +11.62% (86) · 30+: -2.39% (12*) |
| S&P trend | up: +2.23% (216) · down: +12.07% (61) |
| S&P volatility vs normal | quiet: -4.31% (117) · normal: +9.61% (123) · stormy: +14.58% (37) |

### zombie_short (main): FAIL
New data (SEC XBRL fundamentals). Web research (Banerjee and Hofmann 2018, 'The Rise of Zombie Firms'). Each month short the 10 or 30 stocks whose annual operating income is below their interest bill and whose debt is 30%+ of assets, worst cover first; hold 20 or 40 days. Reason: firms that cannot pay interest from operations depend on refinancing, which gets dearer while rates stay high. Different from the failed cash-runway short (debt cover, not cash). Needs a margin account.

By test year (trades, net/trade): 2021: 312 / -1.42%, 2022: 278 / +2.14%, 2023: 66 / -6.96%, 2024: 192 / -5.52%, 2025: 58 / -2.13%
3-slot ~£1k account: -29.7%/yr, -0.68%/week, worst fall -86%, 103 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.43% (454) · normal: -2.47% (393) · hot: +2.15% (59) |
| 20%+ movers (group heat) | cold: -0.34% (137) · normal: -2.09% (532) · hot: -1.40% (237) |
| Movers following through | fading: -0.77% (578) · running: -3.18% (328) |
| VIX | <20: -0.26% (519) · 20-30: -3.52% (289) · 30+: -3.45% (98) |
| S&P trend | up: -1.55% (704) · down: -1.99% (202) |
| S&P volatility vs normal | quiet: -0.84% (318) · normal: -2.86% (457) · stormy: +0.66% (131) |

### zombie_short (small): FAIL
New data (SEC XBRL fundamentals). Web research (Banerjee and Hofmann 2018, 'The Rise of Zombie Firms'). Each month short the 10 or 30 stocks whose annual operating income is below their interest bill and whose debt is 30%+ of assets, worst cover first; hold 20 or 40 days. Reason: firms that cannot pay interest from operations depend on refinancing, which gets dearer while rates stay high. Different from the failed cash-runway short (debt cover, not cash). Needs a margin account.

By test year (trades, net/trade): 2021: 73 / -0.77%, 2022: 70 / -6.11%, 2023: 66 / -2.83%, 2024: 68 / -0.65%, 2025: 66 / -5.60%
3-slot ~£1k account: -35.0%/yr, -0.82%/week, worst fall -91%, 62 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.68% (200) · normal: -7.23% (120) · hot: -1.63% (17*) |
| 20%+ movers (group heat) | cold: -7.58% (41) · normal: -3.27% (226) · hot: -0.45% (76) |
| Movers following through | fading: -0.92% (191) · running: -5.98% (152) |
| VIX | <20: -2.47% (216) · 20-30: -6.15% (98) · 30+: +1.76% (29*) |
| S&P trend | up: -3.64% (283) · down: -0.90% (60) |
| S&P volatility vs normal | quiet: -3.61% (126) · normal: -4.33% (178) · stormy: +3.63% (39) |
