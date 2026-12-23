# Research loop round, 2026-12-23

Project-wide count: 662 ideas and about 31,666 settings tested (405 ideas / 3017 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| results_volume_long | main | FAIL | 5645 | +0.57% | +0.49% | 0.01 | +0.25% | not steady across years |
| results_volume_long | small | FAIL | 3871 | -0.03% | - | nan | -0.17% | pass mark (+0.5%/trade net) |

## Detail

### results_volume_long (main): FAIL
SEC 8-K store. Web research (Garfinkel and Sokobin 2006, 'Volume, opinion divergence, and returns: a study of post-earnings announcement drift', Journal of Accounting Research). On a results day (8-K item 2.02) with volume 3 or 5 times the stock's 60-day average, whichever way the price moved, buy the next open; hold 20 or 40 days. Reason: unusually heavy results-day volume marks disagreement, and published tests found later returns rise steadily with it. Different from the failed results tests, which all conditioned on the size or direction of the price move or the surprise, and from the quiet high-volume day test (any day, no price change). Long-only.

By test year (trades, net/trade): 2021: 982 / -1.16%, 2022: 978 / +0.93%, 2023: 391 / +1.64%, 2024: 1668 / +1.85%, 2025: 1626 / -0.16%
3-slot ~£1k account: +13.9%/yr, +0.25%/week, worst fall -35%, 177 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.88% (372) · normal: +0.23% (2314) · hot: +0.65% (2902) |
| 20%+ movers (group heat) | cold: +2.45% (559) · normal: +0.49% (2753) · hot: +0.22% (2333) |
| Movers following through | fading: +0.69% (3271) · running: +0.41% (2374) |
| VIX | <20: -0.17% (3736) · 20-30: +1.38% (1648) · 30+: +6.15% (261) |
| S&P trend | up: +0.13% (4621) · down: +2.59% (1024) |
| S&P volatility vs normal | quiet: -0.48% (1624) · normal: +0.76% (3261) · stormy: +2.01% (760) |

### results_volume_long (small): FAIL
SEC 8-K store. Web research (Garfinkel and Sokobin 2006, 'Volume, opinion divergence, and returns: a study of post-earnings announcement drift', Journal of Accounting Research). On a results day (8-K item 2.02) with volume 3 or 5 times the stock's 60-day average, whichever way the price moved, buy the next open; hold 20 or 40 days. Reason: unusually heavy results-day volume marks disagreement, and published tests found later returns rise steadily with it. Different from the failed results tests, which all conditioned on the size or direction of the price move or the surprise, and from the quiet high-volume day test (any day, no price change). Long-only.

By test year (trades, net/trade): 2021: 645 / -1.19%, 2022: 587 / +0.34%, 2023: 864 / -0.08%, 2024: 944 / +0.16%, 2025: 831 / +0.42%
3-slot ~£1k account: -8.3%/yr, -0.17%/week, worst fall -57%, 177 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.01% (324) · normal: +0.15% (1605) · hot: -0.15% (1881) |
| 20%+ movers (group heat) | cold: +0.58% (329) · normal: +0.13% (1830) · hot: -0.32% (1712) |
| Movers following through | fading: -0.38% (2257) · running: +0.45% (1614) |
| VIX | <20: -0.64% (2556) · 20-30: +0.45% (1150) · 30+: +6.00% (165) |
| S&P trend | up: -0.49% (3167) · down: +2.03% (704) |
| S&P volatility vs normal | quiet: -1.40% (1418) · normal: +0.63% (1981) · stormy: +1.30% (472) |
