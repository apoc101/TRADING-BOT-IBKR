# Research loop round, 2026-12-08

Project-wide count: 324 ideas and about 29,580 settings tested (167 ideas / 2014 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| registration_spike_short | main | FAIL | 110 | +10.31% | -0.39% | 0.57 | +0.63% | too few out-of-sample trades |
| registration_spike_short | small | FAIL | 125 | +1.65% | -2.29% | 0.00 | -0.32% | too few out-of-sample trades |
| activist_13d_long | main | FAIL | 307 | -4.06% | - | nan | -0.46% | pass mark (+0.5%/trade net) |
| activist_13d_long | small | FAIL | 347 | -1.44% | - | nan | -0.23% | pass mark (+0.5%/trade net) |

## Detail

### registration_spike_short (main): FAIL
First test on the crawler project's SEC form history (2015 on, matched by company id). Short the next open after a share registration or equity prospectus (S-1, S-3, F-1, F-3, 424B3/4/5; bank-note 424B2 excluded) at a stock up 50% or 100% over 20 sessions; hold 10 or 20 days. Reason: companies sell new stock into spikes; risk: shelf filings are routine and squeezes run on. Needs a margin account.

By test year (trades, net/trade): 2021: 60 / +11.64%, 2022: 6 / +25.74%, 2023: 1 / +3.32%, 2024: 20 / +1.82%, 2025: 23 / +10.53%
3-slot ~£1k account: +38.5%/yr, +0.63%/week, worst fall -52%, 69 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +11.72% (20*) · normal: +6.70% (36) · hot: +8.20% (44) |
| 20%+ movers (group heat) | cold: +8.94% (12*) · normal: +12.68% (40) · hot: +8.97% (58) |
| Movers following through | fading: +12.95% (46) · running: +8.42% (64) |
| VIX | <20: +14.17% (70) · 20-30: -0.76% (36) · 30+: +42.51% (4*) |
| S&P trend | up: +9.42% (104) · down: +25.74% (6*) |
| S&P volatility vs normal | quiet: +9.38% (66) · normal: +6.12% (38) · stormy: +47.15% (6*) |

### registration_spike_short (small): FAIL
First test on the crawler project's SEC form history (2015 on, matched by company id). Short the next open after a share registration or equity prospectus (S-1, S-3, F-1, F-3, 424B3/4/5; bank-note 424B2 excluded) at a stock up 50% or 100% over 20 sessions; hold 10 or 20 days. Reason: companies sell new stock into spikes; risk: shelf filings are routine and squeezes run on. Needs a margin account.

By test year (trades, net/trade): 2021: 43 / -1.62%, 2022: 19 / +14.49%, 2023: 7 / -1.97%, 2024: 12 / -4.26%, 2025: 44 / +1.50%
3-slot ~£1k account: -15.2%/yr, -0.32%/week, worst fall -88%, 78 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.67% (21*) · normal: +0.93% (35) · hot: +2.95% (59) |
| 20%+ movers (group heat) | cold: -5.10% (17*) · normal: -2.99% (47) · hot: +7.11% (61) |
| Movers following through | fading: +1.29% (53) · running: +1.92% (72) |
| VIX | <20: +2.97% (65) · 20-30: -0.80% (52) · 30+: +6.92% (8*) |
| S&P trend | up: +1.69% (105) · down: +1.45% (20*) |
| S&P volatility vs normal | quiet: +0.18% (65) · normal: +5.15% (49) · stormy: -5.24% (11*) |

### activist_13d_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a new Schedule 13D (an investor crossing 5% with intent to push for change; amendments excluded; banks and fund managers named as the subject dropped); hold 20 or 60 days. Reason: activists force buybacks, sales and board changes; risk: the filing day already prices it. Long-only.

By test year (trades, net/trade): 2021: 88 / -7.39%, 2022: 54 / -5.26%, 2023: 48 / -1.33%, 2024: 57 / -1.71%, 2025: 60 / -2.52%
3-slot ~£1k account: -21.4%/yr, -0.46%/week, worst fall -64%, 58 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.71% (96) · normal: -2.56% (142) · hot: -9.90% (56) |
| 20%+ movers (group heat) | cold: +0.03% (65) · normal: -5.79% (165) · hot: -3.80% (77) |
| Movers following through | fading: -5.39% (164) · running: -2.54% (143) |
| VIX | <20: -5.17% (200) · 20-30: -1.70% (97) · 30+: -4.68% (10*) |
| S&P trend | up: -5.24% (254) · down: +1.59% (53) |
| S&P volatility vs normal | quiet: -6.70% (127) · normal: -1.84% (135) · stormy: -3.30% (45) |

### activist_13d_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a new Schedule 13D (an investor crossing 5% with intent to push for change; amendments excluded; banks and fund managers named as the subject dropped); hold 20 or 60 days. Reason: activists force buybacks, sales and board changes; risk: the filing day already prices it. Long-only.

By test year (trades, net/trade): 2021: 117 / -2.76%, 2022: 73 / -6.34%, 2023: 34 / +1.73%, 2024: 58 / -0.08%, 2025: 65 / +3.58%
3-slot ~£1k account: -11.3%/yr, -0.23%/week, worst fall -81%, 132 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.08% (88) · normal: -1.37% (150) · hot: -2.55% (89) |
| 20%+ movers (group heat) | cold: -0.22% (66) · normal: -2.96% (202) · hot: +1.42% (79) |
| Movers following through | fading: -1.43% (186) · running: -1.46% (161) |
| VIX | <20: -0.89% (217) · 20-30: -2.88% (108) · 30+: +0.17% (22*) |
| S&P trend | up: -1.17% (283) · down: -2.65% (64) |
| S&P volatility vs normal | quiet: -1.73% (145) · normal: -0.44% (148) · stormy: -3.42% (54) |
