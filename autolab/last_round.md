# Research loop round, 2026-12-08

Project-wide count: 320 ideas and about 29,568 settings tested (163 ideas / 2002 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| impairment_short | main | FAIL | 98 | -2.66% | - | nan | -0.18% | pass mark (+0.5%/trade net) |
| impairment_short | small | FAIL | 28 | -3.22% | - | nan | -0.13% | pass mark (+0.5%/trade net) |
| short_capitulation_long | main | FAIL | 2029 | +1.31% | +1.16% | 0.15 | -0.06% | does not beat random stocks |
| short_capitulation_long | small | FAIL | 2547 | +0.16% | - | nan | -0.36% | pass mark (+0.5%/trade net) |

## Detail

### impairment_short (main): FAIL
Fresh idea from the SEC 8-K store. Short the next open after a material impairment filing (8-K item 2.06: the company writes down goodwill or an asset); hold 20 or 60 days. Reason: write-downs admit a failed deal or business and are often followed by more bad news; risk: the price already knew. Needs a margin account.

By test year (trades, net/trade): 2021: 17 / -4.97%, 2022: 15 / +3.36%, 2023: 20 / -5.25%, 2024: 21 / +0.37%, 2025: 25 / -5.20%
3-slot ~£1k account: -8.7%/yr, -0.18%/week, worst fall -40%, 49 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.85% (35) · normal: -3.55% (55) · hot: -4.35% (7*) |
| 20%+ movers (group heat) | cold: -4.63% (28*) · normal: -1.11% (41) · hot: -2.96% (29*) |
| Movers following through | fading: -2.85% (46) · running: -2.50% (52) |
| VIX | <20: -2.12% (63) · 20-30: -4.73% (31) · 30+: +4.82% (4*) |
| S&P trend | up: -2.96% (81) · down: -1.24% (17*) |
| S&P volatility vs normal | quiet: -4.11% (36) · normal: -0.88% (52) · stormy: -6.74% (10*) |

### impairment_short (small): FAIL
Fresh idea from the SEC 8-K store. Short the next open after a material impairment filing (8-K item 2.06: the company writes down goodwill or an asset); hold 20 or 60 days. Reason: write-downs admit a failed deal or business and are often followed by more bad news; risk: the price already knew. Needs a margin account.

By test year (trades, net/trade): 2021: 7 / -7.09%, 2022: 3 / +0.66%, 2023: 6 / -3.27%, 2024: 8 / -8.17%, 2025: 4 / +10.61%
3-slot ~£1k account: -6.4%/yr, -0.13%/week, worst fall -37%, 25 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.64% (9*) · normal: +0.03% (17*) · hot: +2.53% (2*) |
| 20%+ movers (group heat) | cold: -9.35% (5*) · normal: -1.17% (18*) · hot: -4.46% (5*) |
| Movers following through | fading: -2.59% (14*) · running: -3.85% (14*) |
| VIX | <20: -1.10% (19*) · 20-30: -7.70% (9*) · 30+: n/a (0) |
| S&P trend | up: -3.43% (22*) · down: -2.47% (6*) |
| S&P volatility vs normal | quiet: -1.24% (11*) · normal: -5.56% (13*) · stormy: -1.09% (4*) |

### short_capitulation_long (main): FAIL
Fresh idea from FINRA short volume. Buy a stock that has fallen 15% or 25% in 10 sessions while its 5-day short-sale share of volume is 10 or 20 points above its 60-day norm; hold 5 or 10 days. Reason: late short sellers piling into a washed-out stock mark the low and must buy back; risk: shorts are often right. Long-only.

By test year (trades, net/trade): 2021: 429 / +0.91%, 2022: 730 / +1.30%, 2023: 200 / +1.85%, 2024: 249 / +1.71%, 2025: 421 / +1.22%
3-slot ~£1k account: -3.2%/yr, -0.06%/week, worst fall -65%, 291 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.64% (417) · normal: +1.55% (1046) · hot: +2.02% (468) |
| 20%+ movers (group heat) | cold: +2.29% (813) · normal: +0.93% (871) · hot: -0.06% (345) |
| Movers following through | fading: +1.73% (1451) · running: +0.24% (578) |
| VIX | <20: -1.71% (699) · 20-30: +1.74% (824) · 30+: +4.76% (506) |
| S&P trend | up: +0.19% (1242) · down: +3.06% (787) |
| S&P volatility vs normal | quiet: +0.60% (500) · normal: +0.31% (974) · stormy: +3.69% (555) |

### short_capitulation_long (small): FAIL
Fresh idea from FINRA short volume. Buy a stock that has fallen 15% or 25% in 10 sessions while its 5-day short-sale share of volume is 10 or 20 points above its 60-day norm; hold 5 or 10 days. Reason: late short sellers piling into a washed-out stock mark the low and must buy back; risk: shorts are often right. Long-only.

By test year (trades, net/trade): 2021: 591 / +0.58%, 2022: 819 / -0.90%, 2023: 343 / -0.09%, 2024: 343 / +1.47%, 2025: 451 / +0.76%
3-slot ~£1k account: -17.0%/yr, -0.36%/week, worst fall -80%, 353 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (636) · normal: +0.87% (1222) · hot: -0.75% (455) |
| 20%+ movers (group heat) | cold: +0.46% (976) · normal: -0.23% (1163) · hot: +0.56% (408) |
| Movers following through | fading: +0.22% (1741) · running: +0.04% (806) |
| VIX | <20: -1.33% (1071) · 20-30: +0.43% (1025) · 30+: +3.11% (451) |
| S&P trend | up: -0.30% (1734) · down: +1.15% (813) |
| S&P volatility vs normal | quiet: +0.55% (744) · normal: -0.74% (1286) · stormy: +1.86% (517) |
