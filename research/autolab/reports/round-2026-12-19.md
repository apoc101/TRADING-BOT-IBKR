# Research loop round, 2026-12-19

Project-wide count: 543 ideas and about 30,508 settings tested (381 ideas / 2903 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| order_book_growth_long | main | FAIL | 1130 | +0.82% | +0.99% | 0.00 | -0.00% | not steady across years |
| order_book_growth_long | small | FAIL | 832 | +0.41% | - | nan | +0.03% | pass mark (+0.5%/trade net) |
| accounts_event_long_book | main | FAIL | 3545 | +2.52% | +1.51% | 0.04 | +0.22% | could be luck (deflated Sharpe) |
| accounts_event_long_book | small | FAIL | 2533 | +1.42% | +0.04% | 0.03 | -0.09% | not steady across years |

## Detail

### order_book_growth_long (main): FAIL
New data (SEC XBRL remaining performance obligation, added 18 Dec). Each month buy the 10 or 30 non-financial stocks whose contracted order book grew most over the year relative to revenue (order book 10%+ of revenue); hold 20 or 40 days. Reason: signed contracts not yet delivered are future revenue, and the number sits in a footnote that screens leave out. Related to the failed deferred revenue test but a wider measure (includes work not yet billed). Long-only.

By test year (trades, net/trade): 2021: 186 / -1.58%, 2022: 189 / -5.08%, 2023: 258 / +2.76%, 2024: 222 / +3.89%, 2025: 275 / +2.18%
3-slot ~£1k account: -0.2%/yr, -0.00%/week, worst fall -59%, 117 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.37% (551) · normal: -0.75% (509) · hot: +0.72% (68) |
| 20%+ movers (group heat) | cold: +2.37% (113) · normal: +0.23% (740) · hot: +1.75% (277) |
| Movers following through | fading: -0.95% (657) · running: +3.27% (473) |
| VIX | <20: +0.83% (692) · 20-30: +2.91% (366) · 30+: -9.88% (72) |
| S&P trend | up: +0.36% (930) · down: +2.96% (200) |
| S&P volatility vs normal | quiet: +0.51% (371) · normal: +1.09% (629) · stormy: +0.40% (130) |

### order_book_growth_long (small): FAIL
New data (SEC XBRL remaining performance obligation, added 18 Dec). Each month buy the 10 or 30 non-financial stocks whose contracted order book grew most over the year relative to revenue (order book 10%+ of revenue); hold 20 or 40 days. Reason: signed contracts not yet delivered are future revenue, and the number sits in a footnote that screens leave out. Related to the failed deferred revenue test but a wider measure (includes work not yet billed). Long-only.

By test year (trades, net/trade): 2021: 214 / -1.06%, 2022: 198 / -2.26%, 2023: 73 / +2.31%, 2024: 66 / +3.44%, 2025: 281 / +2.22%
3-slot ~£1k account: +1.7%/yr, +0.03%/week, worst fall -49%, 99 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.99% (366) · normal: -0.00% (418) · hot: -0.73% (44) |
| 20%+ movers (group heat) | cold: +2.36% (86) · normal: +0.20% (500) · hot: +0.17% (246) |
| Movers following through | fading: -0.31% (551) · running: +1.84% (281) |
| VIX | <20: -0.43% (449) · 20-30: +2.40% (304) · 30+: -2.41% (79) |
| S&P trend | up: +0.01% (638) · down: +1.74% (194) |
| S&P volatility vs normal | quiet: +1.88% (282) · normal: -0.48% (410) · stormy: +0.07% (140) |

### accounts_event_long_book (main): FAIL
Told to James 18 Dec 23:00. One long-only book of the three filing-day 'accounts are improving' events that came close alone: tax expense jump, sales turning up after 4+ falling quarters, earnings acceleration. Fixed settings (strictest trigger and longest hold of each part's grid), one position per stock. Reason: the parts fire on different companies and quarters, so pooled the result may be steadier. Different from the failed fundamental_long_book (monthly rankings); these are dated events. Counted as one idea. Long-only.

By test year (trades, net/trade): 2021: 1177 / +0.54%, 2022: 676 / -0.61%, 2023: 483 / +4.93%, 2024: 548 / +3.67%, 2025: 661 / +6.52%
3-slot ~£1k account: +11.8%/yr, +0.22%/week, worst fall -21%, 69 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.44% (917) · normal: +3.01% (1924) · hot: +2.47% (674) |
| 20%+ movers (group heat) | cold: +1.03% (179) · normal: +2.85% (1597) · hot: +2.37% (1769) |
| Movers following through | fading: +2.25% (2149) · running: +2.93% (1396) |
| VIX | <20: +2.13% (2283) · 20-30: +2.95% (1080) · 30+: +4.83% (182) |
| S&P trend | up: +2.60% (2774) · down: +2.23% (771) |
| S&P volatility vs normal | quiet: +0.70% (1372) · normal: +3.54% (1737) · stormy: +4.18% (436) |

### accounts_event_long_book (small): FAIL
Told to James 18 Dec 23:00. One long-only book of the three filing-day 'accounts are improving' events that came close alone: tax expense jump, sales turning up after 4+ falling quarters, earnings acceleration. Fixed settings (strictest trigger and longest hold of each part's grid), one position per stock. Reason: the parts fire on different companies and quarters, so pooled the result may be steadier. Different from the failed fundamental_long_book (monthly rankings); these are dated events. Counted as one idea. Long-only.

By test year (trades, net/trade): 2021: 794 / -0.75%, 2022: 496 / -1.80%, 2023: 415 / +3.00%, 2024: 411 / +0.84%, 2025: 417 / +8.41%
3-slot ~£1k account: -4.7%/yr, -0.09%/week, worst fall -47%, 67 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.01% (653) · normal: +1.70% (1331) · hot: +2.44% (520) |
| 20%+ movers (group heat) | cold: +1.15% (86) · normal: +2.44% (992) · hot: +0.75% (1455) |
| Movers following through | fading: +2.12% (1547) · running: +0.34% (986) |
| VIX | <20: +0.65% (1660) · 20-30: +2.52% (769) · 30+: +5.73% (104) |
| S&P trend | up: +1.64% (1982) · down: +0.66% (551) |
| S&P volatility vs normal | quiet: -1.05% (986) · normal: +2.37% (1277) · stormy: +5.99% (270) |
