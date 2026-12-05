# Research loop round, 2026-12-05

Project-wide count: 187 ideas and about 27,978 settings tested (38 ideas / 696 settings by this loop, 81 / 588 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| same_month_seasonality_long | main | FAIL | 1027 | -1.05% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| same_month_seasonality_long | small | FAIL | 579 | -0.68% | - | nan | -0.44% | pass mark (+0.5%/trade net) |
| volume_quiet_long | main | FAIL | 7421 | +0.39% | - | nan | +0.17% | pass mark (+0.5%/trade net) |
| volume_quiet_long | small | FAIL | 4659 | -0.12% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| lottery_short | main | FAIL | 590 | +0.13% | - | nan | -0.19% | pass mark (+0.5%/trade net) |
| lottery_short | small | FAIL | 824 | +2.42% | -1.49% | 0.09 | +0.15% | could be luck (deflated Sharpe) |

## Detail

### same_month_seasonality_long (main): FAIL
Each month buy the stocks that have done best in that calendar month in past years (Heston & Sadka seasonality). Long-only.

By test year (trades, net/trade): 2021: 340 / -0.83%, 2022: 342 / -4.44%, 2023: 116 / +3.86%, 2024: 120 / +0.75%, 2025: 109 / +1.72%
3-slot ~£1k account: +1.5%/yr, +0.03%/week, worst fall -70%, 165 trades taken.

### same_month_seasonality_long (small): FAIL
Each month buy the stocks that have done best in that calendar month in past years (Heston & Sadka seasonality). Long-only.

By test year (trades, net/trade): 2021: 118 / +5.38%, 2022: 117 / -7.15%, 2023: 117 / -0.31%, 2024: 118 / +0.60%, 2025: 109 / -2.11%
3-slot ~£1k account: -20.6%/yr, -0.44%/week, worst fall -87%, 162 trades taken.

### volume_quiet_long (main): FAIL
Buy after a day with 3-5x normal volume but almost no price change (high-volume return premium: attention without news-driven overreaction). Long-only.

By test year (trades, net/trade): 2021: 1854 / +1.09%, 2022: 1200 / -0.79%, 2023: 1311 / +0.34%, 2024: 1797 / +1.73%, 2025: 1259 / -1.39%
3-slot ~£1k account: +9.2%/yr, +0.17%/week, worst fall -37%, 217 trades taken.

### volume_quiet_long (small): FAIL
Buy after a day with 3-5x normal volume but almost no price change (high-volume return premium: attention without news-driven overreaction). Long-only.

By test year (trades, net/trade): 2021: 1328 / -0.52%, 2022: 918 / -0.85%, 2023: 853 / -1.34%, 2024: 960 / +2.36%, 2025: 600 / -0.39%
3-slot ~£1k account: -3.2%/yr, -0.06%/week, worst fall -52%, 213 trades taken.

### lottery_short (main): FAIL
Each month short the stocks with the biggest one-day jump in the past month (MAX effect: lottery-like stocks are overpriced). Needs a margin account.

By test year (trades, net/trade): 2021: 120 / +0.72%, 2022: 120 / +1.30%, 2023: 120 / +1.39%, 2024: 120 / -0.09%, 2025: 110 / -2.92%
3-slot ~£1k account: -9.6%/yr, -0.19%/week, worst fall -78%, 166 trades taken.

### lottery_short (small): FAIL
Each month short the stocks with the biggest one-day jump in the past month (MAX effect: lottery-like stocks are overpriced). Needs a margin account.

By test year (trades, net/trade): 2021: 120 / +0.02%, 2022: 360 / +3.42%, 2023: 116 / +3.94%, 2024: 120 / +1.51%, 2025: 108 / +1.11%
3-slot ~£1k account: +8.2%/yr, +0.15%/week, worst fall -81%, 156 trades taken.
