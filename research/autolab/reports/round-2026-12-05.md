# Research loop round, 2026-12-05

Project-wide count: 224 ideas and about 29,075 settings tested (67 ideas / 1509 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| crash_odds_short | main | FAIL | 219 | +8.35% | -1.14% | 0.98 | +1.67% | too few out-of-sample trades |
| crash_odds_short | small | FAIL | 437 | +3.91% | -2.07% | 0.49 | +1.66% | could be luck (deflated Sharpe) |
| crash_odds_short_v2 | small | FAIL | 448 | +3.24% | -1.60% | 0.52 | +1.20% | could be luck (deflated Sharpe) |
| follow_through_long | main | FAIL | 4644 | -0.21% | - | nan | -0.61% | pass mark (+0.5%/trade net) |
| follow_through_long | small | FAIL | 2919 | -1.24% | - | nan | -0.65% | pass mark (+0.5%/trade net) |

## Detail

### crash_odds_short (main): FAIL
Movers lab B029: each day short the one in-play name ($5+) with the highest crash odds P(next day -15%) from its tree model refitted year by year, if the odds clear 0/3/5%; hold 5 or 10; no re-shorting an open name; per-stock estimated borrow (or the flat rate if dearer). Needs a margin account.

By test year (trades, net/trade): 2021: 74 / +1.63%, 2022: 44 / +12.89%, 2023: 21 / +10.07%, 2024: 29 / +10.47%, 2025: 51 / +12.25%
3-slot ~£1k account: +136.4%/yr, +1.67%/week, worst fall -60%, 198 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.88% (46) · normal: +5.25% (65) · hot: +9.98% (108) |
| 20%+ movers (group heat) | cold: +8.29% (44) · normal: +8.83% (112) · hot: +7.52% (63) |
| Movers following through | fading: +7.99% (125) · running: +8.82% (94) |
| VIX | <20: +10.53% (124) · 20-30: +3.13% (81) · 30+: +19.16% (14*) |
| S&P trend | up: +7.72% (176) · down: +10.90% (43) |
| S&P volatility vs normal | quiet: +8.88% (82) · normal: +7.62% (104) · stormy: +9.31% (33) |

### crash_odds_short (small): FAIL
Movers lab B029: each day short the one in-play name ($5+) with the highest crash odds P(next day -15%) from its tree model refitted year by year, if the odds clear 0/3/5%; hold 5 or 10; no re-shorting an open name; per-stock estimated borrow (or the flat rate if dearer). Needs a margin account.

By test year (trades, net/trade): 2021: 107 / +2.11%, 2022: 135 / +0.63%, 2023: 45 / +14.03%, 2024: 66 / +6.86%, 2025: 84 / +3.71%
3-slot ~£1k account: +136.0%/yr, +1.66%/week, worst fall -77%, 326 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.25% (85) · normal: +4.69% (129) · hot: +2.18% (223) |
| 20%+ movers (group heat) | cold: +2.94% (119) · normal: +5.56% (216) · hot: +1.54% (102) |
| Movers following through | fading: +1.94% (236) · running: +6.21% (201) |
| VIX | <20: +7.82% (235) · 20-30: -0.74% (172) · 30+: -0.12% (30) |
| S&P trend | up: +6.00% (318) · down: -1.68% (119) |
| S&P volatility vs normal | quiet: +9.04% (138) · normal: +1.71% (235) · stormy: +0.91% (64) |

### crash_odds_short_v2 (small): FAIL
Movers lab audit 'version 2', pre-stated as one trial: top crash-odds in-play name ($5+, $3m+/day) if odds >= 3%, skip days to cover > 5, no entry before a market holiday, 100% catastrophe stop with gap fills, cover at day 5; per-stock estimated borrow. Odds-scaled sizing reported separately. Needs a margin account.

By test year (trades, net/trade): 2021: 114 / +3.70%, 2022: 86 / +3.30%, 2023: 57 / -1.15%, 2024: 86 / +3.60%, 2025: 105 / +4.79%
3-slot ~£1k account: +85.5%/yr, +1.20%/week, worst fall -79%, 392 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.29% (102) · normal: +6.43% (142) · hot: +0.51% (204) |
| 20%+ movers (group heat) | cold: +2.76% (118) · normal: +1.88% (217) · hot: +6.38% (113) |
| Movers following through | fading: +3.13% (244) · running: +3.38% (204) |
| VIX | <20: +2.79% (278) · 20-30: +3.74% (146) · 30+: +5.46% (24*) |
| S&P trend | up: +4.02% (362) · down: -0.04% (86) |
| S&P volatility vs normal | quiet: +4.15% (164) · normal: +3.68% (225) · stormy: -0.95% (59) |

### follow_through_long (main): FAIL
Daily-review idea W2026-12-04-1: buying the day after a 10%+ up day usually loses, but momentum regimes cluster. Buy today's 10%+ movers at the next open only when the last 5 sessions' movers made money open-to-close the day after (gauge > 0 or > 0.5%); sell at that day's close or after 3 days. Long-only.

By test year (trades, net/trade): 2021: 891 / -0.71%, 2022: 1533 / -0.10%, 2023: 545 / -0.99%, 2024: 707 / -0.26%, 2025: 968 / +0.57%
3-slot ~£1k account: -27.1%/yr, -0.61%/week, worst fall -87%, 466 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.57% (333) · normal: -0.08% (2258) · hot: +0.04% (1863) |
| 20%+ movers (group heat) | cold: -0.25% (851) · normal: -1.12% (1895) · hot: +0.72% (1898) |
| Movers following through | fading: -0.43% (560) · running: -0.18% (4084) |
| VIX | <20: -0.84% (2441) · 20-30: +0.91% (2011) · 30+: -3.80% (192) |
| S&P trend | up: -0.90% (3236) · down: +1.38% (1408) |
| S&P volatility vs normal | quiet: -0.48% (1457) · normal: +0.01% (2282) · stormy: -0.32% (905) |

### follow_through_long (small): FAIL
Daily-review idea W2026-12-04-1: buying the day after a 10%+ up day usually loses, but momentum regimes cluster. Buy today's 10%+ movers at the next open only when the last 5 sessions' movers made money open-to-close the day after (gauge > 0 or > 0.5%); sell at that day's close or after 3 days. Long-only.

By test year (trades, net/trade): 2021: 454 / -1.29%, 2022: 985 / -1.49%, 2023: 512 / -0.84%, 2024: 489 / -1.25%, 2025: 479 / -1.10%
3-slot ~£1k account: -28.9%/yr, -0.65%/week, worst fall -85%, 373 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.38% (215) · normal: -1.35% (1454) · hot: -0.75% (1072) |
| 20%+ movers (group heat) | cold: -0.61% (704) · normal: -1.64% (1415) · hot: -1.10% (800) |
| Movers following through | fading: -2.79% (234) · running: -1.11% (2685) |
| VIX | <20: -1.17% (1646) · 20-30: -0.97% (1140) · 30+: -4.43% (133) |
| S&P trend | up: -1.56% (1980) · down: -0.57% (939) |
| S&P volatility vs normal | quiet: -1.58% (801) · normal: -1.30% (1451) · stormy: -0.71% (667) |
