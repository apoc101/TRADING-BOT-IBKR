# Research loop round, 2026-12-12

Project-wide count: 446 ideas and about 30,019 settings tested (284 ideas / 2414 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| dividend_month_long | main | FAIL | 11677 | +0.40% | - | nan | +0.06% | pass mark (+0.5%/trade net) |
| dividend_month_long | small | FAIL | 5809 | -0.02% | - | nan | +0.00% | pass mark (+0.5%/trade net) |
| pr_pump_fade_short | main | FAIL | 51 | +2.51% | +0.34% | 0.03 | +0.16% | too few out-of-sample trades |
| pr_pump_fade_short | small | FAIL | 100 | +2.40% | -0.80% | 0.10 | +0.26% | too few out-of-sample trades |

## Detail

### dividend_month_long (main): FAIL
Web research (Hartzmark and Solomon 2013, 'The Dividend Month Premium'). A regular quarterly payer (4+ ex-dividend dates in 300 sessions, last gap 55-70): buy 5 or 15 sessions before the next ex-date is expected, hold 10 or 20 days. Reason: dividend-seeking buyers crowd in before predictable payouts (price pressure). Different event from the failed dividend initiation and omission tests. Long-only.

By test year (trades, net/trade): 2021: 2124 / +1.06%, 2022: 2236 / -0.61%, 2023: 2316 / +0.76%, 2024: 2532 / +0.70%, 2025: 2469 / +0.09%
3-slot ~£1k account: +3.0%/yr, +0.06%/week, worst fall -31%, 183 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.28% (4374) · normal: +0.38% (6327) · hot: +1.06% (976) |
| 20%+ movers (group heat) | cold: +1.23% (1926) · normal: -0.04% (6475) · hot: +0.78% (3276) |
| Movers following through | fading: +0.36% (6432) · running: +0.44% (5245) |
| VIX | <20: +0.16% (7417) · 20-30: +0.40% (3748) · 30+: +3.78% (512) |
| S&P trend | up: +0.50% (9231) · down: +0.02% (2446) |
| S&P volatility vs normal | quiet: +0.22% (4147) · normal: +0.58% (5909) · stormy: +0.18% (1621) |

### dividend_month_long (small): FAIL
Web research (Hartzmark and Solomon 2013, 'The Dividend Month Premium'). A regular quarterly payer (4+ ex-dividend dates in 300 sessions, last gap 55-70): buy 5 or 15 sessions before the next ex-date is expected, hold 10 or 20 days. Reason: dividend-seeking buyers crowd in before predictable payouts (price pressure). Different event from the failed dividend initiation and omission tests. Long-only.

By test year (trades, net/trade): 2021: 1152 / +0.73%, 2022: 1230 / -0.83%, 2023: 1250 / +0.42%, 2024: 1209 / +0.07%, 2025: 968 / -0.58%
3-slot ~£1k account: +0.1%/yr, +0.00%/week, worst fall -38%, 183 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.09% (2268) · normal: -0.16% (3076) · hot: +1.22% (465) |
| 20%+ movers (group heat) | cold: +0.83% (1052) · normal: -0.42% (3357) · hot: +0.28% (1400) |
| Movers following through | fading: -0.14% (3222) · running: +0.12% (2587) |
| VIX | <20: -0.34% (3554) · 20-30: +0.07% (2017) · 30+: +4.00% (238) |
| S&P trend | up: +0.14% (4517) · down: -0.61% (1292) |
| S&P volatility vs normal | quiet: -0.35% (2055) · normal: +0.33% (3005) · stormy: -0.56% (749) |

### pr_pump_fade_short (main): FAIL
Market-structure idea (promotional press releases in thin stocks). A stock closes 30% or 60%+ up on a day its only 8-K is a press-release item (7.01 or 8.01; no results, deal, financing or officer change): short the next open, hold 3 or 10 days. Reason: soft-news spikes have no lasting value; risk: squeezes and borrow. Needs a margin account.

By test year (trades, net/trade): 2022: 9 / -1.76%, 2023: 14 / +3.20%, 2024: 15 / -1.75%, 2025: 13 / +9.63%
3-slot ~£1k account: +8.6%/yr, +0.16%/week, worst fall -35%, 51 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -6.89% (2*) · normal: +3.76% (6*) · hot: +2.77% (43) |
| 20%+ movers (group heat) | cold: +2.85% (4*) · normal: -0.25% (35) · hot: +10.42% (12*) |
| Movers following through | fading: +1.81% (31) · running: +3.59% (20*) |
| VIX | <20: +0.73% (33) · 20-30: +4.52% (17*) · 30+: +26.91% (1*) |
| S&P trend | up: +1.92% (39) · down: +4.40% (12*) |
| S&P volatility vs normal | quiet: -1.88% (19*) · normal: +3.32% (27*) · stormy: +14.75% (5*) |

### pr_pump_fade_short (small): FAIL
Market-structure idea (promotional press releases in thin stocks). A stock closes 30% or 60%+ up on a day its only 8-K is a press-release item (7.01 or 8.01; no results, deal, financing or officer change): short the next open, hold 3 or 10 days. Reason: soft-news spikes have no lasting value; risk: squeezes and borrow. Needs a margin account.

By test year (trades, net/trade): 2021: 21 / +2.50%, 2022: 14 / +0.17%, 2023: 11 / +3.16%, 2024: 21 / +0.36%, 2025: 33 / +4.34%
3-slot ~£1k account: +14.7%/yr, +0.26%/week, worst fall -20%, 99 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.00% (2*) · normal: -1.91% (4*) · hot: +1.98% (91) |
| 20%+ movers (group heat) | cold: -4.46% (12*) · normal: +2.43% (50) · hot: +4.54% (38) |
| Movers following through | fading: -0.92% (51) · running: +5.86% (49) |
| VIX | <20: +3.84% (62) · 20-30: +0.12% (36) · 30+: -1.06% (2*) |
| S&P trend | up: +3.28% (80) · down: -1.12% (20*) |
| S&P volatility vs normal | quiet: +3.52% (37) · normal: +2.21% (50) · stormy: -0.04% (13*) |
