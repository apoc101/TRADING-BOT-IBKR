# Research loop round, 2026-12-15

Project-wide count: 476 ideas and about 30,135 settings tested (314 ideas / 2530 settings by this loop, 94 / 911 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| asset_growth_long | main | FAIL | 1010 | +2.90% | +0.89% | 0.08 | +0.23% | could be luck (deflated Sharpe) |
| asset_growth_long | small | FAIL | 804 | +4.25% | -0.50% | 0.01 | -0.26% | not steady across years |
| piotroski_long | main | FAIL | 465 | +1.27% | +0.83% | 0.00 | +0.11% | does not beat random stocks |
| piotroski_long | small | FAIL | 562 | +1.16% | -0.08% | 0.07 | +0.07% | does not beat random stocks |
| rd_intensity_long | main | FAIL | 716 | +1.82% | +1.17% | 0.00 | +0.12% | not steady across years |
| rd_intensity_long | small | FAIL | 435 | -2.62% | - | nan | -0.61% | pass mark (+0.5%/trade net) |

## Detail

### asset_growth_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Cooper, Gulen and Schill 2008, 'Asset Growth and the Cross-Section of Stock Returns'). Each month buy the 10 or 30 stocks whose total assets grew least over the past year (filings already public); hold 20 or 40 days. Reason: investors over-extrapolate fast growth (acquisitions, share sales) and under-price slow growers. Long-only.

By test year (trades, net/trade): 2021: 210 / +1.53%, 2022: 201 / +1.09%, 2023: 203 / +1.31%, 2024: 207 / +5.74%, 2025: 189 / +4.93%
3-slot ~£1k account: +12.9%/yr, +0.23%/week, worst fall -48%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.75% (490) · normal: +3.10% (435) · hot: +1.23% (77) |
| 20%+ movers (group heat) | cold: +5.45% (112) · normal: +3.70% (657) · hot: -0.49% (241) |
| Movers following through | fading: +3.25% (565) · running: +2.45% (445) |
| VIX | <20: +1.49% (653) · 20-30: +7.73% (281) · 30+: -2.88% (76) |
| S&P trend | up: +2.14% (835) · down: +6.52% (175) |
| S&P volatility vs normal | quiet: +3.93% (387) · normal: +1.74% (510) · stormy: +4.56% (113) |

### asset_growth_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Cooper, Gulen and Schill 2008, 'Asset Growth and the Cross-Section of Stock Returns'). Each month buy the 10 or 30 stocks whose total assets grew least over the past year (filings already public); hold 20 or 40 days. Reason: investors over-extrapolate fast growth (acquisitions, share sales) and under-price slow growers. Long-only.

By test year (trades, net/trade): 2021: 225 / +2.34%, 2022: 214 / -1.48%, 2023: 77 / +3.43%, 2024: 87 / -6.81%, 2025: 201 / +17.60%
3-slot ~£1k account: -12.4%/yr, -0.26%/week, worst fall -83%, 96 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.50% (386) · normal: +10.14% (321) · hot: -4.25% (76) |
| 20%+ movers (group heat) | cold: -8.04% (91) · normal: +8.35% (493) · hot: +0.17% (220) |
| Movers following through | fading: +5.71% (512) · running: +1.70% (292) |
| VIX | <20: -1.70% (455) · 20-30: +16.34% (259) · 30+: -0.43% (90) |
| S&P trend | up: -0.01% (621) · down: +18.73% (183) |
| S&P volatility vs normal | quiet: +3.40% (268) · normal: -1.58% (414) · stormy: +25.92% (122) |

### piotroski_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Piotroski 2000, 'Value Investing: The Use of Historical Financial Statement Information'). Each month, among the cheapest fifth by book-to-market, buy the 10 or 30 with the highest F-score (7+ of 9 accounting tests vs a year earlier); hold 20 or 40 days. Reason: in cheap stocks, improving accounts mark the ones that recover. Long-only.

By test year (trades, net/trade): 2021: 104 / +3.10%, 2022: 98 / -1.85%, 2023: 87 / +3.41%, 2024: 82 / +0.53%, 2025: 94 / +1.17%
3-slot ~£1k account: +5.8%/yr, +0.11%/week, worst fall -39%, 144 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.77% (193) · normal: +0.64% (236) · hot: +2.44% (35) |
| 20%+ movers (group heat) | cold: +0.15% (57) · normal: +0.63% (282) · hot: +3.23% (126) |
| Movers following through | fading: +1.32% (287) · running: +1.20% (178) |
| VIX | <20: +0.67% (280) · 20-30: +1.00% (150) · 30+: +7.26% (35) |
| S&P trend | up: +1.44% (371) · down: +0.61% (94) |
| S&P volatility vs normal | quiet: +1.97% (165) · normal: +1.32% (239) · stormy: -0.80% (61) |

### piotroski_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Piotroski 2000, 'Value Investing: The Use of Historical Financial Statement Information'). Each month, among the cheapest fifth by book-to-market, buy the 10 or 30 with the highest F-score (7+ of 9 accounting tests vs a year earlier); hold 20 or 40 days. Reason: in cheap stocks, improving accounts mark the ones that recover. Long-only.

By test year (trades, net/trade): 2021: 203 / +1.51%, 2022: 75 / -0.87%, 2023: 151 / +0.30%, 2024: 72 / +2.30%, 2025: 61 / +3.24%
3-slot ~£1k account: +3.5%/yr, +0.07%/week, worst fall -40%, 102 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.21% (297) · normal: +0.44% (228) · hot: -2.90% (34) |
| 20%+ movers (group heat) | cold: +2.08% (50) · normal: +0.16% (373) · hot: +3.50% (139) |
| Movers following through | fading: +1.36% (323) · running: +0.88% (239) |
| VIX | <20: +0.10% (366) · 20-30: +2.43% (154) · 30+: +5.73% (42) |
| S&P trend | up: +1.01% (490) · down: +2.12% (72) |
| S&P volatility vs normal | quiet: +0.53% (278) · normal: +1.93% (245) · stormy: +0.75% (39) |

### rd_intensity_long (main): FAIL
New data (SEC XBRL fundamentals). Web research (Chan, Lakonishok and Sougiannis 2001, 'The Stock Market Valuation of Research and Development Expenditures'). Each month buy the 10 or 30 stocks with the highest annual R&D / market value; hold 20 or 40 days. Reason: R&D is expensed, so heavy spenders look unprofitable and the market under-prices their future. Long-only.

By test year (trades, net/trade): 2021: 77 / -3.27%, 2022: 72 / -5.13%, 2023: 209 / +4.75%, 2024: 78 / +3.33%, 2025: 280 / +2.40%
3-slot ~£1k account: +6.5%/yr, +0.12%/week, worst fall -62%, 109 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.65% (324) · normal: +3.52% (325) · hot: -5.74% (61) |
| 20%+ movers (group heat) | cold: -1.53% (62) · normal: +3.40% (469) · hot: -1.07% (185) |
| Movers following through | fading: -0.25% (422) · running: +4.78% (294) |
| VIX | <20: +1.98% (465) · 20-30: +2.81% (226) · 30+: -10.08% (25*) |
| S&P trend | up: +1.48% (586) · down: +3.35% (130) |
| S&P volatility vs normal | quiet: +1.70% (301) · normal: +1.85% (324) · stormy: +2.08% (91) |

### rd_intensity_long (small): FAIL
New data (SEC XBRL fundamentals). Web research (Chan, Lakonishok and Sougiannis 2001, 'The Stock Market Valuation of Research and Development Expenditures'). Each month buy the 10 or 30 stocks with the highest annual R&D / market value; hold 20 or 40 days. Reason: R&D is expensed, so heavy spenders look unprofitable and the market under-prices their future. Long-only.

By test year (trades, net/trade): 2021: 68 / -8.94%, 2022: 94 / -4.02%, 2023: 95 / -0.51%, 2024: 82 / -2.75%, 2025: 96 / +1.24%
3-slot ~£1k account: -27.2%/yr, -0.61%/week, worst fall -85%, 93 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -4.82% (210) · normal: +0.11% (195) · hot: -4.48% (29*) |
| 20%+ movers (group heat) | cold: -2.12% (55) · normal: -2.41% (279) · hot: -3.47% (101) |
| Movers following through | fading: -5.80% (264) · running: +2.28% (171) |
| VIX | <20: -3.23% (267) · 20-30: +0.21% (136) · 30+: -9.54% (32) |
| S&P trend | up: -4.26% (344) · down: +3.57% (91) |
| S&P volatility vs normal | quiet: -2.96% (142) · normal: -3.48% (233) · stormy: +1.51% (60) |
