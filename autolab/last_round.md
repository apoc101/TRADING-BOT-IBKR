# Research loop round, 2026-12-24

Project-wide count: 682 ideas and about 31,756 settings tested (425 ideas / 3107 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| atypical_firm_short | main | FAIL | 694 | -2.61% | - | nan | -1.67% | pass mark (+0.5%/trade net) |
| atypical_firm_short | small | FAIL | 1056 | -0.42% | - | nan | -0.20% | pass mark (+0.5%/trade net) |
| typical_firm_long | main | FAIL | 501 | +0.98% | +0.66% | 0.03 | +0.16% | does not beat random stocks |
| typical_firm_long | small | FAIL | 509 | +0.39% | - | nan | -0.02% | pass mark (+0.5%/trade net) |

## Detail

### atypical_firm_short (main): FAIL
Web research (Weibels 2026, CFR working paper 26-05, 'Hard to process: atypical firms'). Each month short the 10 or 30 stocks whose mix of twelve characteristics (size, leverage, profitability, growth, cash, accruals, turnover, momentum, volatility, distance from the high) fits the usual pattern worst, the usual pattern being learned from the 36 earlier months only; hold 20 days. Reason given: firms that are hard to compare with others are hard to value, attract optimists and earn less afterwards. Simple linear stand-in for the paper's 117-characteristic autoencoder. Needs margin.

By test year (trades, net/trade): 2021: 318 / -0.12%, 2022: 100 / +5.52%, 2023: 91 / -10.43%, 2024: 90 / -5.92%, 2025: 95 / -8.88%
3-slot ~£1k account: -58.4%/yr, -1.67%/week, worst fall -87%, 104 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.78% (357) · normal: -3.87% (269) · hot: +2.55% (66) |
| 20%+ movers (group heat) | cold: +0.04% (58) · normal: -1.79% (423) · hot: -4.96% (213) |
| Movers following through | fading: -1.29% (482) · running: -5.61% (212) |
| VIX | <20: -0.04% (420) · 20-30: -8.45% (211) · 30+: -0.21% (63) |
| S&P trend | up: -2.26% (598) · down: -4.77% (96) |
| S&P volatility vs normal | quiet: -2.09% (317) · normal: -3.16% (316) · stormy: -2.45% (61) |

### atypical_firm_short (small): FAIL
Web research (Weibels 2026, CFR working paper 26-05, 'Hard to process: atypical firms'). Each month short the 10 or 30 stocks whose mix of twelve characteristics (size, leverage, profitability, growth, cash, accruals, turnover, momentum, volatility, distance from the high) fits the usual pattern worst, the usual pattern being learned from the 36 earlier months only; hold 20 days. Reason given: firms that are hard to compare with others are hard to value, attract optimists and earn less afterwards. Simple linear stand-in for the paper's 117-characteristic autoencoder. Needs margin.

By test year (trades, net/trade): 2021: 109 / -3.30%, 2022: 296 / +1.76%, 2023: 284 / -2.29%, 2024: 268 / -0.55%, 2025: 99 / +1.94%
3-slot ~£1k account: -9.7%/yr, -0.20%/week, worst fall -66%, 145 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -0.24% (535) · normal: -0.71% (426) · hot: -0.41% (94) |
| 20%+ movers (group heat) | cold: +0.61% (171) · normal: -0.63% (695) · hot: -0.58% (190) |
| Movers following through | fading: +0.25% (544) · running: -1.13% (512) |
| VIX | <20: +0.80% (653) · 20-30: -2.17% (322) · 30+: -3.30% (81) |
| S&P trend | up: -0.02% (810) · down: -1.74% (246) |
| S&P volatility vs normal | quiet: -1.52% (324) · normal: +0.05% (588) · stormy: +0.16% (144) |

### typical_firm_long (main): FAIL
Web research (Weibels 2026, same measure as atypical_firm_short, other end). Each month buy the 10 or 30 stocks whose mix of twelve characteristics fits the usual pattern best; hold 20 days. Reason: the paper's most typical firms earn the most. Long-only.

By test year (trades, net/trade): 2021: 112 / +1.19%, 2022: 103 / -1.80%, 2023: 93 / +2.64%, 2024: 92 / +1.49%, 2025: 101 / +1.62%
3-slot ~£1k account: +8.6%/yr, +0.16%/week, worst fall -29%, 147 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.64% (241) · normal: +1.18% (247) · hot: +3.69% (13*) |
| 20%+ movers (group heat) | cold: -0.57% (60) · normal: +1.11% (311) · hot: +1.40% (130) |
| Movers following through | fading: +0.83% (305) · running: +1.23% (196) |
| VIX | <20: +0.02% (304) · 20-30: +1.85% (157) · 30+: +4.90% (40) |
| S&P trend | up: +0.83% (403) · down: +1.62% (98) |
| S&P volatility vs normal | quiet: +1.06% (182) · normal: +0.98% (255) · stormy: +0.80% (64) |

### typical_firm_long (small): FAIL
Web research (Weibels 2026, same measure as atypical_firm_short, other end). Each month buy the 10 or 30 stocks whose mix of twelve characteristics fits the usual pattern best; hold 20 days. Reason: the paper's most typical firms earn the most. Long-only.

By test year (trades, net/trade): 2021: 111 / +0.46%, 2022: 102 / -1.87%, 2023: 105 / +1.78%, 2024: 95 / +1.89%, 2025: 96 / -0.28%
3-slot ~£1k account: -1.1%/yr, -0.02%/week, worst fall -49%, 147 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.50% (223) · normal: +0.97% (253) · hot: -4.72% (33) |
| 20%+ movers (group heat) | cold: -0.07% (59) · normal: +0.44% (323) · hot: +0.50% (127) |
| Movers following through | fading: -0.42% (303) · running: +1.59% (206) |
| VIX | <20: -0.58% (316) · 20-30: +1.09% (153) · 30+: +5.44% (40) |
| S&P trend | up: +0.38% (411) · down: +0.46% (98) |
| S&P volatility vs normal | quiet: +0.39% (194) · normal: +1.21% (250) · stormy: -2.75% (65) |
