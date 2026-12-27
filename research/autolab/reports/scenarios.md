# What works when: every tested idea by scenario

Net per trade (out-of-sample 2021-Nov 2025, after costs) split by scenario bands that were fixed in advance (see scenarios.py). Reporting only: a band that looks good here is a lead, not a rule. A rule that says "only trade when X" has to be stated first and pass the gates as its own idea. * = under 30 trades, too thin to read.

**Scenario now** (as of 2026-12-24): VIX <20 (14.82), S&P trend up, S&P volatility normal, 20%+ movers cold (0.8/day).

## Ideas that cleared +0.5%/trade in every one of today's market bands (100+ trades each)

- smallcap_fade_short_book (small, PROPOSE): vix <20 +6.22% (371), spy_trend up +6.00% (444), spy_vol normal +6.55% (264), movers cold +6.21% (106)
- washout_leaders_bull_long (main, FAIL): vix <20 +10.10% (189), spy_trend up +8.15% (289), spy_vol normal +7.09% (139), movers cold +4.96% (150)
- washout_leaders_bull_long (small, FAIL): vix <20 +6.20% (202), spy_trend up +5.06% (302), spy_vol normal +6.49% (152), movers cold +3.26% (150)
- crash_odds_short_v2 (small, FAIL): vix <20 +2.79% (278), spy_trend up +4.02% (362), spy_vol normal +3.68% (225), movers cold +2.76% (118)
- rare_events_long_book (main, FAIL): vix <20 +4.61% (676), spy_trend up +4.58% (985), spy_vol normal +4.85% (597), movers cold +2.51% (375)
- rare_events_long_book (small, FAIL): vix <20 +4.61% (676), spy_trend up +4.58% (985), spy_vol normal +4.85% (597), movers cold +2.51% (375)
- strategy_switch_v3 (main, FAIL): vix <20 +4.64% (878), spy_trend up +3.14% (1310), spy_vol normal +2.17% (773), movers cold +2.73% (341)
- strategy_switch_v3 (small, FAIL): vix <20 +4.64% (878), spy_trend up +3.14% (1310), spy_vol normal +2.17% (773), movers cold +2.73% (341)
- strategy_switch_v7 (main, PROPOSE): vix <20 +3.13% (1292), spy_trend up +2.79% (1753), spy_vol normal +2.37% (1144), movers cold +2.10% (636)
- strategy_switch_v11 (main, FAIL): vix <20 +2.95% (1437), spy_trend up +2.48% (1859), spy_vol normal +2.32% (1202), movers cold +1.90% (591)
- crash_odds_short (small, FAIL): vix <20 +7.82% (235), spy_trend up +6.00% (318), spy_vol normal +1.71% (235), movers cold +2.94% (119)
- strategy_switch_v12 (main, PROPOSE): vix <20 +3.17% (1674), spy_trend up +2.80% (2188), spy_vol normal +2.48% (1401), movers cold +1.67% (821)
- strategy_switch_v5 (main, PROPOSE): vix <20 +2.91% (1589), spy_trend up +2.51% (2077), spy_vol normal +2.28% (1332), movers cold +1.64% (772)
- lottery_short (small, FAIL): vix <20 +2.83% (394), spy_trend up +3.56% (544), spy_vol normal +1.51% (448), movers cold +1.75% (300)
- strategy_switch_v2 (main, PROPOSE): vix <20 +3.02% (1565), spy_trend up +2.53% (2013), spy_vol normal +1.88% (1238), movers cold +1.50% (679)
- strategy_switch_v2 (small, PROPOSE): vix <20 +3.02% (1565), spy_trend up +2.53% (2013), spy_vol normal +1.88% (1238), movers cold +1.50% (679)
- asset_growth_long (main, FAIL): vix <20 +1.49% (653), spy_trend up +2.14% (835), spy_vol normal +1.74% (510), movers cold +5.45% (112)
- strategy_switch_v11 (small, FAIL): vix <20 +2.96% (1466), spy_trend up +2.31% (1887), spy_vol normal +2.12% (1224), movers cold +1.44% (603)
- earnings_acceleration_long (main, FAIL): vix <20 +1.37% (1710), spy_trend up +1.69% (2131), spy_vol normal +2.23% (1318), movers cold +2.35% (122)
- strategy_switch_book (main, PROPOSE): vix <20 +2.96% (1589), spy_trend up +2.57% (2077), spy_vol normal +2.10% (1332), movers cold +1.37% (772)
- strategy_switch_book (small, PROPOSE): vix <20 +2.96% (1589), spy_trend up +2.57% (2077), spy_vol normal +2.10% (1332), movers cold +1.37% (772)
- margin_expansion_long (main, FAIL): vix <20 +1.34% (577), spy_trend up +1.39% (746), spy_vol normal +1.57% (449), movers cold +3.91% (123)
- strategy_switch_v6 (main, FAIL): vix <20 +2.85% (1486), spy_trend up +2.52% (1906), spy_vol normal +2.03% (1261), movers cold +1.31% (756)
- strategy_switch_v13 (main, PROPOSE): vix <20 +3.28% (1612), spy_trend up +2.72% (2106), spy_vol normal +2.43% (1352), movers cold +1.25% (784)
- strategy_switch_v13 (small, PROPOSE): vix <20 +3.28% (1612), spy_trend up +2.72% (2106), spy_vol normal +2.43% (1352), movers cold +1.25% (784)
- strategy_switch_v12 (small, FAIL): vix <20 +2.83% (1671), spy_trend up +2.50% (2181), spy_vol normal +2.26% (1399), movers cold +1.25% (816)
- strategy_switch_v4 (main, FAIL): vix <20 +2.16% (1535), spy_trend up +1.92% (2117), spy_vol normal +1.65% (1322), movers cold +1.23% (656)
- peer_surprise_long (main, FAIL): vix <20 +1.23% (1755), spy_trend up +1.34% (2111), spy_vol normal +2.09% (1306), movers cold +4.16% (160)
- strategy_switch_v10 (main, FAIL): vix <20 +2.80% (1552), spy_trend up +2.50% (2027), spy_vol normal +2.27% (1307), movers cold +1.20% (759)
- strategy_switch_v4 (small, FAIL): vix <20 +2.39% (1425), spy_trend up +2.09% (1908), spy_vol normal +1.85% (1247), movers cold +1.16% (642)
- accruals_long (main, FAIL): vix <20 +1.15% (709), spy_trend up +2.18% (950), spy_vol normal +1.92% (621), movers cold +7.09% (133)
- revenue_surprise_long (main, FAIL): vix <20 +1.11% (1885), spy_trend up +1.90% (2267), spy_vol normal +3.04% (1471), movers cold +3.13% (156)
- fundamental_long_book (main, FAIL): vix <20 +1.11% (2365), spy_trend up +2.38% (3020), spy_vol normal +2.34% (1875), movers cold +6.33% (429)
- smooth_momentum_long (small, FAIL): vix <20 +1.33% (386), spy_trend up +1.94% (531), spy_vol normal +1.06% (352), movers cold +4.06% (180)
- accounts_event_long_book (main, FAIL): vix <20 +2.13% (2283), spy_trend up +2.60% (2774), spy_vol normal +3.54% (1737), movers cold +1.03% (179)
- shareholder_yield_long (main, FAIL): vix <20 +0.97% (609), spy_trend up +2.31% (800), spy_vol normal +1.35% (478), movers cold +1.23% (107)
- dividend_raise_long (main, FAIL): vix <20 +1.71% (754), spy_trend up +1.90% (1020), spy_vol normal +0.92% (615), movers cold +1.86% (152)
- earnings_yield_long (main, FAIL): vix <20 +1.52% (608), spy_trend up +2.32% (811), spy_vol normal +1.45% (485), movers cold +0.86% (136)
- strategy_switch_v9 (main, FAIL): vix <20 +2.29% (1589), spy_trend up +1.81% (2077), spy_vol normal +1.71% (1332), movers cold +0.85% (772)
- insider_buyback_book_long (main, FAIL): vix <20 +0.93% (1916), spy_trend up +1.00% (2430), spy_vol normal +0.81% (1635), movers cold +1.68% (776)
- insider_buyback_book_long (small, FAIL): vix <20 +0.93% (1916), spy_trend up +1.00% (2430), spy_vol normal +0.81% (1635), movers cold +1.68% (776)
- tax_momentum_long (main, FAIL): vix <20 +2.37% (1162), spy_trend up +2.59% (1368), spy_vol normal +3.50% (913), movers cold +0.81% (106)
- low_vol_long (main, FAIL): vix <20 +0.77% (945), spy_trend up +1.16% (1171), spy_vol normal +1.05% (748), movers cold +2.06% (507)
- strategy_switch_v14 (main, FAIL): vix <20 +1.70% (1583), spy_trend up +1.46% (2071), spy_vol normal +1.38% (1329), movers cold +0.72% (765)
- newsy_month_industry_long (main, FAIL): vix <20 +0.66% (891), spy_trend up +1.34% (1104), spy_vol normal +2.56% (569), movers cold +2.83% (128)
- debt_paydown_long (main, FAIL): vix <20 +0.90% (626), spy_trend up +1.37% (810), spy_vol normal +0.65% (480), movers cold +2.90% (121)
- strategy_switch_v8 (main, FAIL): vix <20 +2.30% (1589), spy_trend up +2.03% (2077), spy_vol normal +1.55% (1332), movers cold +0.64% (772)
- strategy_switch_v14 (small, FAIL): vix <20 +1.72% (1583), spy_trend up +1.48% (2069), spy_vol normal +1.51% (1328), movers cold +0.55% (765)

### foreign_ipo_short (small): FAIL, +21.81% over 19 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +59.88% (3*) · normal: +1.64% (7*) · hot: +24.82% (9*) |
| Movers following through | fading: +16.54% (13*) · running: +33.25% (6*) |
| VIX | <20: +20.30% (13*) · 20-30: +39.23% (5*) · 30+: -45.52% (1*) |
| S&P trend | up: +20.59% (15*) · down: +26.42% (4*) |
| S&P volatility vs normal | quiet: +17.57% (6*) · normal: +26.19% (11*) · stormy: +10.51% (2*) |

### restructure_turnaround_long (small): FAIL, +13.49% over 28 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +17.07% (7*) · normal: +10.40% (14*) · hot: +16.10% (7*) |
| 20%+ movers (group heat) | cold: +23.27% (3*) · normal: +4.96% (19*) · hot: +35.62% (6*) |
| Movers following through | fading: +18.23% (17*) · running: +6.17% (11*) |
| VIX | <20: +11.26% (17*) · 20-30: +16.94% (11*) · 30+: n/a (0) |
| S&P trend | up: +17.76% (24*) · down: -12.11% (4*) |
| S&P volatility vs normal | quiet: +6.35% (7*) · normal: +20.47% (17*) · stormy: -3.68% (4*) |

### washout_leaders_long (small): FAIL, +12.47% over 366 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.08% (115) · normal: +18.25% (203) · hot: +0.96% (48) |
| 20%+ movers (group heat) | cold: +26.50% (191) · normal: -1.82% (123) · hot: -5.25% (52) |
| Movers following through | fading: +48.35% (91) · running: +0.60% (275) |
| VIX | <20: +7.12% (85) · 20-30: +15.09% (256) · 30+: +3.82% (25*) |
| S&P trend | up: +11.48% (155) · down: +13.20% (211) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +3.71% (160) · stormy: +19.28% (206) |

### registration_spike_short (main): FAIL, +10.31% over 110 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +11.72% (20*) · normal: +6.70% (36) · hot: +8.20% (44) |
| 20%+ movers (group heat) | cold: +8.94% (12*) · normal: +12.68% (40) · hot: +8.97% (58) |
| Movers following through | fading: +12.95% (46) · running: +8.42% (64) |
| VIX | <20: +14.17% (70) · 20-30: -0.76% (36) · 30+: +42.51% (4*) |
| S&P trend | up: +9.42% (104) · down: +25.74% (6*) |
| S&P volatility vs normal | quiet: +9.38% (66) · normal: +6.12% (38) · stormy: +47.15% (6*) |

### crash_odds_more_short (main): FAIL, +9.73% over 212 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +9.50% (45) · normal: +6.67% (62) · hot: +11.65% (105) |
| 20%+ movers (group heat) | cold: +7.86% (44) · normal: +10.28% (110) · hot: +10.12% (58) |
| Movers following through | fading: +8.06% (122) · running: +12.00% (90) |
| VIX | <20: +11.36% (118) · 20-30: +5.90% (80) · 30+: +17.99% (14*) |
| S&P trend | up: +9.44% (169) · down: +10.90% (43) |
| S&P volatility vs normal | quiet: +10.82% (77) · normal: +8.66% (102) · stormy: +10.52% (33) |

### issuer_tender_long (small): FAIL, +9.70% over 31 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.97% (7*) · normal: +14.54% (14*) · hot: +4.83% (10*) |
| 20%+ movers (group heat) | cold: +11.72% (17*) · normal: +9.05% (7*) · hot: +5.44% (7*) |
| Movers following through | fading: +12.95% (18*) · running: +5.20% (13*) |
| VIX | <20: +14.11% (19*) · 20-30: +2.72% (12*) · 30+: n/a (0) |
| S&P trend | up: +13.20% (19*) · down: +4.15% (12*) |
| S&P volatility vs normal | quiet: +16.79% (8*) · normal: +4.42% (15*) · stormy: +12.51% (8*) |

### new_boss_turnaround_long (main): FAIL, +8.82% over 60 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +16.11% (6*) · normal: +4.96% (29*) · hot: +12.74% (23*) |
| 20%+ movers (group heat) | cold: +10.05% (21*) · normal: +10.42% (31) · hot: -0.61% (8*) |
| Movers following through | fading: +14.14% (29*) · running: +3.84% (31) |
| VIX | <20: +5.61% (22*) · 20-30: +10.78% (27*) · 30+: +10.45% (11*) |
| S&P trend | up: +5.02% (35) · down: +14.14% (25*) |
| S&P volatility vs normal | quiet: +20.48% (11*) · normal: +13.35% (23*) · stormy: -0.11% (26*) |

### crash_odds_more_short (small): FAIL, +8.60% over 212 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.53% (45) · normal: +5.46% (62) · hot: +10.48% (105) |
| 20%+ movers (group heat) | cold: +6.73% (44) · normal: +9.16% (110) · hot: +8.96% (58) |
| Movers following through | fading: +6.93% (122) · running: +10.86% (90) |
| VIX | <20: +10.27% (118) · 20-30: +4.71% (80) · 30+: +16.72% (14*) |
| S&P trend | up: +8.33% (169) · down: +9.65% (43) |
| S&P volatility vs normal | quiet: +9.83% (77) · normal: +7.42% (102) · stormy: +9.36% (33) |

### crash_odds_short (main): FAIL, +8.35% over 219 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.88% (46) · normal: +5.25% (65) · hot: +9.98% (108) |
| 20%+ movers (group heat) | cold: +8.29% (44) · normal: +8.83% (112) · hot: +7.52% (63) |
| Movers following through | fading: +7.99% (125) · running: +8.82% (94) |
| VIX | <20: +10.53% (124) · 20-30: +3.13% (81) · 30+: +19.16% (14*) |
| S&P trend | up: +7.72% (176) · down: +10.90% (43) |
| S&P volatility vs normal | quiet: +8.88% (82) · normal: +7.62% (104) · stormy: +9.31% (33) |

### reverse_split_short (small): FAIL, +8.31% over 140 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.24% (38) · normal: +9.97% (64) · hot: +11.58% (38) |
| 20%+ movers (group heat) | cold: +6.35% (28*) · normal: +7.97% (75) · hot: +10.47% (37) |
| Movers following through | fading: +8.84% (77) · running: +7.65% (63) |
| VIX | <20: +8.60% (103) · 20-30: +6.14% (29*) · 30+: +12.41% (8*) |
| S&P trend | up: +8.16% (121) · down: +9.27% (19*) |
| S&P volatility vs normal | quiet: +8.32% (60) · normal: +9.96% (67) · stormy: -0.27% (13*) |

### washout_leaders_bull_long (main): FAIL, +8.15% over 289 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.02% (83) · normal: +7.03% (174) · hot: +17.16% (32) |
| 20%+ movers (group heat) | cold: +4.96% (150) · normal: +11.11% (89) · hot: +12.42% (50) |
| Movers following through | fading: +9.20% (100) · running: +7.58% (189) |
| VIX | <20: +10.10% (189) · 20-30: +4.45% (100) · 30+: n/a (0) |
| S&P trend | up: +8.15% (289) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +7.09% (139) · stormy: +9.12% (150) |

### crash_odds_capped_short (main): FAIL, +6.40% over 166 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.14% (31) · normal: +5.69% (52) · hot: +6.94% (83) |
| 20%+ movers (group heat) | cold: -3.55% (32) · normal: +8.45% (87) · hot: +9.38% (47) |
| Movers following through | fading: +3.95% (94) · running: +9.61% (72) |
| VIX | <20: +8.86% (90) · 20-30: +2.14% (65) · 30+: +11.42% (11*) |
| S&P trend | up: +6.48% (133) · down: +6.09% (33) |
| S&P volatility vs normal | quiet: +8.50% (58) · normal: +5.22% (84) · stormy: +5.46% (24*) |

### cash_rich_low_long (main): FAIL, +6.34% over 70 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.11% (12*) · normal: +5.57% (43) · hot: +7.95% (15*) |
| 20%+ movers (group heat) | cold: +15.98% (25*) · normal: +2.63% (33) · hot: -3.52% (12*) |
| Movers following through | fading: +5.16% (47) · running: +8.75% (23*) |
| VIX | <20: +1.08% (26*) · 20-30: +2.63% (27*) · 30+: +20.28% (17*) |
| S&P trend | up: +2.76% (40) · down: +11.12% (30) |
| S&P volatility vs normal | quiet: +2.73% (11*) · normal: +2.74% (38) · stormy: +14.74% (21*) |

### reverse_split_short (main): FAIL, +5.98% over 11 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -9.10% (3*) · normal: +4.76% (6*) · hot: +32.25% (2*) |
| 20%+ movers (group heat) | cold: +56.13% (1*) · normal: -9.64% (6*) · hot: +16.87% (4*) |
| Movers following through | fading: +3.67% (5*) · running: +7.90% (6*) |
| VIX | <20: +2.19% (9*) · 20-30: -10.09% (1*) · 30+: +56.13% (1*) |
| S&P trend | up: +2.19% (9*) · down: +23.02% (2*) |
| S&P volatility vs normal | quiet: -3.50% (5*) · normal: +9.30% (4*) · stormy: +23.02% (2*) |

### smallcap_fade_short_book (small): PROPOSE, +5.96% over 535 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.21% (129) · normal: +8.60% (154) · hot: +5.81% (232) |
| 20%+ movers (group heat) | cold: +6.21% (106) · normal: +5.15% (264) · hot: +7.08% (165) |
| Movers following through | fading: +6.00% (286) · running: +5.90% (249) |
| VIX | <20: +6.22% (371) · 20-30: +4.76% (142) · 30+: +9.16% (22*) |
| S&P trend | up: +6.00% (444) · down: +5.73% (91) |
| S&P volatility vs normal | quiet: +6.76% (217) · normal: +6.55% (264) · stormy: -0.19% (54) |

### ext_volume_gap_fade_short (small): FAIL, +5.84% over 246 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.19% (104) · normal: +4.50% (86) · hot: +15.59% (36) |
| 20%+ movers (group heat) | cold: +4.53% (47) · normal: +5.66% (119) · hot: +6.86% (80) |
| Movers following through | fading: +5.68% (134) · running: +6.02% (112) |
| VIX | <20: +5.49% (164) · 20-30: +6.91% (75) · 30+: +2.42% (7*) |
| S&P trend | up: +5.92% (226) · down: +4.93% (20*) |
| S&P volatility vs normal | quiet: +7.03% (133) · normal: +4.78% (99) · stormy: +1.90% (14*) |

### crash_odds_short_v2 (main): FAIL, +5.76% over 303 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.43% (73) · normal: +4.54% (110) · hot: +7.07% (120) |
| 20%+ movers (group heat) | cold: +6.06% (68) · normal: +3.06% (153) · hot: +10.55% (82) |
| Movers following through | fading: +5.34% (174) · running: +6.31% (129) |
| VIX | <20: +5.40% (176) · 20-30: +4.34% (110) · 30+: +18.61% (17*) |
| S&P trend | up: +5.55% (246) · down: +6.67% (57) |
| S&P volatility vs normal | quiet: +8.19% (112) · normal: +3.53% (146) · stormy: +6.93% (45) |

### cash_rich_low_long (small): FAIL, +5.08% over 82 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.05% (25*) · normal: +6.46% (40) · hot: +4.80% (17*) |
| 20%+ movers (group heat) | cold: +11.83% (18*) · normal: +2.84% (49) · hot: +4.27% (15*) |
| Movers following through | fading: +4.21% (54) · running: +6.74% (28*) |
| VIX | <20: +2.50% (33) · 20-30: +4.74% (23*) · 30+: +8.64% (26*) |
| S&P trend | up: +1.28% (41) · down: +8.87% (41) |
| S&P volatility vs normal | quiet: -4.18% (21*) · normal: +4.93% (37) · stormy: +13.41% (24*) |

### washout_leaders_bull_long (small): FAIL, +5.06% over 302 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.99% (116) · normal: +4.11% (156) · hot: +2.49% (30) |
| 20%+ movers (group heat) | cold: +3.26% (150) · normal: +6.63% (102) · hot: +7.24% (50) |
| Movers following through | fading: +5.75% (100) · running: +4.71% (202) |
| VIX | <20: +6.20% (202) · 20-30: +2.76% (100) · 30+: n/a (0) |
| S&P trend | up: +5.06% (302) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +6.49% (152) · stormy: +3.61% (150) |

### crash_odds_capped_short (small): FAIL, +5.03% over 166 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.89% (31) · normal: +4.31% (52) · hot: +5.54% (83) |
| 20%+ movers (group heat) | cold: -4.98% (32) · normal: +7.09% (87) · hot: +8.03% (47) |
| Movers following through | fading: +2.58% (94) · running: +8.23% (72) |
| VIX | <20: +7.51% (90) · 20-30: +0.76% (65) · 30+: +9.92% (11*) |
| S&P trend | up: +5.15% (133) · down: +4.55% (33) |
| S&P volatility vs normal | quiet: +7.26% (58) · normal: +3.80% (84) · stormy: +3.95% (24*) |

### earn_gapup_from_low_long (small): FAIL, +4.78% over 222 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: +7.06% (54) · hot: +4.05% (168) |
| 20%+ movers (group heat) | cold: +6.97% (30) · normal: +0.77% (103) · hot: +8.69% (89) |
| Movers following through | fading: +6.11% (101) · running: +3.67% (121) |
| VIX | <20: +3.07% (123) · 20-30: +7.57% (82) · 30+: +3.68% (17*) |
| S&P trend | up: +3.32% (145) · down: +7.53% (77) |
| S&P volatility vs normal | quiet: +14.69% (42) · normal: +2.80% (134) · stormy: +1.49% (46) |

### gap_hold_follow_long (main): FAIL, +4.68% over 93 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +48.23% (2*) · normal: +16.92% (5*) · hot: +3.11% (85) |
| 20%+ movers (group heat) | cold: +1.42% (7*) · normal: +2.95% (33) · hot: +6.18% (53) |
| Movers following through | fading: n/a (0) · running: +4.68% (93) |
| VIX | <20: +5.69% (45) · 20-30: +4.79% (43) · 30+: -5.42% (5*) |
| S&P trend | up: +6.51% (59) · down: +1.49% (34) |
| S&P volatility vs normal | quiet: +5.41% (27*) · normal: +6.92% (42) · stormy: -0.08% (24*) |

### resale_effective_short (main): FAIL, +4.60% over 113 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.75% (37) · normal: -0.09% (56) · hot: +17.46% (20*) |
| 20%+ movers (group heat) | cold: +3.98% (23*) · normal: +6.55% (55) · hot: +1.94% (35) |
| Movers following through | fading: +5.02% (52) · running: +4.24% (61) |
| VIX | <20: +3.21% (63) · 20-30: +6.95% (44) · 30+: +1.98% (6*) |
| S&P trend | up: +4.70% (102) · down: +3.70% (11*) |
| S&P volatility vs normal | quiet: +5.39% (60) · normal: +1.66% (45) · stormy: +15.19% (8*) |

### first_profit_long (small): FAIL, +4.39% over 277 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.69% (82) · normal: +5.73% (133) · hot: +6.84% (53) |
| 20%+ movers (group heat) | cold: +0.89% (7*) · normal: +0.80% (95) · hot: +6.49% (175) |
| Movers following through | fading: +3.21% (159) · running: +5.99% (118) |
| VIX | <20: +1.38% (179) · 20-30: +11.62% (86) · 30+: -2.39% (12*) |
| S&P trend | up: +2.23% (216) · down: +12.07% (61) |
| S&P volatility vs normal | quiet: -4.31% (117) · normal: +9.61% (123) · stormy: +14.58% (37) |

### restructure_turnaround_long (main): FAIL, +4.36% over 47 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +9.32% (12*) · normal: +3.12% (21*) · hot: +1.95% (14*) |
| 20%+ movers (group heat) | cold: -3.32% (13*) · normal: +8.37% (21*) · hot: +5.55% (13*) |
| Movers following through | fading: +0.39% (29*) · running: +10.74% (18*) |
| VIX | <20: -0.19% (34) · 20-30: +15.65% (12*) · 30+: +23.46% (1*) |
| S&P trend | up: +1.21% (41) · down: +25.86% (6*) |
| S&P volatility vs normal | quiet: -2.49% (14*) · normal: +6.48% (27*) · stormy: +10.78% (6*) |

### lev_etf_trend_dip_long (main): FAIL, +4.30% over 102 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.02% (27*) · normal: +2.93% (66) · hot: +6.21% (9*) |
| 20%+ movers (group heat) | cold: +3.14% (33) · normal: +3.10% (52) · hot: +10.23% (17*) |
| Movers following through | fading: +5.55% (78) · running: +0.26% (24*) |
| VIX | <20: +1.33% (49) · 20-30: +6.30% (43) · 30+: +10.29% (10*) |
| S&P trend | up: +4.28% (101) · down: +6.66% (1*) |
| S&P volatility vs normal | quiet: +7.23% (28*) · normal: +2.19% (64) · stormy: +9.64% (10*) |

### fee_collapse_long (small): FAIL, +4.29% over 23 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.92% (14*) · normal: +0.12% (6*) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +1.95% (1*) · normal: +7.25% (14*) · hot: -0.60% (8*) |
| Movers following through | fading: +9.96% (10*) · running: -0.08% (13*) |
| VIX | <20: +7.60% (17*) · 20-30: -6.51% (5*) · 30+: +1.95% (1*) |
| S&P trend | up: +9.90% (16*) · down: -8.53% (7*) |
| S&P volatility vs normal | quiet: +10.25% (6*) · normal: +9.68% (10*) · stormy: -8.53% (7*) |

### asset_growth_long (small): FAIL, +4.25% over 804 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.50% (386) · normal: +10.14% (321) · hot: -4.25% (76) |
| 20%+ movers (group heat) | cold: -8.04% (91) · normal: +8.35% (493) · hot: +0.17% (220) |
| Movers following through | fading: +5.71% (512) · running: +1.70% (292) |
| VIX | <20: -1.70% (455) · 20-30: +16.34% (259) · 30+: -0.43% (90) |
| S&P trend | up: -0.01% (621) · down: +18.73% (183) |
| S&P volatility vs normal | quiet: +3.40% (268) · normal: -1.58% (414) · stormy: +25.92% (122) |

### net_net_long (main): FAIL, +4.24% over 127 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.75% (55) · normal: +8.40% (61) · hot: -7.13% (9*) |
| 20%+ movers (group heat) | cold: +2.40% (14*) · normal: +1.66% (86) · hot: +13.42% (27*) |
| Movers following through | fading: +5.76% (73) · running: +2.18% (54) |
| VIX | <20: +2.40% (75) · 20-30: +7.75% (46) · 30+: +0.35% (6*) |
| S&P trend | up: +6.11% (95) · down: -1.30% (32) |
| S&P volatility vs normal | quiet: +3.79% (35) · normal: +6.16% (69) · stormy: -0.83% (23*) |

### squeeze_short_live_rule (small): FAIL, +4.22% over 182 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.58% (2*) · normal: +32.25% (5*) · hot: +0.65% (156) |
| 20%+ movers (group heat) | cold: +2.59% (42) · normal: +6.51% (86) · hot: +1.82% (54) |
| Movers following through | fading: +2.01% (87) · running: +6.24% (95) |
| VIX | <20: +6.20% (129) · 20-30: +0.64% (48) · 30+: -12.54% (5*) |
| S&P trend | up: +4.13% (165) · down: +5.08% (17*) |
| S&P volatility vs normal | quiet: +3.17% (83) · normal: +4.92% (82) · stormy: +5.95% (17*) |

### crash_odds_realfee_cap_short (main): FAIL, +4.16% over 285 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.71% (62) · normal: +5.71% (97) · hot: +2.69% (126) |
| 20%+ movers (group heat) | cold: -0.88% (62) · normal: +4.66% (142) · hot: +7.13% (81) |
| Movers following through | fading: +2.88% (152) · running: +5.62% (133) |
| VIX | <20: +4.35% (169) · 20-30: +2.52% (100) · 30+: +12.37% (16*) |
| S&P trend | up: +4.01% (230) · down: +4.78% (55) |
| S&P volatility vs normal | quiet: +4.51% (95) · normal: +2.95% (149) · stormy: +7.70% (41) |

### deadcat_short (small): FAIL, +4.13% over 199 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.78% (3*) · normal: +16.28% (22*) · hot: +1.81% (166) |
| 20%+ movers (group heat) | cold: +5.82% (40) · normal: +3.24% (93) · hot: +4.37% (66) |
| Movers following through | fading: +3.51% (103) · running: +4.80% (96) |
| VIX | <20: +4.39% (131) · 20-30: +3.08% (58) · 30+: +6.79% (10*) |
| S&P trend | up: +3.91% (147) · down: +4.74% (52) |
| S&P volatility vs normal | quiet: +3.33% (56) · normal: +5.79% (114) · stormy: -0.82% (29*) |

### rare_events_long_book (small): FAIL, +4.01% over 1161 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.21% (324) · normal: +2.19% (556) · hot: +6.55% (271) |
| 20%+ movers (group heat) | cold: +2.51% (375) · normal: +4.05% (515) · hot: +6.00% (271) |
| Movers following through | fading: +5.08% (587) · running: +2.91% (574) |
| VIX | <20: +4.61% (676) · 20-30: +2.70% (414) · 30+: +5.96% (71) |
| S&P trend | up: +4.58% (985) · down: +0.84% (176) |
| S&P volatility vs normal | quiet: +2.39% (238) · normal: +4.85% (597) · stormy: +3.65% (326) |

### rare_events_long_book (main): FAIL, +4.01% over 1161 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.21% (324) · normal: +2.19% (556) · hot: +6.55% (271) |
| 20%+ movers (group heat) | cold: +2.51% (375) · normal: +4.05% (515) · hot: +6.00% (271) |
| Movers following through | fading: +5.08% (587) · running: +2.91% (574) |
| VIX | <20: +4.61% (676) · 20-30: +2.70% (414) · 30+: +5.96% (71) |
| S&P trend | up: +4.58% (985) · down: +0.84% (176) |
| S&P volatility vs normal | quiet: +2.39% (238) · normal: +4.85% (597) · stormy: +3.65% (326) |

### crash_odds_short (small): FAIL, +3.91% over 437 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.25% (85) · normal: +4.69% (129) · hot: +2.18% (223) |
| 20%+ movers (group heat) | cold: +2.94% (119) · normal: +5.56% (216) · hot: +1.54% (102) |
| Movers following through | fading: +1.94% (236) · running: +6.21% (201) |
| VIX | <20: +7.82% (235) · 20-30: -0.74% (172) · 30+: -0.12% (30) |
| S&P trend | up: +6.00% (318) · down: -1.68% (119) |
| S&P volatility vs normal | quiet: +9.04% (138) · normal: +1.71% (235) · stormy: +0.91% (64) |

### revenue_inflection_long (main): FAIL, +3.72% over 650 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.04% (205) · normal: +5.10% (340) · hot: +2.52% (105) |
| 20%+ movers (group heat) | cold: +5.97% (23*) · normal: +3.91% (305) · hot: +3.38% (322) |
| Movers following through | fading: +3.35% (385) · running: +4.26% (265) |
| VIX | <20: +1.71% (455) · 20-30: +8.24% (167) · 30+: +9.37% (28*) |
| S&P trend | up: +3.13% (568) · down: +7.77% (82) |
| S&P volatility vs normal | quiet: +1.51% (267) · normal: +4.54% (302) · stormy: +7.96% (81) |

### industry_momentum_long (main): FAIL, +3.53% over 1204 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.87% (519) · normal: +4.69% (620) · hot: +5.80% (65) |
| 20%+ movers (group heat) | cold: +8.35% (173) · normal: +3.21% (717) · hot: +1.62% (314) |
| Movers following through | fading: +4.77% (672) · running: +1.97% (532) |
| VIX | <20: +0.39% (753) · 20-30: +10.16% (367) · 30+: +2.82% (84) |
| S&P trend | up: +3.18% (1004) · down: +5.32% (200) |
| S&P volatility vs normal | quiet: +3.83% (465) · normal: +2.44% (617) · stormy: +7.91% (122) |

### new_boss_turnaround_long (small): FAIL, +3.30% over 63 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.15% (16*) · normal: -2.62% (25*) · hot: +10.85% (22*) |
| 20%+ movers (group heat) | cold: -0.23% (19*) · normal: +9.22% (30) · hot: -4.62% (14*) |
| Movers following through | fading: +4.83% (34) · running: +1.50% (29*) |
| VIX | <20: +3.35% (32) · 20-30: +4.85% (24*) · 30+: -2.28% (7*) |
| S&P trend | up: +3.79% (42) · down: +2.32% (21*) |
| S&P volatility vs normal | quiet: -0.95% (10*) · normal: +7.33% (38) · stormy: -4.08% (15*) |

### crash_odds_short_v2 (small): FAIL, +3.24% over 448 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.29% (102) · normal: +6.43% (142) · hot: +0.51% (204) |
| 20%+ movers (group heat) | cold: +2.76% (118) · normal: +1.88% (217) · hot: +6.38% (113) |
| Movers following through | fading: +3.13% (244) · running: +3.38% (204) |
| VIX | <20: +2.79% (278) · 20-30: +3.74% (146) · 30+: +5.46% (24*) |
| S&P trend | up: +4.02% (362) · down: -0.04% (86) |
| S&P volatility vs normal | quiet: +4.15% (164) · normal: +3.68% (225) · stormy: -0.95% (59) |

### gap_hold_long (main): FAIL, +3.13% over 141 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +48.23% (2*) · normal: +12.39% (6*) · hot: +2.26% (130) |
| 20%+ movers (group heat) | cold: +5.81% (17*) · normal: +2.45% (57) · hot: +3.03% (67) |
| Movers following through | fading: +0.82% (65) · running: +5.11% (76) |
| VIX | <20: +3.15% (82) · 20-30: +3.43% (53) · 30+: +0.16% (6*) |
| S&P trend | up: +3.38% (106) · down: +2.36% (35) |
| S&P volatility vs normal | quiet: +0.71% (53) · normal: +6.21% (60) · stormy: +1.11% (28*) |

### book_to_market_long (main): FAIL, +2.93% over 787 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.83% (318) · normal: +3.78% (400) · hot: -2.95% (59) |
| 20%+ movers (group heat) | cold: +0.97% (77) · normal: +1.73% (513) · hot: +6.80% (197) |
| Movers following through | fading: +4.09% (469) · running: +1.21% (318) |
| VIX | <20: +0.80% (516) · 20-30: +6.33% (221) · 30+: +9.76% (50) |
| S&P trend | up: +3.39% (649) · down: +0.74% (138) |
| S&P volatility vs normal | quiet: +6.54% (298) · normal: +1.29% (392) · stormy: -1.56% (97) |

### asset_growth_long (main): FAIL, +2.90% over 1010 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.75% (490) · normal: +3.10% (435) · hot: +1.23% (77) |
| 20%+ movers (group heat) | cold: +5.45% (112) · normal: +3.70% (657) · hot: -0.49% (241) |
| Movers following through | fading: +3.25% (565) · running: +2.45% (445) |
| VIX | <20: +1.49% (653) · 20-30: +7.73% (281) · 30+: -2.88% (76) |
| S&P trend | up: +2.14% (835) · down: +6.52% (175) |
| S&P volatility vs normal | quiet: +3.93% (387) · normal: +1.74% (510) · stormy: +4.56% (113) |

### revenue_inflection_long (small): FAIL, +2.86% over 343 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.20% (107) · normal: +5.87% (182) · hot: +0.87% (51) |
| 20%+ movers (group heat) | cold: +1.13% (6*) · normal: +0.73% (149) · hot: +4.60% (188) |
| Movers following through | fading: +3.07% (219) · running: +2.48% (124) |
| VIX | <20: +2.05% (244) · 20-30: +4.75% (87) · 30+: +5.60% (12*) |
| S&P trend | up: +2.36% (300) · down: +6.33% (43) |
| S&P volatility vs normal | quiet: +0.96% (134) · normal: +4.12% (174) · stormy: +3.88% (35) |

### fundamental_long_book (main): FAIL, +2.79% over 3697 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.35% (1574) · normal: +3.01% (1776) · hot: +3.55% (326) |
| 20%+ movers (group heat) | cold: +6.33% (429) · normal: +2.90% (2216) · hot: +1.11% (1052) |
| Movers following through | fading: +3.38% (2090) · running: +2.02% (1607) |
| VIX | <20: +1.11% (2365) · 20-30: +7.65% (1050) · 30+: -1.23% (282) |
| S&P trend | up: +2.38% (3020) · down: +4.60% (677) |
| S&P volatility vs normal | quiet: +2.63% (1387) · normal: +2.34% (1875) · stormy: +5.21% (435) |

### first_profit_long (main): FAIL, +2.77% over 316 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.37% (89) · normal: +2.80% (161) · hot: +2.67% (64) |
| 20%+ movers (group heat) | cold: -3.90% (12*) · normal: +4.89% (131) · hot: +1.62% (173) |
| Movers following through | fading: +1.90% (195) · running: +4.16% (121) |
| VIX | <20: +2.25% (225) · 20-30: +3.58% (77) · 30+: +6.67% (14*) |
| S&P trend | up: +2.52% (267) · down: +4.12% (49) |
| S&P volatility vs normal | quiet: -0.62% (120) · normal: +5.14% (155) · stormy: +3.71% (41) |

### tax_momentum_long (main): FAIL, +2.76% over 1861 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.13% (440) · normal: +3.16% (1017) · hot: +2.44% (385) |
| 20%+ movers (group heat) | cold: +0.81% (106) · normal: +3.33% (866) · hot: +2.43% (889) |
| Movers following through | fading: +2.46% (1026) · running: +3.12% (835) |
| VIX | <20: +2.37% (1162) · 20-30: +3.07% (572) · 30+: +4.95% (127) |
| S&P trend | up: +2.59% (1368) · down: +3.21% (493) |
| S&P volatility vs normal | quiet: +1.57% (683) · normal: +3.50% (913) · stormy: +3.29% (265) |

### strategy_switch_v3 (main): FAIL, +2.73% over 1605 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.44% (301) · normal: +2.54% (478) · hot: +1.67% (763) |
| 20%+ movers (group heat) | cold: +2.73% (341) · normal: +3.33% (787) · hot: +1.72% (477) |
| Movers following through | fading: +3.11% (854) · running: +2.29% (751) |
| VIX | <20: +4.64% (878) · 20-30: -0.19% (624) · 30+: +4.07% (103) |
| S&P trend | up: +3.14% (1310) · down: +0.87% (295) |
| S&P volatility vs normal | quiet: +3.86% (586) · normal: +2.17% (773) · stormy: +1.76% (246) |

### strategy_switch_v3 (small): FAIL, +2.73% over 1605 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.44% (301) · normal: +2.54% (478) · hot: +1.67% (763) |
| 20%+ movers (group heat) | cold: +2.73% (341) · normal: +3.33% (787) · hot: +1.72% (477) |
| Movers following through | fading: +3.11% (854) · running: +2.29% (751) |
| VIX | <20: +4.64% (878) · 20-30: -0.19% (624) · 30+: +4.07% (103) |
| S&P trend | up: +3.14% (1310) · down: +0.87% (295) |
| S&P volatility vs normal | quiet: +3.86% (586) · normal: +2.17% (773) · stormy: +1.76% (246) |

### sue_drift_long (main): FAIL, +2.68% over 705 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.80% (178) · normal: +2.63% (383) · hot: +4.16% (143) |
| 20%+ movers (group heat) | cold: +6.26% (47) · normal: +2.97% (345) · hot: +1.83% (313) |
| Movers following through | fading: +3.84% (416) · running: +1.02% (289) |
| VIX | <20: +2.29% (483) · 20-30: +2.15% (171) · 30+: +8.16% (51) |
| S&P trend | up: +2.38% (561) · down: +3.87% (144) |
| S&P volatility vs normal | quiet: +0.90% (255) · normal: +2.98% (355) · stormy: +6.37% (95) |

### long_term_reversal_long (main): FAIL, +2.59% over 543 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.79% (280) · normal: +2.02% (225) · hot: -10.32% (38) |
| 20%+ movers (group heat) | cold: +9.36% (122) · normal: +0.43% (341) · hot: +1.46% (80) |
| Movers following through | fading: +4.57% (246) · running: +0.94% (297) |
| VIX | <20: -0.48% (411) · 20-30: +12.22% (118) · 30+: +11.23% (14*) |
| S&P trend | up: +1.64% (472) · down: +8.88% (71) |
| S&P volatility vs normal | quiet: +3.25% (220) · normal: +0.38% (279) · stormy: +13.24% (44) |

### accruals_long (main): FAIL, +2.56% over 1177 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.96% (596) · normal: +2.01% (494) · hot: +4.10% (72) |
| 20%+ movers (group heat) | cold: +7.09% (133) · normal: +1.64% (719) · hot: +2.77% (325) |
| Movers following through | fading: +2.41% (686) · running: +2.78% (491) |
| VIX | <20: +1.15% (709) · 20-30: +7.42% (383) · 30+: -7.50% (85) |
| S&P trend | up: +2.18% (950) · down: +4.17% (227) |
| S&P volatility vs normal | quiet: +4.35% (406) · normal: +1.92% (621) · stormy: +0.40% (150) |

### accounts_event_long_book (main): FAIL, +2.52% over 3545 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.44% (917) · normal: +3.01% (1924) · hot: +2.47% (674) |
| 20%+ movers (group heat) | cold: +1.03% (179) · normal: +2.85% (1597) · hot: +2.37% (1769) |
| Movers following through | fading: +2.25% (2149) · running: +2.93% (1396) |
| VIX | <20: +2.13% (2283) · 20-30: +2.95% (1080) · 30+: +4.83% (182) |
| S&P trend | up: +2.60% (2774) · down: +2.23% (771) |
| S&P volatility vs normal | quiet: +0.70% (1372) · normal: +3.54% (1737) · stormy: +4.18% (436) |

### pr_pump_fade_short (main): FAIL, +2.51% over 51 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -6.89% (2*) · normal: +3.76% (6*) · hot: +2.77% (43) |
| 20%+ movers (group heat) | cold: +2.85% (4*) · normal: -0.25% (35) · hot: +10.42% (12*) |
| Movers following through | fading: +1.81% (31) · running: +3.59% (20*) |
| VIX | <20: +0.73% (33) · 20-30: +4.52% (17*) · 30+: +26.91% (1*) |
| S&P trend | up: +1.92% (39) · down: +4.40% (12*) |
| S&P volatility vs normal | quiet: -1.88% (19*) · normal: +3.32% (27*) · stormy: +14.75% (5*) |

### auditor_change_short (main): FAIL, +2.46% over 164 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.87% (55) · normal: +3.58% (77) · hot: +2.91% (28*) |
| 20%+ movers (group heat) | cold: +1.58% (37) · normal: +1.04% (84) · hot: +5.97% (43) |
| Movers following through | fading: +3.45% (96) · running: +1.06% (68) |
| VIX | <20: +3.09% (98) · 20-30: +1.74% (60) · 30+: -0.75% (6*) |
| S&P trend | up: +2.23% (134) · down: +3.46% (30) |
| S&P volatility vs normal | quiet: +5.44% (64) · normal: +0.50% (73) · stormy: +0.68% (27*) |

### lottery_short (small): FAIL, +2.42% over 824 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.90% (245) · normal: +2.41% (245) · hot: -0.71% (266) |
| 20%+ movers (group heat) | cold: +1.75% (300) · normal: +3.40% (404) · hot: +0.79% (120) |
| Movers following through | fading: +3.65% (328) · running: +1.60% (496) |
| VIX | <20: +2.83% (394) · 20-30: +1.69% (330) · 30+: +3.20% (100) |
| S&P trend | up: +3.56% (544) · down: +0.20% (280) |
| S&P volatility vs normal | quiet: +1.76% (206) · normal: +1.51% (448) · stormy: +5.62% (170) |

### pr_pump_fade_short (small): FAIL, +2.40% over 100 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.00% (2*) · normal: -1.91% (4*) · hot: +1.98% (91) |
| 20%+ movers (group heat) | cold: -4.46% (12*) · normal: +2.43% (50) · hot: +4.54% (38) |
| Movers following through | fading: -0.92% (51) · running: +5.86% (49) |
| VIX | <20: +3.84% (62) · 20-30: +0.12% (36) · 30+: -1.06% (2*) |
| S&P trend | up: +3.28% (80) · down: -1.12% (20*) |
| S&P volatility vs normal | quiet: +3.52% (37) · normal: +2.21% (50) · stormy: -0.04% (13*) |

### strategy_switch_v7 (main): PROPOSE, +2.39% over 2253 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.39% (398) · normal: +2.21% (800) · hot: +1.62% (989) |
| 20%+ movers (group heat) | cold: +2.10% (636) · normal: +3.15% (996) · hot: +1.48% (621) |
| Movers following through | fading: +3.11% (1141) · running: +1.66% (1112) |
| VIX | <20: +3.13% (1292) · 20-30: +1.13% (818) · 30+: +3.00% (143) |
| S&P trend | up: +2.79% (1753) · down: +1.00% (500) |
| S&P volatility vs normal | quiet: +2.83% (793) · normal: +2.37% (1144) · stormy: +1.39% (316) |

### strategy_switch_v13 (main): PROPOSE, +2.35% over 2650 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.98% (485) · normal: +2.44% (969) · hot: +1.51% (1133) |
| 20%+ movers (group heat) | cold: +1.25% (784) · normal: +3.57% (1200) · hot: +1.44% (666) |
| Movers following through | fading: +3.16% (1344) · running: +1.52% (1306) |
| VIX | <20: +3.28% (1612) · 20-30: +0.57% (890) · 30+: +2.95% (148) |
| S&P trend | up: +2.72% (2106) · down: +0.91% (544) |
| S&P volatility vs normal | quiet: +2.70% (954) · normal: +2.43% (1352) · stormy: +1.06% (344) |

### strategy_switch_v13 (small): PROPOSE, +2.35% over 2650 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.98% (485) · normal: +2.44% (969) · hot: +1.51% (1133) |
| 20%+ movers (group heat) | cold: +1.25% (784) · normal: +3.57% (1200) · hot: +1.44% (666) |
| Movers following through | fading: +3.16% (1344) · running: +1.52% (1306) |
| VIX | <20: +3.28% (1612) · 20-30: +0.57% (890) · 30+: +2.95% (148) |
| S&P trend | up: +2.72% (2106) · down: +0.91% (544) |
| S&P volatility vs normal | quiet: +2.70% (954) · normal: +2.43% (1352) · stormy: +1.06% (344) |

### strategy_switch_v12 (main): PROPOSE, +2.34% over 2742 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.79% (502) · normal: +2.66% (1054) · hot: +1.41% (1121) |
| 20%+ movers (group heat) | cold: +1.67% (821) · normal: +3.20% (1250) · hot: +1.55% (671) |
| Movers following through | fading: +2.89% (1405) · running: +1.76% (1337) |
| VIX | <20: +3.17% (1674) · 20-30: +0.77% (915) · 30+: +2.68% (153) |
| S&P trend | up: +2.80% (2188) · down: +0.53% (554) |
| S&P volatility vs normal | quiet: +2.83% (990) · normal: +2.48% (1401) · stormy: +0.39% (351) |

### strategy_switch_v5 (main): PROPOSE, +2.32% over 2612 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (475) · normal: +2.57% (956) · hot: +1.66% (1116) |
| 20%+ movers (group heat) | cold: +1.64% (772) · normal: +3.08% (1174) · hot: +1.78% (666) |
| Movers following through | fading: +3.14% (1328) · running: +1.48% (1284) |
| VIX | <20: +2.91% (1589) · 20-30: +0.93% (879) · 30+: +4.31% (144) |
| S&P trend | up: +2.51% (2077) · down: +1.59% (535) |
| S&P volatility vs normal | quiet: +2.34% (943) · normal: +2.28% (1332) · stormy: +2.46% (337) |

### strategy_switch_v11 (main): FAIL, +2.31% over 2294 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.85% (353) · normal: +2.33% (812) · hot: +1.60% (1068) |
| 20%+ movers (group heat) | cold: +1.90% (591) · normal: +3.07% (1145) · hot: +1.18% (558) |
| Movers following through | fading: +2.42% (1201) · running: +2.18% (1093) |
| VIX | <20: +2.95% (1437) · 20-30: +0.72% (733) · 30+: +4.26% (124) |
| S&P trend | up: +2.48% (1859) · down: +1.59% (435) |
| S&P volatility vs normal | quiet: +2.59% (798) · normal: +2.32% (1202) · stormy: +1.49% (294) |

### short_into_rally_short (main): FAIL, +2.28% over 235 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.36% (15*) · normal: +2.51% (105) · hot: +2.22% (98) |
| 20%+ movers (group heat) | cold: -1.06% (21*) · normal: +0.93% (103) · hot: +4.17% (111) |
| Movers following through | fading: +3.02% (72) · running: +1.96% (163) |
| VIX | <20: +3.83% (115) · 20-30: +0.48% (106) · 30+: +3.23% (14*) |
| S&P trend | up: +2.56% (177) · down: +1.44% (58) |
| S&P volatility vs normal | quiet: +3.41% (70) · normal: +0.83% (101) · stormy: +3.35% (64) |

### strategy_switch_v2 (main): PROPOSE, +2.28% over 2474 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.82% (459) · normal: +2.73% (914) · hot: +1.18% (1036) |
| 20%+ movers (group heat) | cold: +1.50% (679) · normal: +3.24% (1136) · hot: +1.43% (659) |
| Movers following through | fading: +3.02% (1241) · running: +1.53% (1233) |
| VIX | <20: +3.02% (1565) · 20-30: +0.63% (795) · 30+: +3.59% (114) |
| S&P trend | up: +2.53% (2013) · down: +1.19% (461) |
| S&P volatility vs normal | quiet: +3.07% (915) · normal: +1.88% (1238) · stormy: +1.56% (321) |

### strategy_switch_v2 (small): PROPOSE, +2.28% over 2474 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.82% (459) · normal: +2.73% (914) · hot: +1.18% (1036) |
| 20%+ movers (group heat) | cold: +1.50% (679) · normal: +3.24% (1136) · hot: +1.43% (659) |
| Movers following through | fading: +3.02% (1241) · running: +1.53% (1233) |
| VIX | <20: +3.02% (1565) · 20-30: +0.63% (795) · 30+: +3.59% (114) |
| S&P trend | up: +2.53% (2013) · down: +1.19% (461) |
| S&P volatility vs normal | quiet: +3.07% (915) · normal: +1.88% (1238) · stormy: +1.56% (321) |

### strategy_switch_book (main): PROPOSE, +2.27% over 2612 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.62% (475) · normal: +2.89% (956) · hot: +1.14% (1116) |
| 20%+ movers (group heat) | cold: +1.37% (772) · normal: +3.23% (1174) · hot: +1.63% (666) |
| Movers following through | fading: +3.02% (1328) · running: +1.49% (1284) |
| VIX | <20: +2.96% (1589) · 20-30: +0.73% (879) · 30+: +4.05% (144) |
| S&P trend | up: +2.57% (2077) · down: +1.11% (535) |
| S&P volatility vs normal | quiet: +2.70% (943) · normal: +2.10% (1332) · stormy: +1.74% (337) |

### strategy_switch_book (small): PROPOSE, +2.27% over 2612 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.62% (475) · normal: +2.89% (956) · hot: +1.14% (1116) |
| 20%+ movers (group heat) | cold: +1.37% (772) · normal: +3.23% (1174) · hot: +1.63% (666) |
| Movers following through | fading: +3.02% (1328) · running: +1.49% (1284) |
| VIX | <20: +2.96% (1589) · 20-30: +0.73% (879) · 30+: +4.05% (144) |
| S&P trend | up: +2.57% (2077) · down: +1.11% (535) |
| S&P volatility vs normal | quiet: +2.70% (943) · normal: +2.10% (1332) · stormy: +1.74% (337) |

### offering_gapdown_short (main): FAIL, +2.24% over 205 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +8.33% (21*) · normal: +1.30% (103) · hot: +1.85% (81) |
| 20%+ movers (group heat) | cold: -2.10% (26*) · normal: +2.28% (85) · hot: +3.40% (94) |
| Movers following through | fading: +2.13% (128) · running: +2.42% (77) |
| VIX | <20: +2.19% (122) · 20-30: +1.84% (69) · 30+: +4.60% (14*) |
| S&P trend | up: +2.54% (172) · down: +0.66% (33) |
| S&P volatility vs normal | quiet: +2.42% (88) · normal: +2.68% (104) · stormy: -2.54% (13*) |

### strategy_switch_v10 (main): FAIL, +2.20% over 2558 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.24% (479) · normal: +2.63% (987) · hot: +1.44% (1034) |
| 20%+ movers (group heat) | cold: +1.20% (759) · normal: +3.27% (1143) · hot: +1.48% (656) |
| Movers following through | fading: +2.91% (1297) · running: +1.47% (1261) |
| VIX | <20: +2.80% (1552) · 20-30: +0.81% (862) · 30+: +4.05% (144) |
| S&P trend | up: +2.50% (2027) · down: +1.05% (531) |
| S&P volatility vs normal | quiet: +2.26% (921) · normal: +2.27% (1307) · stormy: +1.75% (330) |

### strategy_switch_v6 (main): FAIL, +2.19% over 2436 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.56% (434) · normal: +2.70% (906) · hot: +1.23% (1041) |
| 20%+ movers (group heat) | cold: +1.31% (756) · normal: +2.91% (1072) · hot: +2.01% (608) |
| Movers following through | fading: +2.78% (1229) · running: +1.59% (1207) |
| VIX | <20: +2.85% (1486) · 20-30: +0.65% (807) · 30+: +4.07% (143) |
| S&P trend | up: +2.52% (1906) · down: +1.00% (530) |
| S&P volatility vs normal | quiet: +2.56% (844) · normal: +2.03% (1261) · stormy: +1.88% (331) |

### gap_hold_noholiday_long (main): FAIL, +2.14% over 143 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +46.33% (1*) · normal: +8.67% (5*) · hot: +1.80% (134) |
| 20%+ movers (group heat) | cold: +1.37% (10*) · normal: +1.95% (53) · hot: +2.37% (80) |
| Movers following through | fading: -0.50% (68) · running: +4.54% (75) |
| VIX | <20: +1.89% (79) · 20-30: +2.95% (55) · 30+: -0.52% (9*) |
| S&P trend | up: +1.97% (102) · down: +2.57% (41) |
| S&P volatility vs normal | quiet: -0.76% (56) · normal: +5.31% (58) · stormy: +1.42% (29*) |

### revenue_surprise_long (main): FAIL, +2.13% over 2897 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.09% (595) · normal: +1.75% (1544) · hot: +2.29% (754) |
| 20%+ movers (group heat) | cold: +3.13% (156) · normal: +4.60% (1253) · hot: -0.04% (1488) |
| Movers following through | fading: +2.91% (1751) · running: +0.94% (1146) |
| VIX | <20: +1.11% (1885) · 20-30: +3.59% (858) · 30+: +6.53% (154) |
| S&P trend | up: +1.90% (2267) · down: +2.98% (630) |
| S&P volatility vs normal | quiet: -0.61% (1019) · normal: +3.04% (1471) · stormy: +5.74% (407) |

### earnings_yield_long (main): FAIL, +2.13% over 1013 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.53% (418) · normal: +1.80% (520) · hot: -3.32% (71) |
| 20%+ movers (group heat) | cold: +0.86% (136) · normal: +1.52% (622) · hot: +4.31% (255) |
| Movers following through | fading: +2.85% (591) · running: +1.14% (422) |
| VIX | <20: +1.52% (608) · 20-30: +4.45% (314) · 30+: -1.76% (91) |
| S&P trend | up: +2.32% (811) · down: +1.40% (202) |
| S&P volatility vs normal | quiet: +3.75% (400) · normal: +1.45% (485) · stormy: -0.33% (128) |

### lockup_short (main): FAIL, +2.06% over 148 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +2.60% (30) · normal: +1.35% (72) · hot: +2.81% (46) |
| Movers following through | fading: +3.77% (77) · running: +0.20% (71) |
| VIX | <20: +4.63% (90) · 20-30: -1.43% (47) · 30+: -4.08% (11*) |
| S&P trend | up: +2.71% (131) · down: -3.00% (17*) |
| S&P volatility vs normal | quiet: +5.36% (67) · normal: +0.38% (68) · stormy: -6.15% (13*) |

### strategy_switch_v11 (small): FAIL, +2.06% over 2322 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.68% (358) · normal: +1.95% (829) · hot: +1.41% (1073) |
| 20%+ movers (group heat) | cold: +1.44% (603) · normal: +2.92% (1144) · hot: +0.99% (575) |
| Movers following through | fading: +2.14% (1212) · running: +1.97% (1110) |
| VIX | <20: +2.96% (1466) · 20-30: +0.10% (732) · 30+: +2.95% (124) |
| S&P trend | up: +2.31% (1887) · down: +0.98% (435) |
| S&P volatility vs normal | quiet: +2.39% (803) · normal: +2.12% (1224) · stormy: +0.87% (295) |

### strategy_switch_v12 (small): FAIL, +2.03% over 2735 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.63% (511) · normal: +2.10% (1049) · hot: +1.32% (1112) |
| 20%+ movers (group heat) | cold: +1.25% (816) · normal: +2.89% (1248) · hot: +1.39% (671) |
| Movers following through | fading: +2.83% (1401) · running: +1.19% (1334) |
| VIX | <20: +2.83% (1671) · 20-30: +0.46% (911) · 30+: +2.70% (153) |
| S&P trend | up: +2.50% (2181) · down: +0.21% (554) |
| S&P volatility vs normal | quiet: +2.30% (985) · normal: +2.26% (1399) · stormy: +0.37% (351) |

### deferred_revenue_growth_long (small): FAIL, +1.99% over 755 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.69% (393) · normal: +1.77% (319) · hot: -3.42% (33) |
| 20%+ movers (group heat) | cold: +4.26% (79) · normal: +2.51% (511) · hot: -0.69% (165) |
| Movers following through | fading: +2.14% (402) · running: +1.83% (353) |
| VIX | <20: +0.83% (549) · 20-30: +7.86% (179) · 30+: -13.12% (27*) |
| S&P trend | up: +0.96% (657) · down: +8.90% (98) |
| S&P volatility vs normal | quiet: +1.34% (302) · normal: +1.01% (391) · stormy: +11.40% (62) |

### strategy_switch_v4 (small): FAIL, +1.98% over 2410 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.60% (462) · normal: +2.05% (854) · hot: +1.12% (1036) |
| 20%+ movers (group heat) | cold: +1.16% (642) · normal: +2.92% (1158) · hot: +1.07% (610) |
| Movers following through | fading: +2.48% (1267) · running: +1.44% (1143) |
| VIX | <20: +2.39% (1425) · 20-30: +0.72% (844) · 30+: +5.42% (141) |
| S&P trend | up: +2.09% (1908) · down: +1.57% (502) |
| S&P volatility vs normal | quiet: +2.11% (832) · normal: +1.85% (1247) · stormy: +2.14% (331) |

### restatement_short (main): FAIL, +1.97% over 30 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.99% (8*) · normal: +1.93% (17*) · hot: +19.64% (5*) |
| 20%+ movers (group heat) | cold: -2.63% (10*) · normal: +4.76% (16*) · hot: +2.30% (4*) |
| Movers following through | fading: +0.37% (17*) · running: +4.06% (13*) |
| VIX | <20: +0.41% (18*) · 20-30: -5.13% (8*) · 30+: +23.15% (4*) |
| S&P trend | up: +0.14% (21*) · down: +6.24% (9*) |
| S&P volatility vs normal | quiet: -5.01% (8*) · normal: -0.60% (17*) · stormy: +21.88% (5*) |

### insider_sell_cluster_short (main): FAIL, +1.97% over 396 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.30% (166) · normal: +2.58% (173) · hot: +1.74% (52) |
| 20%+ movers (group heat) | cold: -0.63% (85) · normal: +2.10% (164) · hot: +3.32% (147) |
| Movers following through | fading: +1.96% (217) · running: +1.97% (179) |
| VIX | <20: +4.69% (176) · 20-30: +0.19% (197) · 30+: -3.66% (23*) |
| S&P trend | up: +2.32% (324) · down: +0.36% (72) |
| S&P volatility vs normal | quiet: +2.49% (261) · normal: +2.01% (110) · stormy: -3.66% (25*) |

### insider_after_offering_allyears_long (main): FAIL, +1.95% over 181 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.09% (46) · normal: +2.33% (100) · hot: +3.30% (35) |
| 20%+ movers (group heat) | cold: +1.39% (25*) · normal: +1.18% (104) · hot: +3.75% (52) |
| Movers following through | fading: +3.51% (113) · running: -0.64% (68) |
| VIX | <20: +1.46% (105) · 20-30: +3.22% (67) · 30+: -1.76% (9*) |
| S&P trend | up: +1.95% (142) · down: +1.93% (39) |
| S&P volatility vs normal | quiet: +1.92% (69) · normal: +1.94% (88) · stormy: +2.10% (24*) |

### sue_drift_long (small): FAIL, +1.91% over 334 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.06% (96) · normal: +2.50% (171) · hot: +3.21% (67) |
| 20%+ movers (group heat) | cold: -0.82% (14*) · normal: +3.26% (131) · hot: +1.18% (189) |
| Movers following through | fading: +3.01% (191) · running: +0.44% (143) |
| VIX | <20: +1.65% (228) · 20-30: +1.65% (86) · 30+: +5.97% (20*) |
| S&P trend | up: +2.18% (262) · down: +0.90% (72) |
| S&P volatility vs normal | quiet: +0.92% (132) · normal: +2.18% (158) · stormy: +3.87% (44) |

### washout_leaders_long (main): FAIL, +1.90% over 346 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.01% (113) · normal: +0.73% (212) · hot: +13.03% (21*) |
| 20%+ movers (group heat) | cold: +3.21% (189) · normal: -0.26% (114) · hot: +1.81% (43) |
| Movers following through | fading: +5.68% (89) · running: +0.59% (257) |
| VIX | <20: +11.98% (74) · 20-30: -0.72% (246) · 30+: -2.12% (26*) |
| S&P trend | up: +11.83% (144) · down: -5.19% (202) |
| S&P volatility vs normal | quiet: n/a (0) · normal: +1.34% (150) · stormy: +2.32% (196) |

### shareholder_yield_long (main): FAIL, +1.89% over 979 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.39% (396) · normal: +1.12% (500) · hot: +2.64% (79) |
| 20%+ movers (group heat) | cold: +1.23% (107) · normal: +1.14% (636) · hot: +4.21% (236) |
| Movers following through | fading: +2.43% (554) · running: +1.19% (425) |
| VIX | <20: +0.97% (609) · 20-30: +3.09% (291) · 30+: +4.60% (79) |
| S&P trend | up: +2.31% (800) · down: +0.03% (179) |
| S&P volatility vs normal | quiet: +3.69% (383) · normal: +1.35% (478) · stormy: -1.75% (118) |

### new_low_capitulation_long (small): FAIL, +1.89% over 1547 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.06% (61) · normal: +3.13% (702) · hot: +0.76% (784) |
| 20%+ movers (group heat) | cold: +3.51% (581) · normal: +0.90% (745) · hot: +0.95% (221) |
| Movers following through | fading: +1.92% (916) · running: +1.84% (631) |
| VIX | <20: -0.73% (667) · 20-30: +1.92% (540) · 30+: +6.97% (340) |
| S&P trend | up: -0.24% (858) · down: +4.53% (689) |
| S&P volatility vs normal | quiet: -1.01% (362) · normal: +1.40% (747) · stormy: +5.11% (438) |

### smooth_momentum_long (small): FAIL, +1.89% over 698 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.35% (278) · normal: +2.19% (382) · hot: +2.69% (38) |
| 20%+ movers (group heat) | cold: +4.06% (180) · normal: +0.43% (440) · hot: +5.10% (78) |
| Movers following through | fading: +1.82% (351) · running: +1.96% (347) |
| VIX | <20: +1.33% (386) · 20-30: +4.44% (231) · 30+: -2.77% (81) |
| S&P trend | up: +1.94% (531) · down: +1.70% (167) |
| S&P volatility vs normal | quiet: +4.02% (245) · normal: +1.06% (352) · stormy: -0.41% (101) |

### resale_effective_short (small): FAIL, +1.87% over 154 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.02% (44) · normal: +3.74% (69) · hot: +2.88% (41) |
| 20%+ movers (group heat) | cold: +1.12% (38) · normal: -0.86% (89) · hot: +11.92% (27*) |
| Movers following through | fading: +1.06% (78) · running: +2.70% (76) |
| VIX | <20: +2.41% (96) · 20-30: +2.12% (51) · 30+: -7.43% (7*) |
| S&P trend | up: +2.32% (129) · down: -0.45% (25*) |
| S&P volatility vs normal | quiet: +3.02% (54) · normal: +0.45% (76) · stormy: +3.77% (24*) |

### strategy_switch_v4 (main): FAIL, +1.83% over 2622 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.12% (507) · normal: +2.03% (960) · hot: +1.03% (1089) |
| 20%+ movers (group heat) | cold: +1.23% (656) · normal: +2.69% (1221) · hot: +0.95% (745) |
| Movers following through | fading: +2.40% (1388) · running: +1.19% (1234) |
| VIX | <20: +2.16% (1535) · 20-30: +0.75% (945) · 30+: +5.42% (142) |
| S&P trend | up: +1.92% (2117) · down: +1.44% (505) |
| S&P volatility vs normal | quiet: +2.05% (966) · normal: +1.65% (1322) · stormy: +1.89% (334) |

### dividend_raise_long (main): FAIL, +1.82% over 1237 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.47% (503) · normal: +1.54% (650) · hot: +0.07% (84) |
| 20%+ movers (group heat) | cold: +1.86% (152) · normal: +1.82% (786) · hot: +1.80% (299) |
| Movers following through | fading: +2.14% (679) · running: +1.43% (558) |
| VIX | <20: +1.71% (754) · 20-30: +1.98% (378) · 30+: +1.98% (105) |
| S&P trend | up: +1.90% (1020) · down: +1.42% (217) |
| S&P volatility vs normal | quiet: +3.38% (481) · normal: +0.92% (615) · stormy: +0.39% (141) |

### rd_intensity_long (main): FAIL, +1.82% over 716 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (324) · normal: +3.52% (325) · hot: -5.74% (61) |
| 20%+ movers (group heat) | cold: -1.53% (62) · normal: +3.40% (469) · hot: -1.07% (185) |
| Movers following through | fading: -0.25% (422) · running: +4.78% (294) |
| VIX | <20: +1.98% (465) · 20-30: +2.81% (226) · 30+: -10.08% (25*) |
| S&P trend | up: +1.48% (586) · down: +3.35% (130) |
| S&P volatility vs normal | quiet: +1.70% (301) · normal: +1.85% (324) · stormy: +2.08% (91) |

### shareholder_yield_long (small): FAIL, +1.78% over 363 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.80% (141) · normal: +0.79% (186) · hot: +6.03% (32) |
| 20%+ movers (group heat) | cold: +10.37% (43) · normal: -0.02% (238) · hot: +2.51% (82) |
| Movers following through | fading: +3.91% (210) · running: -1.14% (153) |
| VIX | <20: -1.05% (219) · 20-30: +7.04% (111) · 30+: +2.97% (33) |
| S&P trend | up: +1.37% (297) · down: +3.65% (66) |
| S&P volatility vs normal | quiet: -1.90% (134) · normal: +4.32% (185) · stormy: +2.36% (44) |

### earnings_acceleration_long (main): FAIL, +1.78% over 2604 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.40% (731) · normal: +1.84% (1401) · hot: +2.03% (456) |
| 20%+ movers (group heat) | cold: +2.35% (122) · normal: +2.01% (1087) · hot: +1.56% (1395) |
| Movers following through | fading: +1.66% (1709) · running: +2.02% (895) |
| VIX | <20: +1.37% (1710) · 20-30: +2.23% (815) · 30+: +6.12% (79) |
| S&P trend | up: +1.69% (2131) · down: +2.19% (473) |
| S&P volatility vs normal | quiet: +0.34% (1039) · normal: +2.23% (1318) · stormy: +5.52% (247) |

### earn_gapup_from_low_long (main): FAIL, +1.78% over 275 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: +2.82% (74) · hot: +1.40% (201) |
| 20%+ movers (group heat) | cold: +3.13% (51) · normal: +2.18% (125) · hot: +0.58% (99) |
| Movers following through | fading: +2.23% (124) · running: +1.41% (151) |
| VIX | <20: +1.11% (135) · 20-30: +1.55% (119) · 30+: +7.44% (21*) |
| S&P trend | up: +0.28% (166) · down: +4.06% (109) |
| S&P volatility vs normal | quiet: -0.84% (51) · normal: +2.10% (143) · stormy: +2.87% (81) |

### momentum_acceleration_long (main): FAIL, +1.77% over 430 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.15% (186) · normal: +3.62% (195) · hot: -14.64% (49) |
| 20%+ movers (group heat) | cold: +6.05% (97) · normal: +4.42% (269) · hot: -15.86% (64) |
| Movers following through | fading: +0.06% (214) · running: +3.46% (216) |
| VIX | <20: -1.33% (273) · 20-30: +11.70% (122) · 30+: -8.74% (35) |
| S&P trend | up: +0.73% (351) · down: +6.39% (79) |
| S&P volatility vs normal | quiet: +6.23% (163) · normal: -3.51% (221) · stormy: +11.29% (46) |

### strategy_switch_v8 (main): FAIL, +1.72% over 2612 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.93% (475) · normal: +1.65% (956) · hot: +1.40% (1116) |
| 20%+ movers (group heat) | cold: +0.64% (772) · normal: +2.53% (1174) · hot: +1.55% (666) |
| Movers following through | fading: +2.14% (1328) · running: +1.28% (1284) |
| VIX | <20: +2.30% (1589) · 20-30: +0.52% (879) · 30+: +2.64% (144) |
| S&P trend | up: +2.03% (2077) · down: +0.51% (535) |
| S&P volatility vs normal | quiet: +2.07% (943) · normal: +1.55% (1332) · stormy: +1.42% (337) |

### ext_volume_gap_fade_short (main): FAIL, +1.72% over 212 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.89% (91) · normal: -0.24% (87) · hot: +6.73% (30) |
| 20%+ movers (group heat) | cold: +0.12% (26*) · normal: +2.69% (97) · hot: +1.13% (89) |
| Movers following through | fading: +2.61% (99) · running: +0.94% (113) |
| VIX | <20: +2.03% (136) · 20-30: +0.84% (67) · 30+: +3.66% (9*) |
| S&P trend | up: +2.22% (188) · down: -2.18% (24*) |
| S&P volatility vs normal | quiet: +2.39% (109) · normal: +1.42% (83) · stormy: -0.70% (20*) |

### revenue_surprise_long (small): FAIL, +1.72% over 1794 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (369) · normal: +1.15% (961) · hot: +3.69% (450) |
| 20%+ movers (group heat) | cold: +2.00% (81) · normal: +3.33% (708) · hot: +0.56% (1005) |
| Movers following through | fading: +2.06% (1010) · running: +1.28% (784) |
| VIX | <20: +1.17% (1090) · 20-30: +1.86% (588) · 30+: +6.11% (116) |
| S&P trend | up: +1.97% (1277) · down: +1.09% (517) |
| S&P volatility vs normal | quiet: -1.73% (567) · normal: +2.45% (945) · stormy: +6.21% (282) |

### tax_momentum_long (small): FAIL, +1.68% over 1690 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.56% (377) · normal: +1.47% (899) · hot: +2.56% (378) |
| 20%+ movers (group heat) | cold: +4.93% (77) · normal: +2.97% (768) · hot: +0.22% (845) |
| Movers following through | fading: +2.70% (970) · running: +0.31% (720) |
| VIX | <20: -0.60% (1082) · 20-30: +5.00% (490) · 30+: +8.84% (118) |
| S&P trend | up: +0.77% (1216) · down: +4.01% (474) |
| S&P volatility vs normal | quiet: -1.77% (676) · normal: +3.25% (811) · stormy: +6.93% (203) |

### margin_expansion_long (small): FAIL, +1.66% over 389 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.18% (170) · normal: +0.37% (196) · hot: +1.47% (21*) |
| 20%+ movers (group heat) | cold: -0.72% (37) · normal: +2.94% (253) · hot: -0.71% (99) |
| Movers following through | fading: +2.91% (230) · running: -0.15% (159) |
| VIX | <20: +0.75% (253) · 20-30: +4.85% (104) · 30+: -1.47% (32) |
| S&P trend | up: +0.67% (326) · down: +6.78% (63) |
| S&P volatility vs normal | quiet: +2.87% (147) · normal: -0.21% (198) · stormy: +6.08% (44) |

### registration_spike_short (small): FAIL, +1.65% over 125 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.67% (21*) · normal: +0.93% (35) · hot: +2.95% (59) |
| 20%+ movers (group heat) | cold: -5.10% (17*) · normal: -2.99% (47) · hot: +7.11% (61) |
| Movers following through | fading: +1.29% (53) · running: +1.92% (72) |
| VIX | <20: +2.97% (65) · 20-30: -0.80% (52) · 30+: +6.92% (8*) |
| S&P trend | up: +1.69% (105) · down: +1.45% (20*) |
| S&P volatility vs normal | quiet: +0.18% (65) · normal: +5.15% (49) · stormy: -5.24% (11*) |

### strategy_switch_v9 (main): FAIL, +1.62% over 2612 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.01% (475) · normal: +2.71% (956) · hot: +0.21% (1116) |
| 20%+ movers (group heat) | cold: +0.85% (772) · normal: +2.49% (1174) · hot: +0.98% (666) |
| Movers following through | fading: +2.44% (1328) · running: +0.76% (1284) |
| VIX | <20: +2.29% (1589) · 20-30: +0.01% (879) · 30+: +3.93% (144) |
| S&P trend | up: +1.81% (2077) · down: +0.87% (535) |
| S&P volatility vs normal | quiet: +1.56% (943) · normal: +1.71% (1332) · stormy: +1.43% (337) |

### russell_climbers_long (main): FAIL, +1.62% over 180 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.73% (100) · normal: -4.93% (68) · hot: +12.76% (12*) |
| 20%+ movers (group heat) | cold: -17.55% (30) · normal: +1.76% (90) · hot: +10.99% (60) |
| Movers following through | fading: +10.99% (60) · running: -3.07% (120) |
| VIX | <20: +5.45% (150) · 20-30: -17.55% (30) · 30+: n/a (0) |
| S&P trend | up: +5.45% (150) · down: -17.55% (30) |
| S&P volatility vs normal | quiet: +1.34% (30) · normal: +6.48% (120) · stormy: -17.55% (30) |

### eps_streak_long (main): FAIL, +1.60% over 604 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.75% (122) · normal: +2.10% (350) · hot: +0.14% (132) |
| 20%+ movers (group heat) | cold: +1.45% (58) · normal: +2.33% (273) · hot: +0.91% (273) |
| Movers following through | fading: +2.98% (335) · running: -0.11% (269) |
| VIX | <20: +0.41% (304) · 20-30: +2.82% (260) · 30+: +2.77% (40) |
| S&P trend | up: +1.67% (387) · down: +1.49% (217) |
| S&P volatility vs normal | quiet: -0.69% (165) · normal: +2.41% (313) · stormy: +2.61% (126) |

### lev_etf_trend_dip_long (small): FAIL, +1.60% over 148 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.87% (59) · normal: +1.28% (87) · hot: +7.14% (2*) |
| 20%+ movers (group heat) | cold: +1.94% (46) · normal: +0.92% (75) · hot: +2.89% (27*) |
| Movers following through | fading: +2.01% (101) · running: +0.72% (47) |
| VIX | <20: -0.06% (81) · 20-30: +4.08% (63) · 30+: -4.01% (4*) |
| S&P trend | up: +1.68% (143) · down: -0.82% (5*) |
| S&P volatility vs normal | quiet: +1.77% (71) · normal: +0.86% (70) · stormy: +7.26% (7*) |

### margin_expansion_long (main): FAIL, +1.58% over 926 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.08% (397) · normal: +1.77% (457) · hot: -2.41% (69) |
| 20%+ movers (group heat) | cold: +3.91% (123) · normal: +1.31% (579) · hot: +1.01% (224) |
| Movers following through | fading: +1.83% (516) · running: +1.27% (410) |
| VIX | <20: +1.34% (577) · 20-30: +4.18% (276) · 30+: -6.38% (73) |
| S&P trend | up: +1.39% (746) · down: +2.35% (180) |
| S&P volatility vs normal | quiet: +1.96% (362) · normal: +1.57% (449) · stormy: +0.40% (115) |

### smooth_momentum_long (main): FAIL, +1.56% over 599 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.61% (174) · normal: +1.13% (363) · hot: +3.97% (62) |
| 20%+ movers (group heat) | cold: +3.83% (145) · normal: +0.86% (387) · hot: +0.65% (67) |
| Movers following through | fading: +0.93% (288) · running: +2.14% (311) |
| VIX | <20: +0.44% (320) · 20-30: +2.33% (209) · 30+: +4.39% (70) |
| S&P trend | up: +1.41% (423) · down: +1.91% (176) |
| S&P volatility vs normal | quiet: +0.80% (167) · normal: +1.84% (310) · stormy: +1.87% (122) |

### cfo_buy_long (main): FAIL, +1.55% over 416 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.69% (68) · normal: +2.94% (195) · hot: +0.41% (144) |
| 20%+ movers (group heat) | cold: +3.33% (59) · normal: +1.97% (204) · hot: +0.31% (153) |
| Movers following through | fading: +2.44% (215) · running: +0.60% (201) |
| VIX | <20: +0.86% (235) · 20-30: +2.85% (149) · 30+: +0.64% (32) |
| S&P trend | up: +1.65% (302) · down: +1.31% (114) |
| S&P volatility vs normal | quiet: +2.06% (132) · normal: +2.12% (202) · stormy: -0.67% (82) |

### buyback_shrink_long (small): FAIL, +1.55% over 1054 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.55% (498) · normal: +1.74% (500) · hot: -0.14% (56) |
| 20%+ movers (group heat) | cold: +1.54% (259) · normal: +1.14% (617) · hot: +2.98% (178) |
| Movers following through | fading: +3.30% (448) · running: +0.25% (606) |
| VIX | <20: +1.20% (684) · 20-30: +1.12% (311) · 30+: +7.83% (59) |
| S&P trend | up: +0.89% (860) · down: +4.45% (194) |
| S&P volatility vs normal | quiet: +2.79% (371) · normal: +0.43% (563) · stormy: +2.98% (120) |

### crash_odds_realfee_cap_short (small): FAIL, +1.54% over 433 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.73% (80) · normal: +3.27% (140) · hot: -1.55% (213) |
| 20%+ movers (group heat) | cold: +0.04% (115) · normal: +1.67% (215) · hot: +2.94% (103) |
| Movers following through | fading: +2.47% (236) · running: +0.42% (197) |
| VIX | <20: +3.24% (261) · 20-30: -0.73% (152) · 30+: -3.36% (20*) |
| S&P trend | up: +3.36% (344) · down: -5.52% (89) |
| S&P volatility vs normal | quiet: +4.33% (152) · normal: +1.01% (222) · stormy: -3.65% (59) |

### debt_paydown_long (main): FAIL, +1.53% over 990 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.28% (434) · normal: +0.00% (472) · hot: +5.36% (76) |
| 20%+ movers (group heat) | cold: +2.90% (121) · normal: +1.07% (638) · hot: +2.08% (231) |
| Movers following through | fading: +1.71% (549) · running: +1.31% (441) |
| VIX | <20: +0.90% (626) · 20-30: +3.62% (285) · 30+: -0.96% (79) |
| S&P trend | up: +1.37% (810) · down: +2.26% (180) |
| S&P volatility vs normal | quiet: +3.02% (390) · normal: +0.65% (480) · stormy: +0.21% (120) |

### sp500_candidate_long (small): FAIL, +1.49% over 320 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.08% (130) · normal: +0.91% (172) · hot: +3.06% (15*) |
| 20%+ movers (group heat) | cold: -0.63% (20*) · normal: -0.29% (200) · hot: +5.48% (100) |
| Movers following through | fading: +2.37% (210) · running: -0.18% (110) |
| VIX | <20: -0.00% (200) · 20-30: +2.15% (90) · 30+: +9.49% (30) |
| S&P trend | up: +2.16% (270) · down: -2.13% (50) |
| S&P volatility vs normal | quiet: +1.16% (110) · normal: +2.16% (180) · stormy: -1.27% (30) |

### inplay_crash_short (main): FAIL, +1.47% over 644 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.41% (157) · normal: +0.46% (285) · hot: +2.93% (202) |
| 20%+ movers (group heat) | cold: -0.14% (190) · normal: +1.70% (321) · hot: +3.19% (133) |
| Movers following through | fading: +1.79% (337) · running: +1.11% (307) |
| VIX | <20: +2.10% (382) · 20-30: +0.43% (221) · 30+: +1.11% (41) |
| S&P trend | up: +1.83% (492) · down: +0.28% (152) |
| S&P volatility vs normal | quiet: +2.11% (210) · normal: +0.87% (344) · stormy: +2.24% (90) |

### book_to_market_long (small): FAIL, +1.46% over 1387 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (594) · normal: +1.05% (671) · hot: +3.91% (93) |
| 20%+ movers (group heat) | cold: -1.72% (165) · normal: +1.32% (910) · hot: +3.54% (312) |
| Movers following through | fading: +2.14% (763) · running: +0.63% (624) |
| VIX | <20: +1.12% (901) · 20-30: +0.91% (380) · 30+: +6.37% (106) |
| S&P trend | up: +2.01% (1146) · down: -1.17% (241) |
| S&P volatility vs normal | quiet: +3.50% (520) · normal: +0.55% (706) · stormy: -1.13% (161) |

### newsy_month_industry_long (main): FAIL, +1.44% over 1261 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.46% (589) · normal: +1.60% (593) · hot: +1.16% (69) |
| 20%+ movers (group heat) | cold: +2.83% (128) · normal: +0.93% (859) · hot: +2.40% (274) |
| Movers following through | fading: +0.95% (756) · running: +2.16% (505) |
| VIX | <20: +0.66% (891) · 20-30: +2.60% (293) · 30+: +6.07% (77) |
| S&P trend | up: +1.34% (1104) · down: +2.12% (157) |
| S&P volatility vs normal | quiet: +0.79% (595) · normal: +2.56% (569) · stormy: -1.15% (97) |

### accounts_event_long_book (small): FAIL, +1.42% over 2533 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.01% (653) · normal: +1.70% (1331) · hot: +2.44% (520) |
| 20%+ movers (group heat) | cold: +1.15% (86) · normal: +2.44% (992) · hot: +0.75% (1455) |
| Movers following through | fading: +2.12% (1547) · running: +0.34% (986) |
| VIX | <20: +0.65% (1660) · 20-30: +2.52% (769) · 30+: +5.73% (104) |
| S&P trend | up: +1.64% (1982) · down: +0.66% (551) |
| S&P volatility vs normal | quiet: -1.05% (986) · normal: +2.37% (1277) · stormy: +5.99% (270) |

### insider_sell_cluster_allyears_short (main): FAIL, +1.42% over 652 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.03% (268) · normal: +2.93% (269) · hot: +0.97% (108) |
| 20%+ movers (group heat) | cold: -3.53% (61) · normal: +1.56% (287) · hot: +2.29% (304) |
| Movers following through | fading: +2.07% (353) · running: +0.65% (299) |
| VIX | <20: +2.36% (382) · 20-30: +0.75% (238) · 30+: -4.69% (32) |
| S&P trend | up: +1.29% (556) · down: +2.19% (96) |
| S&P volatility vs normal | quiet: +0.65% (374) · normal: +3.24% (242) · stormy: -2.78% (36) |

### peer_surprise_long (main): FAIL, +1.42% over 2652 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.08% (989) · normal: +1.47% (1364) · hot: +2.44% (263) |
| 20%+ movers (group heat) | cold: +4.16% (160) · normal: +1.82% (1301) · hot: +0.62% (1191) |
| Movers following through | fading: +1.88% (1475) · running: +0.85% (1177) |
| VIX | <20: +1.23% (1755) · 20-30: +1.32% (679) · 30+: +3.30% (218) |
| S&P trend | up: +1.34% (2111) · down: +1.75% (541) |
| S&P volatility vs normal | quiet: +0.13% (951) · normal: +2.09% (1306) · stormy: +2.32% (395) |

### momentum_acceleration_long (small): FAIL, +1.39% over 1149 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.39% (578) · normal: +2.42% (481) · hot: +2.35% (90) |
| 20%+ movers (group heat) | cold: +0.83% (236) · normal: +2.09% (775) · hot: -1.57% (138) |
| Movers following through | fading: +4.53% (575) · running: -1.75% (574) |
| VIX | <20: -2.69% (694) · 20-30: +11.66% (347) · 30+: -5.36% (108) |
| S&P trend | up: -0.86% (911) · down: +10.02% (238) |
| S&P volatility vs normal | quiet: +0.96% (479) · normal: -2.37% (522) · stormy: +16.09% (148) |

### premarket_gap_fade_intraday_short (main): FAIL, +1.37% over 146 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.71% (44) · normal: -1.39% (55) · hot: +5.13% (42) |
| 20%+ movers (group heat) | cold: -0.09% (15*) · normal: +0.09% (48) · hot: +2.37% (83) |
| Movers following through | fading: +1.77% (65) · running: +1.05% (81) |
| VIX | <20: +0.74% (65) · 20-30: +1.23% (60) · 30+: +3.70% (21*) |
| S&P trend | up: +1.34% (139) · down: +1.86% (7*) |
| S&P volatility vs normal | quiet: +1.68% (101) · normal: +1.87% (36) · stormy: -4.20% (9*) |

### gap_hold_follow_noholiday_long (small): FAIL, +1.32% over 80 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.47% (1*) · normal: -10.54% (1*) · hot: +1.78% (77) |
| 20%+ movers (group heat) | cold: -5.48% (4*) · normal: +5.32% (40) · hot: -2.36% (36) |
| Movers following through | fading: n/a (0) · running: +1.32% (80) |
| VIX | <20: +3.66% (45) · 20-30: -1.15% (33) · 30+: -10.51% (2*) |
| S&P trend | up: +2.82% (53) · down: -1.61% (27*) |
| S&P volatility vs normal | quiet: +5.81% (27*) · normal: -0.17% (37) · stormy: -2.80% (16*) |

### short_capitulation_long (main): FAIL, +1.31% over 2029 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.64% (417) · normal: +1.55% (1046) · hot: +2.02% (468) |
| 20%+ movers (group heat) | cold: +2.29% (813) · normal: +0.93% (871) · hot: -0.06% (345) |
| Movers following through | fading: +1.73% (1451) · running: +0.24% (578) |
| VIX | <20: -1.71% (699) · 20-30: +1.74% (824) · 30+: +4.76% (506) |
| S&P trend | up: +0.19% (1242) · down: +3.06% (787) |
| S&P volatility vs normal | quiet: +0.60% (500) · normal: +0.31% (974) · stormy: +3.69% (555) |

### industry_momentum_long (small): FAIL, +1.28% over 864 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.78% (394) · normal: +1.46% (428) · hot: +4.11% (42) |
| 20%+ movers (group heat) | cold: +7.54% (129) · normal: +0.17% (518) · hot: +0.19% (217) |
| Movers following through | fading: +1.66% (537) · running: +0.65% (327) |
| VIX | <20: -1.61% (492) · 20-30: +5.23% (283) · 30+: +4.70% (89) |
| S&P trend | up: +0.42% (696) · down: +4.84% (168) |
| S&P volatility vs normal | quiet: +0.96% (328) · normal: +1.35% (438) · stormy: +2.05% (98) |

### piotroski_long (main): FAIL, +1.27% over 465 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.77% (193) · normal: +0.64% (236) · hot: +2.44% (35) |
| 20%+ movers (group heat) | cold: +0.15% (57) · normal: +0.63% (282) · hot: +3.23% (126) |
| Movers following through | fading: +1.32% (287) · running: +1.20% (178) |
| VIX | <20: +0.67% (280) · 20-30: +1.00% (150) · 30+: +7.26% (35) |
| S&P trend | up: +1.44% (371) · down: +0.61% (94) |
| S&P volatility vs normal | quiet: +1.97% (165) · normal: +1.32% (239) · stormy: -0.80% (61) |

### strategy_switch_v14 (small): FAIL, +1.27% over 2603 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.10% (472) · normal: +2.10% (979) · hot: -0.31% (1086) |
| 20%+ movers (group heat) | cold: +0.55% (765) · normal: +1.97% (1172) · hot: +0.87% (666) |
| Movers following through | fading: +2.04% (1324) · running: +0.48% (1279) |
| VIX | <20: +1.72% (1583) · 20-30: +0.28% (876) · 30+: +2.38% (144) |
| S&P trend | up: +1.48% (2069) · down: +0.44% (534) |
| S&P volatility vs normal | quiet: +1.05% (938) · normal: +1.51% (1328) · stormy: +0.94% (337) |

### strategy_switch_v14 (main): FAIL, +1.26% over 2605 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.61% (467) · normal: +2.15% (966) · hot: -0.05% (1107) |
| 20%+ movers (group heat) | cold: +0.72% (765) · normal: +2.01% (1174) · hot: +0.57% (666) |
| Movers following through | fading: +1.96% (1325) · running: +0.54% (1280) |
| VIX | <20: +1.70% (1583) · 20-30: +0.27% (878) · 30+: +2.54% (144) |
| S&P trend | up: +1.46% (2071) · down: +0.49% (534) |
| S&P volatility vs normal | quiet: +1.14% (939) · normal: +1.38% (1329) · stormy: +1.15% (337) |

### rs_crash_day_long (small): FAIL, +1.24% over 384 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (75) · normal: +1.17% (200) · hot: +2.35% (99) |
| 20%+ movers (group heat) | cold: +3.20% (118) · normal: +0.73% (170) · hot: -0.26% (96) |
| Movers following through | fading: +0.75% (190) · running: +1.73% (194) |
| VIX | <20: -11.92% (10*) · 20-30: +1.74% (176) · 30+: +1.46% (198) |
| S&P trend | up: -0.25% (159) · down: +2.29% (225) |
| S&P volatility vs normal | quiet: -1.51% (79) · normal: +0.86% (140) · stormy: +2.88% (165) |

### first_new_high_long (main): FAIL, +1.23% over 470 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.06% (48) · normal: +2.53% (193) · hot: -0.05% (229) |
| 20%+ movers (group heat) | cold: -0.40% (78) · normal: +2.95% (218) · hot: -0.20% (174) |
| Movers following through | fading: +2.89% (228) · running: -0.34% (242) |
| VIX | <20: +1.47% (357) · 20-30: +0.84% (106) · 30+: -5.50% (7*) |
| S&P trend | up: +1.49% (438) · down: -2.33% (32) |
| S&P volatility vs normal | quiet: +1.32% (216) · normal: +1.55% (228) · stormy: -2.44% (26*) |

### earnings_acceleration_long (small): FAIL, +1.22% over 1718 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.30% (504) · normal: +0.64% (884) · hot: +2.70% (318) |
| 20%+ movers (group heat) | cold: +2.16% (73) · normal: +2.36% (630) · hot: +0.43% (1015) |
| Movers following through | fading: +1.62% (1087) · running: +0.51% (631) |
| VIX | <20: +1.15% (1092) · 20-30: +0.97% (578) · 30+: +5.68% (48) |
| S&P trend | up: +1.63% (1337) · down: -0.25% (381) |
| S&P volatility vs normal | quiet: +0.45% (694) · normal: +1.56% (882) · stormy: +2.82% (142) |

### sp500_candidate_long (main): FAIL, +1.18% over 400 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.73% (156) · normal: +1.54% (200) · hot: +1.09% (44) |
| 20%+ movers (group heat) | cold: +0.62% (40) · normal: +0.24% (260) · hot: +3.83% (100) |
| Movers following through | fading: +1.43% (220) · running: +0.86% (180) |
| VIX | <20: -0.12% (240) · 20-30: +3.91% (120) · 30+: +0.73% (40) |
| S&P trend | up: +1.52% (320) · down: -0.21% (80) |
| S&P volatility vs normal | quiet: +0.91% (140) · normal: +1.62% (220) · stormy: -0.35% (40) |

### insider_buyback_book_long (main): FAIL, +1.17% over 3238 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.60% (901) · normal: +1.07% (1675) · hot: +0.96% (642) |
| 20%+ movers (group heat) | cold: +1.68% (776) · normal: +0.72% (1709) · hot: +1.65% (753) |
| Movers following through | fading: +1.49% (1636) · running: +0.85% (1602) |
| VIX | <20: +0.93% (1916) · 20-30: +0.61% (1072) · 30+: +5.41% (250) |
| S&P trend | up: +1.00% (2430) · down: +1.68% (808) |
| S&P volatility vs normal | quiet: +1.49% (1045) · normal: +0.81% (1635) · stormy: +1.61% (558) |

### insider_buyback_book_long (small): FAIL, +1.17% over 3238 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.60% (901) · normal: +1.07% (1675) · hot: +0.96% (642) |
| 20%+ movers (group heat) | cold: +1.68% (776) · normal: +0.72% (1709) · hot: +1.65% (753) |
| Movers following through | fading: +1.49% (1636) · running: +0.85% (1602) |
| VIX | <20: +0.93% (1916) · 20-30: +0.61% (1072) · 30+: +5.41% (250) |
| S&P trend | up: +1.00% (2430) · down: +1.68% (808) |
| S&P volatility vs normal | quiet: +1.49% (1045) · normal: +0.81% (1635) · stormy: +1.61% (558) |

### piotroski_long (small): FAIL, +1.16% over 562 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.21% (297) · normal: +0.44% (228) · hot: -2.90% (34) |
| 20%+ movers (group heat) | cold: +2.08% (50) · normal: +0.16% (373) · hot: +3.50% (139) |
| Movers following through | fading: +1.36% (323) · running: +0.88% (239) |
| VIX | <20: +0.10% (366) · 20-30: +2.43% (154) · 30+: +5.73% (42) |
| S&P trend | up: +1.01% (490) · down: +2.12% (72) |
| S&P volatility vs normal | quiet: +0.53% (278) · normal: +1.93% (245) · stormy: +0.75% (39) |

### insider_sell_silence_long (main): FAIL, +1.14% over 4615 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.51% (1985) · normal: +1.06% (2352) · hot: -0.77% (275) |
| 20%+ movers (group heat) | cold: -0.40% (611) · normal: +1.12% (3061) · hot: +2.19% (943) |
| Movers following through | fading: +1.15% (2542) · running: +1.12% (2073) |
| VIX | <20: +0.75% (2769) · 20-30: +2.55% (1426) · 30+: -1.10% (420) |
| S&P trend | up: +1.38% (3570) · down: +0.29% (1045) |
| S&P volatility vs normal | quiet: +2.86% (1677) · normal: +0.22% (2236) · stormy: -0.05% (702) |

### deferred_revenue_growth_long (main): FAIL, +1.13% over 440 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.63% (222) · normal: +2.49% (181) · hot: -8.09% (33) |
| 20%+ movers (group heat) | cold: +6.11% (37) · normal: +3.19% (280) · hot: -5.06% (123) |
| Movers following through | fading: +0.60% (280) · running: +2.06% (160) |
| VIX | <20: -0.61% (286) · 20-30: +8.65% (128) · 30+: -16.87% (26*) |
| S&P trend | up: -0.38% (361) · down: +8.00% (79) |
| S&P volatility vs normal | quiet: -0.84% (161) · normal: +0.42% (221) · stormy: +9.27% (58) |

### offering_gapdown_short (small): FAIL, +1.11% over 220 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.22% (18*) · normal: +0.00% (101) · hot: +1.83% (101) |
| 20%+ movers (group heat) | cold: -0.84% (29*) · normal: +0.25% (106) · hot: +2.84% (85) |
| Movers following through | fading: +0.71% (124) · running: +1.62% (96) |
| VIX | <20: +1.23% (143) · 20-30: +2.00% (67) · 30+: -6.64% (10*) |
| S&P trend | up: +1.29% (187) · down: +0.10% (33) |
| S&P volatility vs normal | quiet: +0.37% (102) · normal: +2.53% (102) · stormy: -3.27% (16*) |

### organisation_capital_long (main): FAIL, +1.08% over 938 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.70% (456) · normal: -0.13% (413) · hot: +5.67% (64) |
| 20%+ movers (group heat) | cold: -2.21% (98) · normal: +0.89% (632) · hot: +3.24% (208) |
| Movers following through | fading: +1.94% (503) · running: +0.09% (435) |
| VIX | <20: +0.31% (588) · 20-30: +3.03% (270) · 30+: +0.24% (80) |
| S&P trend | up: +0.96% (779) · down: +1.69% (159) |
| S&P volatility vs normal | quiet: +3.95% (348) · normal: -0.66% (484) · stormy: -0.35% (106) |

### long_term_reversal_long (small): FAIL, +1.04% over 771 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.19% (430) · normal: +3.10% (300) · hot: -1.07% (41) |
| 20%+ movers (group heat) | cold: +4.46% (162) · normal: +0.35% (486) · hot: -0.73% (123) |
| Movers following through | fading: +1.36% (330) · running: +0.80% (441) |
| VIX | <20: -1.30% (555) · 20-30: +6.69% (201) · 30+: +11.96% (15*) |
| S&P trend | up: +0.15% (674) · down: +7.25% (97) |
| S&P volatility vs normal | quiet: +2.01% (274) · normal: -0.03% (445) · stormy: +5.06% (52) |

### residual_momentum_long (main): FAIL, +1.04% over 693 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.83% (219) · normal: +0.23% (395) · hot: +0.13% (79) |
| 20%+ movers (group heat) | cold: +0.58% (102) · normal: +1.40% (434) · hot: +0.33% (157) |
| Movers following through | fading: +1.05% (423) · running: +1.03% (270) |
| VIX | <20: +0.01% (398) · 20-30: +3.84% (230) · 30+: -2.56% (65) |
| S&P trend | up: +0.43% (498) · down: +2.59% (195) |
| S&P volatility vs normal | quiet: +2.83% (206) · normal: -0.75% (353) · stormy: +2.99% (134) |

### low_vol_long (main): FAIL, +1.03% over 1465 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.74% (858) · normal: +1.51% (567) · hot: +0.11% (39) |
| 20%+ movers (group heat) | cold: +2.06% (507) · normal: +0.32% (632) · hot: +0.82% (326) |
| Movers following through | fading: +1.29% (726) · running: +0.79% (739) |
| VIX | <20: +0.77% (945) · 20-30: +0.94% (411) · 30+: +3.69% (109) |
| S&P trend | up: +1.16% (1171) · down: +0.54% (294) |
| S&P volatility vs normal | quiet: +0.84% (539) · normal: +1.05% (748) · stormy: +1.55% (178) |

### residual_momentum_long (small): FAIL, +1.03% over 1089 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.03% (476) · normal: +0.30% (551) · hot: -0.17% (62) |
| 20%+ movers (group heat) | cold: +7.23% (109) · normal: +1.26% (725) · hot: -2.27% (255) |
| Movers following through | fading: +1.69% (668) · running: -0.03% (421) |
| VIX | <20: -1.06% (666) · 20-30: +5.15% (326) · 30+: +1.53% (97) |
| S&P trend | up: +0.73% (880) · down: +2.27% (209) |
| S&P volatility vs normal | quiet: +0.86% (482) · normal: +1.20% (478) · stormy: +1.02% (129) |

### spike_raise_short (main): FAIL, +1.01% over 46 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.46% (5*) · normal: +11.75% (8*) · hot: -1.67% (33) |
| 20%+ movers (group heat) | cold: -5.08% (4*) · normal: -4.21% (22*) · hot: +7.96% (20*) |
| Movers following through | fading: +0.21% (16*) · running: +1.43% (30) |
| VIX | <20: +3.01% (34) · 20-30: -4.79% (9*) · 30+: -4.33% (3*) |
| S&P trend | up: +2.14% (39) · down: -5.30% (7*) |
| S&P volatility vs normal | quiet: +3.41% (18*) · normal: +1.75% (22*) · stormy: -8.91% (6*) |

### operating_leverage_long (main): FAIL, +0.99% over 668 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.27% (286) · normal: +0.80% (333) · hot: +0.97% (45) |
| 20%+ movers (group heat) | cold: -2.06% (65) · normal: +1.57% (477) · hot: +0.35% (126) |
| Movers following through | fading: +1.17% (322) · running: +0.81% (346) |
| VIX | <20: +0.72% (415) · 20-30: +0.26% (201) · 30+: +5.98% (52) |
| S&P trend | up: +0.61% (516) · down: +2.26% (152) |
| S&P volatility vs normal | quiet: +1.83% (251) · normal: +0.52% (315) · stormy: +0.35% (102) |

### typical_firm_long (main): FAIL, +0.98% over 501 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.64% (241) · normal: +1.18% (247) · hot: +3.69% (13*) |
| 20%+ movers (group heat) | cold: -0.57% (60) · normal: +1.11% (311) · hot: +1.40% (130) |
| Movers following through | fading: +0.83% (305) · running: +1.23% (196) |
| VIX | <20: +0.02% (304) · 20-30: +1.85% (157) · 30+: +4.90% (40) |
| S&P trend | up: +0.83% (403) · down: +1.62% (98) |
| S&P volatility vs normal | quiet: +1.06% (182) · normal: +0.98% (255) · stormy: +0.80% (64) |

### newsy_month_industry_long (small): FAIL, +0.97% over 1267 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.19% (562) · normal: +1.76% (613) · hot: -2.84% (51) |
| 20%+ movers (group heat) | cold: +1.33% (173) · normal: +0.78% (854) · hot: +1.41% (240) |
| Movers following through | fading: +0.20% (701) · running: +1.93% (566) |
| VIX | <20: +0.02% (852) · 20-30: +2.37% (317) · 30+: +4.76% (98) |
| S&P trend | up: +0.64% (1048) · down: +2.58% (219) |
| S&P volatility vs normal | quiet: +0.93% (538) · normal: +1.38% (601) · stormy: -0.78% (128) |

### premarket_gap_fade_intraday_short (small): FAIL, +0.93% over 132 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.81% (31) · normal: +3.74% (49) · hot: -0.81% (46) |
| 20%+ movers (group heat) | cold: -5.28% (21*) · normal: +1.36% (67) · hot: +3.23% (44) |
| Movers following through | fading: -0.52% (60) · running: +2.13% (72) |
| VIX | <20: -0.99% (86) · 20-30: +4.65% (40) · 30+: +3.54% (6*) |
| S&P trend | up: +0.34% (115) · down: +4.91% (17*) |
| S&P volatility vs normal | quiet: +2.35% (52) · normal: -1.30% (67) · stormy: +6.72% (13*) |

### earnings_yield_long (small): FAIL, +0.92% over 1073 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.29% (506) · normal: +0.46% (497) · hot: -7.01% (58) |
| 20%+ movers (group heat) | cold: +0.65% (118) · normal: +0.90% (681) · hot: +1.09% (274) |
| Movers following through | fading: +1.14% (633) · running: +0.61% (440) |
| VIX | <20: +0.34% (661) · 20-30: +1.92% (321) · 30+: +1.61% (91) |
| S&P trend | up: +1.17% (904) · down: -0.40% (169) |
| S&P volatility vs normal | quiet: +0.78% (419) · normal: +1.29% (549) · stormy: -0.48% (105) |

### peer_surprise_long (small): FAIL, +0.91% over 2410 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.83% (1000) · normal: +1.55% (1118) · hot: -0.41% (188) |
| 20%+ movers (group heat) | cold: +1.68% (135) · normal: +1.20% (1172) · hot: +0.51% (1103) |
| Movers following through | fading: +1.33% (1316) · running: +0.40% (1094) |
| VIX | <20: +0.54% (1599) · 20-30: +1.13% (618) · 30+: +3.33% (193) |
| S&P trend | up: +0.67% (1907) · down: +1.83% (503) |
| S&P volatility vs normal | quiet: +0.60% (849) · normal: +0.45% (1203) · stormy: +3.19% (358) |

### margin_trough_long (main): FAIL, +0.90% over 635 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.20% (284) · normal: +0.57% (310) · hot: -5.22% (37) |
| 20%+ movers (group heat) | cold: -0.76% (86) · normal: +1.33% (393) · hot: +0.74% (156) |
| Movers following through | fading: +0.86% (365) · running: +0.96% (270) |
| VIX | <20: +0.98% (388) · 20-30: +1.75% (195) · 30+: -2.87% (52) |
| S&P trend | up: +1.16% (509) · down: -0.12% (126) |
| S&P volatility vs normal | quiet: +1.88% (249) · normal: +0.59% (307) · stormy: -0.96% (79) |

### forward_split_long (main): FAIL, +0.87% over 83 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.27% (27*) · normal: +1.03% (49) · hot: -5.67% (7*) |
| 20%+ movers (group heat) | cold: +4.07% (24*) · normal: +0.40% (40) · hot: -2.18% (19*) |
| Movers following through | fading: +2.77% (47) · running: -1.62% (36) |
| VIX | <20: -0.25% (49) · 20-30: +2.04% (32) · 30+: +9.35% (2*) |
| S&P trend | up: -0.14% (67) · down: +5.09% (16*) |
| S&P volatility vs normal | quiet: -2.57% (28*) · normal: +1.87% (45) · stormy: +5.99% (10*) |

### steady_cashflow_long (main): FAIL, +0.86% over 1148 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.87% (417) · normal: +0.92% (657) · hot: +0.69% (70) |
| 20%+ movers (group heat) | cold: -0.04% (155) · normal: +0.18% (727) · hot: +3.22% (266) |
| Movers following through | fading: +0.09% (674) · running: +1.94% (474) |
| VIX | <20: +0.49% (678) · 20-30: +0.74% (390) · 30+: +4.50% (80) |
| S&P trend | up: +0.97% (868) · down: +0.50% (280) |
| S&P volatility vs normal | quiet: +0.77% (341) · normal: +1.50% (621) · stormy: -1.14% (186) |

### cash_conversion_cycle_long (main): FAIL, +0.85% over 913 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.34% (390) · normal: -0.04% (453) · hot: -1.63% (66) |
| 20%+ movers (group heat) | cold: +0.97% (87) · normal: +0.15% (622) · hot: +2.92% (204) |
| Movers following through | fading: +1.48% (486) · running: +0.13% (427) |
| VIX | <20: -0.21% (572) · 20-30: +2.28% (256) · 30+: +3.66% (85) |
| S&P trend | up: +1.39% (765) · down: -1.94% (148) |
| S&P volatility vs normal | quiet: +2.85% (337) · normal: +0.33% (472) · stormy: -3.28% (104) |

### operating_leverage_long (small): FAIL, +0.83% over 732 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.24% (365) · normal: -0.46% (317) · hot: +1.17% (47) |
| 20%+ movers (group heat) | cold: +3.93% (63) · normal: +0.74% (508) · hot: -0.08% (161) |
| Movers following through | fading: +2.03% (379) · running: -0.45% (353) |
| VIX | <20: -0.28% (533) · 20-30: +5.44% (169) · 30+: -5.34% (30) |
| S&P trend | up: +0.27% (647) · down: +5.13% (85) |
| S&P volatility vs normal | quiet: +0.66% (315) · normal: +0.26% (359) · stormy: +5.30% (58) |

### turn_of_month_momentum_long (small): FAIL, +0.82% over 1642 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.98% (795) · normal: +0.13% (719) · hot: -2.45% (128) |
| 20%+ movers (group heat) | cold: -0.35% (468) · normal: +0.86% (894) · hot: +2.66% (280) |
| Movers following through | fading: +0.31% (672) · running: +1.18% (970) |
| VIX | <20: +0.36% (1077) · 20-30: +0.82% (508) · 30+: +9.66% (57) |
| S&P trend | up: +0.48% (1273) · down: +2.00% (369) |
| S&P volatility vs normal | quiet: +1.18% (543) · normal: +0.44% (878) · stormy: +1.47% (221) |

### order_book_growth_long (main): FAIL, +0.82% over 1130 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.37% (551) · normal: -0.75% (509) · hot: +0.72% (68) |
| 20%+ movers (group heat) | cold: +2.37% (113) · normal: +0.23% (740) · hot: +1.75% (277) |
| Movers following through | fading: -0.95% (657) · running: +3.27% (473) |
| VIX | <20: +0.83% (692) · 20-30: +2.91% (366) · 30+: -9.88% (72) |
| S&P trend | up: +0.36% (930) · down: +2.96% (200) |
| S&P volatility vs normal | quiet: +0.51% (371) · normal: +1.09% (629) · stormy: +0.40% (130) |

### lev_etf_panic_long (main): FAIL, +0.77% over 94 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.72% (3*) · normal: -3.32% (52) · hot: +6.35% (34) |
| 20%+ movers (group heat) | cold: +3.66% (35) · normal: -1.33% (50) · hot: +1.17% (9*) |
| Movers following through | fading: -0.12% (72) · running: +3.67% (22*) |
| VIX | <20: -6.45% (22*) · 20-30: -0.08% (41) · 30+: +7.02% (31) |
| S&P trend | up: -0.65% (51) · down: +2.46% (43) |
| S&P volatility vs normal | quiet: -0.12% (6*) · normal: -2.66% (38) · stormy: +3.48% (50) |

### dividend_raise_long (small): FAIL, +0.74% over 1013 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.69% (398) · normal: +0.96% (559) · hot: -0.94% (55) |
| 20%+ movers (group heat) | cold: -0.19% (111) · normal: -0.05% (663) · hot: +3.37% (239) |
| Movers following through | fading: +1.07% (540) · running: +0.36% (473) |
| VIX | <20: -0.02% (631) · 20-30: +1.92% (303) · 30+: +2.25% (79) |
| S&P trend | up: +0.86% (824) · down: +0.20% (189) |
| S&P volatility vs normal | quiet: +0.88% (362) · normal: +0.75% (538) · stormy: +0.25% (113) |

### turn_of_month_momentum_long (main): FAIL, +0.72% over 1630 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.35% (761) · normal: -0.74% (729) · hot: -0.46% (140) |
| 20%+ movers (group heat) | cold: -0.82% (469) · normal: +1.18% (884) · hot: +1.87% (277) |
| Movers following through | fading: +0.94% (664) · running: +0.57% (966) |
| VIX | <20: +0.31% (1077) · 20-30: +1.23% (497) · 30+: +4.12% (56) |
| S&P trend | up: +0.32% (1265) · down: +2.11% (365) |
| S&P volatility vs normal | quiet: +0.59% (514) · normal: +0.94% (896) · stormy: +0.17% (220) |

### sp500_deletion_long (main): FAIL, +0.70% over 51 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.08% (18*) · normal: +2.86% (26*) · hot: -11.14% (5*) |
| 20%+ movers (group heat) | cold: -1.49% (13*) · normal: +1.85% (25*) · hot: +0.68% (13*) |
| Movers following through | fading: +2.13% (34) · running: -2.16% (17*) |
| VIX | <20: +1.28% (39) · 20-30: +0.43% (9*) · 30+: -6.00% (3*) |
| S&P trend | up: +0.70% (45) · down: +0.67% (6*) |
| S&P volatility vs normal | quiet: -2.79% (16*) · normal: +4.60% (25*) · stormy: -3.48% (10*) |

### insider_sell_silence_long (small): FAIL, +0.69% over 2158 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.10% (1000) · normal: +0.48% (1069) · hot: -1.03% (88) |
| 20%+ movers (group heat) | cold: -1.43% (320) · normal: +1.12% (1450) · hot: +0.85% (388) |
| Movers following through | fading: -1.15% (1108) · running: +2.64% (1050) |
| VIX | <20: +0.85% (1333) · 20-30: +1.34% (632) · 30+: -2.52% (193) |
| S&P trend | up: +0.76% (1687) · down: +0.48% (471) |
| S&P volatility vs normal | quiet: +1.39% (767) · normal: +0.40% (1101) · stormy: -0.03% (290) |

### inplay_crash_short (small): FAIL, +0.69% over 754 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.10% (158) · normal: -0.02% (285) · hot: +0.61% (310) |
| 20%+ movers (group heat) | cold: -0.99% (244) · normal: +0.61% (358) · hot: +3.60% (152) |
| Movers following through | fading: +1.26% (401) · running: +0.05% (353) |
| VIX | <20: +1.12% (448) · 20-30: +0.04% (257) · 30+: +0.21% (49) |
| S&P trend | up: +1.17% (572) · down: -0.80% (182) |
| S&P volatility vs normal | quiet: +2.03% (260) · normal: +0.05% (389) · stormy: -0.24% (105) |

### earnings_season_long (small): FAIL, +0.68% over 449 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.99% (220) · normal: +0.13% (212) · hot: +3.39% (16*) |
| 20%+ movers (group heat) | cold: +1.86% (102) · normal: +1.27% (232) · hot: -1.58% (115) |
| Movers following through | fading: +1.02% (220) · running: +0.35% (229) |
| VIX | <20: +0.27% (255) · 20-30: +1.23% (158) · 30+: +1.10% (36) |
| S&P trend | up: +0.49% (342) · down: +1.28% (107) |
| S&P volatility vs normal | quiet: +0.34% (143) · normal: +0.32% (261) · stormy: +3.80% (45) |

### dividend_initiation_long (main): FAIL, +0.66% over 157 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.42% (63) · normal: -0.65% (79) · hot: +4.42% (15*) |
| 20%+ movers (group heat) | cold: +1.45% (40) · normal: +2.25% (86) · hot: -4.74% (31) |
| Movers following through | fading: +1.68% (75) · running: -0.26% (82) |
| VIX | <20: +0.21% (88) · 20-30: +1.40% (56) · 30+: +0.54% (13*) |
| S&P trend | up: +0.59% (115) · down: +0.87% (42) |
| S&P volatility vs normal | quiet: -0.36% (50) · normal: +2.19% (79) · stormy: -1.81% (28*) |

### si_breakout_long (main): FAIL, +0.65% over 603 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.99% (86) · normal: -0.57% (268) · hot: +1.83% (245) |
| 20%+ movers (group heat) | cold: +5.87% (75) · normal: -0.91% (259) · hot: +0.70% (269) |
| Movers following through | fading: -0.86% (261) · running: +1.80% (342) |
| VIX | <20: -0.70% (418) · 20-30: +4.55% (170) · 30+: -5.89% (15*) |
| S&P trend | up: +0.71% (563) · down: -0.23% (40) |
| S&P volatility vs normal | quiet: +2.24% (312) · normal: -0.32% (261) · stormy: -7.43% (30) |

### shelf_takedown_absorbed_long (main): FAIL, +0.62% over 1503 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.29% (497) · normal: +0.22% (801) · hot: +0.55% (205) |
| 20%+ movers (group heat) | cold: +0.74% (271) · normal: +0.26% (756) · hot: +1.11% (476) |
| Movers following through | fading: +0.77% (769) · running: +0.46% (734) |
| VIX | <20: +0.26% (1011) · 20-30: +1.13% (453) · 30+: +3.98% (39) |
| S&P trend | up: +0.71% (1272) · down: +0.13% (231) |
| S&P volatility vs normal | quiet: +0.39% (585) · normal: +1.00% (743) · stormy: -0.27% (175) |

### results_volume_long (main): FAIL, +0.57% over 5645 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.88% (372) · normal: +0.23% (2314) · hot: +0.65% (2902) |
| 20%+ movers (group heat) | cold: +2.45% (559) · normal: +0.49% (2753) · hot: +0.22% (2333) |
| Movers following through | fading: +0.69% (3271) · running: +0.41% (2374) |
| VIX | <20: -0.17% (3736) · 20-30: +1.38% (1648) · 30+: +6.15% (261) |
| S&P trend | up: +0.13% (4621) · down: +2.59% (1024) |
| S&P volatility vs normal | quiet: -0.48% (1624) · normal: +0.76% (3261) · stormy: +2.01% (760) |

### crash_reclaim_long (main): FAIL, +0.57% over 139 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.33% (20*) · normal: -0.40% (79) · hot: +3.42% (40) |
| 20%+ movers (group heat) | cold: -6.85% (26*) · normal: +3.85% (62) · hot: +0.36% (51) |
| Movers following through | fading: +2.90% (59) · running: -1.15% (80) |
| VIX | <20: +0.56% (74) · 20-30: +1.22% (59) · 30+: -5.77% (6*) |
| S&P trend | up: +0.35% (82) · down: +0.88% (57) |
| S&P volatility vs normal | quiet: +0.72% (49) · normal: -0.69% (74) · stormy: +5.93% (16*) |

### opportunistic_insider_buy_long (main): FAIL, +0.56% over 2172 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.14% (438) · normal: +0.19% (1071) · hot: +0.18% (630) |
| 20%+ movers (group heat) | cold: +1.96% (304) · normal: +0.28% (1064) · hot: +0.41% (804) |
| Movers following through | fading: +1.00% (1213) · running: +0.01% (959) |
| VIX | <20: +0.43% (1226) · 20-30: +0.09% (802) · 30+: +4.29% (144) |
| S&P trend | up: +0.69% (1648) · down: +0.18% (524) |
| S&P volatility vs normal | quiet: +0.07% (734) · normal: +1.12% (1036) · stormy: +0.02% (402) |

### new_low_capitulation_long (main): FAIL, +0.56% over 837 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.59% (7*) · normal: -1.42% (162) · hot: +1.06% (668) |
| 20%+ movers (group heat) | cold: +1.40% (231) · normal: +0.21% (405) · hot: +0.28% (201) |
| Movers following through | fading: +0.70% (457) · running: +0.39% (380) |
| VIX | <20: -0.59% (441) · 20-30: +1.00% (300) · 30+: +4.47% (96) |
| S&P trend | up: -0.02% (558) · down: +1.71% (279) |
| S&P volatility vs normal | quiet: -0.46% (203) · normal: +0.49% (460) · stormy: +1.92% (174) |

### quiet_catalyst_long (small): FAIL, +0.56% over 66 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +31.53% (1*) · normal: +3.31% (17*) · hot: -0.85% (46) |
| 20%+ movers (group heat) | cold: +6.26% (10*) · normal: -0.72% (37) · hot: +0.03% (19*) |
| Movers following through | fading: +1.07% (38) · running: -0.14% (28*) |
| VIX | <20: +1.57% (40) · 20-30: -0.79% (24*) · 30+: -3.54% (2*) |
| S&P trend | up: +0.83% (55) · down: -0.81% (11*) |
| S&P volatility vs normal | quiet: +2.88% (26*) · normal: -0.11% (37) · stormy: -11.36% (3*) |

### insider_cluster_allyears_long (main): FAIL, +0.53% over 608 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.31% (123) · normal: +0.98% (291) · hot: -0.20% (178) |
| 20%+ movers (group heat) | cold: +0.67% (104) · normal: +0.32% (336) · hot: +0.86% (168) |
| Movers following through | fading: +1.92% (326) · running: -1.08% (282) |
| VIX | <20: -0.24% (298) · 20-30: +0.98% (263) · 30+: +2.85% (47) |
| S&P trend | up: +0.87% (425) · down: -0.26% (183) |
| S&P volatility vs normal | quiet: +1.18% (211) · normal: +0.38% (274) · stormy: -0.28% (123) |

### tax_loss_rebound_long (main): FAIL, +0.52% over 323 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.42% (129) · normal: +0.89% (180) · hot: -3.22% (14*) |
| 20%+ movers (group heat) | cold: +0.94% (309) · normal: -18.65% (3*) · hot: -6.02% (11*) |
| Movers following through | fading: n/a (0) · running: +0.52% (323) |
| VIX | <20: -7.96% (91) · 20-30: +3.85% (232) · 30+: n/a (0) |
| S&P trend | up: -7.96% (91) · down: +3.85% (232) |
| S&P volatility vs normal | quiet: -18.65% (3*) · normal: +0.70% (320) · stormy: n/a (0) |

### crash_drift_short (small): FAIL, +0.52% over 728 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.32% (7*) · normal: -0.54% (135) · hot: +0.48% (560) |
| 20%+ movers (group heat) | cold: -0.56% (226) · normal: -0.08% (371) · hot: +4.09% (131) |
| Movers following through | fading: +0.90% (369) · running: +0.13% (359) |
| VIX | <20: +2.69% (383) · 20-30: -1.94% (290) · 30+: -1.66% (55) |
| S&P trend | up: +1.87% (476) · down: -2.04% (252) |
| S&P volatility vs normal | quiet: +1.56% (245) · normal: +0.65% (381) · stormy: -2.46% (102) |

### low_skew_long (main): FAIL, +0.50% over 1244 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.22% (544) · normal: +1.49% (477) · hot: -0.92% (223) |
| 20%+ movers (group heat) | cold: +2.55% (263) · normal: -0.21% (813) · hot: +0.73% (168) |
| Movers following through | fading: +0.38% (587) · running: +0.62% (657) |
| VIX | <20: +0.54% (795) · 20-30: +1.61% (339) · 30+: -3.14% (110) |
| S&P trend | up: +0.26% (1005) · down: +1.51% (239) |
| S&P volatility vs normal | quiet: +0.65% (473) · normal: +0.24% (617) · stormy: +1.12% (154) |

### earnings_premium_long (small): FAIL, +0.50% over 12499 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.51% (6045) · normal: +0.40% (5979) · hot: +1.74% (449) |
| 20%+ movers (group heat) | cold: +0.64% (4964) · normal: +0.29% (5327) · hot: +0.68% (2208) |
| Movers following through | fading: +0.13% (6274) · running: +0.87% (6225) |
| VIX | <20: -0.41% (8101) · 20-30: +1.73% (3587) · 30+: +4.13% (811) |
| S&P trend | up: -0.08% (9989) · down: +2.79% (2510) |
| S&P volatility vs normal | quiet: +0.62% (4698) · normal: +0.31% (6847) · stormy: +1.26% (954) |

### default_short (small): FAIL, +0.49% over 15 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.33% (10*) · normal: -3.48% (4*) · hot: +7.99% (1*) |
| 20%+ movers (group heat) | cold: -4.02% (2*) · normal: +0.26% (8*) · hot: +2.66% (5*) |
| Movers following through | fading: -2.97% (5*) · running: +2.22% (10*) |
| VIX | <20: +1.24% (13*) · 20-30: -4.40% (2*) · 30+: n/a (0) |
| S&P trend | up: +0.61% (14*) · down: -1.20% (1*) |
| S&P volatility vs normal | quiet: +2.53% (4*) · normal: -0.25% (11*) · stormy: n/a (0) |

### steady_cashflow_long (small): FAIL, +0.49% over 854 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (387) · normal: +0.50% (410) · hot: +2.47% (40) |
| 20%+ movers (group heat) | cold: -2.45% (119) · normal: +0.17% (515) · hot: +2.82% (220) |
| Movers following through | fading: +0.58% (574) · running: +0.29% (280) |
| VIX | <20: -1.24% (460) · 20-30: +1.24% (294) · 30+: +6.23% (100) |
| S&P trend | up: +0.02% (640) · down: +1.89% (214) |
| S&P volatility vs normal | quiet: +1.10% (304) · normal: +0.37% (408) · stormy: -0.49% (142) |

### friday_results_drift_long (small): FAIL, +0.49% over 492 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.32% (15*) · normal: -0.59% (182) · hot: +1.43% (279) |
| 20%+ movers (group heat) | cold: +1.93% (10*) · normal: +1.48% (224) · hot: -0.43% (258) |
| Movers following through | fading: -0.71% (248) · running: +1.70% (244) |
| VIX | <20: +0.86% (291) · 20-30: -0.82% (187) · 30+: +10.23% (14*) |
| S&P trend | up: +0.63% (351) · down: +0.12% (141) |
| S&P volatility vs normal | quiet: -1.17% (157) · normal: +1.65% (254) · stormy: +0.04% (81) |

### industry_leadlag_long (main): FAIL, +0.48% over 5273 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.11% (1980) · normal: +0.78% (2809) · hot: +0.53% (443) |
| 20%+ movers (group heat) | cold: +0.75% (1032) · normal: +0.22% (2909) · hot: +0.82% (1332) |
| Movers following through | fading: +0.07% (2696) · running: +0.90% (2577) |
| VIX | <20: +0.21% (3471) · 20-30: +0.66% (1621) · 30+: +3.98% (181) |
| S&P trend | up: +0.36% (4111) · down: +0.88% (1162) |
| S&P volatility vs normal | quiet: +0.60% (1825) · normal: +0.38% (2711) · stormy: +0.55% (737) |

### extension_short (main): FAIL, +0.45% over 137 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.01% (6*) · normal: -3.11% (36) · hot: +1.18% (85) |
| 20%+ movers (group heat) | cold: +4.58% (7*) · normal: +2.23% (45) · hot: -0.83% (85) |
| Movers following through | fading: +4.19% (38) · running: -0.98% (99) |
| VIX | <20: +3.31% (85) · 20-30: -6.21% (45) · 30+: +8.55% (7*) |
| S&P trend | up: +0.12% (125) · down: +3.89% (12*) |
| S&P volatility vs normal | quiet: -3.42% (72) · normal: +5.36% (52) · stormy: +2.29% (13*) |

### ipo_breakdown_short (small): FAIL, +0.43% over 263 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.04% (32) · normal: -3.81% (49) · hot: +6.03% (18*) |
| 20%+ movers (group heat) | cold: -1.46% (63) · normal: -0.11% (166) · hot: +6.55% (34) |
| Movers following through | fading: +1.27% (168) · running: -1.06% (95) |
| VIX | <20: +0.58% (164) · 20-30: -0.06% (83) · 30+: +1.46% (16*) |
| S&P trend | up: -0.01% (243) · down: +5.72% (20*) |
| S&P volatility vs normal | quiet: +0.15% (115) · normal: +1.11% (118) · stormy: -1.16% (30) |

### opportunistic_insider_buy_long (small): FAIL, +0.42% over 2006 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.12% (447) · normal: +0.68% (971) · hot: +0.38% (532) |
| 20%+ movers (group heat) | cold: +1.08% (303) · normal: +0.56% (1052) · hot: -0.12% (651) |
| Movers following through | fading: +0.46% (1127) · running: +0.35% (879) |
| VIX | <20: +0.38% (1257) · 20-30: -0.53% (634) · 30+: +5.96% (115) |
| S&P trend | up: +0.64% (1601) · down: -0.45% (405) |
| S&P volatility vs normal | quiet: +0.11% (738) · normal: +1.14% (953) · stormy: -1.07% (315) |

### earnings_premium_long (main): FAIL, +0.41% over 21879 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.38% (10014) · normal: +0.26% (10733) · hot: +2.34% (1119) |
| 20%+ movers (group heat) | cold: +0.55% (8110) · normal: +0.32% (9565) · hot: +0.37% (4204) |
| Movers following through | fading: +0.19% (10781) · running: +0.63% (11098) |
| VIX | <20: -0.19% (14214) · 20-30: +1.26% (6225) · 30+: +2.70% (1440) |
| S&P trend | up: +0.03% (17403) · down: +1.92% (4476) |
| S&P volatility vs normal | quiet: +0.43% (8510) · normal: +0.17% (11294) · stormy: +1.67% (2075) |

### order_book_growth_long (small): FAIL, +0.41% over 832 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.99% (366) · normal: -0.00% (418) · hot: -0.73% (44) |
| 20%+ movers (group heat) | cold: +2.36% (86) · normal: +0.20% (500) · hot: +0.17% (246) |
| Movers following through | fading: -0.31% (551) · running: +1.84% (281) |
| VIX | <20: -0.43% (449) · 20-30: +2.40% (304) · 30+: -2.41% (79) |
| S&P trend | up: +0.01% (638) · down: +1.74% (194) |
| S&P volatility vs normal | quiet: +1.88% (282) · normal: -0.48% (410) · stormy: +0.07% (140) |

### gap_hold_follow_long (small): FAIL, +0.40% over 198 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.47% (1*) · normal: +2.87% (18*) · hot: +0.57% (172) |
| 20%+ movers (group heat) | cold: +3.97% (13*) · normal: +0.86% (100) · hot: -0.68% (85) |
| Movers following through | fading: n/a (0) · running: +0.40% (198) |
| VIX | <20: -0.19% (100) · 20-30: +1.62% (90) · 30+: -5.90% (8*) |
| S&P trend | up: +0.06% (131) · down: +1.08% (67) |
| S&P volatility vs normal | quiet: +2.01% (73) · normal: +0.08% (88) · stormy: -1.99% (37) |

### spike_raise_short (small): FAIL, +0.40% over 84 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.14% (4*) · normal: +6.46% (6*) · hot: -0.61% (70) |
| 20%+ movers (group heat) | cold: +2.04% (8*) · normal: -1.55% (37) · hot: +1.91% (39) |
| Movers following through | fading: +0.25% (30) · running: +0.48% (54) |
| VIX | <20: +0.40% (49) · 20-30: +1.94% (31) · 30+: -11.55% (4*) |
| S&P trend | up: +1.47% (73) · down: -6.69% (11*) |
| S&P volatility vs normal | quiet: +0.98% (40) · normal: +1.23% (35) · stormy: -5.39% (9*) |

### dividend_month_long (main): FAIL, +0.40% over 11677 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.28% (4374) · normal: +0.38% (6327) · hot: +1.06% (976) |
| 20%+ movers (group heat) | cold: +1.23% (1926) · normal: -0.04% (6475) · hot: +0.78% (3276) |
| Movers following through | fading: +0.36% (6432) · running: +0.44% (5245) |
| VIX | <20: +0.16% (7417) · 20-30: +0.40% (3748) · 30+: +3.78% (512) |
| S&P trend | up: +0.50% (9231) · down: +0.02% (2446) |
| S&P volatility vs normal | quiet: +0.22% (4147) · normal: +0.58% (5909) · stormy: +0.18% (1621) |

### typical_firm_long (small): FAIL, +0.39% over 509 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.50% (223) · normal: +0.97% (253) · hot: -4.72% (33) |
| 20%+ movers (group heat) | cold: -0.07% (59) · normal: +0.44% (323) · hot: +0.50% (127) |
| Movers following through | fading: -0.42% (303) · running: +1.59% (206) |
| VIX | <20: -0.58% (316) · 20-30: +1.09% (153) · 30+: +5.44% (40) |
| S&P trend | up: +0.38% (411) · down: +0.46% (98) |
| S&P volatility vs normal | quiet: +0.39% (194) · normal: +1.21% (250) · stormy: -2.75% (65) |

### earnings_season_long (main): FAIL, +0.39% over 379 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.31% (174) · normal: +0.51% (187) · hot: -0.06% (18*) |
| 20%+ movers (group heat) | cold: +2.25% (83) · normal: -0.46% (194) · hot: +0.47% (102) |
| Movers following through | fading: -0.78% (194) · running: +1.61% (185) |
| VIX | <20: -0.08% (223) · 20-30: +0.67% (131) · 30+: +3.07% (25*) |
| S&P trend | up: +0.40% (304) · down: +0.32% (75) |
| S&P volatility vs normal | quiet: +0.05% (124) · normal: +0.65% (212) · stormy: +0.07% (43) |

### volume_quiet_long (main): FAIL, +0.39% over 7421 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.47% (3117) · normal: +0.34% (3714) · hot: +0.45% (511) |
| 20%+ movers (group heat) | cold: +0.85% (2205) · normal: -0.37% (3673) · hot: +1.52% (1543) |
| Movers following through | fading: +1.45% (3666) · running: -0.65% (3755) |
| VIX | <20: -0.01% (4603) · 20-30: +0.70% (2557) · 30+: +4.30% (261) |
| S&P trend | up: +0.79% (6165) · down: -1.58% (1256) |
| S&P volatility vs normal | quiet: -0.05% (2892) · normal: +1.03% (3568) · stormy: -0.68% (961) |

### accumulation_breakout_long (main): FAIL, +0.38% over 345 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.38% (111) · normal: -0.60% (160) · hot: +1.28% (72) |
| 20%+ movers (group heat) | cold: +0.17% (61) · normal: +0.75% (192) · hot: -0.24% (92) |
| Movers following through | fading: +0.83% (179) · running: -0.10% (166) |
| VIX | <20: +0.16% (280) · 20-30: +1.81% (58) · 30+: -2.36% (7*) |
| S&P trend | up: +0.44% (334) · down: -1.29% (11*) |
| S&P volatility vs normal | quiet: +0.21% (182) · normal: +0.55% (148) · stormy: +0.78% (15*) |

### margin_trough_long (small): FAIL, +0.38% over 677 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (310) · normal: -0.11% (323) · hot: -3.56% (40) |
| 20%+ movers (group heat) | cold: +1.09% (79) · normal: +0.04% (432) · hot: +0.93% (166) |
| Movers following through | fading: +1.52% (370) · running: -0.99% (307) |
| VIX | <20: +0.70% (414) · 20-30: +0.60% (203) · 30+: -2.56% (60) |
| S&P trend | up: +0.81% (551) · down: -1.48% (126) |
| S&P volatility vs normal | quiet: +1.30% (266) · normal: -0.01% (331) · stormy: -1.06% (80) |

### low_vol_long (small): FAIL, +0.37% over 556 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.02% (338) · normal: +0.49% (179) · hot: +4.22% (25*) |
| 20%+ movers (group heat) | cold: +2.71% (188) · normal: -0.71% (247) · hot: -1.08% (121) |
| Movers following through | fading: +0.05% (269) · running: +0.67% (287) |
| VIX | <20: -1.04% (344) · 20-30: +2.36% (169) · 30+: +3.79% (43) |
| S&P trend | up: +0.07% (430) · down: +1.38% (126) |
| S&P volatility vs normal | quiet: -1.13% (213) · normal: +0.87% (270) · stormy: +2.87% (73) |

### ipo_first_results_long (main): FAIL, +0.35% over 18 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: -0.86% (5*) · hot: +8.99% (1*) |
| 20%+ movers (group heat) | cold: n/a (0) · normal: -0.76% (12*) · hot: +2.57% (6*) |
| Movers following through | fading: -0.22% (8*) · running: +0.80% (10*) |
| VIX | <20: -3.43% (10*) · 20-30: -1.25% (4*) · 30+: +11.41% (4*) |
| S&P trend | up: -1.89% (12*) · down: +4.83% (6*) |
| S&P volatility vs normal | quiet: -8.84% (4*) · normal: -1.44% (9*) · stormy: +10.92% (5*) |

### insider_big_bite_allyears_long (main): FAIL, +0.33% over 181 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.47% (45) · normal: -2.50% (79) · hot: -1.84% (51) |
| 20%+ movers (group heat) | cold: -3.12% (23*) · normal: +1.80% (101) · hot: -0.88% (57) |
| Movers following through | fading: -0.30% (99) · running: +1.09% (82) |
| VIX | <20: +0.03% (93) · 20-30: +0.08% (73) · 30+: +3.48% (15*) |
| S&P trend | up: -0.39% (137) · down: +2.57% (44) |
| S&P volatility vs normal | quiet: +0.21% (73) · normal: -0.88% (80) · stormy: +4.11% (28*) |

### gross_profitability_long (main): FAIL, +0.32% over 935 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.97% (414) · normal: -0.37% (437) · hot: -3.36% (82) |
| 20%+ movers (group heat) | cold: +1.22% (102) · normal: +0.44% (619) · hot: -0.44% (214) |
| Movers following through | fading: +0.27% (506) · running: +0.38% (429) |
| VIX | <20: -0.63% (584) · 20-30: +2.99% (273) · 30+: -1.92% (78) |
| S&P trend | up: -0.20% (778) · down: +2.92% (157) |
| S&P volatility vs normal | quiet: +1.81% (353) · normal: -0.19% (476) · stormy: -2.35% (106) |

### convert_issue_rebound_long (main): FAIL, +0.32% over 366 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.41% (92) · normal: +0.03% (211) · hot: -0.31% (63) |
| 20%+ movers (group heat) | cold: +0.22% (42) · normal: -0.16% (184) · hot: +0.97% (140) |
| Movers following through | fading: -0.02% (212) · running: +0.78% (154) |
| VIX | <20: +0.64% (251) · 20-30: -1.20% (104) · 30+: +7.29% (11*) |
| S&P trend | up: +0.56% (314) · down: -1.14% (52) |
| S&P volatility vs normal | quiet: +1.33% (168) · normal: -0.01% (167) · stormy: -3.38% (31) |

### catalyst_8k_long (small): FAIL, +0.30% over 76 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -7.63% (1*) · normal: -1.61% (9*) · hot: +0.39% (64) |
| 20%+ movers (group heat) | cold: -1.78% (11*) · normal: -0.37% (40) · hot: +2.29% (25*) |
| Movers following through | fading: +1.52% (37) · running: -0.85% (39) |
| VIX | <20: +1.96% (42) · 20-30: -1.56% (32) · 30+: -4.76% (2*) |
| S&P trend | up: +0.84% (62) · down: -2.07% (14*) |
| S&P volatility vs normal | quiet: +1.62% (36) · normal: -0.89% (34) · stormy: -0.88% (6*) |

### short_into_rally_short (small): FAIL, +0.29% over 437 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.14% (48) · normal: -0.62% (195) · hot: -1.03% (150) |
| 20%+ movers (group heat) | cold: -11.05% (37) · normal: -0.42% (221) · hot: +3.51% (179) |
| Movers following through | fading: -1.08% (173) · running: +1.18% (264) |
| VIX | <20: +0.91% (233) · 20-30: +0.79% (165) · 30+: -5.55% (39) |
| S&P trend | up: +1.82% (321) · down: -3.96% (116) |
| S&P volatility vs normal | quiet: +2.19% (161) · normal: -0.38% (172) · stormy: -1.56% (104) |

### close_spike_nonews_short (main): FAIL, +0.28% over 90 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +9.76% (4*) · normal: +3.60% (20*) · hot: -1.46% (65) |
| 20%+ movers (group heat) | cold: -2.87% (18*) · normal: +4.09% (39) · hot: -2.51% (33) |
| Movers following through | fading: +2.66% (34) · running: -1.17% (56) |
| VIX | <20: -0.04% (59) · 20-30: -0.65% (26*) · 30+: +8.84% (5*) |
| S&P trend | up: -0.11% (76) · down: +2.36% (14*) |
| S&P volatility vs normal | quiet: +1.10% (40) · normal: -1.17% (35) · stormy: +1.45% (15*) |

### friday_results_drift_long (main): FAIL, +0.27% over 1092 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.83% (41) · normal: +0.58% (546) · hot: -0.37% (495) |
| 20%+ movers (group heat) | cold: +3.03% (67) · normal: +1.03% (567) · hot: -1.08% (458) |
| Movers following through | fading: +1.38% (571) · running: -0.95% (521) |
| VIX | <20: +0.41% (640) · 20-30: +0.59% (425) · 30+: -8.02% (27*) |
| S&P trend | up: +1.20% (807) · down: -2.37% (285) |
| S&P volatility vs normal | quiet: +0.71% (353) · normal: -1.01% (561) · stormy: +3.44% (178) |

### earn_second_leg_long (small): FAIL, +0.26% over 278 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.27% (73) · normal: +1.33% (111) · hot: -1.55% (87) |
| 20%+ movers (group heat) | cold: +0.57% (42) · normal: -0.75% (158) · hot: +2.15% (78) |
| Movers following through | fading: +3.75% (100) · running: -1.70% (178) |
| VIX | <20: +0.89% (168) · 20-30: -0.68% (102) · 30+: -0.89% (8*) |
| S&P trend | up: +1.67% (201) · down: -3.41% (77) |
| S&P volatility vs normal | quiet: +4.62% (103) · normal: -2.01% (120) · stormy: -2.92% (55) |

### washout_long (main): FAIL, +0.24% over 9506 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.06% (1902) · normal: -0.16% (4591) · hot: +1.57% (2693) |
| 20%+ movers (group heat) | cold: +2.14% (2439) · normal: -1.77% (4146) · hot: +1.51% (2921) |
| Movers following through | fading: +0.73% (5246) · running: -0.36% (4260) |
| VIX | <20: -0.29% (4569) · 20-30: -1.61% (3559) · 30+: +6.78% (1378) |
| S&P trend | up: -0.79% (6359) · down: +2.32% (3147) |
| S&P volatility vs normal | quiet: -0.37% (2762) · normal: -0.06% (4357) · stormy: +1.50% (2387) |

### close_location_long (main): FAIL, +0.24% over 1648 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.57% (811) · normal: +0.81% (735) · hot: +1.87% (92) |
| 20%+ movers (group heat) | cold: +1.33% (545) · normal: -0.46% (773) · hot: +0.07% (330) |
| Movers following through | fading: +0.07% (818) · running: +0.41% (830) |
| VIX | <20: +0.03% (1065) · 20-30: +0.06% (483) · 30+: +3.42% (100) |
| S&P trend | up: +0.38% (1295) · down: -0.27% (353) |
| S&P volatility vs normal | quiet: -0.29% (615) · normal: +0.63% (817) · stormy: +0.25% (216) |

### debt_paydown_long (small): FAIL, +0.21% over 661 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.03% (325) · normal: -0.81% (286) · hot: -0.01% (35) |
| 20%+ movers (group heat) | cold: +0.31% (89) · normal: -0.59% (400) · hot: +2.01% (172) |
| Movers following through | fading: +1.61% (385) · running: -1.74% (276) |
| VIX | <20: -0.30% (362) · 20-30: +1.25% (225) · 30+: -0.48% (74) |
| S&P trend | up: +1.32% (504) · down: -3.34% (157) |
| S&P volatility vs normal | quiet: +3.28% (214) · normal: -0.29% (347) · stormy: -4.62% (100) |

### growth_dip_long (main): FAIL, +0.19% over 554 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.32% (296) · normal: -1.67% (219) · hot: +2.02% (39) |
| 20%+ movers (group heat) | cold: +1.27% (63) · normal: +0.63% (365) · hot: -1.64% (126) |
| Movers following through | fading: -1.06% (345) · running: +2.25% (209) |
| VIX | <20: -2.81% (319) · 20-30: +4.70% (193) · 30+: +2.19% (42) |
| S&P trend | up: -1.34% (431) · down: +5.55% (123) |
| S&P volatility vs normal | quiet: -3.92% (196) · normal: +2.41% (278) · stormy: +2.54% (80) |

### holder_selldown_short (main): FAIL, +0.18% over 367 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.70% (111) · normal: -0.29% (214) · hot: +1.22% (42) |
| 20%+ movers (group heat) | cold: +3.39% (38) · normal: +0.30% (190) · hot: -0.86% (139) |
| Movers following through | fading: +0.02% (204) · running: +0.38% (163) |
| VIX | <20: -0.82% (260) · 20-30: +3.59% (98) · 30+: -7.89% (9*) |
| S&P trend | up: -0.39% (320) · down: +4.04% (47) |
| S&P volatility vs normal | quiet: +0.25% (153) · normal: -0.03% (180) · stormy: +0.96% (34) |

### lev_etf_panic_long (small): FAIL, +0.17% over 85 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.58% (8*) · normal: -0.37% (46) · hot: +0.54% (30) |
| 20%+ movers (group heat) | cold: +0.49% (48) · normal: -0.42% (33) · hot: +1.18% (4*) |
| Movers following through | fading: +1.72% (69) · running: -6.53% (16*) |
| VIX | <20: -2.78% (7*) · 20-30: -1.01% (51) · 30+: +3.17% (27*) |
| S&P trend | up: -0.98% (24*) · down: +0.62% (61) |
| S&P volatility vs normal | quiet: -3.59% (7*) · normal: -1.32% (39) · stormy: +2.34% (39) |

### short_capitulation_long (small): FAIL, +0.16% over 2547 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (636) · normal: +0.87% (1222) · hot: -0.75% (455) |
| 20%+ movers (group heat) | cold: +0.46% (976) · normal: -0.23% (1163) · hot: +0.56% (408) |
| Movers following through | fading: +0.22% (1741) · running: +0.04% (806) |
| VIX | <20: -1.33% (1071) · 20-30: +0.43% (1025) · 30+: +3.11% (451) |
| S&P trend | up: -0.30% (1734) · down: +1.15% (813) |
| S&P volatility vs normal | quiet: +0.55% (744) · normal: -0.74% (1286) · stormy: +1.86% (517) |

### offering_after_fall_short (main): FAIL, +0.16% over 321 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.48% (88) · normal: +0.67% (164) · hot: -0.22% (69) |
| 20%+ movers (group heat) | cold: -0.15% (57) · normal: -0.32% (159) · hot: +1.06% (105) |
| Movers following through | fading: +0.19% (207) · running: +0.12% (114) |
| VIX | <20: +1.07% (159) · 20-30: -0.50% (142) · 30+: -2.33% (20*) |
| S&P trend | up: +0.85% (233) · down: -1.66% (88) |
| S&P volatility vs normal | quiet: +0.83% (112) · normal: +0.31% (145) · stormy: -1.35% (64) |

### low_turnover_momentum_long (main): FAIL, +0.16% over 758 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.89% (503) · normal: +2.55% (242) · hot: -3.83% (13*) |
| 20%+ movers (group heat) | cold: +6.94% (153) · normal: -0.74% (527) · hot: -7.05% (78) |
| Movers following through | fading: -1.01% (341) · running: +1.12% (417) |
| VIX | <20: -0.29% (518) · 20-30: +7.85% (172) · 30+: -15.82% (68) |
| S&P trend | up: -1.02% (666) · down: +8.69% (92) |
| S&P volatility vs normal | quiet: -1.88% (380) · normal: +1.36% (325) · stormy: +7.49% (53) |

### low_turnover_momentum_long (small): FAIL, +0.16% over 1250 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.38% (795) · normal: +0.97% (426) · hot: +3.11% (29*) |
| 20%+ movers (group heat) | cold: +3.84% (276) · normal: -0.12% (810) · hot: -4.64% (164) |
| Movers following through | fading: -0.87% (590) · running: +1.08% (660) |
| VIX | <20: -0.80% (798) · 20-30: +3.38% (344) · 30+: -2.98% (108) |
| S&P trend | up: -0.65% (1017) · down: +3.70% (233) |
| S&P volatility vs normal | quiet: +1.25% (493) · normal: -1.23% (605) · stormy: +2.16% (152) |

### lottery_short (main): FAIL, +0.13% over 590 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.47% (226) · normal: +0.46% (153) · hot: -0.63% (189) |
| 20%+ movers (group heat) | cold: +1.23% (160) · normal: -0.25% (330) · hot: -0.35% (100) |
| Movers following through | fading: -0.80% (250) · running: +0.82% (340) |
| VIX | <20: +0.74% (380) · 20-30: -2.12% (170) · 30+: +3.89% (40) |
| S&P trend | up: +0.44% (470) · down: -1.07% (120) |
| S&P volatility vs normal | quiet: -0.94% (210) · normal: -0.58% (310) · stormy: +6.49% (70) |

### breadth_thrust_long (small): FAIL, +0.12% over 60 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.98% (28*) · normal: +0.67% (24*) · hot: +3.12% (7*) |
| 20%+ movers (group heat) | cold: n/a (0) · normal: +0.12% (60) · hot: n/a (0) |
| Movers following through | fading: n/a (0) · running: +0.12% (60) |
| VIX | <20: +0.12% (60) · 20-30: n/a (0) · 30+: n/a (0) |
| S&P trend | up: +0.12% (60) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: -6.31% (30) · stormy: +6.56% (30) |

### high52_proximity_long (main): FAIL, +0.09% over 2008 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.75% (981) · normal: -0.15% (844) · hot: -2.31% (183) |
| 20%+ movers (group heat) | cold: +0.53% (640) · normal: +0.38% (929) · hot: -1.15% (439) |
| Movers following through | fading: +0.54% (1021) · running: -0.37% (987) |
| VIX | <20: +0.58% (1311) · 20-30: -0.70% (587) · 30+: -1.49% (110) |
| S&P trend | up: +0.73% (1614) · down: -2.51% (394) |
| S&P volatility vs normal | quiet: +1.09% (764) · normal: -0.33% (1003) · stormy: -1.30% (241) |

### newsless_reversal_long (main): FAIL, +0.09% over 5852 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.13% (1390) · normal: +0.11% (3319) · hot: +0.46% (977) |
| 20%+ movers (group heat) | cold: +0.53% (2009) · normal: +0.32% (2615) · hot: -1.11% (1228) |
| Movers following through | fading: -0.35% (2832) · running: +0.50% (3020) |
| VIX | <20: -0.66% (3790) · 20-30: +0.95% (1658) · 30+: +3.60% (404) |
| S&P trend | up: -0.20% (4420) · down: +1.00% (1432) |
| S&P volatility vs normal | quiet: +0.03% (1967) · normal: +0.18% (3042) · stormy: -0.08% (843) |

### smallcap_fade_short_book (main): FAIL, +0.03% over 306 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.22% (74) · normal: +3.74% (99) · hot: -4.53% (121) |
| 20%+ movers (group heat) | cold: -4.83% (59) · normal: +2.07% (146) · hot: -0.09% (101) |
| Movers following through | fading: +0.03% (259) · running: +0.02% (47) |
| VIX | <20: +0.08% (187) · 20-30: +0.92% (95) · 30+: -3.93% (24*) |
| S&P trend | up: +0.59% (245) · down: -2.24% (61) |
| S&P volatility vs normal | quiet: +2.21% (111) · normal: -1.64% (139) · stormy: -0.17% (56) |

### accruals_long (small): FAIL, +0.02% over 1047 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.73% (537) · normal: -1.39% (414) · hot: -10.36% (76) |
| 20%+ movers (group heat) | cold: -0.71% (123) · normal: +0.28% (675) · hot: -0.31% (249) |
| Movers following through | fading: -0.97% (597) · running: +1.33% (450) |
| VIX | <20: -1.36% (661) · 20-30: +5.05% (295) · 30+: -6.25% (91) |
| S&P trend | up: +0.07% (856) · down: -0.22% (191) |
| S&P volatility vs normal | quiet: -0.04% (394) · normal: -0.38% (526) · stormy: +1.87% (127) |

### insider_crowded_allyears_long (main): FAIL, +0.01% over 555 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (115) · normal: -0.34% (304) · hot: -1.01% (134) |
| 20%+ movers (group heat) | cold: +2.16% (69) · normal: -1.06% (290) · hot: +0.84% (196) |
| Movers following through | fading: +1.08% (305) · running: -1.29% (250) |
| VIX | <20: -0.68% (345) · 20-30: +0.38% (172) · 30+: +4.61% (38) |
| S&P trend | up: -0.21% (446) · down: +0.93% (109) |
| S&P volatility vs normal | quiet: -1.05% (197) · normal: +1.33% (272) · stormy: -1.72% (86) |

### daytime_reversal_long (main): FAIL, +0.00% over 583 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.06% (266) · normal: +0.41% (248) · hot: +1.66% (50) |
| 20%+ movers (group heat) | cold: -2.14% (68) · normal: -0.34% (377) · hot: +2.00% (138) |
| Movers following through | fading: -0.04% (337) · running: +0.07% (246) |
| VIX | <20: -1.38% (367) · 20-30: +1.79% (167) · 30+: +4.28% (49) |
| S&P trend | up: -0.40% (473) · down: +1.75% (110) |
| S&P volatility vs normal | quiet: +0.11% (225) · normal: -0.39% (288) · stormy: +1.27% (70) |

### early_filer_long (main): FAIL, +0.00% over 866 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.90% (251) · normal: -0.73% (471) · hot: -0.16% (141) |
| 20%+ movers (group heat) | cold: -2.82% (65) · normal: +1.30% (414) · hot: -0.91% (387) |
| Movers following through | fading: +0.84% (529) · running: -1.31% (337) |
| VIX | <20: +1.01% (527) · 20-30: -1.72% (290) · 30+: -0.68% (49) |
| S&P trend | up: +1.19% (651) · down: -3.59% (215) |
| S&P volatility vs normal | quiet: +2.11% (297) · normal: -1.46% (429) · stormy: +0.01% (140) |

### insider_after_offering_allyears_long (small): FAIL, +0.00% over 183 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.15% (39) · normal: -3.65% (87) · hot: +3.26% (55) |
| 20%+ movers (group heat) | cold: +8.55% (22*) · normal: -0.97% (112) · hot: -1.60% (49) |
| Movers following through | fading: +0.27% (106) · running: -0.37% (77) |
| VIX | <20: +0.28% (114) · 20-30: -1.89% (60) · 30+: +9.19% (9*) |
| S&P trend | up: -1.15% (152) · down: +5.65% (31) |
| S&P volatility vs normal | quiet: -4.33% (74) · normal: +3.41% (86) · stormy: +1.20% (23*) |

### industry_relative_dip_long (main): FAIL, -0.01% over 3899 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.76% (751) · normal: -0.15% (1790) · hot: -0.08% (1328) |
| 20%+ movers (group heat) | cold: +1.22% (452) · normal: -0.13% (1919) · hot: -0.22% (1528) |
| Movers following through | fading: -0.99% (1870) · running: +0.89% (2029) |
| VIX | <20: -0.81% (2551) · 20-30: +0.91% (1179) · 30+: +5.69% (169) |
| S&P trend | up: -0.43% (3152) · down: +1.75% (747) |
| S&P volatility vs normal | quiet: +0.22% (1376) · normal: -0.36% (1975) · stormy: +0.66% (548) |

### dividend_month_long (small): FAIL, -0.02% over 5809 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.09% (2268) · normal: -0.16% (3076) · hot: +1.22% (465) |
| 20%+ movers (group heat) | cold: +0.83% (1052) · normal: -0.42% (3357) · hot: +0.28% (1400) |
| Movers following through | fading: -0.14% (3222) · running: +0.12% (2587) |
| VIX | <20: -0.34% (3554) · 20-30: +0.07% (2017) · 30+: +4.00% (238) |
| S&P trend | up: +0.14% (4517) · down: -0.61% (1292) |
| S&P volatility vs normal | quiet: -0.35% (2055) · normal: +0.33% (3005) · stormy: -0.56% (749) |

### results_volume_long (small): FAIL, -0.03% over 3871 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.01% (324) · normal: +0.15% (1605) · hot: -0.15% (1881) |
| 20%+ movers (group heat) | cold: +0.58% (329) · normal: +0.13% (1830) · hot: -0.32% (1712) |
| Movers following through | fading: -0.38% (2257) · running: +0.45% (1614) |
| VIX | <20: -0.64% (2556) · 20-30: +0.45% (1150) · 30+: +6.00% (165) |
| S&P trend | up: -0.49% (3167) · down: +2.03% (704) |
| S&P volatility vs normal | quiet: -1.40% (1418) · normal: +0.63% (1981) · stormy: +1.30% (472) |

### tax_loss_rebound_long (small): FAIL, -0.05% over 387 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.19% (153) · normal: -0.31% (217) · hot: +1.04% (17*) |
| 20%+ movers (group heat) | cold: +1.10% (286) · normal: -7.55% (38) · hot: -0.76% (63) |
| Movers following through | fading: n/a (0) · running: -0.05% (387) |
| VIX | <20: -5.88% (190) · 20-30: +5.56% (197) · 30+: n/a (0) |
| S&P trend | up: -5.88% (190) · down: +5.56% (197) |
| S&P volatility vs normal | quiet: -7.55% (38) · normal: +0.76% (349) · stormy: n/a (0) |

### meeting_runup_long (main): FAIL, -0.06% over 1103 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.28% (424) · normal: -1.74% (543) · hot: +5.61% (136) |
| 20%+ movers (group heat) | cold: +3.52% (208) · normal: -1.92% (665) · hot: +2.11% (230) |
| Movers following through | fading: -0.92% (621) · running: +1.05% (482) |
| VIX | <20: -1.72% (677) · 20-30: -0.71% (338) · 30+: +15.30% (88) |
| S&P trend | up: -0.97% (808) · down: +2.45% (295) |
| S&P volatility vs normal | quiet: +0.54% (294) · normal: -2.92% (545) · stormy: +5.19% (264) |

### intraday_condition_entry_long (main): FAIL, -0.08% over 1566 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.32% (392) · normal: -0.90% (788) · hot: +1.52% (302) |
| 20%+ movers (group heat) | cold: +0.63% (703) · normal: -1.02% (521) · hot: -0.12% (342) |
| Movers following through | fading: -0.74% (821) · running: +0.64% (745) |
| VIX | <20: -2.02% (699) · 20-30: +1.23% (746) · 30+: +3.02% (121) |
| S&P trend | up: -0.84% (1086) · down: +1.64% (480) |
| S&P volatility vs normal | quiet: -1.25% (550) · normal: +0.66% (774) · stormy: +0.20% (242) |

### leader_pullback_long (small): FAIL, -0.08% over 850 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.91% (328) · normal: -1.52% (430) · hot: -0.44% (92) |
| 20%+ movers (group heat) | cold: -0.69% (189) · normal: -2.54% (405) · hot: +4.25% (256) |
| Movers following through | fading: -0.03% (445) · running: -0.14% (405) |
| VIX | <20: -1.26% (561) · 20-30: +0.61% (255) · 30+: +14.07% (34) |
| S&P trend | up: +0.01% (738) · down: -0.71% (112) |
| S&P volatility vs normal | quiet: -0.35% (346) · normal: +0.03% (431) · stormy: +0.54% (73) |

### coil_breakout_long (small): FAIL, -0.11% over 384 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.64% (107) · normal: -0.57% (199) · hot: +1.80% (78) |
| 20%+ movers (group heat) | cold: -1.49% (61) · normal: +0.05% (221) · hot: +0.37% (102) |
| Movers following through | fading: -1.28% (185) · running: +0.98% (199) |
| VIX | <20: +0.39% (299) · 20-30: -1.76% (79) · 30+: -3.22% (6*) |
| S&P trend | up: +0.27% (367) · down: -8.24% (17*) |
| S&P volatility vs normal | quiet: +0.14% (222) · normal: -0.28% (153) · stormy: -3.44% (9*) |

### post_exdiv_rebound_long (main): FAIL, -0.12% over 1472 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.36% (520) · normal: -0.10% (818) · hot: +0.75% (129) |
| 20%+ movers (group heat) | cold: -0.06% (231) · normal: -0.38% (851) · hot: +0.44% (390) |
| Movers following through | fading: +0.03% (783) · running: -0.28% (689) |
| VIX | <20: -0.35% (869) · 20-30: -0.10% (484) · 30+: +1.53% (119) |
| S&P trend | up: -0.18% (1109) · down: +0.09% (363) |
| S&P volatility vs normal | quiet: -0.35% (567) · normal: -0.05% (678) · stormy: +0.26% (227) |

### volume_quiet_long (small): FAIL, -0.12% over 4659 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.54% (2136) · normal: -0.58% (2154) · hot: -0.78% (253) |
| 20%+ movers (group heat) | cold: +0.26% (1622) · normal: -0.26% (2141) · hot: -0.51% (896) |
| Movers following through | fading: +1.26% (2135) · running: -1.29% (2524) |
| VIX | <20: -0.55% (2711) · 20-30: +0.21% (1801) · 30+: +3.65% (147) |
| S&P trend | up: +0.09% (3784) · down: -1.06% (875) |
| S&P volatility vs normal | quiet: -0.64% (1962) · normal: +0.59% (2057) · stormy: -0.84% (640) |

### close_spike_nonews_short (small): FAIL, -0.13% over 97 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.41% (4*) · normal: +2.98% (14*) · hot: -1.55% (74) |
| 20%+ movers (group heat) | cold: -5.86% (17*) · normal: +0.64% (51) · hot: +1.88% (29*) |
| Movers following through | fading: -1.23% (44) · running: +0.79% (53) |
| VIX | <20: +0.83% (66) · 20-30: -3.06% (24*) · 30+: +0.87% (7*) |
| S&P trend | up: +0.11% (82) · down: -1.43% (15*) |
| S&P volatility vs normal | quiet: +0.26% (50) · normal: -1.01% (37) · stormy: +1.22% (10*) |

### dividend_capture_long (main): FAIL, -0.14% over 12392 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.25% (4597) · normal: -0.10% (6658) · hot: +0.06% (1137) |
| 20%+ movers (group heat) | cold: +0.35% (1742) · normal: -0.32% (6760) · hot: -0.05% (3890) |
| Movers following through | fading: -0.23% (6229) · running: -0.04% (6163) |
| VIX | <20: -0.37% (8107) · 20-30: +0.05% (3637) · 30+: +1.74% (648) |
| S&P trend | up: -0.21% (9769) · down: +0.14% (2623) |
| S&P volatility vs normal | quiet: -0.25% (4620) · normal: -0.02% (5975) · stormy: -0.25% (1797) |

### short_ratio_low_long (main): FAIL, -0.14% over 2924 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.35% (1023) · normal: -0.23% (1568) · hot: +0.73% (322) |
| 20%+ movers (group heat) | cold: -0.04% (1112) · normal: -0.28% (1301) · hot: +0.02% (511) |
| Movers following through | fading: -0.43% (1452) · running: +0.15% (1472) |
| VIX | <20: -0.36% (1450) · 20-30: -0.61% (1173) · 30+: +2.77% (301) |
| S&P trend | up: -0.03% (1814) · down: -0.32% (1110) |
| S&P volatility vs normal | quiet: -0.06% (792) · normal: -0.35% (1562) · stormy: +0.32% (570) |

### rights_plan_long (small): FAIL, -0.15% over 83 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.34% (30) · normal: -0.04% (30) · hot: -5.86% (22*) |
| 20%+ movers (group heat) | cold: +5.92% (25*) · normal: -5.33% (36) · hot: +1.44% (22*) |
| Movers following through | fading: +3.23% (47) · running: -4.56% (36) |
| VIX | <20: -2.23% (56) · 20-30: +4.66% (24*) · 30+: +0.25% (3*) |
| S&P trend | up: -1.91% (74) · down: +14.33% (9*) |
| S&P volatility vs normal | quiet: -0.77% (43) · normal: -1.42% (33) · stormy: +9.70% (7*) |

### breadth_thrust_long (main): FAIL, -0.15% over 60 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.95% (28*) · normal: -3.64% (22*) · hot: -0.62% (9*) |
| 20%+ movers (group heat) | cold: n/a (0) · normal: -0.15% (60) · hot: n/a (0) |
| Movers following through | fading: n/a (0) · running: -0.15% (60) |
| VIX | <20: -0.15% (60) · 20-30: n/a (0) · 30+: n/a (0) |
| S&P trend | up: -0.15% (60) · down: n/a (0) |
| S&P volatility vs normal | quiet: n/a (0) · normal: -5.50% (30) · stormy: +5.19% (30) |

### offering_after_fall_short (small): FAIL, -0.15% over 245 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.31% (63) · normal: -2.10% (121) · hot: +1.16% (61) |
| 20%+ movers (group heat) | cold: -4.50% (46) · normal: +0.45% (126) · hot: +1.54% (73) |
| Movers following through | fading: -0.24% (138) · running: -0.04% (107) |
| VIX | <20: -0.18% (139) · 20-30: +0.34% (91) · 30+: -2.91% (15*) |
| S&P trend | up: -0.29% (188) · down: +0.31% (57) |
| S&P volatility vs normal | quiet: +0.12% (92) · normal: -0.48% (112) · stormy: +0.12% (41) |

### insider_cluster_allyears_long (small): FAIL, -0.16% over 622 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.72% (122) · normal: -1.19% (288) · hot: -0.11% (179) |
| 20%+ movers (group heat) | cold: -0.93% (97) · normal: -1.37% (346) · hot: +2.61% (179) |
| Movers following through | fading: -1.51% (323) · running: +1.30% (299) |
| VIX | <20: -0.19% (388) · 20-30: +0.44% (210) · 30+: -4.89% (24*) |
| S&P trend | up: +0.74% (490) · down: -3.50% (132) |
| S&P volatility vs normal | quiet: -0.87% (219) · normal: +1.25% (302) · stormy: -2.81% (101) |

### price_delay_long (main): FAIL, -0.16% over 486 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.86% (261) · normal: -1.56% (175) · hot: -0.59% (50) |
| 20%+ movers (group heat) | cold: -2.29% (61) · normal: -1.37% (310) · hot: +4.22% (115) |
| Movers following through | fading: -0.34% (297) · running: +0.12% (189) |
| VIX | <20: -1.82% (303) · 20-30: +1.34% (151) · 30+: +8.48% (32) |
| S&P trend | up: -0.10% (395) · down: -0.44% (91) |
| S&P volatility vs normal | quiet: +0.49% (172) · normal: -0.02% (255) · stormy: -2.67% (59) |

### high52_proximity_long (small): FAIL, -0.20% over 2144 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.57% (819) · normal: -0.69% (1056) · hot: -0.59% (269) |
| 20%+ movers (group heat) | cold: +0.10% (717) · normal: -0.63% (988) · hot: +0.29% (439) |
| Movers following through | fading: -0.56% (1062) · running: +0.15% (1082) |
| VIX | <20: -0.45% (1272) · 20-30: -0.50% (733) · 30+: +3.70% (139) |
| S&P trend | up: -0.29% (1595) · down: +0.06% (549) |
| S&P volatility vs normal | quiet: +0.78% (746) · normal: -0.75% (1102) · stormy: -0.61% (296) |

### ext_volume_gapdown_rebound_long (main): FAIL, -0.20% over 1027 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.13% (425) · normal: +0.51% (456) · hot: -1.45% (99) |
| 20%+ movers (group heat) | cold: +1.64% (168) · normal: +0.59% (507) · hot: -2.23% (352) |
| Movers following through | fading: -0.08% (558) · running: -0.35% (469) |
| VIX | <20: -0.91% (684) · 20-30: +0.99% (304) · 30+: +2.92% (39) |
| S&P trend | up: -0.98% (901) · down: +5.35% (126) |
| S&P volatility vs normal | quiet: -0.95% (490) · normal: -0.24% (443) · stormy: +3.88% (94) |

### follow_through_long (main): FAIL, -0.21% over 4644 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.57% (333) · normal: -0.08% (2258) · hot: +0.04% (1863) |
| 20%+ movers (group heat) | cold: -0.25% (851) · normal: -1.12% (1895) · hot: +0.72% (1898) |
| Movers following through | fading: -0.43% (560) · running: -0.18% (4084) |
| VIX | <20: -0.84% (2441) · 20-30: +0.91% (2011) · 30+: -3.80% (192) |
| S&P trend | up: -0.90% (3236) · down: +1.38% (1408) |
| S&P volatility vs normal | quiet: -0.48% (1457) · normal: +0.01% (2282) · stormy: -0.32% (905) |

### late_results_short (small): FAIL, -0.23% over 449 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.26% (195) · normal: -0.89% (225) · hot: -8.03% (24*) |
| 20%+ movers (group heat) | cold: -0.51% (77) · normal: +0.52% (260) · hot: -1.77% (112) |
| Movers following through | fading: +1.68% (270) · running: -3.10% (179) |
| VIX | <20: +0.29% (190) · 20-30: +1.78% (187) · 30+: -6.82% (72) |
| S&P trend | up: +0.58% (327) · down: -2.38% (122) |
| S&P volatility vs normal | quiet: +1.56% (175) · normal: +0.18% (175) · stormy: -4.10% (99) |

### si_cover_long (small): FAIL, -0.23% over 180 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (95) · normal: -0.56% (67) · hot: -2.77% (13*) |
| 20%+ movers (group heat) | cold: -5.65% (32) · normal: -0.68% (88) · hot: +3.31% (60) |
| Movers following through | fading: -2.48% (92) · running: +2.12% (88) |
| VIX | <20: +0.52% (100) · 20-30: -2.48% (68) · 30+: +6.24% (12*) |
| S&P trend | up: +0.35% (145) · down: -2.63% (35) |
| S&P volatility vs normal | quiet: +0.95% (79) · normal: -0.15% (91) · stormy: -10.33% (10*) |

### intraday_gap_entry_long (main): FAIL, -0.23% over 708 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.11% (274) · normal: -0.27% (363) · hot: -0.53% (61) |
| 20%+ movers (group heat) | cold: +1.68% (120) · normal: +1.23% (329) · hot: -2.98% (259) |
| Movers following through | fading: -0.47% (327) · running: -0.03% (381) |
| VIX | <20: -0.20% (508) · 20-30: -0.36% (182) · 30+: +0.09% (18*) |
| S&P trend | up: -0.42% (618) · down: +1.06% (90) |
| S&P volatility vs normal | quiet: -1.35% (228) · normal: +0.40% (398) · stormy: -0.19% (82) |

### follow_through_noholiday_long (main): FAIL, -0.24% over 2728 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.41% (188) · normal: -0.06% (1279) · hot: -0.09% (1144) |
| 20%+ movers (group heat) | cold: +1.00% (306) · normal: -1.31% (1362) · hot: +0.79% (1060) |
| Movers following through | fading: +0.29% (154) · running: -0.27% (2574) |
| VIX | <20: -0.58% (1390) · 20-30: +0.89% (1168) · 30+: -5.18% (170) |
| S&P trend | up: -0.55% (1717) · down: +0.29% (1011) |
| S&P volatility vs normal | quiet: +0.07% (752) · normal: -0.27% (1198) · stormy: -0.48% (778) |

### short_ratio_low_long (small): FAIL, -0.24% over 2776 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.12% (1115) · normal: -0.40% (1342) · hot: +0.35% (285) |
| 20%+ movers (group heat) | cold: -0.49% (754) · normal: -0.15% (1244) · hot: -0.15% (778) |
| Movers following through | fading: -0.16% (1381) · running: -0.33% (1395) |
| VIX | <20: -0.75% (1855) · 20-30: -0.19% (744) · 30+: +4.87% (177) |
| S&P trend | up: -0.35% (2208) · down: +0.18% (568) |
| S&P volatility vs normal | quiet: -0.05% (1005) · normal: -0.54% (1397) · stormy: +0.36% (374) |

### eps_streak_long (small): FAIL, -0.26% over 418 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.40% (101) · normal: -0.38% (244) · hot: +1.71% (73) |
| 20%+ movers (group heat) | cold: +1.75% (20*) · normal: +1.52% (152) · hot: -1.53% (246) |
| Movers following through | fading: +0.97% (246) · running: -2.04% (172) |
| VIX | <20: -1.01% (282) · 20-30: +0.69% (114) · 30+: +4.31% (22*) |
| S&P trend | up: -0.53% (321) · down: +0.62% (97) |
| S&P volatility vs normal | quiet: -3.10% (169) · normal: +1.07% (208) · stormy: +4.63% (41) |

### preannounce_drop_short (main): FAIL, -0.27% over 161 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.94% (8*) · normal: +0.04% (75) · hot: -0.40% (75) |
| 20%+ movers (group heat) | cold: -0.40% (22*) · normal: -1.76% (87) · hot: +2.28% (52) |
| Movers following through | fading: -0.29% (95) · running: -0.24% (66) |
| VIX | <20: +1.74% (77) · 20-30: -1.68% (74) · 30+: -5.24% (10*) |
| S&P trend | up: +1.94% (114) · down: -5.63% (47) |
| S&P volatility vs normal | quiet: +1.43% (52) · normal: +0.55% (75) · stormy: -4.67% (34) |

### extension_short (small): FAIL, -0.27% over 301 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.76% (17*) · normal: -3.55% (71) · hot: +0.88% (189) |
| 20%+ movers (group heat) | cold: -0.26% (15*) · normal: -3.02% (116) · hot: +1.61% (170) |
| Movers following through | fading: -1.88% (115) · running: +0.73% (186) |
| VIX | <20: -1.15% (147) · 20-30: +0.86% (139) · 30+: -2.07% (15*) |
| S&P trend | up: +0.19% (279) · down: -6.03% (22*) |
| S&P volatility vs normal | quiet: -0.80% (173) · normal: +1.94% (114) · stormy: -11.70% (14*) |

### organisation_capital_long (small): FAIL, -0.27% over 1202 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.20% (628) · normal: -0.49% (495) · hot: +1.23% (73) |
| 20%+ movers (group heat) | cold: +0.53% (117) · normal: -0.01% (795) · hot: -1.29% (290) |
| Movers following through | fading: -0.78% (712) · running: +0.48% (490) |
| VIX | <20: -0.90% (757) · 20-30: +1.21% (371) · 30+: -1.25% (74) |
| S&P trend | up: -0.41% (1025) · down: +0.54% (177) |
| S&P volatility vs normal | quiet: -0.01% (474) · normal: -0.44% (623) · stormy: -0.42% (105) |

### leader_shock_long (main): FAIL, -0.27% over 783 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.35% (34) · normal: -1.79% (332) · hot: +1.19% (417) |
| 20%+ movers (group heat) | cold: +2.49% (102) · normal: -1.04% (304) · hot: -0.39% (377) |
| Movers following through | fading: +1.20% (408) · running: -1.86% (375) |
| VIX | <20: -1.26% (473) · 20-30: -0.27% (238) · 30+: +6.25% (72) |
| S&P trend | up: -0.66% (728) · down: +4.84% (55) |
| S&P volatility vs normal | quiet: +0.34% (321) · normal: -1.50% (405) · stormy: +5.02% (57) |

### holder_selldown_short (small): FAIL, -0.28% over 175 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.87% (38) · normal: -0.30% (99) · hot: +1.36% (38) |
| 20%+ movers (group heat) | cold: -1.25% (32) · normal: -0.99% (94) · hot: +1.72% (49) |
| Movers following through | fading: +0.20% (95) · running: -0.85% (80) |
| VIX | <20: -0.39% (107) · 20-30: +0.71% (64) · 30+: -13.14% (4*) |
| S&P trend | up: -0.14% (141) · down: -0.87% (34) |
| S&P volatility vs normal | quiet: -0.01% (72) · normal: -1.04% (89) · stormy: +3.16% (14*) |

### dividend_capture_long (small): FAIL, -0.28% over 1244 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.08% (451) · normal: -0.46% (680) · hot: -0.00% (111) |
| 20%+ movers (group heat) | cold: +0.02% (230) · normal: -0.44% (663) · hot: -0.19% (351) |
| Movers following through | fading: -0.06% (616) · running: -0.51% (628) |
| VIX | <20: -0.61% (819) · 20-30: +0.14% (365) · 30+: +1.60% (60) |
| S&P trend | up: -0.35% (969) · down: -0.06% (275) |
| S&P volatility vs normal | quiet: -0.43% (448) · normal: -0.05% (618) · stormy: -0.73% (178) |

### pre_holiday_long (small): FAIL, -0.28% over 470 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.16% (192) · normal: -0.67% (237) · hot: +0.95% (29*) |
| 20%+ movers (group heat) | cold: -0.61% (130) · normal: -0.29% (250) · hot: +0.21% (90) |
| Movers following through | fading: -0.09% (210) · running: -0.44% (260) |
| VIX | <20: -0.10% (310) · 20-30: -0.82% (140) · 30+: +0.54% (20*) |
| S&P trend | up: -0.18% (370) · down: -0.69% (100) |
| S&P volatility vs normal | quiet: -0.43% (160) · normal: -0.14% (240) · stormy: -0.46% (70) |

### pre_holiday_long (main): FAIL, -0.29% over 1410 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.31% (563) · normal: -0.44% (725) · hot: +0.78% (102) |
| 20%+ movers (group heat) | cold: -0.47% (390) · normal: -0.43% (750) · hot: +0.35% (270) |
| Movers following through | fading: -0.43% (630) · running: -0.18% (780) |
| VIX | <20: -0.20% (930) · 20-30: -0.67% (420) · 30+: +1.04% (60) |
| S&P trend | up: -0.16% (1110) · down: -0.76% (300) |
| S&P volatility vs normal | quiet: -0.27% (480) · normal: -0.26% (720) · stormy: -0.44% (210) |

### gap_hold_long (small): FAIL, -0.30% over 892 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.50% (12*) · normal: +0.26% (181) · hot: -0.55% (675) |
| 20%+ movers (group heat) | cold: -0.49% (128) · normal: +0.59% (438) · hot: -1.43% (326) |
| Movers following through | fading: -1.36% (462) · running: +0.83% (430) |
| VIX | <20: -0.43% (624) · 20-30: -0.39% (242) · 30+: +3.49% (26*) |
| S&P trend | up: -0.86% (755) · down: +2.76% (137) |
| S&P volatility vs normal | quiet: -1.04% (330) · normal: -0.28% (476) · stormy: +2.38% (86) |

### insider_cluster_long (main): FAIL, -0.31% over 316 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.42% (65) · normal: +0.24% (154) · hot: -2.68% (87) |
| 20%+ movers (group heat) | cold: +0.71% (117) · normal: -0.54% (141) · hot: -1.82% (58) |
| Movers following through | fading: -0.17% (172) · running: -0.48% (144) |
| VIX | <20: -2.53% (81) · 20-30: +0.16% (197) · 30+: +1.98% (38) |
| S&P trend | up: +0.28% (172) · down: -1.03% (144) |
| S&P volatility vs normal | quiet: +0.71% (88) · normal: -0.10% (138) · stormy: -1.64% (90) |

### intraday_gap_entry_long (small): FAIL, -0.32% over 70 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.74% (29*) · normal: -4.05% (20*) · hot: -8.45% (19*) |
| 20%+ movers (group heat) | cold: +0.40% (10*) · normal: -1.47% (34) · hot: +0.90% (26*) |
| Movers following through | fading: +1.04% (34) · running: -1.60% (36) |
| VIX | <20: -0.83% (44) · 20-30: +1.38% (22*) · 30+: -4.14% (4*) |
| S&P trend | up: -1.01% (62) · down: +5.02% (8*) |
| S&P volatility vs normal | quiet: +0.81% (36) · normal: -1.61% (26*) · stormy: -1.22% (8*) |

### buyback_shrink_long (main): FAIL, -0.33% over 508 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.29% (214) · normal: -0.15% (251) · hot: -4.52% (43) |
| 20%+ movers (group heat) | cold: +3.18% (149) · normal: -2.11% (297) · hot: -0.23% (62) |
| Movers following through | fading: +0.70% (198) · running: -0.99% (310) |
| VIX | <20: +0.31% (249) · 20-30: -1.68% (215) · 30+: +2.62% (44) |
| S&P trend | up: -0.37% (361) · down: -0.24% (147) |
| S&P volatility vs normal | quiet: +0.78% (143) · normal: +0.24% (275) · stormy: -3.84% (90) |

### industry_leadlag_long (small): FAIL, -0.34% over 2206 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.29% (885) · normal: -0.22% (1026) · hot: -0.18% (213) |
| 20%+ movers (group heat) | cold: +0.67% (403) · normal: -0.65% (1222) · hot: -0.39% (581) |
| Movers following through | fading: -0.70% (1155) · running: +0.05% (1051) |
| VIX | <20: -0.85% (1450) · 20-30: -0.02% (680) · 30+: +6.53% (76) |
| S&P trend | up: -0.38% (1771) · down: -0.19% (435) |
| S&P volatility vs normal | quiet: -0.36% (846) · normal: -0.48% (1080) · stormy: +0.24% (280) |

### gap_hold_noholiday_long (small): FAIL, -0.38% over 971 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -7.90% (16*) · normal: +0.66% (192) · hot: -0.51% (729) |
| 20%+ movers (group heat) | cold: -1.15% (67) · normal: +0.44% (460) · hot: -1.11% (444) |
| Movers following through | fading: -1.42% (549) · running: +0.97% (422) |
| VIX | <20: -0.44% (678) · 20-30: -0.68% (258) · 30+: +2.99% (35) |
| S&P trend | up: -0.81% (809) · down: +1.76% (162) |
| S&P volatility vs normal | quiet: -0.70% (360) · normal: -0.53% (514) · stormy: +1.64% (97) |

### newsless_reversal_long (small): FAIL, -0.39% over 6589 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.34% (1762) · normal: -0.17% (3436) · hot: -0.05% (922) |
| 20%+ movers (group heat) | cold: -0.13% (2177) · normal: -0.51% (2994) · hot: -0.54% (1418) |
| Movers following through | fading: -0.91% (3253) · running: +0.11% (3336) |
| VIX | <20: -1.01% (4236) · 20-30: +0.64% (1945) · 30+: +1.11% (408) |
| S&P trend | up: -0.39% (5178) · down: -0.41% (1411) |
| S&P volatility vs normal | quiet: -0.30% (2458) · normal: -0.21% (3297) · stormy: -1.39% (834) |

### insider_sell_cluster_short (small): FAIL, -0.41% over 153 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.07% (68) · normal: -1.48% (70) · hot: +2.93% (14*) |
| 20%+ movers (group heat) | cold: -1.47% (25*) · normal: +1.23% (66) · hot: -1.73% (62) |
| Movers following through | fading: -0.24% (82) · running: -0.61% (71) |
| VIX | <20: +2.61% (62) · 20-30: -1.83% (86) · 30+: -13.50% (5*) |
| S&P trend | up: -0.40% (118) · down: -0.44% (35) |
| S&P volatility vs normal | quiet: -1.18% (92) · normal: +0.43% (50) · stormy: +2.22% (11*) |

### atypical_firm_short (small): FAIL, -0.42% over 1056 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.24% (535) · normal: -0.71% (426) · hot: -0.41% (94) |
| 20%+ movers (group heat) | cold: +0.61% (171) · normal: -0.63% (695) · hot: -0.58% (190) |
| Movers following through | fading: +0.25% (544) · running: -1.13% (512) |
| VIX | <20: +0.80% (653) · 20-30: -2.17% (322) · 30+: -3.30% (81) |
| S&P trend | up: -0.02% (810) · down: -1.74% (246) |
| S&P volatility vs normal | quiet: -1.52% (324) · normal: +0.05% (588) · stormy: +0.16% (144) |

### overnight_momentum_long (small): FAIL, -0.44% over 1382 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.62% (254) · normal: +1.36% (499) · hot: +0.10% (514) |
| 20%+ movers (group heat) | cold: -0.46% (420) · normal: -1.30% (642) · hot: +1.31% (320) |
| Movers following through | fading: -1.41% (680) · running: +0.49% (702) |
| VIX | <20: -0.42% (888) · 20-30: -0.85% (401) · 30+: +1.12% (93) |
| S&P trend | up: -0.22% (1086) · down: -1.25% (296) |
| S&P volatility vs normal | quiet: -0.55% (506) · normal: +0.03% (694) · stormy: -1.94% (182) |

### post_exdiv_rebound_long (small): FAIL, -0.44% over 438 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.71% (164) · normal: -0.43% (224) · hot: +0.81% (47) |
| 20%+ movers (group heat) | cold: -0.59% (75) · normal: -0.69% (239) · hot: +0.11% (124) |
| Movers following through | fading: -0.57% (236) · running: -0.30% (202) |
| VIX | <20: -0.85% (263) · 20-30: -0.30% (139) · 30+: +1.98% (36) |
| S&P trend | up: -0.62% (327) · down: +0.08% (111) |
| S&P volatility vs normal | quiet: -0.71% (170) · normal: -0.30% (202) · stormy: -0.22% (66) |

### dividend_initiation_long (small): FAIL, -0.44% over 90 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.69% (32) · normal: +0.22% (47) · hot: -6.60% (11*) |
| 20%+ movers (group heat) | cold: +2.20% (25*) · normal: -1.39% (54) · hot: -1.83% (11*) |
| Movers following through | fading: -0.86% (44) · running: -0.05% (46) |
| VIX | <20: -0.79% (52) · 20-30: -1.89% (30) · 30+: +7.20% (8*) |
| S&P trend | up: -2.13% (63) · down: +3.50% (27*) |
| S&P volatility vs normal | quiet: -2.33% (30) · normal: +0.74% (42) · stormy: -0.06% (18*) |

### close_location_long (small): FAIL, -0.47% over 3750 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.77% (1600) · normal: +0.08% (1817) · hot: +0.95% (262) |
| 20%+ movers (group heat) | cold: +0.32% (1296) · normal: -0.72% (1693) · hot: -1.25% (761) |
| Movers following through | fading: -0.34% (1824) · running: -0.59% (1926) |
| VIX | <20: -0.75% (2393) · 20-30: -1.31% (1087) · 30+: +5.42% (270) |
| S&P trend | up: -0.63% (2804) · down: +0.01% (946) |
| S&P volatility vs normal | quiet: -0.85% (1238) · normal: -0.42% (1966) · stormy: +0.20% (546) |

### coil_breakout_long (main): FAIL, -0.48% over 485 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.76% (118) · normal: -0.19% (271) · hot: +1.51% (96) |
| 20%+ movers (group heat) | cold: +1.46% (104) · normal: -1.52% (240) · hot: -0.14% (141) |
| Movers following through | fading: -0.54% (269) · running: -0.41% (216) |
| VIX | <20: -1.26% (392) · 20-30: +2.86% (85) · 30+: +2.27% (8*) |
| S&P trend | up: -0.55% (462) · down: +1.00% (23*) |
| S&P volatility vs normal | quiet: -1.21% (301) · normal: +0.47% (178) · stormy: +7.80% (6*) |

### sp500_addition_short (main): FAIL, -0.48% over 81 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.65% (18*) · normal: -1.71% (49) · hot: +1.44% (13*) |
| 20%+ movers (group heat) | cold: -10.28% (17*) · normal: +0.62% (47) · hot: +6.26% (17*) |
| Movers following through | fading: -1.64% (50) · running: +1.38% (31) |
| VIX | <20: +0.94% (47) · 20-30: +0.06% (27*) · 30+: -12.16% (7*) |
| S&P trend | up: +0.91% (60) · down: -4.46% (21*) |
| S&P volatility vs normal | quiet: +0.32% (30) · normal: -1.82% (36) · stormy: +1.11% (15*) |

### accumulation_breakout_long (small): FAIL, -0.49% over 270 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.30% (98) · normal: -0.65% (133) · hot: -2.10% (31) |
| 20%+ movers (group heat) | cold: -0.72% (39) · normal: -0.60% (148) · hot: -0.18% (83) |
| Movers following through | fading: -0.98% (129) · running: -0.04% (141) |
| VIX | <20: -0.46% (231) · 20-30: -0.85% (35) · 30+: +1.24% (4*) |
| S&P trend | up: -0.43% (262) · down: -2.56% (8*) |
| S&P volatility vs normal | quiet: +1.93% (116) · normal: -2.31% (147) · stormy: -2.24% (7*) |

### insider_big_bite_allyears_long (small): FAIL, -0.49% over 563 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.02% (105) · normal: +1.28% (257) · hot: -0.16% (176) |
| 20%+ movers (group heat) | cold: +5.33% (89) · normal: -1.42% (294) · hot: -1.85% (180) |
| Movers following through | fading: -0.88% (314) · running: -0.00% (249) |
| VIX | <20: -1.61% (331) · 20-30: +0.84% (192) · 30+: +2.30% (40) |
| S&P trend | up: -1.72% (432) · down: +3.56% (131) |
| S&P volatility vs normal | quiet: -3.13% (196) · normal: +1.20% (269) · stormy: +0.15% (98) |

### dtc_short (main): FAIL, -0.51% over 2231 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.52% (954) · normal: -0.19% (1099) · hot: -2.91% (169) |
| 20%+ movers (group heat) | cold: -0.34% (609) · normal: -0.28% (1077) · hot: -1.15% (545) |
| Movers following through | fading: -0.05% (1046) · running: -0.91% (1185) |
| VIX | <20: -0.93% (1422) · 20-30: +0.88% (675) · 30+: -3.06% (134) |
| S&P trend | up: -0.66% (1718) · down: +0.00% (513) |
| S&P volatility vs normal | quiet: +0.29% (822) · normal: -0.69% (1138) · stormy: -2.17% (271) |

### overnight_attention_long (main): FAIL, -0.52% over 483 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.34% (174) · normal: -1.23% (225) · hot: +2.15% (67) |
| 20%+ movers (group heat) | cold: -1.78% (111) · normal: -0.23% (214) · hot: -0.01% (158) |
| Movers following through | fading: -1.21% (248) · running: +0.22% (235) |
| VIX | <20: -0.13% (289) · 20-30: -1.50% (182) · 30+: +5.05% (12*) |
| S&P trend | up: +0.03% (393) · down: -2.92% (90) |
| S&P volatility vs normal | quiet: +0.05% (197) · normal: -0.88% (219) · stormy: -0.97% (67) |

### quiet_period_long (main): FAIL, -0.52% over 157 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -0.32% (26*) · normal: +0.65% (81) · hot: -2.52% (50) |
| Movers following through | fading: -1.97% (77) · running: +0.87% (80) |
| VIX | <20: -2.69% (95) · 20-30: +3.56% (55) · 30+: -3.23% (7*) |
| S&P trend | up: -0.86% (134) · down: +1.46% (23*) |
| S&P volatility vs normal | quiet: -0.01% (77) · normal: -2.49% (67) · stormy: +6.59% (13*) |

### inventory_glut_short (small): FAIL, -0.54% over 421 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.99% (175) · normal: -0.43% (209) · hot: +1.83% (34) |
| 20%+ movers (group heat) | cold: -2.11% (47) · normal: +0.22% (266) · hot: -1.74% (108) |
| Movers following through | fading: -0.59% (245) · running: -0.47% (176) |
| VIX | <20: +0.89% (267) · 20-30: -5.50% (131) · 30+: +11.02% (23*) |
| S&P trend | up: +0.43% (347) · down: -5.09% (74) |
| S&P volatility vs normal | quiet: -1.40% (150) · normal: +0.43% (224) · stormy: -2.47% (47) |

### loss_debt_raise_short (main): FAIL, -0.57% over 360 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.67% (143) · normal: -0.50% (181) · hot: +2.03% (33) |
| 20%+ movers (group heat) | cold: -2.35% (54) · normal: -0.59% (188) · hot: +0.28% (118) |
| Movers following through | fading: +0.25% (207) · running: -1.67% (153) |
| VIX | <20: +0.28% (222) · 20-30: -1.22% (118) · 30+: -6.04% (20*) |
| S&P trend | up: -0.20% (283) · down: -1.93% (77) |
| S&P volatility vs normal | quiet: +0.72% (159) · normal: -1.01% (150) · stormy: -3.27% (51) |

### intraday_reversal_long (main): FAIL, -0.57% over 4144 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.10% (1333) · normal: -0.60% (2096) · hot: -0.92% (552) |
| 20%+ movers (group heat) | cold: -0.06% (1385) · normal: -0.99% (1933) · hot: -0.43% (826) |
| Movers following through | fading: -0.89% (2076) · running: -0.24% (2068) |
| VIX | <20: -1.14% (2594) · 20-30: -0.45% (1238) · 30+: +3.78% (312) |
| S&P trend | up: -0.89% (3191) · down: +0.53% (953) |
| S&P volatility vs normal | quiet: -0.93% (1513) · normal: -0.13% (2061) · stormy: -1.17% (570) |

### shelf_takedown_absorbed_long (small): FAIL, -0.60% over 546 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.53% (160) · normal: -0.53% (270) · hot: -0.87% (116) |
| 20%+ movers (group heat) | cold: +1.33% (99) · normal: -0.14% (280) · hot: -2.53% (167) |
| Movers following through | fading: -0.59% (291) · running: -0.62% (255) |
| VIX | <20: -0.05% (366) · 20-30: -2.56% (164) · 30+: +6.72% (16*) |
| S&P trend | up: -0.80% (474) · down: +0.67% (72) |
| S&P volatility vs normal | quiet: -1.83% (234) · normal: -0.27% (260) · stormy: +3.26% (52) |

### insider_big_bite_long (main): FAIL, -0.61% over 52 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.54% (9*) · normal: -1.07% (24*) · hot: -1.68% (18*) |
| 20%+ movers (group heat) | cold: -0.49% (23*) · normal: +0.87% (21*) · hot: -4.82% (8*) |
| Movers following through | fading: +1.88% (34) · running: -5.30% (18*) |
| VIX | <20: -0.56% (10*) · 20-30: -1.09% (31) · 30+: +0.73% (11*) |
| S&P trend | up: -6.46% (20*) · down: +3.05% (32) |
| S&P volatility vs normal | quiet: -1.60% (13*) · normal: -2.45% (23*) · stormy: +2.85% (16*) |

### bear_rally_fade_short (main): FAIL, -0.61% over 419 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +14.68% (3*) · normal: -0.96% (91) · hot: -0.65% (325) |
| 20%+ movers (group heat) | cold: +0.50% (63) · normal: -2.71% (113) · hot: +0.08% (243) |
| Movers following through | fading: +0.97% (240) · running: -2.72% (179) |
| VIX | <20: +1.47% (8*) · 20-30: -2.96% (215) · 30+: +1.89% (196) |
| S&P trend | up: n/a (0) · down: -0.61% (419) |
| S&P volatility vs normal | quiet: -8.24% (2*) · normal: -2.14% (105) · stormy: -0.04% (312) |

### borrow_squeeze_long (main): FAIL, -0.61% over 55 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.44% (18*) · normal: -3.14% (13*) · hot: -0.04% (19*) |
| 20%+ movers (group heat) | cold: +20.84% (5*) · normal: +1.51% (27*) · hot: -7.76% (23*) |
| Movers following through | fading: -1.69% (26*) · running: +0.35% (29*) |
| VIX | <20: +0.87% (41) · 20-30: -4.64% (13*) · 30+: -9.00% (1*) |
| S&P trend | up: +0.17% (50) · down: -8.39% (5*) |
| S&P volatility vs normal | quiet: -5.11% (15*) · normal: +2.05% (33) · stormy: -3.53% (7*) |

### deadcat_short (main): FAIL, -0.61% over 395 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.57% (2*) · normal: +4.04% (52) · hot: -1.43% (332) |
| 20%+ movers (group heat) | cold: -2.67% (95) · normal: -1.11% (175) · hot: +1.64% (125) |
| Movers following through | fading: -0.39% (239) · running: -0.95% (156) |
| VIX | <20: +0.18% (212) · 20-30: -1.73% (148) · 30+: -0.73% (35) |
| S&P trend | up: +0.19% (285) · down: -2.69% (110) |
| S&P volatility vs normal | quiet: +1.80% (115) · normal: -1.11% (198) · stormy: -2.79% (82) |

### si_breakout_long (small): FAIL, -0.62% over 303 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.49% (36) · normal: -1.22% (121) · hot: +0.34% (146) |
| 20%+ movers (group heat) | cold: +2.76% (39) · normal: +0.61% (144) · hot: -3.19% (120) |
| Movers following through | fading: +1.89% (136) · running: -2.66% (167) |
| VIX | <20: -0.73% (218) · 20-30: +1.17% (71) · 30+: -7.95% (14*) |
| S&P trend | up: -0.64% (278) · down: -0.37% (25*) |
| S&P volatility vs normal | quiet: -0.13% (161) · normal: -1.47% (129) · stormy: +1.77% (13*) |

### deregistration_short (main): FAIL, -0.64% over 129 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.60% (42) · normal: -0.19% (68) · hot: -2.69% (18*) |
| 20%+ movers (group heat) | cold: -4.07% (37) · normal: +1.61% (62) · hot: -1.06% (30) |
| Movers following through | fading: -0.86% (61) · running: -0.44% (68) |
| VIX | <20: +0.21% (78) · 20-30: -0.35% (44) · 30+: -11.99% (7*) |
| S&P trend | up: +0.10% (104) · down: -3.70% (25*) |
| S&P volatility vs normal | quiet: -1.09% (45) · normal: -0.68% (70) · stormy: +1.03% (14*) |

### stocks_in_play_orb (main): FAIL, -0.67% over 5621 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.69% (2092) · normal: -0.63% (2873) · hot: -0.73% (524) |
| 20%+ movers (group heat) | cold: -0.60% (1641) · normal: -0.62% (2711) · hot: -0.85% (1269) |
| Movers following through | fading: -0.66% (2846) · running: -0.68% (2775) |
| VIX | <20: -0.73% (3503) · 20-30: -0.54% (1803) · 30+: -0.65% (315) |
| S&P trend | up: -0.72% (4437) · down: -0.45% (1184) |
| S&P volatility vs normal | quiet: -0.74% (2207) · normal: -0.69% (2742) · stormy: -0.36% (672) |

### gap_down_reclaim_long (main): FAIL, -0.68% over 259 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +3.85% (20*) · normal: -0.63% (101) · hot: -1.09% (136) |
| 20%+ movers (group heat) | cold: +0.27% (51) · normal: -0.51% (138) · hot: -1.73% (70) |
| Movers following through | fading: +0.85% (125) · running: -2.12% (134) |
| VIX | <20: -1.15% (160) · 20-30: +1.41% (80) · 30+: -5.58% (19*) |
| S&P trend | up: -0.25% (198) · down: -2.10% (61) |
| S&P volatility vs normal | quiet: -0.74% (87) · normal: +0.03% (133) · stormy: -2.99% (39) |

### same_month_seasonality_long (small): FAIL, -0.68% over 579 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.63% (317) · normal: -0.51% (237) · hot: -3.04% (25*) |
| 20%+ movers (group heat) | cold: -0.30% (155) · normal: -0.92% (325) · hot: -0.52% (99) |
| Movers following through | fading: +0.79% (246) · running: -1.78% (333) |
| VIX | <20: -0.98% (374) · 20-30: -0.16% (168) · 30+: -0.09% (37) |
| S&P trend | up: -0.92% (461) · down: +0.24% (118) |
| S&P volatility vs normal | quiet: +2.64% (205) · normal: -1.75% (306) · stormy: -5.94% (68) |

### despac_close_short (main): FAIL, -0.70% over 14 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.34% (5*) · normal: +5.59% (7*) · hot: -11.12% (2*) |
| 20%+ movers (group heat) | cold: -4.25% (1*) · normal: -0.81% (7*) · hot: +0.02% (6*) |
| Movers following through | fading: +3.31% (6*) · running: -3.71% (8*) |
| VIX | <20: -0.21% (11*) · 20-30: -2.50% (3*) · 30+: n/a (0) |
| S&P trend | up: -0.70% (14*) · down: n/a (0) |
| S&P volatility vs normal | quiet: -9.74% (2*) · normal: +1.21% (11*) · stormy: -3.65% (1*) |

### up_streak_long (main): FAIL, -0.71% over 727 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.25% (445) · normal: -1.18% (247) · hot: -0.45% (30) |
| 20%+ movers (group heat) | cold: +0.11% (154) · normal: -0.28% (385) · hot: -2.27% (188) |
| Movers following through | fading: -0.81% (294) · running: -0.64% (433) |
| VIX | <20: -0.61% (548) · 20-30: -1.00% (171) · 30+: -1.28% (8*) |
| S&P trend | up: -0.55% (640) · down: -1.85% (87) |
| S&P volatility vs normal | quiet: -0.55% (290) · normal: -0.68% (359) · stormy: -1.44% (78) |

### insider_sell_cluster_allyears_short (small): FAIL, -0.72% over 290 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.12% (128) · normal: -0.37% (122) · hot: -5.06% (37) |
| 20%+ movers (group heat) | cold: -1.46% (36) · normal: +1.11% (126) · hot: -2.31% (128) |
| Movers following through | fading: +0.03% (173) · running: -1.82% (117) |
| VIX | <20: -0.07% (165) · 20-30: -1.05% (119) · 30+: -11.95% (6*) |
| S&P trend | up: -1.13% (240) · down: +1.27% (50) |
| S&P volatility vs normal | quiet: -1.92% (148) · normal: +0.49% (127) · stormy: +0.93% (15*) |

### daytime_reversal_long (small): FAIL, -0.73% over 1007 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.77% (492) · normal: +0.09% (384) · hot: -1.89% (78) |
| 20%+ movers (group heat) | cold: +1.68% (105) · normal: -0.47% (632) · hot: -2.28% (270) |
| Movers following through | fading: -1.03% (633) · running: -0.21% (374) |
| VIX | <20: -1.23% (681) · 20-30: +1.98% (277) · 30+: -9.04% (49) |
| S&P trend | up: -0.90% (865) · down: +0.31% (142) |
| S&P volatility vs normal | quiet: -1.58% (339) · normal: -0.67% (565) · stormy: +1.75% (103) |

### goodwill_bloat_short (small): FAIL, -0.74% over 444 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.04% (244) · normal: -0.71% (169) · hot: -1.08% (20*) |
| 20%+ movers (group heat) | cold: +0.12% (55) · normal: -0.73% (278) · hot: -1.19% (111) |
| Movers following through | fading: +0.77% (270) · running: -3.08% (174) |
| VIX | <20: +0.51% (263) · 20-30: -1.95% (146) · 30+: -5.01% (35) |
| S&P trend | up: -0.74% (349) · down: -0.74% (95) |
| S&P volatility vs normal | quiet: -0.89% (170) · normal: -1.54% (211) · stormy: +2.37% (63) |

### trend_factor_long (main): FAIL, -0.74% over 567 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.21% (140) · normal: +1.32% (230) · hot: -1.39% (197) |
| 20%+ movers (group heat) | cold: +5.77% (80) · normal: -1.24% (362) · hot: -3.44% (125) |
| Movers following through | fading: -1.43% (274) · running: -0.09% (293) |
| VIX | <20: -3.68% (365) · 20-30: +5.76% (162) · 30+: -0.26% (40) |
| S&P trend | up: -2.92% (453) · down: +7.93% (114) |
| S&P volatility vs normal | quiet: -2.17% (201) · normal: -1.04% (299) · stormy: +4.90% (67) |

### earn_gapdown_rebound_long (main): FAIL, -0.74% over 3417 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.69% (249) · normal: -0.89% (1575) · hot: -0.43% (1540) |
| 20%+ movers (group heat) | cold: +1.29% (609) · normal: -0.58% (1786) · hot: -2.23% (1022) |
| Movers following through | fading: -1.24% (1795) · running: -0.19% (1622) |
| VIX | <20: -1.85% (2137) · 20-30: +1.01% (1116) · 30+: +1.78% (164) |
| S&P trend | up: -1.38% (2673) · down: +1.57% (744) |
| S&P volatility vs normal | quiet: -1.83% (1105) · normal: -0.43% (1814) · stormy: +0.54% (498) |

### growth_dip_long (small): FAIL, -0.76% over 393 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.37% (212) · normal: +0.08% (156) · hot: -0.90% (25*) |
| 20%+ movers (group heat) | cold: +0.93% (54) · normal: -1.74% (257) · hot: +1.18% (82) |
| Movers following through | fading: -1.64% (246) · running: +0.70% (147) |
| VIX | <20: -4.00% (219) · 20-30: +2.86% (142) · 30+: +5.26% (32) |
| S&P trend | up: -1.78% (299) · down: +2.45% (94) |
| S&P volatility vs normal | quiet: -2.87% (146) · normal: +0.90% (187) · stormy: -0.82% (60) |

### default_short (main): FAIL, -0.77% over 56 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.07% (24*) · normal: -0.90% (23*) · hot: +0.39% (9*) |
| 20%+ movers (group heat) | cold: -5.13% (16*) · normal: +1.37% (25*) · hot: +0.33% (15*) |
| Movers following through | fading: -0.45% (33) · running: -1.23% (23*) |
| VIX | <20: +1.29% (38) · 20-30: -4.05% (16*) · 30+: -13.56% (2*) |
| S&P trend | up: -0.28% (50) · down: -4.80% (6*) |
| S&P volatility vs normal | quiet: +0.36% (25*) · normal: -0.20% (26*) · stormy: -9.37% (5*) |

### theme_laggard_long (main): FAIL, -0.78% over 3533 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.06% (620) · normal: -0.99% (1996) · hot: -0.12% (914) |
| 20%+ movers (group heat) | cold: -1.36% (527) · normal: -1.34% (1122) · hot: -0.28% (1884) |
| Movers following through | fading: -0.46% (1398) · running: -0.98% (2135) |
| VIX | <20: -1.76% (1278) · 20-30: -0.40% (1572) · 30+: +0.20% (683) |
| S&P trend | up: -1.56% (1671) · down: -0.07% (1862) |
| S&P volatility vs normal | quiet: -0.28% (551) · normal: -1.66% (1601) · stormy: +0.06% (1381) |

### dilution_short (small): FAIL, -0.78% over 728 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.25% (392) · normal: -1.07% (302) · hot: -4.40% (34) |
| 20%+ movers (group heat) | cold: -1.51% (117) · normal: -0.05% (496) · hot: -3.21% (115) |
| Movers following through | fading: -2.14% (339) · running: +0.40% (389) |
| VIX | <20: -0.68% (475) · 20-30: -1.64% (219) · 30+: +3.33% (34) |
| S&P trend | up: -0.45% (610) · down: -2.51% (118) |
| S&P volatility vs normal | quiet: -1.67% (279) · normal: -0.51% (375) · stormy: +1.16% (74) |

### gap_fail_short (main): FAIL, -0.79% over 491 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.66% (91) · normal: +0.17% (212) · hot: -1.26% (175) |
| 20%+ movers (group heat) | cold: +0.98% (81) · normal: -2.25% (226) · hot: +0.23% (184) |
| Movers following through | fading: -0.67% (264) · running: -0.92% (227) |
| VIX | <20: +0.43% (344) · 20-30: -3.74% (130) · 30+: -2.96% (17*) |
| S&P trend | up: -0.55% (466) · down: -5.24% (25*) |
| S&P volatility vs normal | quiet: +1.01% (232) · normal: -2.22% (227) · stormy: -3.64% (32) |

### bear_market_leader_long (small): FAIL, -0.79% over 383 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.64% (61) · normal: -0.72% (214) · hot: +0.11% (108) |
| 20%+ movers (group heat) | cold: -0.44% (151) · normal: +0.08% (175) · hot: -4.38% (57) |
| Movers following through | fading: -3.17% (166) · running: +1.03% (217) |
| VIX | <20: -11.91% (18*) · 20-30: -1.46% (289) · 30+: +4.39% (76) |
| S&P trend | up: n/a (0) · down: -0.79% (383) |
| S&P volatility vs normal | quiet: -7.87% (9*) · normal: -2.82% (204) · stormy: +2.02% (170) |

### goodwill_bloat_short (main): FAIL, -0.82% over 949 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.55% (435) · normal: -0.18% (433) · hot: -0.56% (75) |
| 20%+ movers (group heat) | cold: -0.68% (148) · normal: -1.44% (604) · hot: +0.96% (197) |
| Movers following through | fading: +0.01% (502) · running: -1.75% (447) |
| VIX | <20: +0.56% (584) · 20-30: -2.94% (290) · 30+: -3.37% (75) |
| S&P trend | up: -0.11% (713) · down: -2.96% (236) |
| S&P volatility vs normal | quiet: -0.59% (326) · normal: -1.00% (466) · stormy: -0.79% (157) |

### loss_debt_raise_short (small): FAIL, -0.82% over 355 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.35% (139) · normal: -1.42% (161) · hot: +3.82% (46) |
| 20%+ movers (group heat) | cold: +2.34% (64) · normal: -2.74% (188) · hot: +0.71% (103) |
| Movers following through | fading: -0.41% (209) · running: -1.41% (146) |
| VIX | <20: +0.13% (241) · 20-30: -3.28% (100) · 30+: +0.32% (14*) |
| S&P trend | up: -0.87% (303) · down: -0.56% (52) |
| S&P volatility vs normal | quiet: +1.24% (159) · normal: -3.75% (158) · stormy: +2.71% (38) |

### low_noa_long (main): FAIL, -0.84% over 704 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.37% (343) · normal: -2.39% (304) · hot: +0.09% (56) |
| 20%+ movers (group heat) | cold: -0.34% (63) · normal: -0.90% (467) · hot: -0.87% (174) |
| Movers following through | fading: -2.40% (409) · running: +1.32% (295) |
| VIX | <20: -0.73% (429) · 20-30: +1.89% (222) · 30+: -13.22% (53) |
| S&P trend | up: -0.96% (585) · down: -0.25% (119) |
| S&P volatility vs normal | quiet: -0.12% (252) · normal: -1.21% (364) · stormy: -1.38% (88) |

### insider_crowded_allyears_long (small): FAIL, -0.85% over 362 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (92) · normal: -1.27% (180) · hot: -0.08% (85) |
| 20%+ movers (group heat) | cold: +0.89% (50) · normal: -2.51% (188) · hot: +0.95% (124) |
| Movers following through | fading: -1.48% (182) · running: -0.22% (180) |
| VIX | <20: -0.36% (237) · 20-30: -1.88% (102) · 30+: -1.38% (23*) |
| S&P trend | up: -0.65% (286) · down: -1.61% (76) |
| S&P volatility vs normal | quiet: -1.05% (123) · normal: +0.67% (179) · stormy: -5.00% (60) |

### overnight_attention_long (small): FAIL, -0.85% over 602 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.77% (286) · normal: -0.31% (231) · hot: -3.58% (59) |
| 20%+ movers (group heat) | cold: -1.26% (124) · normal: -0.76% (299) · hot: -0.73% (179) |
| Movers following through | fading: -0.79% (300) · running: -0.92% (302) |
| VIX | <20: -0.74% (405) · 20-30: -1.19% (182) · 30+: +0.15% (15*) |
| S&P trend | up: -0.73% (508) · down: -1.55% (94) |
| S&P volatility vs normal | quiet: -0.54% (259) · normal: -1.27% (286) · stormy: -0.21% (57) |

### stocks_in_play_orb (small): FAIL, -0.87% over 1356 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.96% (340) · normal: -0.61% (554) · hot: -1.04% (373) |
| 20%+ movers (group heat) | cold: -0.61% (295) · normal: -0.83% (699) · hot: -1.15% (362) |
| Movers following through | fading: -0.67% (671) · running: -1.06% (685) |
| VIX | <20: -0.91% (770) · 20-30: -0.81% (508) · 30+: -0.80% (78) |
| S&P trend | up: -0.91% (1094) · down: -0.68% (262) |
| S&P volatility vs normal | quiet: -1.04% (601) · normal: -0.81% (595) · stormy: -0.46% (160) |

### rights_plan_long (main): FAIL, -0.87% over 75 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.14% (24*) · normal: +0.41% (39) · hot: -4.50% (12*) |
| 20%+ movers (group heat) | cold: -0.18% (27*) · normal: +2.21% (30) · hot: -7.04% (18*) |
| Movers following through | fading: -2.32% (36) · running: +0.46% (39) |
| VIX | <20: -0.60% (39) · 20-30: -1.81% (30) · 30+: +2.00% (6*) |
| S&P trend | up: -1.53% (54) · down: +0.83% (21*) |
| S&P volatility vs normal | quiet: -2.56% (29*) · normal: -1.32% (35) · stormy: +4.98% (11*) |

### daytime_reversal_short (main): FAIL, -0.87% over 579 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.60% (280) · normal: -0.27% (251) · hot: +0.22% (28*) |
| 20%+ movers (group heat) | cold: -1.34% (69) · normal: -0.76% (372) · hot: -0.93% (138) |
| Movers following through | fading: -0.08% (333) · running: -1.95% (246) |
| VIX | <20: -1.37% (365) · 20-30: -1.01% (167) · 30+: +3.50% (47) |
| S&P trend | up: -1.04% (469) · down: -0.18% (110) |
| S&P volatility vs normal | quiet: -2.18% (226) · normal: -0.08% (283) · stormy: +0.12% (70) |

### follow_through_noholiday_long (small): FAIL, -0.89% over 2943 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.46% (214) · normal: -0.88% (1465) · hot: -0.74% (1085) |
| 20%+ movers (group heat) | cold: +0.63% (369) · normal: -1.16% (1590) · hot: -1.02% (984) |
| Movers following through | fading: -0.72% (196) · running: -0.90% (2747) |
| VIX | <20: -0.49% (1549) · 20-30: -0.83% (1202) · 30+: -4.48% (192) |
| S&P trend | up: -0.96% (1826) · down: -0.78% (1117) |
| S&P volatility vs normal | quiet: -0.71% (868) · normal: -0.62% (1319) · stormy: -1.56% (756) |

### late_results_short (main): FAIL, -0.90% over 304 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.72% (126) · normal: -1.18% (154) · hot: +0.39% (20*) |
| 20%+ movers (group heat) | cold: -4.66% (51) · normal: -1.00% (185) · hot: +2.21% (68) |
| Movers following through | fading: +0.04% (158) · running: -1.91% (146) |
| VIX | <20: -0.28% (142) · 20-30: +0.75% (122) · 30+: -8.09% (40) |
| S&P trend | up: +0.55% (228) · down: -5.22% (76) |
| S&P volatility vs normal | quiet: +2.39% (110) · normal: -1.97% (119) · stormy: -4.01% (75) |

### industry_relative_dip_long (small): FAIL, -0.91% over 1044 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.67% (156) · normal: -0.47% (413) · hot: -0.66% (455) |
| 20%+ movers (group heat) | cold: +0.13% (139) · normal: -0.13% (547) · hot: -2.49% (358) |
| Movers following through | fading: -1.25% (501) · running: -0.59% (543) |
| VIX | <20: -1.83% (635) · 20-30: +0.17% (364) · 30+: +3.37% (45) |
| S&P trend | up: -1.59% (770) · down: +1.01% (274) |
| S&P volatility vs normal | quiet: -1.13% (346) · normal: -0.65% (521) · stormy: -1.24% (177) |

### leader_pullback_long (main): FAIL, -0.91% over 1114 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.95% (354) · normal: -1.64% (632) · hot: -2.49% (128) |
| 20%+ movers (group heat) | cold: +0.47% (235) · normal: -1.71% (526) · hot: -0.65% (353) |
| Movers following through | fading: -2.61% (649) · running: +1.47% (465) |
| VIX | <20: -1.01% (722) · 20-30: -2.60% (343) · 30+: +12.42% (49) |
| S&P trend | up: -1.01% (993) · down: -0.07% (121) |
| S&P volatility vs normal | quiet: -1.06% (514) · normal: -0.14% (505) · stormy: -4.21% (95) |

### insider_crowded_long (main): FAIL, -0.94% over 158 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.56% (37) · normal: -0.45% (92) · hot: -6.75% (27*) |
| 20%+ movers (group heat) | cold: +2.28% (49) · normal: -2.84% (78) · hot: -1.27% (31) |
| Movers following through | fading: -1.96% (88) · running: +0.34% (70) |
| VIX | <20: -3.74% (47) · 20-30: +0.00% (87) · 30+: +1.10% (24*) |
| S&P trend | up: -2.55% (87) · down: +1.03% (71) |
| S&P volatility vs normal | quiet: -1.45% (50) · normal: +1.03% (65) · stormy: -3.34% (43) |

### cfo_buy_long (small): FAIL, -0.97% over 330 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.17% (45) · normal: +0.14% (156) · hot: -2.37% (114) |
| 20%+ movers (group heat) | cold: -4.12% (40) · normal: -1.96% (185) · hot: +1.99% (105) |
| Movers following through | fading: -1.58% (177) · running: -0.26% (153) |
| VIX | <20: -1.18% (191) · 20-30: -1.52% (112) · 30+: +2.84% (27*) |
| S&P trend | up: -0.41% (240) · down: -2.46% (90) |
| S&P volatility vs normal | quiet: -0.90% (124) · normal: -0.12% (137) · stormy: -2.79% (69) |

### theme_laggard_long (small): FAIL, -0.98% over 1777 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.46% (389) · normal: -0.93% (979) · hot: -0.69% (405) |
| 20%+ movers (group heat) | cold: -1.48% (218) · normal: -2.31% (376) · hot: -0.47% (1183) |
| Movers following through | fading: +0.06% (809) · running: -1.85% (968) |
| VIX | <20: -1.94% (636) · 20-30: -1.02% (778) · 30+: +0.79% (363) |
| S&P trend | up: -1.73% (901) · down: -0.21% (876) |
| S&P volatility vs normal | quiet: -0.93% (258) · normal: -2.05% (820) · stormy: +0.25% (699) |

### lockup_short (small): FAIL, -0.99% over 249 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.55% (51) · normal: -0.37% (63) · hot: -1.70% (15*) |
| 20%+ movers (group heat) | cold: -0.39% (63) · normal: -2.07% (127) · hot: +0.69% (59) |
| Movers following through | fading: -0.53% (134) · running: -1.52% (115) |
| VIX | <20: -0.46% (156) · 20-30: -1.13% (81) · 30+: -6.95% (12*) |
| S&P trend | up: -0.73% (216) · down: -2.67% (33) |
| S&P volatility vs normal | quiet: -0.97% (96) · normal: -0.52% (124) · stormy: -3.03% (29*) |

### tender_target_long (main): FAIL, -1.00% over 58 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.95% (19*) · normal: -1.30% (36) · hot: -9.65% (3*) |
| 20%+ movers (group heat) | cold: +0.20% (21*) · normal: -1.89% (26*) · hot: -1.17% (11*) |
| Movers following through | fading: -2.36% (26*) · running: +0.11% (32) |
| VIX | <20: -1.35% (41) · 20-30: +0.19% (13*) · 30+: -1.22% (4*) |
| S&P trend | up: -0.82% (47) · down: -1.75% (11*) |
| S&P volatility vs normal | quiet: -0.37% (18*) · normal: +0.98% (32) · stormy: -10.31% (8*) |

### gross_profitability_long (small): FAIL, -1.01% over 1080 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.24% (548) · normal: -1.65% (457) · hot: -5.23% (62) |
| 20%+ movers (group heat) | cold: +0.35% (118) · normal: -0.60% (696) · hot: -2.67% (266) |
| Movers following through | fading: -1.54% (638) · running: -0.23% (442) |
| VIX | <20: -2.27% (682) · 20-30: +2.04% (324) · 30+: -2.72% (74) |
| S&P trend | up: -1.35% (914) · down: +0.87% (166) |
| S&P volatility vs normal | quiet: -0.55% (461) · normal: -1.75% (508) · stormy: +0.51% (111) |

### friday_evening_8k_short (small): FAIL, -1.04% over 216 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.44% (68) · normal: +0.58% (115) · hot: -1.49% (23*) |
| 20%+ movers (group heat) | cold: -0.74% (23*) · normal: -2.35% (112) · hot: +0.70% (81) |
| Movers following through | fading: -0.56% (122) · running: -1.66% (94) |
| VIX | <20: -0.45% (119) · 20-30: -1.47% (84) · 30+: -3.62% (13*) |
| S&P trend | up: -1.22% (161) · down: -0.52% (55) |
| S&P volatility vs normal | quiet: -2.62% (86) · normal: +0.67% (99) · stormy: -2.10% (31) |

### same_month_seasonality_long (main): FAIL, -1.05% over 1027 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.96% (505) · normal: -0.50% (475) · hot: -7.50% (47) |
| 20%+ movers (group heat) | cold: -1.46% (286) · normal: -0.74% (609) · hot: -1.54% (132) |
| Movers following through | fading: -0.05% (436) · running: -1.78% (591) |
| VIX | <20: -2.00% (528) · 20-30: +0.85% (394) · 30+: -3.38% (105) |
| S&P trend | up: -1.50% (759) · down: +0.24% (268) |
| S&P volatility vs normal | quiet: +0.92% (335) · normal: -2.43% (532) · stormy: -0.55% (160) |

### month_end_losers_long (main): FAIL, -1.06% over 1769 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.21% (673) · normal: -1.23% (709) · hot: -1.73% (324) |
| 20%+ movers (group heat) | cold: -0.10% (510) · normal: -1.69% (959) · hot: -0.66% (300) |
| Movers following through | fading: -2.57% (720) · running: -0.02% (1049) |
| VIX | <20: -0.65% (1170) · 20-30: -2.18% (539) · 30+: +1.10% (60) |
| S&P trend | up: -1.24% (1380) · down: -0.42% (389) |
| S&P volatility vs normal | quiet: -1.24% (600) · normal: +0.82% (930) · stormy: -7.92% (239) |

### quiet_catalyst_long (main): FAIL, -1.07% over 70 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +7.73% (1*) · normal: -4.35% (19*) · hot: -0.04% (47) |
| 20%+ movers (group heat) | cold: +4.51% (17*) · normal: -3.52% (33) · hot: -1.77% (20*) |
| Movers following through | fading: -2.77% (31) · running: +0.29% (39) |
| VIX | <20: -1.55% (45) · 20-30: -0.20% (23*) · 30+: -0.28% (2*) |
| S&P trend | up: -2.25% (58) · down: +4.67% (12*) |
| S&P volatility vs normal | quiet: -3.44% (19*) · normal: -0.36% (44) · stormy: +0.96% (7*) |

### preannounce_drop_short (small): FAIL, -1.09% over 229 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.41% (3*) · normal: -2.45% (111) · hot: +0.23% (115) |
| 20%+ movers (group heat) | cold: -1.49% (19*) · normal: -0.86% (125) · hot: -1.34% (85) |
| Movers following through | fading: -1.59% (116) · running: -0.57% (113) |
| VIX | <20: +1.21% (132) · 20-30: -2.29% (66) · 30+: -8.30% (31) |
| S&P trend | up: +0.56% (162) · down: -5.07% (67) |
| S&P volatility vs normal | quiet: -1.82% (75) · normal: +0.99% (104) · stormy: -4.31% (50) |

### passive_13g_long (main): FAIL, -1.09% over 4037 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.14% (1347) · normal: -1.46% (2055) · hot: -0.81% (473) |
| 20%+ movers (group heat) | cold: -1.55% (644) · normal: -1.02% (1747) · hot: -0.99% (1646) |
| Movers following through | fading: -0.48% (1539) · running: -1.47% (2498) |
| VIX | <20: -0.44% (2359) · 20-30: -2.68% (1567) · 30+: +7.55% (111) |
| S&P trend | up: -1.12% (3585) · down: -0.86% (452) |
| S&P volatility vs normal | quiet: -2.50% (1563) · normal: +1.19% (1776) · stormy: -3.75% (698) |

### first_new_high_long (small): FAIL, -1.09% over 578 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.05% (65) · normal: -0.99% (267) · hot: -1.77% (246) |
| 20%+ movers (group heat) | cold: -1.76% (110) · normal: -0.07% (301) · hot: -2.50% (167) |
| Movers following through | fading: -1.11% (236) · running: -1.08% (342) |
| VIX | <20: -2.04% (395) · 20-30: +0.78% (160) · 30+: +2.10% (23*) |
| S&P trend | up: -1.30% (482) · down: -0.07% (96) |
| S&P volatility vs normal | quiet: -3.14% (213) · normal: -0.00% (315) · stormy: +0.77% (50) |

### meeting_runup_long (small): FAIL, -1.11% over 450 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.34% (170) · normal: -2.25% (234) · hot: +1.80% (46) |
| 20%+ movers (group heat) | cold: +6.25% (101) · normal: -4.97% (276) · hot: +3.28% (73) |
| Movers following through | fading: -2.88% (244) · running: +0.98% (206) |
| VIX | <20: -0.57% (267) · 20-30: -5.76% (138) · 30+: +9.90% (45) |
| S&P trend | up: -0.51% (315) · down: -2.53% (135) |
| S&P volatility vs normal | quiet: -0.75% (140) · normal: -1.08% (212) · stormy: -1.71% (98) |

### insider_big_bite_long (small): FAIL, -1.12% over 84 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.06% (11*) · normal: -0.22% (42) · hot: -2.93% (26*) |
| 20%+ movers (group heat) | cold: -1.10% (21*) · normal: -0.67% (41) · hot: -1.97% (22*) |
| Movers following through | fading: -3.77% (52) · running: +3.18% (32) |
| VIX | <20: -4.99% (23*) · 20-30: +0.01% (46) · 30+: +1.36% (15*) |
| S&P trend | up: -5.54% (47) · down: +4.50% (37) |
| S&P volatility vs normal | quiet: -2.39% (28*) · normal: -3.49% (34) · stormy: +4.16% (22*) |

### earn_gapdown_rebound_long (small): FAIL, -1.13% over 953 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.85% (78) · normal: -0.27% (353) · hot: -1.33% (490) |
| 20%+ movers (group heat) | cold: -0.73% (117) · normal: -0.57% (543) · hot: -2.32% (293) |
| Movers following through | fading: -0.87% (547) · running: -1.48% (406) |
| VIX | <20: -1.86% (603) · 20-30: -0.14% (309) · 30+: +2.24% (41) |
| S&P trend | up: -1.24% (779) · down: -0.63% (174) |
| S&P volatility vs normal | quiet: -1.40% (373) · normal: -1.24% (457) · stormy: +0.12% (123) |

### intraday_condition_entry_long (small): FAIL, -1.14% over 395 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.59% (71) · normal: -1.88% (131) · hot: -0.37% (159) |
| 20%+ movers (group heat) | cold: +1.97% (180) · normal: -4.92% (150) · hot: -1.01% (65) |
| Movers following through | fading: -2.06% (217) · running: -0.01% (178) |
| VIX | <20: -1.81% (171) · 20-30: -1.01% (184) · 30+: +1.20% (40) |
| S&P trend | up: -1.93% (276) · down: +0.70% (119) |
| S&P volatility vs normal | quiet: -1.66% (124) · normal: -0.62% (209) · stormy: -1.81% (62) |

### offering_withdrawn_long (main): FAIL, -1.14% over 32 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.23% (8*) · normal: +2.81% (21*) · hot: -23.27% (3*) |
| 20%+ movers (group heat) | cold: -4.50% (9*) · normal: -1.19% (13*) · hot: +1.94% (10*) |
| Movers following through | fading: -0.33% (15*) · running: -1.86% (17*) |
| VIX | <20: +0.51% (26*) · 20-30: -3.32% (5*) · 30+: -33.36% (1*) |
| S&P trend | up: +0.03% (29*) · down: -12.46% (3*) |
| S&P volatility vs normal | quiet: +0.56% (9*) · normal: -0.56% (21*) · stormy: -14.94% (2*) |

### friday_evening_8k_short (main): FAIL, -1.18% over 184 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.69% (84) · normal: -0.21% (77) · hot: +0.26% (22*) |
| 20%+ movers (group heat) | cold: -4.98% (17*) · normal: -3.51% (90) · hot: +2.38% (77) |
| Movers following through | fading: -0.83% (105) · running: -1.66% (79) |
| VIX | <20: -2.02% (110) · 20-30: +0.62% (67) · 30+: -5.27% (7*) |
| S&P trend | up: -1.46% (146) · down: -0.13% (38) |
| S&P volatility vs normal | quiet: -3.78% (62) · normal: +0.16% (98) · stormy: +0.04% (24*) |

### ext_volume_gap_long (main): FAIL, -1.19% over 410 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.79% (183) · normal: -0.91% (177) · hot: -3.90% (37) |
| 20%+ movers (group heat) | cold: +1.61% (70) · normal: -1.16% (184) · hot: -2.48% (156) |
| Movers following through | fading: -1.82% (205) · running: -0.57% (205) |
| VIX | <20: -1.71% (302) · 20-30: +0.55% (100) · 30+: -3.61% (8*) |
| S&P trend | up: -1.33% (379) · down: +0.49% (31) |
| S&P volatility vs normal | quiet: -0.87% (215) · normal: -1.39% (169) · stormy: -2.60% (26*) |

### bear_rally_fade_short (small): FAIL, -1.21% over 293 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.65% (1*) · normal: +0.22% (77) · hot: -1.66% (215) |
| 20%+ movers (group heat) | cold: -3.10% (70) · normal: -1.03% (104) · hot: -0.26% (119) |
| Movers following through | fading: -0.95% (138) · running: -1.45% (155) |
| VIX | <20: +3.01% (15*) · 20-30: -1.77% (174) · 30+: -0.89% (104) |
| S&P trend | up: n/a (0) · down: -1.21% (293) |
| S&P volatility vs normal | quiet: n/a (0) · normal: -1.58% (102) · stormy: -1.02% (191) |

### daytime_reversal_short (small): FAIL, -1.22% over 564 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.48% (258) · normal: -4.11% (212) · hot: +1.31% (37) |
| 20%+ movers (group heat) | cold: -6.68% (66) · normal: -1.39% (363) · hot: +1.89% (135) |
| Movers following through | fading: +0.35% (327) · running: -3.39% (237) |
| VIX | <20: -0.78% (355) · 20-30: -3.46% (161) · 30+: +2.96% (48) |
| S&P trend | up: -1.80% (459) · down: +1.28% (105) |
| S&P volatility vs normal | quiet: +0.54% (216) · normal: -3.30% (281) · stormy: +1.80% (67) |

### follow_through_long (small): FAIL, -1.24% over 2919 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.38% (215) · normal: -1.35% (1454) · hot: -0.75% (1072) |
| 20%+ movers (group heat) | cold: -0.61% (704) · normal: -1.64% (1415) · hot: -1.10% (800) |
| Movers following through | fading: -2.79% (234) · running: -1.11% (2685) |
| VIX | <20: -1.17% (1646) · 20-30: -0.97% (1140) · 30+: -4.43% (133) |
| S&P trend | up: -1.56% (1980) · down: -0.57% (939) |
| S&P volatility vs normal | quiet: -1.58% (801) · normal: -1.30% (1451) · stormy: -0.71% (667) |

### down_resilience_long (main): FAIL, -1.29% over 1123 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.13% (506) · normal: +0.30% (469) · hot: -5.95% (133) |
| 20%+ movers (group heat) | cold: +0.75% (256) · normal: -1.53% (732) · hot: -3.88% (135) |
| Movers following through | fading: -1.52% (550) · running: -1.07% (573) |
| VIX | <20: -2.20% (733) · 20-30: +4.67% (299) · 30+: -13.56% (91) |
| S&P trend | up: -1.54% (922) · down: -0.16% (201) |
| S&P volatility vs normal | quiet: -0.58% (435) · normal: -1.82% (564) · stormy: -1.38% (124) |

### low_noa_long (small): FAIL, -1.30% over 881 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.36% (437) · normal: -1.19% (369) · hot: -7.43% (65) |
| 20%+ movers (group heat) | cold: -1.99% (105) · normal: -0.80% (560) · hot: -2.27% (216) |
| Movers following through | fading: -0.84% (500) · running: -1.90% (381) |
| VIX | <20: -2.80% (591) · 20-30: +6.49% (241) · 30+: -21.52% (49) |
| S&P trend | up: -1.87% (764) · down: +2.41% (117) |
| S&P volatility vs normal | quiet: -1.17% (257) · normal: -1.70% (546) · stormy: +1.06% (78) |

### agreement_termination_short (main): FAIL, -1.31% over 248 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.74% (98) · normal: -0.63% (115) · hot: -10.28% (34) |
| 20%+ movers (group heat) | cold: +0.72% (53) · normal: -1.85% (136) · hot: -1.90% (59) |
| Movers following through | fading: -0.86% (132) · running: -1.83% (116) |
| VIX | <20: +1.30% (156) · 20-30: -6.18% (82) · 30+: -2.09% (10*) |
| S&P trend | up: -0.92% (208) · down: -3.34% (40) |
| S&P volatility vs normal | quiet: -2.10% (108) · normal: -0.58% (114) · stormy: -1.25% (26*) |

### gap_fail_short (small): FAIL, -1.32% over 204 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.63% (32) · normal: +0.62% (80) · hot: -3.67% (79) |
| 20%+ movers (group heat) | cold: -2.25% (33) · normal: -1.23% (87) · hot: -1.05% (84) |
| Movers following through | fading: -0.33% (104) · running: -2.35% (100) |
| VIX | <20: +0.68% (123) · 20-30: -5.03% (72) · 30+: +0.96% (9*) |
| S&P trend | up: -0.34% (174) · down: -7.01% (30) |
| S&P volatility vs normal | quiet: +1.50% (81) · normal: -2.58% (102) · stormy: -6.12% (21*) |

### crash_drift_short (main): FAIL, -1.36% over 1508 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.83% (14*) · normal: -0.58% (280) · hot: -1.67% (1186) |
| 20%+ movers (group heat) | cold: -3.81% (303) · normal: -1.71% (758) · hot: +0.90% (447) |
| Movers following through | fading: -1.08% (827) · running: -1.70% (681) |
| VIX | <20: +0.23% (886) · 20-30: -2.65% (494) · 30+: -7.44% (128) |
| S&P trend | up: -0.27% (1142) · down: -4.75% (366) |
| S&P volatility vs normal | quiet: +0.67% (463) · normal: -1.42% (792) · stormy: -4.91% (253) |

### overnight_momentum_long (main): FAIL, -1.37% over 1592 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.65% (325) · normal: -0.31% (619) · hot: -1.54% (548) |
| 20%+ movers (group heat) | cold: +1.17% (484) · normal: -1.36% (748) · hot: -4.81% (360) |
| Movers following through | fading: -1.72% (782) · running: -1.03% (810) |
| VIX | <20: -2.32% (1015) · 20-30: +1.33% (490) · 30+: -5.44% (87) |
| S&P trend | up: -1.48% (1336) · down: -0.80% (256) |
| S&P volatility vs normal | quiet: -2.52% (695) · normal: +0.46% (729) · stormy: -4.56% (168) |

### stock_deal_acquirer_short (main): FAIL, -1.38% over 298 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.56% (125) · normal: -2.30% (138) · hot: -0.62% (26*) |
| 20%+ movers (group heat) | cold: -0.79% (75) · normal: -1.30% (137) · hot: -2.01% (86) |
| Movers following through | fading: -0.67% (134) · running: -1.96% (164) |
| VIX | <20: -0.93% (185) · 20-30: -1.84% (95) · 30+: -3.52% (18*) |
| S&P trend | up: -1.40% (240) · down: -1.27% (58) |
| S&P volatility vs normal | quiet: -1.94% (132) · normal: -1.74% (125) · stormy: +1.52% (41) |

### down_resilience_long (small): FAIL, -1.39% over 1252 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.69% (606) · normal: +4.42% (462) · hot: -3.55% (150) |
| 20%+ movers (group heat) | cold: -0.97% (284) · normal: -0.66% (815) · hot: -6.08% (153) |
| Movers following through | fading: -0.63% (599) · running: -2.09% (653) |
| VIX | <20: -5.19% (785) · 20-30: +7.64% (372) · 30+: -5.34% (95) |
| S&P trend | up: -4.42% (1023) · down: +12.16% (229) |
| S&P volatility vs normal | quiet: -2.36% (492) · normal: -4.85% (622) · stormy: +17.66% (138) |

### low_skew_long (small): FAIL, -1.41% over 618 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.39% (330) · normal: -1.27% (223) · hot: -1.96% (65) |
| 20%+ movers (group heat) | cold: +1.02% (121) · normal: -2.69% (409) · hot: +1.23% (88) |
| Movers following through | fading: -1.35% (307) · running: -1.46% (311) |
| VIX | <20: -2.17% (381) · 20-30: +1.34% (163) · 30+: -3.50% (74) |
| S&P trend | up: -1.57% (526) · down: -0.46% (92) |
| S&P volatility vs normal | quiet: -0.65% (280) · normal: -2.53% (277) · stormy: +0.25% (61) |

### up_streak_long (small): FAIL, -1.42% over 410 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.12% (245) · normal: -1.73% (131) · hot: -1.60% (22*) |
| 20%+ movers (group heat) | cold: -0.51% (94) · normal: -1.09% (210) · hot: -2.90% (106) |
| Movers following through | fading: -0.36% (130) · running: -1.92% (280) |
| VIX | <20: -1.92% (308) · 20-30: +0.07% (99) · 30+: +0.17% (3*) |
| S&P trend | up: -1.69% (353) · down: +0.25% (57) |
| S&P volatility vs normal | quiet: -1.92% (189) · normal: -0.69% (197) · stormy: -3.52% (24*) |

### activist_13d_long (small): FAIL, -1.44% over 347 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.08% (88) · normal: -1.37% (150) · hot: -2.55% (89) |
| 20%+ movers (group heat) | cold: -0.22% (66) · normal: -2.96% (202) · hot: +1.42% (79) |
| Movers following through | fading: -1.43% (186) · running: -1.46% (161) |
| VIX | <20: -0.89% (217) · 20-30: -2.88% (108) · 30+: +0.17% (22*) |
| S&P trend | up: -1.17% (283) · down: -2.65% (64) |
| S&P volatility vs normal | quiet: -1.73% (145) · normal: -0.44% (148) · stormy: -3.42% (54) |

### ext_volume_gap_long (small): FAIL, -1.44% over 1000 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.28% (395) · normal: -1.20% (344) · hot: -4.57% (166) |
| 20%+ movers (group heat) | cold: -0.46% (179) · normal: -1.81% (454) · hot: -1.47% (367) |
| Movers following through | fading: -0.77% (494) · running: -2.11% (506) |
| VIX | <20: -2.63% (581) · 20-30: +0.09% (369) · 30+: +0.96% (50) |
| S&P trend | up: -1.76% (894) · down: +1.18% (106) |
| S&P volatility vs normal | quiet: -1.76% (540) · normal: -1.00% (386) · stormy: -1.51% (74) |

### exec_exit_short (small): FAIL, -1.45% over 187 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.13% (39) · normal: -1.88% (102) · hot: -0.37% (34) |
| 20%+ movers (group heat) | cold: -2.00% (65) · normal: -0.10% (81) · hot: -3.24% (41) |
| Movers following through | fading: -0.57% (104) · running: -2.54% (83) |
| VIX | <20: -0.97% (90) · 20-30: -1.61% (72) · 30+: -2.71% (25*) |
| S&P trend | up: -0.92% (135) · down: -2.81% (52) |
| S&P volatility vs normal | quiet: -1.19% (52) · normal: -1.71% (98) · stormy: -1.11% (37) |

### washout_long (small): FAIL, -1.45% over 7283 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.98% (1641) · normal: -0.78% (3559) · hot: -0.96% (1587) |
| 20%+ movers (group heat) | cold: +0.56% (2448) · normal: -2.17% (3284) · hot: -3.10% (1551) |
| Movers following through | fading: -1.29% (3841) · running: -1.63% (3442) |
| VIX | <20: -2.49% (3778) · 20-30: -1.50% (2757) · 30+: +3.98% (748) |
| S&P trend | up: -2.31% (5159) · down: +0.64% (2124) |
| S&P volatility vs normal | quiet: -2.79% (2393) · normal: -0.62% (3501) · stormy: -1.25% (1389) |

### auditor_change_short (small): FAIL, -1.49% over 257 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.91% (86) · normal: +1.32% (111) · hot: +4.66% (55) |
| 20%+ movers (group heat) | cold: -1.54% (61) · normal: -1.27% (144) · hot: -2.03% (52) |
| Movers following through | fading: -0.24% (142) · running: -3.03% (115) |
| VIX | <20: -0.07% (162) · 20-30: -3.70% (79) · 30+: -4.98% (16*) |
| S&P trend | up: +0.42% (204) · down: -8.82% (53) |
| S&P volatility vs normal | quiet: +0.41% (104) · normal: -0.56% (110) · stormy: -8.45% (43) |

### amihud_illiquid_long (main): FAIL, -1.49% over 1499 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.80% (540) · normal: -0.88% (675) · hot: -5.39% (213) |
| 20%+ movers (group heat) | cold: +1.60% (181) · normal: -0.41% (946) · hot: -5.76% (372) |
| Movers following through | fading: -3.14% (864) · running: +0.75% (635) |
| VIX | <20: -2.56% (945) · 20-30: +3.07% (441) · 30+: -10.45% (113) |
| S&P trend | up: -2.81% (1223) · down: +4.33% (276) |
| S&P volatility vs normal | quiet: -3.53% (571) · normal: -0.65% (751) · stormy: +1.50% (177) |

### price_delay_long (small): FAIL, -1.53% over 1156 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.16% (651) · normal: +2.52% (375) · hot: -10.02% (130) |
| 20%+ movers (group heat) | cold: -1.81% (152) · normal: -0.53% (743) · hot: -4.21% (261) |
| Movers following through | fading: -2.12% (658) · running: -0.74% (498) |
| VIX | <20: -4.65% (717) · 20-30: +7.32% (345) · 30+: -10.20% (94) |
| S&P trend | up: -4.39% (935) · down: +10.59% (221) |
| S&P volatility vs normal | quiet: -3.84% (439) · normal: -4.50% (574) · stormy: +17.51% (143) |

### gap_hold_follow_noholiday_long (main): FAIL, -1.53% over 171 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.05% (4*) · normal: -4.23% (40) · hot: -0.76% (120) |
| 20%+ movers (group heat) | cold: +1.50% (9*) · normal: -0.10% (63) · hot: -2.72% (99) |
| Movers following through | fading: n/a (0) · running: -1.53% (171) |
| VIX | <20: -2.76% (88) · 20-30: +0.51% (76) · 30+: -8.34% (7*) |
| S&P trend | up: -2.34% (138) · down: +1.84% (33) |
| S&P volatility vs normal | quiet: -3.30% (85) · normal: -0.00% (64) · stormy: +0.85% (22*) |

### dilution_short (main): FAIL, -1.53% over 469 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.11% (240) · normal: -2.61% (206) · hot: +3.62% (23*) |
| 20%+ movers (group heat) | cold: -1.65% (114) · normal: -0.86% (275) · hot: -3.70% (80) |
| Movers following through | fading: -1.85% (204) · running: -1.29% (265) |
| VIX | <20: -0.25% (289) · 20-30: -3.16% (149) · 30+: -5.67% (31) |
| S&P trend | up: -1.00% (359) · down: -3.29% (110) |
| S&P volatility vs normal | quiet: -1.21% (151) · normal: -1.61% (253) · stormy: -2.02% (65) |

### convert_issue_rebound_long (small): FAIL, -1.54% over 150 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.24% (36) · normal: -1.70% (63) · hot: -3.31% (51) |
| 20%+ movers (group heat) | cold: +1.74% (27*) · normal: +0.42% (77) · hot: -6.77% (46) |
| Movers following through | fading: +0.90% (81) · running: -4.41% (69) |
| VIX | <20: -6.00% (89) · 20-30: +3.40% (54) · 30+: +16.95% (7*) |
| S&P trend | up: -3.46% (123) · down: +7.18% (27*) |
| S&P volatility vs normal | quiet: -3.12% (64) · normal: -0.96% (64) · stormy: +1.34% (22*) |

### bear_market_leader_long (main): FAIL, -1.56% over 466 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.19% (111) · normal: -0.62% (246) · hot: -2.00% (109) |
| 20%+ movers (group heat) | cold: -1.47% (175) · normal: -2.51% (225) · hot: +1.47% (66) |
| Movers following through | fading: -3.75% (189) · running: -0.06% (277) |
| VIX | <20: -4.81% (27*) · 20-30: -2.63% (361) · 30+: +4.52% (78) |
| S&P trend | up: n/a (0) · down: -1.56% (466) |
| S&P volatility vs normal | quiet: -7.04% (10*) · normal: -1.86% (258) · stormy: -0.88% (198) |

### dividend_stop_short (main): FAIL, -1.59% over 371 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.61% (131) · normal: -0.62% (206) · hot: -3.50% (34) |
| 20%+ movers (group heat) | cold: -0.97% (48) · normal: -1.30% (203) · hot: -2.32% (120) |
| Movers following through | fading: -0.96% (207) · running: -2.38% (164) |
| VIX | <20: -0.99% (256) · 20-30: -2.01% (102) · 30+: -9.99% (13*) |
| S&P trend | up: -1.83% (304) · down: -0.47% (67) |
| S&P volatility vs normal | quiet: -2.98% (133) · normal: -0.26% (192) · stormy: -3.10% (46) |

### erratic_cashflow_short (small): FAIL, -1.61% over 473 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.25% (235) · normal: -1.56% (202) · hot: -2.56% (23*) |
| 20%+ movers (group heat) | cold: -1.89% (56) · normal: -0.97% (299) · hot: -3.10% (118) |
| Movers following through | fading: -1.00% (295) · running: -2.63% (178) |
| VIX | <20: +0.43% (285) · 20-30: -5.02% (156) · 30+: -3.18% (32) |
| S&P trend | up: -0.61% (380) · down: -5.70% (93) |
| S&P volatility vs normal | quiet: -0.94% (172) · normal: -1.33% (241) · stormy: -4.67% (60) |

### inventory_glut_short (main): FAIL, -1.61% over 1145 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.44% (469) · normal: -1.96% (592) · hot: +0.12% (79) |
| 20%+ movers (group heat) | cold: -1.97% (156) · normal: -1.55% (736) · hot: -1.56% (253) |
| Movers following through | fading: -0.38% (662) · running: -3.30% (483) |
| VIX | <20: -0.58% (695) · 20-30: -3.79% (351) · 30+: -1.16% (99) |
| S&P trend | up: -1.16% (905) · down: -3.33% (240) |
| S&P volatility vs normal | quiet: -1.11% (443) · normal: -2.31% (557) · stormy: -0.46% (145) |

### price_cross_long (small): FAIL, -1.62% over 154 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.14% (25*) · normal: +1.67% (66) · hot: -5.76% (63) |
| 20%+ movers (group heat) | cold: -5.05% (12*) · normal: +1.59% (66) · hot: -3.86% (76) |
| Movers following through | fading: -3.92% (63) · running: -0.02% (91) |
| VIX | <20: -5.03% (100) · 20-30: -0.84% (48) · 30+: +49.02% (6*) |
| S&P trend | up: -3.60% (140) · down: +18.24% (14*) |
| S&P volatility vs normal | quiet: -2.85% (81) · normal: -4.80% (61) · stormy: +22.85% (12*) |

### zombie_short (main): FAIL, -1.65% over 906 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.43% (454) · normal: -2.47% (393) · hot: +2.15% (59) |
| 20%+ movers (group heat) | cold: -0.34% (137) · normal: -2.09% (532) · hot: -1.40% (237) |
| Movers following through | fading: -0.77% (578) · running: -3.18% (328) |
| VIX | <20: -0.26% (519) · 20-30: -3.52% (289) · 30+: -3.45% (98) |
| S&P trend | up: -1.55% (704) · down: -1.99% (202) |
| S&P volatility vs normal | quiet: -0.84% (318) · normal: -2.86% (457) · stormy: +0.66% (131) |

### agreement_termination_short (small): FAIL, -1.66% over 139 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.93% (68) · normal: +0.12% (55) · hot: -1.44% (13*) |
| 20%+ movers (group heat) | cold: -1.88% (42) · normal: -2.70% (75) · hot: +2.36% (22*) |
| Movers following through | fading: -2.50% (69) · running: -0.82% (70) |
| VIX | <20: -0.82% (87) · 20-30: -3.27% (42) · 30+: -2.19% (10*) |
| S&P trend | up: -1.46% (114) · down: -2.56% (25*) |
| S&P volatility vs normal | quiet: -0.19% (59) · normal: -2.61% (63) · stormy: -3.18% (17*) |

### gap_down_reclaim_long (small): FAIL, -1.68% over 383 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.34% (42) · normal: -1.13% (192) · hot: -1.29% (137) |
| 20%+ movers (group heat) | cold: -1.19% (68) · normal: -0.37% (213) · hot: -4.73% (102) |
| Movers following through | fading: -2.59% (209) · running: -0.58% (174) |
| VIX | <20: -2.86% (227) · 20-30: -0.78% (131) · 30+: +4.39% (25*) |
| S&P trend | up: -2.00% (296) · down: -0.58% (87) |
| S&P volatility vs normal | quiet: -2.57% (124) · normal: -1.87% (197) · stormy: +0.73% (62) |

### ext_volume_gapdown_rebound_long (small): FAIL, -1.70% over 285 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.41% (106) · normal: +0.46% (114) · hot: -5.10% (52) |
| 20%+ movers (group heat) | cold: -0.91% (41) · normal: -0.24% (148) · hot: -4.29% (96) |
| Movers following through | fading: -1.04% (136) · running: -2.31% (149) |
| VIX | <20: -2.00% (187) · 20-30: -0.86% (89) · 30+: -3.93% (9*) |
| S&P trend | up: -1.97% (260) · down: +1.03% (25*) |
| S&P volatility vs normal | quiet: -1.91% (119) · normal: -1.44% (150) · stormy: -2.63% (16*) |

### deregistration_short (small): FAIL, -1.71% over 87 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.50% (29*) · normal: -2.80% (43) · hot: +7.19% (14*) |
| 20%+ movers (group heat) | cold: -6.84% (33) · normal: +1.68% (34) · hot: +0.98% (20*) |
| Movers following through | fading: -6.18% (36) · running: +1.45% (51) |
| VIX | <20: -1.34% (58) · 20-30: -2.63% (23*) · 30+: -1.73% (6*) |
| S&P trend | up: -1.03% (67) · down: -3.98% (20*) |
| S&P volatility vs normal | quiet: +2.57% (32) · normal: -2.96% (44) · stormy: -9.17% (11*) |

### cash_conversion_cycle_long (small): FAIL, -1.73% over 1022 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.58% (491) · normal: -2.16% (460) · hot: +2.86% (58) |
| 20%+ movers (group heat) | cold: -0.25% (120) · normal: -1.77% (676) · hot: -2.41% (226) |
| Movers following through | fading: -2.39% (576) · running: -0.89% (446) |
| VIX | <20: -3.82% (661) · 20-30: +5.06% (288) · 30+: -9.64% (73) |
| S&P trend | up: -2.82% (850) · down: +3.64% (172) |
| S&P volatility vs normal | quiet: -2.86% (401) · normal: -1.43% (505) · stormy: +0.85% (116) |

### dtc_short (small): FAIL, -1.74% over 2155 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.53% (986) · normal: -1.82% (1034) · hot: -3.01% (106) |
| 20%+ movers (group heat) | cold: -1.96% (610) · normal: -0.96% (1039) · hot: -3.08% (506) |
| Movers following through | fading: -0.79% (1017) · running: -2.59% (1138) |
| VIX | <20: -1.51% (1373) · 20-30: -1.60% (665) · 30+: -5.29% (117) |
| S&P trend | up: -1.89% (1671) · down: -1.23% (484) |
| S&P volatility vs normal | quiet: -1.30% (814) · normal: -1.76% (1089) · stormy: -3.07% (252) |

### early_filer_long (small): FAIL, -1.80% over 583 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.27% (175) · normal: -2.97% (303) · hot: +2.70% (97) |
| 20%+ movers (group heat) | cold: -1.86% (28*) · normal: +1.98% (329) · hot: -7.29% (226) |
| Movers following through | fading: -1.23% (285) · running: -2.34% (298) |
| VIX | <20: -0.74% (315) · 20-30: -3.76% (201) · 30+: -0.85% (67) |
| S&P trend | up: -0.78% (372) · down: -3.59% (211) |
| S&P volatility vs normal | quiet: -1.89% (252) · normal: -0.28% (235) · stormy: -5.25% (96) |

### upsized_ipo_long (small): FAIL, -1.85% over 72 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -5.46% (14*) · normal: -0.40% (36) · hot: -1.92% (22*) |
| Movers following through | fading: -4.18% (39) · running: +0.91% (33) |
| VIX | <20: -1.96% (43) · 20-30: -1.63% (26*) · 30+: -2.19% (3*) |
| S&P trend | up: -0.47% (65) · down: -14.60% (7*) |
| S&P volatility vs normal | quiet: -5.30% (35) · normal: +0.95% (32) · stormy: +4.45% (5*) |

### cash_tax_gap_short (main): FAIL, -1.86% over 1314 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.33% (569) · normal: -1.44% (673) · hot: -2.45% (69) |
| 20%+ movers (group heat) | cold: -2.76% (155) · normal: -1.31% (815) · hot: -2.74% (344) |
| Movers following through | fading: -1.59% (845) · running: -2.34% (469) |
| VIX | <20: -0.29% (773) · 20-30: -3.76% (448) · 30+: -5.69% (93) |
| S&P trend | up: -1.25% (1042) · down: -4.16% (272) |
| S&P volatility vs normal | quiet: -2.04% (463) · normal: -2.11% (671) · stormy: -0.44% (180) |

### exec_exit_short (main): FAIL, -1.86% over 279 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.21% (40) · normal: -2.13% (164) · hot: -1.56% (66) |
| 20%+ movers (group heat) | cold: -4.28% (98) · normal: -0.56% (126) · hot: -0.54% (55) |
| Movers following through | fading: -3.15% (184) · running: +0.63% (95) |
| VIX | <20: -1.48% (107) · 20-30: -1.50% (107) · 30+: -3.09% (65) |
| S&P trend | up: -2.08% (171) · down: -1.52% (108) |
| S&P volatility vs normal | quiet: -1.00% (73) · normal: -1.95% (127) · stormy: -2.51% (79) |

### quiet_period_long (small): FAIL, -1.88% over 286 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -2.90% (69) · normal: -1.98% (135) · hot: -0.84% (82) |
| Movers following through | fading: -2.92% (153) · running: -0.67% (133) |
| VIX | <20: -2.49% (189) · 20-30: -0.40% (91) · 30+: -4.84% (6*) |
| S&P trend | up: -1.70% (266) · down: -4.24% (20*) |
| S&P volatility vs normal | quiet: -2.16% (144) · normal: -2.03% (118) · stormy: +0.59% (24*) |

### issuer_tender_long (main): FAIL, -1.88% over 54 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.72% (13*) · normal: -0.80% (27*) · hot: -4.29% (12*) |
| 20%+ movers (group heat) | cold: -9.24% (9*) · normal: +2.84% (32) · hot: -8.41% (13*) |
| Movers following through | fading: -0.99% (31) · running: -3.09% (23*) |
| VIX | <20: -3.02% (33) · 20-30: +3.44% (19*) · 30+: -33.79% (2*) |
| S&P trend | up: -3.26% (44) · down: +4.18% (10*) |
| S&P volatility vs normal | quiet: -5.36% (13*) · normal: -0.29% (37) · stormy: -5.34% (4*) |

### insider_after_offering_long (main): FAIL, -1.93% over 69 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.64% (18*) · normal: -2.97% (37) · hot: -5.06% (14*) |
| 20%+ movers (group heat) | cold: -3.43% (22*) · normal: +0.31% (31) · hot: -4.21% (16*) |
| Movers following through | fading: +0.34% (38) · running: -4.72% (31) |
| VIX | <20: -2.93% (24*) · 20-30: -0.35% (38) · 30+: -7.11% (7*) |
| S&P trend | up: -1.77% (45) · down: -2.23% (24*) |
| S&P volatility vs normal | quiet: -1.69% (28*) · normal: -1.14% (30) · stormy: -4.70% (11*) |

### receivables_bloat_short (small): FAIL, -1.96% over 367 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.88% (175) · normal: -2.11% (170) · hot: +3.18% (17*) |
| 20%+ movers (group heat) | cold: -2.10% (36) · normal: -0.84% (242) · hot: -4.93% (89) |
| Movers following through | fading: -2.56% (208) · running: -1.17% (159) |
| VIX | <20: -2.10% (249) · 20-30: -4.08% (96) · 30+: +8.93% (22*) |
| S&P trend | up: -2.61% (306) · down: +1.33% (61) |
| S&P volatility vs normal | quiet: +0.64% (142) · normal: -5.00% (184) · stormy: +2.72% (41) |

### earn_second_leg_long (main): FAIL, -1.96% over 353 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.63% (81) · normal: -5.07% (129) · hot: +0.75% (139) |
| 20%+ movers (group heat) | cold: -2.54% (50) · normal: -1.37% (173) · hot: -2.52% (130) |
| Movers following through | fading: -1.58% (148) · running: -2.23% (205) |
| VIX | <20: -0.51% (208) · 20-30: -3.68% (140) · 30+: -14.13% (5*) |
| S&P trend | up: -0.81% (251) · down: -4.80% (102) |
| S&P volatility vs normal | quiet: -0.72% (112) · normal: -2.02% (165) · stormy: -3.66% (76) |

### leader_shock_long (small): FAIL, -1.96% over 339 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.00% (19*) · normal: +1.21% (135) · hot: -4.68% (185) |
| 20%+ movers (group heat) | cold: +0.30% (54) · normal: -1.24% (148) · hot: -3.63% (137) |
| Movers following through | fading: -3.77% (184) · running: +0.19% (155) |
| VIX | <20: -2.47% (162) · 20-30: -2.73% (157) · 30+: +8.23% (20*) |
| S&P trend | up: -2.05% (315) · down: -0.74% (24*) |
| S&P volatility vs normal | quiet: -3.53% (172) · normal: -0.79% (151) · stormy: +3.85% (16*) |

### sbc_heavy_short (main): FAIL, -2.02% over 457 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.69% (237) · normal: -0.88% (190) · hot: -4.50% (29*) |
| 20%+ movers (group heat) | cold: +0.58% (54) · normal: -2.99% (283) · hot: -0.89% (120) |
| Movers following through | fading: -0.68% (290) · running: -4.35% (167) |
| VIX | <20: +0.89% (272) · 20-30: -7.29% (152) · 30+: -1.66% (33) |
| S&P trend | up: -0.44% (364) · down: -8.20% (93) |
| S&P volatility vs normal | quiet: -1.75% (162) · normal: -0.97% (233) · stormy: -6.66% (62) |

### insider_crowded_long (small): FAIL, -2.03% over 99 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.09% (25*) · normal: -1.56% (53) · hot: -5.16% (19*) |
| 20%+ movers (group heat) | cold: +3.78% (31) · normal: -5.57% (55) · hot: -0.91% (13*) |
| Movers following through | fading: -1.08% (55) · running: -3.22% (44) |
| VIX | <20: -3.78% (35) · 20-30: -2.74% (51) · 30+: +5.45% (13*) |
| S&P trend | up: -4.71% (57) · down: +1.60% (42) |
| S&P volatility vs normal | quiet: -3.92% (30) · normal: +1.76% (46) · stormy: -7.14% (23*) |

### si_cover_long (main): FAIL, -2.03% over 193 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.86% (86) · normal: -2.27% (83) · hot: +6.14% (19*) |
| 20%+ movers (group heat) | cold: -0.20% (42) · normal: -2.86% (88) · hot: -2.11% (63) |
| Movers following through | fading: -2.20% (79) · running: -1.92% (114) |
| VIX | <20: -1.99% (114) · 20-30: -3.49% (66) · 30+: +4.91% (13*) |
| S&P trend | up: -1.98% (167) · down: -2.37% (26*) |
| S&P volatility vs normal | quiet: -1.92% (110) · normal: -0.22% (65) · stormy: -9.27% (18*) |

### month_end_losers_long (small): FAIL, -2.08% over 1070 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.33% (361) · normal: -2.14% (444) · hot: -1.37% (157) |
| 20%+ movers (group heat) | cold: -0.03% (330) · normal: -2.28% (600) · hot: -6.02% (140) |
| Movers following through | fading: -3.04% (380) · running: -1.55% (690) |
| VIX | <20: -2.62% (570) · 20-30: -1.83% (440) · 30+: +1.20% (60) |
| S&P trend | up: -2.63% (740) · down: -0.85% (330) |
| S&P volatility vs normal | quiet: -3.12% (320) · normal: +0.64% (570) · stormy: -8.82% (180) |

### intraday_reversal_long (small): FAIL, -2.20% over 2030 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.28% (680) · normal: -1.32% (878) · hot: -1.76% (293) |
| 20%+ movers (group heat) | cold: -1.08% (544) · normal: -2.68% (912) · hot: -2.48% (574) |
| Movers following through | fading: -2.89% (1031) · running: -1.48% (999) |
| VIX | <20: -2.79% (1364) · 20-30: -2.23% (528) · 30+: +3.82% (138) |
| S&P trend | up: -2.86% (1623) · down: +0.46% (407) |
| S&P volatility vs normal | quiet: -1.96% (708) · normal: -2.49% (1059) · stormy: -1.65% (263) |

### trend_factor_long (small): FAIL, -2.29% over 573 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.90% (197) · normal: -1.87% (211) · hot: -2.11% (165) |
| 20%+ movers (group heat) | cold: +1.92% (80) · normal: -3.66% (365) · hot: -1.02% (128) |
| Movers following through | fading: -1.70% (284) · running: -2.87% (289) |
| VIX | <20: -3.01% (369) · 20-30: -1.10% (166) · 30+: -0.49% (38) |
| S&P trend | up: -3.17% (458) · down: +1.22% (115) |
| S&P volatility vs normal | quiet: -2.88% (203) · normal: -2.14% (302) · stormy: -1.20% (68) |

### upsized_ipo_long (main): FAIL, -2.35% over 16 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -12.96% (2*) · normal: -3.20% (8*) · hot: +2.31% (6*) |
| Movers following through | fading: +18.80% (9*) · running: -29.55% (7*) |
| VIX | <20: -4.72% (13*) · 20-30: -12.96% (2*) · 30+: +49.62% (1*) |
| S&P trend | up: -4.72% (13*) · down: +7.90% (3*) |
| S&P volatility vs normal | quiet: -2.59% (12*) · normal: -18.72% (3*) · stormy: +49.62% (1*) |

### cash_tax_gap_short (small): FAIL, -2.45% over 466 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.01% (219) · normal: -2.20% (213) · hot: +0.00% (29*) |
| 20%+ movers (group heat) | cold: -3.15% (56) · normal: -2.83% (293) · hot: -1.14% (117) |
| Movers following through | fading: -2.55% (290) · running: -2.28% (176) |
| VIX | <20: -0.90% (279) · 20-30: -4.74% (151) · 30+: -4.83% (36) |
| S&P trend | up: -1.54% (372) · down: -6.02% (94) |
| S&P volatility vs normal | quiet: -0.63% (166) · normal: -3.77% (238) · stormy: -2.25% (62) |

### rs_crash_day_long (main): FAIL, -2.46% over 534 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.38% (87) · normal: -2.93% (291) · hot: -0.21% (141) |
| 20%+ movers (group heat) | cold: +1.90% (177) · normal: -0.80% (197) · hot: -9.32% (160) |
| Movers following through | fading: +0.27% (250) · running: -4.86% (284) |
| VIX | <20: +2.86% (21*) · 20-30: -2.94% (225) · 30+: -2.47% (288) |
| S&P trend | up: -6.30% (242) · down: +0.73% (292) |
| S&P volatility vs normal | quiet: -9.97% (146) · normal: +0.01% (170) · stormy: +0.65% (218) |

### erratic_cashflow_short (main): FAIL, -2.47% over 465 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.07% (194) · normal: -2.88% (243) · hot: -9.26% (24*) |
| 20%+ movers (group heat) | cold: -0.53% (56) · normal: -2.87% (291) · hot: -2.43% (118) |
| Movers following through | fading: -1.50% (288) · running: -4.06% (177) |
| VIX | <20: -1.25% (277) · 20-30: -3.49% (155) · 30+: -7.96% (33) |
| S&P trend | up: -2.56% (371) · down: -2.13% (94) |
| S&P volatility vs normal | quiet: -3.29% (166) · normal: -2.18% (238) · stormy: -1.38% (61) |

### crash_reclaim_long (small): FAIL, -2.54% over 225 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.14% (31) · normal: -4.96% (117) · hot: -1.97% (77) |
| 20%+ movers (group heat) | cold: -1.45% (49) · normal: -8.56% (111) · hot: +6.91% (65) |
| Movers following through | fading: -4.97% (86) · running: -1.04% (139) |
| VIX | <20: -2.53% (150) · 20-30: -3.86% (67) · 30+: +8.22% (8*) |
| S&P trend | up: -1.17% (163) · down: -6.15% (62) |
| S&P volatility vs normal | quiet: -2.98% (84) · normal: -1.59% (128) · stormy: -9.11% (13*) |

### net_net_long (small): FAIL, -2.59% over 149 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.03% (76) · normal: -2.21% (58) · hot: -0.78% (11*) |
| 20%+ movers (group heat) | cold: -3.64% (25*) · normal: -0.79% (96) · hot: -7.79% (28*) |
| Movers following through | fading: -4.99% (79) · running: +0.12% (70) |
| VIX | <20: -4.45% (80) · 20-30: +0.54% (58) · 30+: -5.53% (11*) |
| S&P trend | up: -4.38% (102) · down: +1.31% (47) |
| S&P volatility vs normal | quiet: +2.75% (40) · normal: -8.01% (73) · stormy: +2.47% (36) |

### price_cross_long (main): FAIL, -2.59% over 45 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +13.18% (3*) · normal: -6.05% (24*) · hot: -0.60% (18*) |
| 20%+ movers (group heat) | cold: +15.05% (4*) · normal: -4.09% (19*) · hot: -4.50% (22*) |
| Movers following through | fading: +1.02% (20*) · running: -5.47% (25*) |
| VIX | <20: +0.27% (37) · 20-30: -15.80% (8*) · 30+: n/a (0) |
| S&P trend | up: -1.99% (42) · down: -10.93% (3*) |
| S&P volatility vs normal | quiet: +4.00% (21*) · normal: -6.69% (21*) · stormy: -20.03% (3*) |

### atypical_firm_short (main): FAIL, -2.61% over 694 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.78% (357) · normal: -3.87% (269) · hot: +2.55% (66) |
| 20%+ movers (group heat) | cold: +0.04% (58) · normal: -1.79% (423) · hot: -4.96% (213) |
| Movers following through | fading: -1.29% (482) · running: -5.61% (212) |
| VIX | <20: -0.04% (420) · 20-30: -8.45% (211) · 30+: -0.21% (63) |
| S&P trend | up: -2.26% (598) · down: -4.77% (96) |
| S&P volatility vs normal | quiet: -2.09% (317) · normal: -3.16% (316) · stormy: -2.45% (61) |

### passive_13g_long (small): FAIL, -2.61% over 3086 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.09% (1133) · normal: -3.36% (1423) · hot: -4.97% (351) |
| 20%+ movers (group heat) | cold: -3.83% (677) · normal: -5.28% (1285) · hot: +1.17% (1124) |
| Movers following through | fading: -1.47% (1332) · running: -3.48% (1754) |
| VIX | <20: -2.04% (1709) · 20-30: -4.48% (1229) · 30+: +6.37% (148) |
| S&P trend | up: -2.81% (2701) · down: -1.20% (385) |
| S&P volatility vs normal | quiet: -1.48% (1259) · normal: -2.01% (1358) · stormy: -7.38% (469) |

### rd_intensity_long (small): FAIL, -2.62% over 435 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.82% (210) · normal: +0.11% (195) · hot: -4.48% (29*) |
| 20%+ movers (group heat) | cold: -2.12% (55) · normal: -2.41% (279) · hot: -3.47% (101) |
| Movers following through | fading: -5.80% (264) · running: +2.28% (171) |
| VIX | <20: -3.23% (267) · 20-30: +0.21% (136) · 30+: -9.54% (32) |
| S&P trend | up: -4.26% (344) · down: +3.57% (91) |
| S&P volatility vs normal | quiet: -2.96% (142) · normal: -3.48% (233) · stormy: +1.51% (60) |

### catalyst_8k_long (main): FAIL, -2.62% over 76 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.69% (3*) · normal: -6.03% (7*) · hot: -2.64% (66) |
| 20%+ movers (group heat) | cold: +0.13% (20*) · normal: -4.18% (36) · hot: -2.58% (20*) |
| Movers following through | fading: -2.36% (34) · running: -2.84% (42) |
| VIX | <20: -1.99% (50) · 20-30: -4.96% (22*) · 30+: +2.31% (4*) |
| S&P trend | up: -2.30% (53) · down: -3.36% (23*) |
| S&P volatility vs normal | quiet: -1.29% (24*) · normal: -2.10% (41) · stormy: -7.50% (11*) |

### impairment_short (main): FAIL, -2.66% over 98 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.85% (35) · normal: -3.55% (55) · hot: -4.35% (7*) |
| 20%+ movers (group heat) | cold: -4.63% (28*) · normal: -1.11% (41) · hot: -2.96% (29*) |
| Movers following through | fading: -2.85% (46) · running: -2.50% (52) |
| VIX | <20: -2.12% (63) · 20-30: -4.73% (31) · 30+: +4.82% (4*) |
| S&P trend | up: -2.96% (81) · down: -1.24% (17*) |
| S&P volatility vs normal | quiet: -4.11% (36) · normal: -0.88% (52) · stormy: -6.74% (10*) |

### eps_streak_break_short (main): FAIL, -2.83% over 467 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.54% (84) · normal: -2.19% (266) · hot: -4.51% (117) |
| 20%+ movers (group heat) | cold: -6.49% (34) · normal: -2.96% (220) · hot: -2.12% (213) |
| Movers following through | fading: -3.56% (243) · running: -2.04% (224) |
| VIX | <20: -1.92% (285) · 20-30: -4.24% (154) · 30+: -4.37% (28*) |
| S&P trend | up: -2.19% (329) · down: -4.36% (138) |
| S&P volatility vs normal | quiet: -1.21% (186) · normal: -3.81% (203) · stormy: -4.17% (78) |

### fee_collapse_long (main): FAIL, -2.88% over 50 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.60% (23*) · normal: -6.34% (12*) · hot: -8.01% (4*) |
| 20%+ movers (group heat) | cold: +0.97% (3*) · normal: -1.16% (27*) · hot: -5.77% (20*) |
| Movers following through | fading: -3.69% (28*) · running: -1.85% (22*) |
| VIX | <20: -7.37% (36) · 20-30: +13.16% (9*) · 30+: +0.60% (5*) |
| S&P trend | up: -4.05% (40) · down: +1.81% (10*) |
| S&P volatility vs normal | quiet: -2.88% (20*) · normal: -5.21% (20*) · stormy: +1.81% (10*) |

### receivables_bloat_short (main): FAIL, -2.90% over 896 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.78% (388) · normal: -3.76% (431) · hot: -4.19% (76) |
| 20%+ movers (group heat) | cold: -2.30% (154) · normal: -2.39% (577) · hot: -5.27% (165) |
| Movers following through | fading: -2.80% (451) · running: -3.01% (445) |
| VIX | <20: -0.96% (536) · 20-30: -7.08% (283) · 30+: -1.09% (77) |
| S&P trend | up: -2.06% (663) · down: -5.29% (233) |
| S&P volatility vs normal | quiet: -2.03% (228) · normal: -3.08% (533) · stormy: -3.67% (135) |

### offering_withdrawn_long (small): FAIL, -2.93% over 19 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.17% (7*) · normal: -3.21% (10*) · hot: -15.88% (2*) |
| 20%+ movers (group heat) | cold: -6.63% (3*) · normal: -0.48% (11*) · hot: -6.10% (5*) |
| Movers following through | fading: -1.23% (10*) · running: -4.82% (9*) |
| VIX | <20: +0.83% (14*) · 20-30: -4.90% (4*) · 30+: -47.76% (1*) |
| S&P trend | up: +0.46% (15*) · down: -15.66% (4*) |
| S&P volatility vs normal | quiet: +1.92% (9*) · normal: -5.78% (7*) · stormy: -10.84% (3*) |

### insider_after_offering_long (small): FAIL, -2.99% over 66 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.42% (17*) · normal: -5.26% (30) · hot: -0.15% (18*) |
| 20%+ movers (group heat) | cold: +1.53% (19*) · normal: -5.02% (33) · hot: -4.33% (14*) |
| Movers following through | fading: -3.43% (36) · running: -2.46% (30) |
| VIX | <20: -7.87% (28*) · 20-30: -0.90% (33) · 30+: +10.54% (5*) |
| S&P trend | up: -7.06% (46) · down: +6.38% (20*) |
| S&P volatility vs normal | quiet: -4.69% (26*) · normal: -1.38% (29*) · stormy: -3.20% (11*) |

### ipo_breakdown_short (main): FAIL, -3.10% over 163 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.47% (22*) · normal: -5.59% (59) · hot: -8.20% (10*) |
| 20%+ movers (group heat) | cold: -2.80% (49) · normal: -4.16% (98) · hot: +2.46% (16*) |
| Movers following through | fading: -4.98% (115) · running: +1.39% (48) |
| VIX | <20: +0.84% (64) · 20-30: -5.01% (73) · 30+: -7.42% (26*) |
| S&P trend | up: -2.03% (117) · down: -5.83% (46) |
| S&P volatility vs normal | quiet: -0.36% (51) · normal: -4.18% (74) · stormy: -4.69% (38) |

### insider_cluster_long (small): FAIL, -3.13% over 181 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.10% (36) · normal: -3.67% (85) · hot: -3.93% (49) |
| 20%+ movers (group heat) | cold: -3.00% (80) · normal: -3.43% (74) · hot: -2.70% (27*) |
| Movers following through | fading: -3.24% (104) · running: -2.98% (77) |
| VIX | <20: -4.73% (55) · 20-30: -2.41% (109) · 30+: -2.62% (17*) |
| S&P trend | up: -3.47% (103) · down: -2.68% (78) |
| S&P volatility vs normal | quiet: -2.96% (73) · normal: -2.01% (63) · stormy: -5.00% (45) |

### zombie_short (small): FAIL, -3.16% over 343 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.68% (200) · normal: -7.23% (120) · hot: -1.63% (17*) |
| 20%+ movers (group heat) | cold: -7.58% (41) · normal: -3.27% (226) · hot: -0.45% (76) |
| Movers following through | fading: -0.92% (191) · running: -5.98% (152) |
| VIX | <20: -2.47% (216) · 20-30: -6.15% (98) · 30+: +1.76% (29*) |
| S&P trend | up: -3.64% (283) · down: -0.90% (60) |
| S&P volatility vs normal | quiet: -3.61% (126) · normal: -4.33% (178) · stormy: +3.63% (39) |

### impairment_short (small): FAIL, -3.22% over 28 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -10.64% (9*) · normal: +0.03% (17*) · hot: +2.53% (2*) |
| 20%+ movers (group heat) | cold: -9.35% (5*) · normal: -1.17% (18*) · hot: -4.46% (5*) |
| Movers following through | fading: -2.59% (14*) · running: -3.85% (14*) |
| VIX | <20: -1.10% (19*) · 20-30: -7.70% (9*) · 30+: n/a (0) |
| S&P trend | up: -3.43% (22*) · down: -2.47% (6*) |
| S&P volatility vs normal | quiet: -1.24% (11*) · normal: -5.56% (13*) · stormy: -1.09% (4*) |

### borrow_squeeze_long (small): FAIL, -3.30% over 78 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +5.70% (7*) · normal: +0.57% (27*) · hot: -4.22% (37) |
| 20%+ movers (group heat) | cold: -7.74% (14*) · normal: -0.59% (39) · hot: -5.04% (25*) |
| Movers following through | fading: -2.34% (33) · running: -4.01% (45) |
| VIX | <20: -4.10% (61) · 20-30: +1.41% (15*) · 30+: -14.36% (2*) |
| S&P trend | up: -4.38% (70) · down: +6.10% (8*) |
| S&P volatility vs normal | quiet: +0.47% (29*) · normal: -6.92% (41) · stormy: +1.54% (8*) |

### stock_deal_acquirer_short (small): FAIL, -3.32% over 186 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.13% (64) · normal: -6.31% (87) · hot: +4.51% (10*) |
| 20%+ movers (group heat) | cold: -3.98% (53) · normal: -3.59% (98) · hot: -1.55% (35) |
| Movers following through | fading: -2.40% (105) · running: -4.52% (81) |
| VIX | <20: -2.34% (125) · 20-30: -4.79% (54) · 30+: -9.51% (7*) |
| S&P trend | up: -2.60% (156) · down: -7.08% (30) |
| S&P volatility vs normal | quiet: -1.29% (78) · normal: -5.23% (88) · stormy: -2.82% (20*) |

### sbc_heavy_short (small): FAIL, -3.35% over 564 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.44% (264) · normal: -1.19% (262) · hot: +0.17% (32) |
| 20%+ movers (group heat) | cold: -3.01% (38) · normal: -4.21% (345) · hot: -1.78% (181) |
| Movers following through | fading: -3.98% (390) · running: -1.94% (174) |
| VIX | <20: -2.40% (348) · 20-30: -6.42% (191) · 30+: +6.83% (25*) |
| S&P trend | up: -1.87% (453) · down: -9.37% (111) |
| S&P volatility vs normal | quiet: -3.62% (214) · normal: -0.87% (263) · stormy: -10.17% (87) |

### eps_streak_break_short (small): FAIL, -3.39% over 194 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.39% (28*) · normal: -3.82% (130) · hot: -4.77% (36) |
| 20%+ movers (group heat) | cold: -0.49% (15*) · normal: -4.05% (72) · hot: -3.35% (107) |
| Movers following through | fading: -3.58% (112) · running: -3.12% (82) |
| VIX | <20: -4.54% (115) · 20-30: -1.26% (70) · 30+: -5.25% (9*) |
| S&P trend | up: -4.12% (134) · down: -1.75% (60) |
| S&P volatility vs normal | quiet: -5.10% (79) · normal: -1.78% (90) · stormy: -3.76% (25*) |

### delisting_notice_short (small): FAIL, -3.44% over 154 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.36% (54) · normal: -4.89% (74) · hot: -3.16% (23*) |
| 20%+ movers (group heat) | cold: -7.74% (47) · normal: -0.84% (71) · hot: -2.95% (36) |
| Movers following through | fading: -3.59% (76) · running: -3.30% (78) |
| VIX | <20: -3.34% (106) · 20-30: -2.42% (39) · 30+: -9.05% (9*) |
| S&P trend | up: -3.38% (127) · down: -3.73% (27*) |
| S&P volatility vs normal | quiet: -2.53% (70) · normal: -3.83% (69) · stormy: -5.92% (15*) |

### amihud_illiquid_long (small): FAIL, -3.54% over 1416 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.85% (491) · normal: +2.60% (605) · hot: -9.70% (207) |
| 20%+ movers (group heat) | cold: -1.91% (177) · normal: -1.93% (909) · hot: -8.85% (330) |
| Movers following through | fading: -3.97% (826) · running: -2.95% (590) |
| VIX | <20: -7.77% (879) · 20-30: +8.19% (420) · 30+: -13.94% (117) |
| S&P trend | up: -6.20% (1145) · down: +7.67% (271) |
| S&P volatility vs normal | quiet: -5.47% (558) · normal: -5.86% (683) · stormy: +11.66% (175) |

### crypto_laggard_long (main): FAIL, -3.56% over 36 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.38% (9*) · normal: -4.04% (24*) · hot: +5.78% (3*) |
| 20%+ movers (group heat) | cold: +2.85% (8*) · normal: -5.01% (22*) · hot: -6.78% (6*) |
| Movers following through | fading: -4.92% (22*) · running: -1.41% (14*) |
| VIX | <20: -3.33% (31) · 20-30: -4.96% (5*) · 30+: n/a (0) |
| S&P trend | up: -3.55% (33) · down: -3.61% (3*) |
| S&P volatility vs normal | quiet: -0.85% (11*) · normal: -4.55% (23*) · stormy: -6.98% (2*) |

### ipo_followon_short (main): FAIL, -3.75% over 15 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: -24.31% (3*) · normal: -3.48% (8*) · hot: +11.13% (4*) |
| Movers following through | fading: -9.25% (8*) · running: +2.54% (7*) |
| VIX | <20: +8.20% (12*) · 20-30: -53.93% (2*) · 30+: -46.74% (1*) |
| S&P trend | up: +0.71% (13*) · down: -32.71% (2*) |
| S&P volatility vs normal | quiet: +5.69% (8*) · normal: -10.69% (5*) · stormy: -24.13% (2*) |

### dividend_stop_short (small): FAIL, -3.78% over 267 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.36% (128) · normal: -4.44% (115) · hot: -2.83% (24*) |
| 20%+ movers (group heat) | cold: -5.33% (47) · normal: -1.46% (147) · hot: -7.45% (73) |
| Movers following through | fading: -3.79% (149) · running: -3.76% (118) |
| VIX | <20: -2.13% (163) · 20-30: -5.79% (86) · 30+: -9.13% (18*) |
| S&P trend | up: -3.53% (213) · down: -4.75% (54) |
| S&P volatility vs normal | quiet: -3.06% (104) · normal: -5.02% (135) · stormy: -0.44% (28*) |

### restatement_short (small): FAIL, -3.99% over 51 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -8.68% (14*) · normal: -3.33% (23*) · hot: -0.63% (12*) |
| 20%+ movers (group heat) | cold: -11.32% (13*) · normal: +1.05% (24*) · hot: -5.82% (14*) |
| Movers following through | fading: -3.77% (28*) · running: -4.25% (23*) |
| VIX | <20: -1.12% (30) · 20-30: -4.81% (18*) · 30+: -27.83% (3*) |
| S&P trend | up: -1.81% (42) · down: -14.16% (9*) |
| S&P volatility vs normal | quiet: -1.35% (24*) · normal: -1.78% (16*) · stormy: -12.98% (11*) |

### russell_climbers_long (small): FAIL, -4.05% over 270 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.54% (143) · normal: -9.08% (111) · hot: -0.49% (16*) |
| 20%+ movers (group heat) | cold: -14.37% (60) · normal: -2.85% (150) · hot: +3.28% (60) |
| Movers following through | fading: +3.28% (60) · running: -6.14% (210) |
| VIX | <20: -1.10% (210) · 20-30: -14.37% (60) · 30+: n/a (0) |
| S&P trend | up: -1.10% (210) · down: -14.37% (60) |
| S&P volatility vs normal | quiet: +0.71% (60) · normal: -1.82% (150) · stormy: -14.37% (60) |

### activist_13d_long (main): FAIL, -4.06% over 307 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.71% (96) · normal: -2.56% (142) · hot: -9.90% (56) |
| 20%+ movers (group heat) | cold: +0.03% (65) · normal: -5.79% (165) · hot: -3.80% (77) |
| Movers following through | fading: -5.39% (164) · running: -2.54% (143) |
| VIX | <20: -5.17% (200) · 20-30: -1.70% (97) · 30+: -4.68% (10*) |
| S&P trend | up: -5.24% (254) · down: +1.59% (53) |
| S&P volatility vs normal | quiet: -6.70% (127) · normal: -1.84% (135) · stormy: -3.30% (45) |

### cash_runway_short (small): FAIL, -4.30% over 899 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.93% (239) · normal: -6.78% (417) · hot: -2.42% (188) |
| 20%+ movers (group heat) | cold: +4.35% (25*) · normal: -5.93% (335) · hot: -3.69% (539) |
| Movers following through | fading: -5.04% (568) · running: -3.04% (331) |
| VIX | <20: -4.15% (645) · 20-30: -4.92% (221) · 30+: -3.24% (33) |
| S&P trend | up: -4.61% (754) · down: -2.68% (145) |
| S&P volatility vs normal | quiet: -3.32% (418) · normal: -4.29% (373) · stormy: -8.11% (108) |

### delisting_notice_short (main): FAIL, -4.36% over 126 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.07% (40) · normal: -1.17% (59) · hot: -8.95% (25*) |
| 20%+ movers (group heat) | cold: -7.16% (31) · normal: -3.65% (65) · hot: -3.02% (30) |
| Movers following through | fading: -2.35% (61) · running: -6.25% (65) |
| VIX | <20: -0.43% (73) · 20-30: -10.12% (47) · 30+: -7.14% (6*) |
| S&P trend | up: -2.98% (96) · down: -8.79% (30) |
| S&P volatility vs normal | quiet: -3.83% (37) · normal: -5.44% (74) · stormy: -0.39% (15*) |

### cash_runway_short (main): FAIL, -4.73% over 434 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -7.07% (133) · normal: -2.74% (211) · hot: -6.28% (76) |
| 20%+ movers (group heat) | cold: +0.50% (19*) · normal: -8.37% (151) · hot: -3.02% (264) |
| Movers following through | fading: -5.27% (268) · running: -3.86% (166) |
| VIX | <20: -5.19% (260) · 20-30: -3.51% (150) · 30+: -7.39% (24*) |
| S&P trend | up: -5.88% (328) · down: -1.15% (106) |
| S&P volatility vs normal | quiet: -7.72% (146) · normal: -1.99% (209) · stormy: -6.45% (79) |

### ipo_base_breakout_long (small): FAIL, -5.27% over 276 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.46% (17*) · normal: -6.77% (33) · hot: -6.45% (32) |
| 20%+ movers (group heat) | cold: -8.07% (32) · normal: -3.83% (132) · hot: -6.18% (112) |
| Movers following through | fading: -4.24% (145) · running: -6.42% (131) |
| VIX | <20: -4.57% (162) · 20-30: -5.96% (104) · 30+: -9.57% (10*) |
| S&P trend | up: -5.03% (253) · down: -7.97% (23*) |
| S&P volatility vs normal | quiet: -4.27% (160) · normal: -6.67% (92) · stormy: -6.65% (24*) |

### ipo_first_results_long (small): FAIL, -5.32% over 71 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.41% (3*) · normal: +2.76% (3*) · hot: +0.94% (2*) |
| 20%+ movers (group heat) | cold: -1.08% (7*) · normal: -3.47% (45) · hot: -11.27% (19*) |
| Movers following through | fading: -4.84% (43) · running: -6.06% (28*) |
| VIX | <20: -7.94% (54) · 20-30: +0.51% (15*) · 30+: +21.77% (2*) |
| S&P trend | up: -5.37% (64) · down: -4.90% (7*) |
| S&P volatility vs normal | quiet: -10.89% (30) · normal: +0.63% (32) · stormy: -7.94% (9*) |

### ipo_followon_short (small): FAIL, -5.76% over 12 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -14.88% (1*) · normal: n/a (0) · hot: n/a (0) |
| 20%+ movers (group heat) | cold: +10.31% (4*) · normal: -4.40% (3*) · hot: -19.44% (5*) |
| Movers following through | fading: -7.42% (6*) · running: -4.11% (6*) |
| VIX | <20: -14.81% (7*) · 20-30: +6.90% (5*) · 30+: n/a (0) |
| S&P trend | up: -7.08% (10*) · down: +0.84% (2*) |
| S&P volatility vs normal | quiet: +13.68% (3*) · normal: -12.24% (9*) · stormy: n/a (0) |

### ipo_base_breakout_long (main): FAIL, -6.72% over 197 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.37% (28*) · normal: +3.88% (51) · hot: -24.40% (19*) |
| 20%+ movers (group heat) | cold: -4.55% (23*) · normal: -0.91% (83) · hot: -12.58% (91) |
| Movers following through | fading: -5.87% (85) · running: -7.37% (112) |
| VIX | <20: -3.57% (139) · 20-30: -12.85% (52) · 30+: -26.59% (6*) |
| S&P trend | up: -6.92% (192) · down: +0.67% (5*) |
| S&P volatility vs normal | quiet: -8.71% (111) · normal: -3.34% (78) · stormy: -12.17% (8*) |

### despac_short (small): FAIL, -8.46% over 8 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: n/a (0) · normal: n/a (0) · hot: -8.46% (8*) |
| 20%+ movers (group heat) | cold: -9.90% (2*) · normal: -5.77% (5*) · hot: -19.02% (1*) |
| Movers following through | fading: -20.21% (3*) · running: -1.41% (5*) |
| VIX | <20: -9.46% (2*) · 20-30: -18.85% (3*) · 30+: +2.60% (3*) |
| S&P trend | up: -13.84% (3*) · down: -5.23% (5*) |
| S&P volatility vs normal | quiet: -9.46% (2*) · normal: -21.24% (1*) · stormy: -5.50% (5*) |

### forward_split_long (small): FAIL, -15.88% over 5 trades

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -5.59% (1*) · normal: -3.13% (2*) · hot: -33.76% (2*) |
| 20%+ movers (group heat) | cold: n/a (0) · normal: +0.88% (2*) · hot: -27.04% (3*) |
| Movers following through | fading: -18.45% (4*) · running: -5.59% (1*) |
| VIX | <20: -20.39% (4*) · 20-30: +2.19% (1*) · 30+: n/a (0) |
| S&P trend | up: -15.88% (5*) · down: n/a (0) |
| S&P volatility vs normal | quiet: -3.01% (2*) · normal: -24.45% (3*) · stormy: n/a (0) |

