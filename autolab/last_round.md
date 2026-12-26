# Research loop round, 2026-12-26

Project-wide count: 696 ideas and about 31,796 settings tested (439 ideas / 3147 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| cfo_buy_long | main | FAIL | 416 | +1.55% | +0.80% | 0.03 | +0.04% | does not beat random stocks |
| cfo_buy_long | small | FAIL | 330 | -0.97% | - | nan | -0.34% | pass mark (+0.5%/trade net) |
| steady_cashflow_long | main | FAIL | 1148 | +0.86% | +1.04% | 0.02 | +0.10% | does not beat random stocks |
| steady_cashflow_long | small | FAIL | 854 | +0.49% | - | nan | +0.10% | pass mark (+0.5%/trade net) |
| erratic_cashflow_short | main | FAIL | 465 | -2.47% | - | nan | -0.39% | pass mark (+0.5%/trade net) |
| erratic_cashflow_short | small | FAIL | 473 | -1.61% | - | nan | -0.31% | pass mark (+0.5%/trade net) |

## Detail

### cfo_buy_long (main): FAIL
SEC insider store plus web research (Wang, Shin and Francis 2012, 'Are CFOs' trades more informative than CEOs' trades?'). Buy the session after the finance chief files an open-market purchase of the company's shares (no plan trades; any size, or $50,000 and up); hold 20 or 40 days. Reason given: the finance chief knows the numbers best and buys less for show. First idea to use the filer's role. Long-only.

By test year (trades, net/trade): 2021: 80 / +0.44%, 2022: 107 / -0.51%, 2023: 63 / +4.01%, 2024: 53 / +0.66%, 2025: 113 / +3.35%
3-slot ~£1k account: +2.1%/yr, +0.04%/week, worst fall -24%, 83 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.69% (68) · normal: +2.94% (195) · hot: +0.41% (144) |
| 20%+ movers (group heat) | cold: +3.33% (59) · normal: +1.97% (204) · hot: +0.31% (153) |
| Movers following through | fading: +2.44% (215) · running: +0.60% (201) |
| VIX | <20: +0.86% (235) · 20-30: +2.85% (149) · 30+: +0.64% (32) |
| S&P trend | up: +1.65% (302) · down: +1.31% (114) |
| S&P volatility vs normal | quiet: +2.06% (132) · normal: +2.12% (202) · stormy: -0.67% (82) |

### cfo_buy_long (small): FAIL
SEC insider store plus web research (Wang, Shin and Francis 2012, 'Are CFOs' trades more informative than CEOs' trades?'). Buy the session after the finance chief files an open-market purchase of the company's shares (no plan trades; any size, or $50,000 and up); hold 20 or 40 days. Reason given: the finance chief knows the numbers best and buys less for show. First idea to use the filer's role. Long-only.

By test year (trades, net/trade): 2021: 76 / +0.21%, 2022: 79 / -3.03%, 2023: 61 / -2.33%, 2024: 48 / -2.22%, 2025: 66 / +2.32%
3-slot ~£1k account: -16.2%/yr, -0.34%/week, worst fall -76%, 86 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.17% (45) · normal: +0.14% (156) · hot: -2.37% (114) |
| 20%+ movers (group heat) | cold: -4.12% (40) · normal: -1.96% (185) · hot: +1.99% (105) |
| Movers following through | fading: -1.58% (177) · running: -0.26% (153) |
| VIX | <20: -1.18% (191) · 20-30: -1.52% (112) · 30+: +2.84% (27*) |
| S&P trend | up: -0.41% (240) · down: -2.46% (90) |
| S&P volatility vs normal | quiet: -0.90% (124) · normal: -0.12% (137) · stormy: -2.79% (69) |

### steady_cashflow_long (main): FAIL
SEC company accounts plus web research (Huang 2009, 'The cash flow volatility anomaly'). Each month buy the 10 or 30 companies whose yearly operating cash flow (over total assets) has swung least across the five latest fiscal years, among companies with sales and positive average cash flow; hold 20 days. Reason given: steady cash generators are dull and under-priced. Long-only.

By test year (trades, net/trade): 2021: 104 / +1.25%, 2022: 282 / -2.00%, 2023: 260 / +1.93%, 2024: 229 / +2.69%, 2025: 273 / +1.09%
3-slot ~£1k account: +5.3%/yr, +0.10%/week, worst fall -31%, 146 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.87% (417) · normal: +0.92% (657) · hot: +0.69% (70) |
| 20%+ movers (group heat) | cold: -0.04% (155) · normal: +0.18% (727) · hot: +3.22% (266) |
| Movers following through | fading: +0.09% (674) · running: +1.94% (474) |
| VIX | <20: +0.49% (678) · 20-30: +0.74% (390) · 30+: +4.50% (80) |
| S&P trend | up: +0.97% (868) · down: +0.50% (280) |
| S&P volatility vs normal | quiet: +0.77% (341) · normal: +1.50% (621) · stormy: -1.14% (186) |

### steady_cashflow_long (small): FAIL
SEC company accounts plus web research (Huang 2009, 'The cash flow volatility anomaly'). Each month buy the 10 or 30 companies whose yearly operating cash flow (over total assets) has swung least across the five latest fiscal years, among companies with sales and positive average cash flow; hold 20 days. Reason given: steady cash generators are dull and under-priced. Long-only.

By test year (trades, net/trade): 2021: 310 / +1.24%, 2022: 282 / -1.60%, 2023: 87 / -0.28%, 2024: 81 / +2.14%, 2025: 94 / +3.53%
3-slot ~£1k account: +5.5%/yr, +0.10%/week, worst fall -44%, 144 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.43% (387) · normal: +0.50% (410) · hot: +2.47% (40) |
| 20%+ movers (group heat) | cold: -2.45% (119) · normal: +0.17% (515) · hot: +2.82% (220) |
| Movers following through | fading: +0.58% (574) · running: +0.29% (280) |
| VIX | <20: -1.24% (460) · 20-30: +1.24% (294) · 30+: +6.23% (100) |
| S&P trend | up: +0.02% (640) · down: +1.89% (214) |
| S&P volatility vs normal | quiet: +1.10% (304) · normal: +0.37% (408) · stormy: -0.49% (142) |

### erratic_cashflow_short (main): FAIL
SEC company accounts plus web research (Huang 2009, same measure, other end). Each month short the 10 or 30 companies whose yearly operating cash flow has swung most across the five latest fiscal years; hold 20 days. Reason given: most of the paper's gap comes from erratic companies doing badly. Needs margin.

By test year (trades, net/trade): 2021: 105 / -1.16%, 2022: 97 / +0.50%, 2023: 90 / -5.99%, 2024: 81 / -3.34%, 2025: 92 / -2.91%
3-slot ~£1k account: -18.3%/yr, -0.39%/week, worst fall -76%, 144 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.07% (194) · normal: -2.88% (243) · hot: -9.26% (24*) |
| 20%+ movers (group heat) | cold: -0.53% (56) · normal: -2.87% (291) · hot: -2.43% (118) |
| Movers following through | fading: -1.50% (288) · running: -4.06% (177) |
| VIX | <20: -1.25% (277) · 20-30: -3.49% (155) · 30+: -7.96% (33) |
| S&P trend | up: -2.56% (371) · down: -2.13% (94) |
| S&P volatility vs normal | quiet: -3.29% (166) · normal: -2.18% (238) · stormy: -1.38% (61) |

### erratic_cashflow_short (small): FAIL
SEC company accounts plus web research (Huang 2009, same measure, other end). Each month short the 10 or 30 companies whose yearly operating cash flow has swung most across the five latest fiscal years; hold 20 days. Reason given: most of the paper's gap comes from erratic companies doing badly. Needs margin.

By test year (trades, net/trade): 2021: 107 / +0.15%, 2022: 97 / +1.00%, 2023: 91 / -3.63%, 2024: 81 / -3.36%, 2025: 97 / -2.82%
3-slot ~£1k account: -15.0%/yr, -0.31%/week, worst fall -65%, 145 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.25% (235) · normal: -1.56% (202) · hot: -2.56% (23*) |
| 20%+ movers (group heat) | cold: -1.89% (56) · normal: -0.97% (299) · hot: -3.10% (118) |
| Movers following through | fading: -1.00% (295) · running: -2.63% (178) |
| VIX | <20: +0.43% (285) · 20-30: -5.02% (156) · 30+: -3.18% (32) |
| S&P trend | up: -0.61% (380) · down: -5.70% (93) |
| S&P volatility vs normal | quiet: -0.94% (172) · normal: -1.33% (241) · stormy: -4.67% (60) |
