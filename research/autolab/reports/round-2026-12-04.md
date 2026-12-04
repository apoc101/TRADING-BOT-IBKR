# Research loop round, 2026-12-04

Project-wide count: 86 ideas and about 27,050 settings tested (18 ideas / 356 settings by this loop).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| gap_fail_short | main | FAIL | 491 | -0.79% | - | nan | -0.02% | pass mark (+0.5%/trade net) |
| gap_fail_short | small | FAIL | 204 | -1.32% | - | nan | -0.46% | pass mark (+0.5%/trade net) |
| gap_hold_long | main | FAIL | 141 | +3.13% | +0.44% | 0.07 | +0.50% | too few out-of-sample trades |
| gap_hold_long | small | FAIL | 892 | -0.30% | - | nan | -0.09% | pass mark (+0.5%/trade net) |
| gap_down_reclaim_long | main | FAIL | 259 | -0.68% | - | nan | -0.34% | pass mark (+0.5%/trade net) |
| gap_down_reclaim_long | small | FAIL | 383 | -1.68% | - | nan | -0.48% | pass mark (+0.5%/trade net) |
| crash_drift_short | main | FAIL | 1508 | -1.36% | - | nan | -0.83% | pass mark (+0.5%/trade net) |
| crash_drift_short | small | FAIL | 728 | +0.52% | -0.84% | 0.02 | +0.24% | could be luck (deflated Sharpe) |
| deadcat_short | main | FAIL | 395 | -0.61% | - | nan | -0.17% | pass mark (+0.5%/trade net) |
| deadcat_short | small | FAIL | 199 | +4.13% | -0.57% | 0.43 | +0.57% | too few out-of-sample trades |
| washout_long | main | FAIL | 9506 | +0.24% | - | nan | -0.28% | pass mark (+0.5%/trade net) |
| washout_long | small | FAIL | 7283 | -1.45% | - | nan | -0.63% | pass mark (+0.5%/trade net) |
| reverse_split_short | main | FAIL | 11 | +5.98% | -2.91% | 0.00 | +0.47% | too few out-of-sample trades |
| reverse_split_short | small | FAIL | 140 | +8.31% | -1.64% | 0.95 | +1.23% | too few out-of-sample trades |
| forward_split_long | main | FAIL | 83 | +0.87% | +0.40% | 0.01 | +0.09% | too few out-of-sample trades |
| forward_split_long | small | FAIL | 5 | -15.88% | - | nan | -0.82% | pass mark (+0.5%/trade net) |
| lockup_short | main | FAIL | 148 | +2.06% | -0.83% | 0.03 | +0.22% | too few out-of-sample trades |
| lockup_short | small | FAIL | 249 | -0.99% | - | nan | -0.51% | pass mark (+0.5%/trade net) |

## Detail

### gap_fail_short (main): FAIL
Short a big gap up that closes weak on heavy volume (failed breakout, trapped buyers).

By test year (trades, net/trade): 2021: 172 / -0.29%, 2022: 19 / -0.65%, 2023: 95 / -0.53%, 2024: 154 / -2.41%, 2025: 51 / +1.90%
3-slot ~£1k account: -1.0%/yr, -0.02%/week, worst fall -57%, 211 trades taken.

### gap_fail_short (small): FAIL
Short a big gap up that closes weak on heavy volume (failed breakout, trapped buyers).

By test year (trades, net/trade): 2021: 71 / -0.37%, 2022: 25 / -2.73%, 2023: 18 / -0.56%, 2024: 33 / -3.25%, 2025: 57 / -1.02%
3-slot ~£1k account: -21.5%/yr, -0.46%/week, worst fall -78%, 187 trades taken.

### gap_hold_long (main): FAIL
Buy a big gap up that closes strong on 3x volume (news drift after a defended gap).

By test year (trades, net/trade): 2021: 25 / +9.52%, 2022: 29 / -1.85%, 2023: 23 / +2.03%, 2024: 31 / +3.73%, 2025: 33 / +2.85%
3-slot ~£1k account: +29.9%/yr, +0.50%/week, worst fall -22%, 108 trades taken.

### gap_hold_long (small): FAIL
Buy a big gap up that closes strong on 3x volume (news drift after a defended gap).

By test year (trades, net/trade): 2021: 200 / -3.15%, 2022: 111 / -1.78%, 2023: 171 / +0.94%, 2024: 288 / +0.07%, 2025: 122 / +3.06%
3-slot ~£1k account: -4.6%/yr, -0.09%/week, worst fall -59%, 182 trades taken.

### gap_down_reclaim_long (main): FAIL
Buy a big gap down that is bought back the same day (overreaction absorbed).

By test year (trades, net/trade): 2021: 27 / -0.15%, 2022: 50 / -3.70%, 2023: 55 / +1.61%, 2024: 56 / +0.31%, 2025: 71 / -1.33%
3-slot ~£1k account: -16.4%/yr, -0.34%/week, worst fall -61%, 161 trades taken.

### gap_down_reclaim_long (small): FAIL
Buy a big gap down that is bought back the same day (overreaction absorbed).

By test year (trades, net/trade): 2021: 57 / -2.94%, 2022: 81 / -0.24%, 2023: 67 / -2.09%, 2024: 88 / +1.44%, 2025: 90 / -4.92%
3-slot ~£1k account: -22.3%/yr, -0.48%/week, worst fall -73%, 216 trades taken.

### crash_drift_short (main): FAIL
Short the day after a one-day crash on 3x volume (bad news keeps being digested).

By test year (trades, net/trade): 2021: 268 / -0.01%, 2022: 297 / -3.83%, 2023: 220 / -1.94%, 2024: 285 / -0.50%, 2025: 438 / -0.78%
3-slot ~£1k account: -35.1%/yr, -0.83%/week, worst fall -95%, 312 trades taken.

### crash_drift_short (small): FAIL
Short the day after a one-day crash on 3x volume (bad news keeps being digested).

By test year (trades, net/trade): 2021: 63 / +0.38%, 2022: 240 / -1.03%, 2023: 235 / +0.17%, 2024: 94 / +4.55%, 2025: 96 / +1.41%
3-slot ~£1k account: +13.3%/yr, +0.24%/week, worst fall -70%, 329 trades taken.

### deadcat_short (main): FAIL
Short the first bounce after a crash day (relief rally fades).

By test year (trades, net/trade): 2021: 75 / +2.06%, 2022: 94 / -2.35%, 2023: 51 / +0.29%, 2024: 66 / -0.81%, 2025: 109 / -1.26%
3-slot ~£1k account: -8.5%/yr, -0.17%/week, worst fall -65%, 231 trades taken.

### deadcat_short (small): FAIL
Short the first bounce after a crash day (relief rally fades).

By test year (trades, net/trade): 2021: 31 / +0.30%, 2022: 54 / +6.32%, 2023: 31 / +5.18%, 2024: 43 / +8.33%, 2025: 40 / -1.17%
3-slot ~£1k account: +34.6%/yr, +0.57%/week, worst fall -38%, 153 trades taken.

### washout_long (main): FAIL
Mirror of the squeeze short: buy after a deep fall once it stops making new lows.

By test year (trades, net/trade): 2021: 2022 / -2.95%, 2022: 2593 / -1.46%, 2023: 1260 / +2.69%, 2024: 1323 / +1.52%, 2025: 2308 / +2.87%
3-slot ~£1k account: -13.6%/yr, -0.28%/week, worst fall -76%, 202 trades taken.

### washout_long (small): FAIL
Mirror of the squeeze short: buy after a deep fall once it stops making new lows.

By test year (trades, net/trade): 2021: 2141 / -3.87%, 2022: 2287 / -1.19%, 2023: 1370 / +0.44%, 2024: 1323 / -0.02%, 2025: 162 / -0.92%
3-slot ~£1k account: -28.0%/yr, -0.63%/week, worst fall -85%, 178 trades taken.

### reverse_split_short (main): FAIL
Short on the day a reverse split takes effect (distressed issuers, dilution follows).

By test year (trades, net/trade): 2025: 11 / +5.98%
3-slot ~£1k account: +27.6%/yr, +0.47%/week, worst fall -15%, 11 trades taken.

### reverse_split_short (small): FAIL
Short on the day a reverse split takes effect (distressed issuers, dilution follows).

By test year (trades, net/trade): 2021: 24 / +9.40%, 2022: 16 / +12.31%, 2023: 16 / +8.22%, 2024: 31 / +6.55%, 2025: 53 / +7.66%
3-slot ~£1k account: +88.9%/yr, +1.23%/week, worst fall -39%, 129 trades taken.

### forward_split_long (main): FAIL
Buy on the day a forward split takes effect (retail demand at the lower price).

By test year (trades, net/trade): 2021: 17 / +3.26%, 2022: 17 / -0.45%, 2023: 11 / -2.86%, 2024: 24 / +0.29%, 2025: 14 / +3.47%
3-slot ~£1k account: +4.7%/yr, +0.09%/week, worst fall -21%, 71 trades taken.

### forward_split_long (small): FAIL
Buy on the day a forward split takes effect (retail demand at the lower price).

By test year (trades, net/trade): 2025: 5 / -15.88%
3-slot ~£1k account: -35.0%/yr, -0.82%/week, worst fall -26%, 5 trades taken.

### lockup_short (main): FAIL
Short a new listing just before its insider lock-up ends (known supply shock).

By test year (trades, net/trade): 2021: 82 / +4.91%, 2022: 22 / -0.51%, 2023: 9 / -0.38%, 2024: 18 / -0.61%, 2025: 17 / -4.28%
3-slot ~£1k account: +12.1%/yr, +0.22%/week, worst fall -19%, 103 trades taken.

### lockup_short (small): FAIL
Short a new listing just before its insider lock-up ends (known supply shock).

By test year (trades, net/trade): 2021: 130 / -0.61%, 2022: 45 / +0.67%, 2023: 17 / -2.93%, 2024: 25 / -2.55%, 2025: 32 / -2.62%
3-slot ~£1k account: -23.5%/yr, -0.51%/week, worst fall -82%, 182 trades taken.
