# Research loop round, 2026-12-08

Project-wide count: 336 ideas and about 29,612 settings tested (179 ideas / 2046 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| passive_13g_long | main | FAIL | 4037 | -1.09% | - | nan | -0.08% | pass mark (+0.5%/trade net) |
| passive_13g_long | small | FAIL | 3086 | -2.61% | - | nan | -0.70% | pass mark (+0.5%/trade net) |
| deregistration_short | main | FAIL | 129 | -0.64% | - | nan | -0.19% | pass mark (+0.5%/trade net) |
| deregistration_short | small | FAIL | 87 | -1.71% | - | nan | -0.39% | pass mark (+0.5%/trade net) |

## Detail

### passive_13g_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a new Schedule 13G (a passive investor crossing 5%; amendments excluded; banks and fund managers named as the subject dropped); hold 20 or 60 days. Reason: a new large holder has done the homework and keeps buying; risk: 13Gs are routine index and fund filings. Long-only.

By test year (trades, net/trade): 2021: 761 / -1.84%, 2022: 764 / -4.59%, 2023: 592 / -4.27%, 2024: 890 / +3.49%, 2025: 1030 / -0.08%
3-slot ~£1k account: -3.9%/yr, -0.08%/week, worst fall -64%, 174 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.14% (1347) · normal: -1.46% (2055) · hot: -0.81% (473) |
| 20%+ movers (group heat) | cold: -1.55% (644) · normal: -1.02% (1747) · hot: -0.99% (1646) |
| Movers following through | fading: -0.48% (1539) · running: -1.47% (2498) |
| VIX | <20: -0.44% (2359) · 20-30: -2.68% (1567) · 30+: +7.55% (111) |
| S&P trend | up: -1.12% (3585) · down: -0.86% (452) |
| S&P volatility vs normal | quiet: -2.50% (1563) · normal: +1.19% (1776) · stormy: -3.75% (698) |

### passive_13g_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a new Schedule 13G (a passive investor crossing 5%; amendments excluded; banks and fund managers named as the subject dropped); hold 20 or 60 days. Reason: a new large holder has done the homework and keeps buying; risk: 13Gs are routine index and fund filings. Long-only.

By test year (trades, net/trade): 2021: 682 / -1.86%, 2022: 567 / -10.07%, 2023: 539 / -5.46%, 2024: 678 / -0.83%, 2025: 620 / +3.92%
3-slot ~£1k account: -30.7%/yr, -0.70%/week, worst fall -86%, 59 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.09% (1133) · normal: -3.36% (1423) · hot: -4.97% (351) |
| 20%+ movers (group heat) | cold: -3.83% (677) · normal: -5.28% (1285) · hot: +1.17% (1124) |
| Movers following through | fading: -1.47% (1332) · running: -3.48% (1754) |
| VIX | <20: -2.04% (1709) · 20-30: -4.48% (1229) · 30+: +6.37% (148) |
| S&P trend | up: -2.81% (2701) · down: -1.20% (385) |
| S&P volatility vs normal | quiet: -1.48% (1259) · normal: -2.01% (1358) · stormy: -7.38% (469) |

### deregistration_short (main): FAIL
Crawler project's SEC form history. Short the next open after the company files to stop SEC reporting or to delist voluntarily (Form 15-12G/15-12B, issuer Form 25); hold 10 or 20 days. Reason: going dark strands holders and forces selling; risk: most are mergers closing (price pinned) and borrow is scarce. Needs a margin account.

By test year (trades, net/trade): 2021: 36 / -0.65%, 2022: 28 / -1.89%, 2023: 24 / -1.32%, 2024: 19 / +0.29%, 2025: 22 / +0.91%
3-slot ~£1k account: -9.2%/yr, -0.19%/week, worst fall -48%, 121 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.60% (42) · normal: -0.19% (68) · hot: -2.69% (18*) |
| 20%+ movers (group heat) | cold: -4.07% (37) · normal: +1.61% (62) · hot: -1.06% (30) |
| Movers following through | fading: -0.86% (61) · running: -0.44% (68) |
| VIX | <20: +0.21% (78) · 20-30: -0.35% (44) · 30+: -11.99% (7*) |
| S&P trend | up: +0.10% (104) · down: -3.70% (25*) |
| S&P volatility vs normal | quiet: -1.09% (45) · normal: -0.68% (70) · stormy: +1.03% (14*) |

### deregistration_short (small): FAIL
Crawler project's SEC form history. Short the next open after the company files to stop SEC reporting or to delist voluntarily (Form 15-12G/15-12B, issuer Form 25); hold 10 or 20 days. Reason: going dark strands holders and forces selling; risk: most are mergers closing (price pinned) and borrow is scarce. Needs a margin account.

By test year (trades, net/trade): 2021: 29 / -1.21%, 2022: 22 / -1.85%, 2023: 11 / -0.94%, 2024: 11 / -3.41%, 2025: 14 / -1.81%
3-slot ~£1k account: -18.4%/yr, -0.39%/week, worst fall -62%, 70 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.50% (29*) · normal: -2.80% (43) · hot: +7.19% (14*) |
| 20%+ movers (group heat) | cold: -6.84% (33) · normal: +1.68% (34) · hot: +0.98% (20*) |
| Movers following through | fading: -6.18% (36) · running: +1.45% (51) |
| VIX | <20: -1.34% (58) · 20-30: -2.63% (23*) · 30+: -1.73% (6*) |
| S&P trend | up: -1.03% (67) · down: -3.98% (20*) |
| S&P volatility vs normal | quiet: +2.57% (32) · normal: -2.96% (44) · stormy: -9.17% (11*) |
