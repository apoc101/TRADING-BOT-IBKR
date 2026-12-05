# Research loop round, 2026-12-05

Project-wide count: 197 ideas and about 28,170 settings tested (48 ideas / 888 settings by this loop, 81 / 588 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| buyback_shrink_long | main | FAIL | 508 | -0.33% | - | nan | -0.19% | pass mark (+0.5%/trade net) |
| buyback_shrink_long | small | FAIL | 1054 | +1.55% | +0.19% | 0.05 | +0.03% | could be luck (deflated Sharpe) |
| dilution_short | main | FAIL | 469 | -1.53% | - | nan | -0.21% | pass mark (+0.5%/trade net) |
| dilution_short | small | FAIL | 728 | -0.78% | - | nan | -0.26% | pass mark (+0.5%/trade net) |

## Detail

### buyback_shrink_long (main): FAIL
Each month buy the stocks whose share count (SEC filings, split-adjusted) fell most over the past year, by 3-5%+ (net buybacks: firms buy back cheap stock). Long-only.

By test year (trades, net/trade): 2021: 108 / -0.19%, 2022: 201 / -2.92%, 2023: 65 / +4.60%, 2024: 71 / +2.40%, 2025: 63 / -0.47%
3-slot ~£1k account: -9.5%/yr, -0.19%/week, worst fall -56%, 102 trades taken.

### buyback_shrink_long (small): FAIL
Each month buy the stocks whose share count (SEC filings, split-adjusted) fell most over the past year, by 3-5%+ (net buybacks: firms buy back cheap stock). Long-only.

By test year (trades, net/trade): 2021: 219 / +3.30%, 2022: 217 / -2.15%, 2023: 212 / +1.38%, 2024: 212 / +0.36%, 2025: 194 / +5.20%
3-slot ~£1k account: +1.8%/yr, +0.03%/week, worst fall -48%, 87 trades taken.

### dilution_short (main): FAIL
Each month short the stocks whose share count (SEC filings, split-adjusted) grew most over the past year, by 20-50%+ (heavy issuers underperform). Needs a margin account.

By test year (trades, net/trade): 2021: 104 / -2.34%, 2022: 100 / +1.23%, 2023: 87 / -3.58%, 2024: 80 / -2.50%, 2025: 98 / -0.89%
3-slot ~£1k account: -10.5%/yr, -0.21%/week, worst fall -67%, 154 trades taken.

### dilution_short (small): FAIL
Each month short the stocks whose share count (SEC filings, split-adjusted) grew most over the past year, by 20-50%+ (heavy issuers underperform). Needs a margin account.

By test year (trades, net/trade): 2021: 293 / -0.07%, 2022: 102 / +4.18%, 2023: 85 / -3.75%, 2024: 85 / -2.67%, 2025: 163 / -2.66%
3-slot ~£1k account: -12.5%/yr, -0.26%/week, worst fall -76%, 154 trades taken.
