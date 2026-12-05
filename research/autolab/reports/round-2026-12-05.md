# Research loop round, 2026-12-05

Project-wide count: 181 ideas and about 27,898 settings tested (32 ideas / 616 settings by this loop, 81 / 588 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| new_low_capitulation_long | main | FAIL | 837 | +0.56% | +0.16% | 0.01 | +0.06% | does not beat random stocks |
| new_low_capitulation_long | small | FAIL | 1547 | +1.89% | +1.28% | 0.08 | +0.00% | could be luck (deflated Sharpe) |
| tax_loss_rebound_long | main | FAIL | 323 | +0.52% | +1.46% | 0.00 | -0.21% | not steady across years |
| tax_loss_rebound_long | small | FAIL | 387 | -0.05% | - | nan | -0.10% | pass mark (+0.5%/trade net) |
| overnight_attention_long | main | FAIL | 483 | -0.52% | - | nan | -0.37% | pass mark (+0.5%/trade net) |
| overnight_attention_long | small | FAIL | 602 | -0.85% | - | nan | -0.75% | pass mark (+0.5%/trade net) |

## Detail

### new_low_capitulation_long (main): FAIL
Buy the next open after a stock closes at a 1-year low on a 5-10%+ drop with 2-4x volume (capitulation; James's list #76, B012). Long-only.

By test year (trades, net/trade): 2021: 100 / -1.05%, 2022: 236 / +0.66%, 2023: 117 / +0.74%, 2024: 156 / +0.60%, 2025: 228 / +1.03%
3-slot ~£1k account: +3.1%/yr, +0.06%/week, worst fall -52%, 260 trades taken.

### new_low_capitulation_long (small): FAIL
Buy the next open after a stock closes at a 1-year low on a 5-10%+ drop with 2-4x volume (capitulation; James's list #76, B012). Long-only.

By test year (trades, net/trade): 2021: 168 / -1.86%, 2022: 536 / +3.17%, 2023: 303 / +0.42%, 2024: 199 / +0.68%, 2025: 341 / +3.72%
3-slot ~£1k account: +0.2%/yr, +0.00%/week, worst fall -54%, 163 trades taken.

### tax_loss_rebound_long (main): FAIL
Buy the year's big losers in the last days of December, when tax-loss selling ends; hold into January (B003). Long-only.

By test year (trades, net/trade): 2021: 77 / -7.81%, 2022: 232 / +3.85%, 2023: 3 / -18.65%, 2024: 11 / -6.02%
3-slot ~£1k account: -10.2%/yr, -0.21%/week, worst fall -27%, 12 trades taken.

### tax_loss_rebound_long (small): FAIL
Buy the year's big losers in the last days of December, when tax-loss selling ends; hold into January (B003). Long-only.

By test year (trades, net/trade): 2021: 89 / -8.78%, 2022: 197 / +5.56%, 2023: 38 / -7.55%, 2024: 63 / -0.76%
3-slot ~£1k account: -4.9%/yr, -0.10%/week, worst fall -17%, 12 trades taken.

### overnight_attention_long (main): FAIL
Buy at the close a stock that rose 5-10%+ on 3x volume and closed near its high, sell at the next open (overnight drift in high-attention stocks; Lou, Polk & Skouras). Long-only. Assumes a market-on-close order placed from near-close prices.

By test year (trades, net/trade): 2021: 117 / +0.74%, 2022: 90 / -3.28%, 2023: 72 / -0.83%, 2024: 117 / +0.54%, 2025: 87 / -0.50%
3-slot ~£1k account: -17.5%/yr, -0.37%/week, worst fall -72%, 454 trades taken.

### overnight_attention_long (small): FAIL
Buy at the close a stock that rose 5-10%+ on 3x volume and closed near its high, sell at the next open (overnight drift in high-attention stocks; Lou, Polk & Skouras). Long-only. Assumes a market-on-close order placed from near-close prices.

By test year (trades, net/trade): 2021: 176 / -1.43%, 2022: 79 / -1.82%, 2023: 91 / -0.03%, 2024: 126 / -0.38%, 2025: 130 / -0.52%
3-slot ~£1k account: -32.4%/yr, -0.75%/week, worst fall -91%, 594 trades taken.
