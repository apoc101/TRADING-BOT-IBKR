# Research loop round, 2026-12-08

Project-wide count: 332 ideas and about 29,604 settings tested (175 ideas / 2038 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| tender_target_long | main | FAIL | 58 | -1.00% | - | nan | -0.02% | pass mark (+0.5%/trade net) |
| tender_target_long | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| despac_close_short | main | FAIL | 14 | -0.70% | - | nan | -0.06% | pass mark (+0.5%/trade net) |
| despac_close_short | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| insider_big_bite_long | main | FAIL | 52 | -0.61% | - | nan | -0.43% | pass mark (+0.5%/trade net) |
| insider_big_bite_long | small | FAIL | 84 | -1.12% | - | nan | -0.25% | pass mark (+0.5%/trade net) |
| quiet_catalyst_long | main | FAIL | 70 | -1.07% | - | nan | +0.00% | pass mark (+0.5%/trade net) |
| quiet_catalyst_long | small | FAIL | 66 | +0.56% | +0.43% | 0.01 | +0.00% | too few out-of-sample trades |

## Detail

### tender_target_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a third-party tender offer (Schedule TO-T) for the company; hold 10 or 20 days. Reason: the offer price anchors the stock and bumps or rival bids add upside; risk: deals break and the spread is thin after costs. Long-only.

By test year (trades, net/trade): 2021: 7 / +0.92%, 2022: 11 / -0.31%, 2023: 13 / +1.78%, 2024: 8 / +1.59%, 2025: 19 / -5.09%
3-slot ~£1k account: -0.8%/yr, -0.02%/week, worst fall -23%, 54 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.95% (19*) · normal: -1.30% (36) · hot: -9.65% (3*) |
| 20%+ movers (group heat) | cold: +0.20% (21*) · normal: -1.89% (26*) · hot: -1.17% (11*) |
| Movers following through | fading: -2.36% (26*) · running: +0.11% (32) |
| VIX | <20: -1.35% (41) · 20-30: +0.19% (13*) · 30+: -1.22% (4*) |
| S&P trend | up: -0.82% (47) · down: -1.75% (11*) |
| S&P volatility vs normal | quiet: -0.37% (18*) · normal: +0.98% (32) · stormy: -10.31% (8*) |

### tender_target_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a third-party tender offer (Schedule TO-T) for the company; hold 10 or 20 days. Reason: the offer price anchors the stock and bumps or rival bids add upside; risk: deals break and the spread is thin after costs. Long-only.


### despac_close_short (main): FAIL
Crawler project's SEC form history, a new test of the de-SPAC idea that was untestable on tickers (8 trades on 7 Dec): short the next open after a de-SPAC closing filing (8-K12B or 8-K12G3), matched by company id; hold 20 or 60 days. Reason: sponsor and PIPE shares unlock and redemptions leave a thin float; risk: squeezes on tiny floats, costly borrow. Needs a margin account.

By test year (trades, net/trade): 2024: 8 / -2.19%, 2025: 6 / +1.29%
3-slot ~£1k account: -2.9%/yr, -0.06%/week, worst fall -14%, 14 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.34% (5*) · normal: +5.59% (7*) · hot: -11.12% (2*) |
| 20%+ movers (group heat) | cold: -4.25% (1*) · normal: -0.81% (7*) · hot: +0.02% (6*) |
| Movers following through | fading: +3.31% (6*) · running: -3.71% (8*) |
| VIX | <20: -0.21% (11*) · 20-30: -2.50% (3*) · 30+: n/a (0) |
| S&P trend | up: -0.70% (14*) · down: n/a (0) |
| S&P volatility vs normal | quiet: -9.74% (2*) · normal: +1.21% (11*) · stormy: -3.65% (1*) |

### despac_close_short (small): FAIL
Crawler project's SEC form history, a new test of the de-SPAC idea that was untestable on tickers (8 trades on 7 Dec): short the next open after a de-SPAC closing filing (8-K12B or 8-K12G3), matched by company id; hold 20 or 60 days. Reason: sponsor and PIPE shares unlock and redemptions leave a thin float; risk: squeezes on tiny floats, costly borrow. Needs a margin account.


### insider_big_bite_long (main): FAIL
Crawler insider field, rebuilt from SEC Form 4s. Buy the session after open-market insider buying worth 0.1% or 0.5% of the company's market value in one day; hold 20 or 40 days. Reason: a purchase that large is a costly signal; risk: tiny caps make it cheap. Long-only. Insider data ends 31 Mar 2026.

By test year (trades, net/trade): 2021: 14 / -5.22%, 2022: 35 / +1.36%, 2023: 3 / -1.98%
3-slot ~£1k account: -19.9%/yr, -0.43%/week, worst fall -60%, 31 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.54% (9*) · normal: -1.07% (24*) · hot: -1.68% (18*) |
| 20%+ movers (group heat) | cold: -0.49% (23*) · normal: +0.87% (21*) · hot: -4.82% (8*) |
| Movers following through | fading: +1.88% (34) · running: -5.30% (18*) |
| VIX | <20: -0.56% (10*) · 20-30: -1.09% (31) · 30+: +0.73% (11*) |
| S&P trend | up: -6.46% (20*) · down: +3.05% (32) |
| S&P volatility vs normal | quiet: -1.60% (13*) · normal: -2.45% (23*) · stormy: +2.85% (16*) |

### insider_big_bite_long (small): FAIL
Crawler insider field, rebuilt from SEC Form 4s. Buy the session after open-market insider buying worth 0.1% or 0.5% of the company's market value in one day; hold 20 or 40 days. Reason: a purchase that large is a costly signal; risk: tiny caps make it cheap. Long-only. Insider data ends 31 Mar 2026.

By test year (trades, net/trade): 2021: 32 / -2.31%, 2022: 44 / +1.24%, 2023: 8 / -9.38%
3-slot ~£1k account: -12.3%/yr, -0.25%/week, worst fall -32%, 51 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.06% (11*) · normal: -0.22% (42) · hot: -2.93% (26*) |
| 20%+ movers (group heat) | cold: -1.10% (21*) · normal: -0.67% (41) · hot: -1.97% (22*) |
| Movers following through | fading: -3.77% (52) · running: +3.18% (32) |
| VIX | <20: -4.99% (23*) · 20-30: +0.01% (46) · 30+: +1.36% (15*) |
| S&P trend | up: -5.54% (47) · down: +4.50% (37) |
| S&P volatility vs normal | quiet: -2.39% (28*) · normal: -3.49% (34) · stormy: +4.16% (22*) |

### quiet_catalyst_long (main): FAIL
Crawler 'first headline in 7 days' flag, rebuilt from the SEC 8-K store. Buy the next open after the first non-earnings 8-K in 60 or 120 sessions lands on a day the stock closes up 10%+ on 3x volume; hold 10 or 20 days. Reason: news at an unwatched stock is re-rated over days; risk: pumps. Long-only.

By test year (trades, net/trade): 2021: 14 / +0.36%, 2022: 13 / +3.64%, 2023: 8 / +3.80%, 2024: 21 / -4.20%, 2025: 14 / -4.95%
3-slot ~£1k account: +0.2%/yr, +0.00%/week, worst fall -28%, 60 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.73% (1*) · normal: -4.35% (19*) · hot: -0.04% (47) |
| 20%+ movers (group heat) | cold: +4.51% (17*) · normal: -3.52% (33) · hot: -1.77% (20*) |
| Movers following through | fading: -2.77% (31) · running: +0.29% (39) |
| VIX | <20: -1.55% (45) · 20-30: -0.20% (23*) · 30+: -0.28% (2*) |
| S&P trend | up: -2.25% (58) · down: +4.67% (12*) |
| S&P volatility vs normal | quiet: -3.44% (19*) · normal: -0.36% (44) · stormy: +0.96% (7*) |

### quiet_catalyst_long (small): FAIL
Crawler 'first headline in 7 days' flag, rebuilt from the SEC 8-K store. Buy the next open after the first non-earnings 8-K in 60 or 120 sessions lands on a day the stock closes up 10%+ on 3x volume; hold 10 or 20 days. Reason: news at an unwatched stock is re-rated over days; risk: pumps. Long-only.

By test year (trades, net/trade): 2021: 14 / +2.81%, 2022: 10 / -6.03%, 2023: 11 / -0.22%, 2024: 19 / -0.87%, 2025: 12 / +6.38%
3-slot ~£1k account: +0.2%/yr, +0.00%/week, worst fall -35%, 65 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +31.53% (1*) · normal: +3.31% (17*) · hot: -0.85% (46) |
| 20%+ movers (group heat) | cold: +6.26% (10*) · normal: -0.72% (37) · hot: +0.03% (19*) |
| Movers following through | fading: +1.07% (38) · running: -0.14% (28*) |
| VIX | <20: +1.57% (40) · 20-30: -0.79% (24*) · 30+: -3.54% (2*) |
| S&P trend | up: +0.83% (55) · down: -0.81% (11*) |
| S&P volatility vs normal | quiet: +2.88% (26*) · normal: -0.11% (37) · stormy: -11.36% (3*) |
