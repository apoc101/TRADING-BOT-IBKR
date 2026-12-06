# Research loop round, 2026-12-06

Project-wide count: 257 ideas and about 29,248 settings tested (100 ideas / 1682 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| crash_odds_more_short | small | FAIL | 212 | +8.60% | -2.65% | 0.92 | +1.77% | too few out-of-sample trades |
| strategy_switch_book | small | PROPOSE | 2612 | +2.27% | -0.32% | 0.95 | +0.40% | - |
| strategy_switch_v2 | small | PROPOSE | 2474 | +2.28% | -0.44% | 0.96 | +0.52% | - |
| strategy_switch_v3 | small | FAIL | 1605 | +2.73% | -0.51% | 0.93 | +0.81% | could be luck (deflated Sharpe) |
| earn_gapdown_rebound_long | main | FAIL | 3417 | -0.74% | - | nan | -0.42% | pass mark (+0.5%/trade net) |
| earn_gapdown_rebound_long | small | FAIL | 953 | -1.13% | - | nan | -0.43% | pass mark (+0.5%/trade net) |
| restatement_short | main | FAIL | 30 | +1.97% | -2.30% | 0.03 | +0.19% | too few out-of-sample trades |
| restatement_short | small | FAIL | 51 | -3.99% | - | nan | -0.35% | pass mark (+0.5%/trade net) |
| exec_exit_short | main | FAIL | 279 | -1.86% | - | nan | -0.53% | pass mark (+0.5%/trade net) |
| exec_exit_short | small | FAIL | 187 | -1.45% | - | nan | -0.40% | pass mark (+0.5%/trade net) |
| strategy_switch_v4 | small | FAIL | 2410 | +1.98% | -0.52% | 0.87 | +0.55% | could be luck (deflated Sharpe) |
| crash_odds_short_v2 | main | FAIL | 303 | +5.76% | -0.73% | 0.90 | +1.63% | could be luck (deflated Sharpe) |

## Detail

### crash_odds_more_short (small): FAIL
B033 (James 5 Dec: refine the crash-odds near miss, which failed only on trade count). Pre-stated as one idea: short the top 1 or 2 names a day by walk-forward crash odds P(next day -15%) if 5%+, $5+, liquidity floor $20m or $10m a day, hold 7 or 10, no stop, per-stock borrow (dearer of model and flat). Needs a margin account.

By test year (trades, net/trade): 2021: 67 / +4.26%, 2022: 44 / +11.54%, 2023: 21 / +8.94%, 2024: 29 / +9.38%, 2025: 51 / +11.17%
3-slot ~£1k account: +149.4%/yr, +1.77%/week, worst fall -56%, 191 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.53% (45) · normal: +5.46% (62) · hot: +10.48% (105) |
| 20%+ movers (group heat) | cold: +6.73% (44) · normal: +9.16% (110) · hot: +8.96% (58) |
| Movers following through | fading: +6.93% (122) · running: +10.86% (90) |
| VIX | <20: +10.27% (118) · 20-30: +4.71% (80) · 30+: +16.72% (14*) |
| S&P trend | up: +8.33% (169) · down: +9.65% (43) |
| S&P volatility vs normal | quiet: +9.83% (77) · normal: +7.42% (102) · stormy: +9.36% (33) |

### strategy_switch_book (small): PROPOSE
James 6 Dec: a bot that picks the strategy that suits the market now. 24 already-tested long and short strategies; each is switched on only in the market conditions (VIX band, S&P trend, small-cap movers temperature) where it paid in EARLIER years (band averages shrunk toward the strategy's own average), at most 3 trades a day, best expected first. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 530 / +0.78%, 2022: 511 / +0.50%, 2023: 441 / +3.71%, 2024: 547 / +3.58%, 2025: 583 / +2.87%
3-slot ~£1k account: +23.3%/yr, +0.40%/week, worst fall -70%, 231 trades taken.
Locked final year (2025-12-01 to 2026-12-04): 577 trades, +4.02% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.62% (475) · normal: +2.89% (956) · hot: +1.14% (1116) |
| 20%+ movers (group heat) | cold: +1.37% (772) · normal: +3.23% (1174) · hot: +1.63% (666) |
| Movers following through | fading: +3.02% (1328) · running: +1.49% (1284) |
| VIX | <20: +2.96% (1589) · 20-30: +0.73% (879) · 30+: +4.05% (144) |
| S&P trend | up: +2.57% (2077) · down: +1.11% (535) |
| S&P volatility vs normal | quiet: +2.70% (943) · normal: +2.10% (1332) · stormy: +1.74% (337) |

### strategy_switch_v2 (small): PROPOSE
James 6 Dec: optimise the switcher. Same 24-strategy pool; changes, each for a stated reason: (1) confidence, a strategy is on in a market condition only if a cautious estimate (shrunk average minus one standard error) is positive, and trades are ranked by it; (2) optional stock-level condition (the stock's own volatility vs normal); (3) a strategy with a losing record on earlier years is off everywhere. Max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 491 / +1.03%, 2022: 437 / +0.23%, 2023: 416 / +3.91%, 2024: 547 / +3.58%, 2025: 583 / +2.48%
3-slot ~£1k account: +30.8%/yr, +0.52%/week, worst fall -67%, 234 trades taken.
Locked final year (2025-12-01 to 2026-12-04): 554 trades, +4.37% net/trade.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.82% (459) · normal: +2.73% (914) · hot: +1.18% (1036) |
| 20%+ movers (group heat) | cold: +1.50% (679) · normal: +3.24% (1136) · hot: +1.43% (659) |
| Movers following through | fading: +3.02% (1241) · running: +1.53% (1233) |
| VIX | <20: +3.02% (1565) · 20-30: +0.63% (795) · 30+: +3.59% (114) |
| S&P trend | up: +2.53% (2013) · down: +1.19% (461) |
| S&P volatility vs normal | quiet: +3.07% (915) · normal: +1.88% (1238) · stormy: +1.56% (321) |

### strategy_switch_v3 (small): FAIL
James 6 Dec: optimise the switcher, step 2. Reason: in v1/v2 low-return 20-40 day trades (insider and buyback longs) tie up slots that 5-10 day shorts would use better. v3 ranks and gates by expected net PER DAY HELD (shrunk band average / holding days must clear 0.1% or 0.2% a day), losing-record strategies off, max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 357 / +1.04%, 2022: 267 / +0.33%, 2023: 191 / +6.69%, 2024: 328 / +4.69%, 2025: 462 / +2.38%
3-slot ~£1k account: +52.1%/yr, +0.81%/week, worst fall -74%, 379 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.44% (301) · normal: +2.54% (478) · hot: +1.67% (763) |
| 20%+ movers (group heat) | cold: +2.73% (341) · normal: +3.33% (787) · hot: +1.72% (477) |
| Movers following through | fading: +3.11% (854) · running: +2.29% (751) |
| VIX | <20: +4.64% (878) · 20-30: -0.19% (624) · 30+: +4.07% (103) |
| S&P trend | up: +3.14% (1310) · down: +0.87% (295) |
| S&P volatility vs normal | quiet: +3.86% (586) · normal: +2.17% (773) · stormy: +1.76% (246) |

### earn_gapdown_rebound_long (main): FAIL
B039, SEC 8-Ks back to 2015: results filing (item 2.02) and the stock opens 5-10%+ below the prior close and closes down: buy the next open, hold 5-10 days. Reason: the news lab found $1bn+ stocks rebound after analyst cuts; earnings gap-downs are the same forced, crowded selling. Long-only.

By test year (trades, net/trade): 2021: 506 / -1.81%, 2022: 584 / +0.06%, 2023: 576 / -0.16%, 2024: 823 / -0.41%, 2025: 928 / -1.32%
3-slot ~£1k account: -19.5%/yr, -0.42%/week, worst fall -72%, 354 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.69% (249) · normal: -0.89% (1575) · hot: -0.43% (1540) |
| 20%+ movers (group heat) | cold: +1.29% (609) · normal: -0.58% (1786) · hot: -2.23% (1022) |
| Movers following through | fading: -1.24% (1795) · running: -0.19% (1622) |
| VIX | <20: -1.85% (2137) · 20-30: +1.01% (1116) · 30+: +1.78% (164) |
| S&P trend | up: -1.38% (2673) · down: +1.57% (744) |
| S&P volatility vs normal | quiet: -1.83% (1105) · normal: -0.43% (1814) · stormy: +0.54% (498) |

### earn_gapdown_rebound_long (small): FAIL
B039, SEC 8-Ks back to 2015: results filing (item 2.02) and the stock opens 5-10%+ below the prior close and closes down: buy the next open, hold 5-10 days. Reason: the news lab found $1bn+ stocks rebound after analyst cuts; earnings gap-downs are the same forced, crowded selling. Long-only.

By test year (trades, net/trade): 2021: 280 / -0.97%, 2022: 146 / -2.12%, 2023: 173 / -1.03%, 2024: 174 / -0.64%, 2025: 180 / -1.13%
3-slot ~£1k account: -20.0%/yr, -0.43%/week, worst fall -74%, 317 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.85% (78) · normal: -0.27% (353) · hot: -1.33% (490) |
| 20%+ movers (group heat) | cold: -0.73% (117) · normal: -0.57% (543) · hot: -2.32% (293) |
| Movers following through | fading: -0.87% (547) · running: -1.48% (406) |
| VIX | <20: -1.86% (603) · 20-30: -0.14% (309) · 30+: +2.24% (41) |
| S&P trend | up: -1.24% (779) · down: -0.63% (174) |
| S&P volatility vs normal | quiet: -1.40% (373) · normal: -1.24% (457) · stormy: +0.12% (123) |

### restatement_short (main): FAIL
B040, SEC 8-K item 4.02 (prior financials can't be relied on): short the next open, hold 10-20 days. Reason: restatements bring late filings, lawsuits and index or fund selling over the following weeks. Needs margin.

By test year (trades, net/trade): 2022: 9 / +12.41%, 2023: 9 / -3.32%, 2024: 10 / +0.53%, 2025: 2 / -14.01%
3-slot ~£1k account: +10.4%/yr, +0.19%/week, worst fall -9%, 28 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.99% (8*) · normal: +1.93% (17*) · hot: +19.64% (5*) |
| 20%+ movers (group heat) | cold: -2.63% (10*) · normal: +4.76% (16*) · hot: +2.30% (4*) |
| Movers following through | fading: +0.37% (17*) · running: +4.06% (13*) |
| VIX | <20: +0.41% (18*) · 20-30: -5.13% (8*) · 30+: +23.15% (4*) |
| S&P trend | up: +0.14% (21*) · down: +6.24% (9*) |
| S&P volatility vs normal | quiet: -5.01% (8*) · normal: -0.60% (17*) · stormy: +21.88% (5*) |

### restatement_short (small): FAIL
B040, SEC 8-K item 4.02 (prior financials can't be relied on): short the next open, hold 10-20 days. Reason: restatements bring late filings, lawsuits and index or fund selling over the following weeks. Needs margin.

By test year (trades, net/trade): 2022: 6 / -6.62%, 2023: 15 / +1.48%, 2024: 14 / -2.62%, 2025: 16 / -9.34%
3-slot ~£1k account: -16.5%/yr, -0.35%/week, worst fall -50%, 43 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.68% (14*) · normal: -3.33% (23*) · hot: -0.63% (12*) |
| 20%+ movers (group heat) | cold: -11.32% (13*) · normal: +1.05% (24*) · hot: -5.82% (14*) |
| Movers following through | fading: -3.77% (28*) · running: -4.25% (23*) |
| VIX | <20: -1.12% (30) · 20-30: -4.81% (18*) · 30+: -27.83% (3*) |
| S&P trend | up: -1.81% (42) · down: -14.16% (9*) |
| S&P volatility vs normal | quiet: -1.35% (24*) · normal: -1.78% (16*) · stormy: -12.98% (11*) |

### exec_exit_short (main): FAIL
B041, SEC 8-K item 5.02 filed on its own (no exhibits, so likely an unplanned officer exit) on a day the stock falls 3-5%+: short the next open, hold 5-10 days. Reason: abrupt CEO/CFO exits often come ahead of worse news. Needs margin.

By test year (trades, net/trade): 2021: 59 / -2.51%, 2022: 81 / +0.34%, 2023: 31 / -2.22%, 2024: 40 / -4.38%, 2025: 68 / -2.28%
3-slot ~£1k account: -24.1%/yr, -0.53%/week, worst fall -76%, 212 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.21% (40) · normal: -2.13% (164) · hot: -1.56% (66) |
| 20%+ movers (group heat) | cold: -4.28% (98) · normal: -0.56% (126) · hot: -0.54% (55) |
| Movers following through | fading: -3.15% (184) · running: +0.63% (95) |
| VIX | <20: -1.48% (107) · 20-30: -1.50% (107) · 30+: -3.09% (65) |
| S&P trend | up: -2.08% (171) · down: -1.52% (108) |
| S&P volatility vs normal | quiet: -1.00% (73) · normal: -1.95% (127) · stormy: -2.51% (79) |

### exec_exit_short (small): FAIL
B041, SEC 8-K item 5.02 filed on its own (no exhibits, so likely an unplanned officer exit) on a day the stock falls 3-5%+: short the next open, hold 5-10 days. Reason: abrupt CEO/CFO exits often come ahead of worse news. Needs margin.

By test year (trades, net/trade): 2021: 42 / -1.80%, 2022: 52 / -3.23%, 2023: 26 / +0.54%, 2024: 36 / -1.59%, 2025: 31 / +0.51%
3-slot ~£1k account: -18.8%/yr, -0.40%/week, worst fall -69%, 174 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.13% (39) · normal: -1.88% (102) · hot: -0.37% (34) |
| 20%+ movers (group heat) | cold: -2.00% (65) · normal: -0.10% (81) · hot: -3.24% (41) |
| Movers following through | fading: -0.57% (104) · running: -2.54% (83) |
| VIX | <20: -0.97% (90) · 20-30: -1.61% (72) · 30+: -2.71% (25*) |
| S&P trend | up: -0.92% (135) · down: -2.81% (52) |
| S&P volatility vs normal | quiet: -1.19% (52) · normal: -1.71% (98) · stormy: -1.11% (37) |

### strategy_switch_v4 (small): FAIL
James 6 Dec: optimise the switcher, step 3: make it adapt in real time. Stated before the run, each for a reason: (1) the switch table is rebuilt every MONTH from trades that had already closed (v1 rebuilt it once a year, and its 30-day gap let a few 40-60 day trades count before they had finished); this is how the live table is built each round; (2) strategy momentum, from the research on factor momentum (recent winners among strategies keep winning): a strategy whose trades closed in the last 12 months lost money on average is off, or not (grid); (3) a strategy needs 10 earlier trades in a market condition to be on there, or not (grid); (4) a stock already held is not entered again, long or short, until it has closed (fixes v1 holding SA long and short at once). Max 3 trades a day. One idea; shorts need margin.

By test year (trades, net/trade): 2021: 535 / +1.08%, 2022: 481 / +0.97%, 2023: 341 / +2.64%, 2024: 527 / +3.07%, 2025: 526 / +2.30%
3-slot ~£1k account: +33.0%/yr, +0.55%/week, worst fall -66%, 270 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.60% (462) · normal: +2.05% (854) · hot: +1.12% (1036) |
| 20%+ movers (group heat) | cold: +1.16% (642) · normal: +2.92% (1158) · hot: +1.07% (610) |
| Movers following through | fading: +2.48% (1267) · running: +1.44% (1143) |
| VIX | <20: +2.39% (1425) · 20-30: +0.72% (844) · 30+: +5.42% (141) |
| S&P trend | up: +2.09% (1908) · down: +1.57% (502) |
| S&P volatility vs normal | quiet: +2.11% (832) · normal: +1.85% (1247) · stormy: +2.14% (331) |

### crash_odds_short_v2 (main): FAIL
Movers lab audit 'version 2', pre-stated as one trial: top crash-odds in-play name ($5+, $3m+/day) if odds >= 3%, skip days to cover > 5, no entry before a market holiday, 100% catastrophe stop with gap fills, cover at day 5; per-stock estimated borrow. Odds-scaled sizing reported separately. Needs a margin account.

By test year (trades, net/trade): 2021: 91 / +3.58%, 2022: 60 / +5.15%, 2023: 32 / +7.19%, 2024: 45 / +3.54%, 2025: 75 / +9.60%
3-slot ~£1k account: +131.4%/yr, +1.63%/week, worst fall -55%, 281 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.43% (73) · normal: +4.54% (110) · hot: +7.07% (120) |
| 20%+ movers (group heat) | cold: +6.06% (68) · normal: +3.06% (153) · hot: +10.55% (82) |
| Movers following through | fading: +5.34% (174) · running: +6.31% (129) |
| VIX | <20: +5.40% (176) · 20-30: +4.34% (110) · 30+: +18.61% (17*) |
| S&P trend | up: +5.55% (246) · down: +6.67% (57) |
| S&P volatility vs normal | quiet: +8.19% (112) · normal: +3.53% (146) · stormy: +6.93% (45) |
