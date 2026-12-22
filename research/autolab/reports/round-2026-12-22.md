# Research loop round, 2026-12-22

Project-wide count: 654 ideas and about 31,642 settings tested (397 ideas / 2993 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| cash_conversion_cycle_long | main | FAIL | 913 | +0.85% | +0.69% | 0.00 | -0.02% | not steady across years |
| cash_conversion_cycle_long | small | FAIL | 1022 | -1.73% | - | nan | -0.12% | pass mark (+0.5%/trade net) |
| operating_leverage_long | main | FAIL | 668 | +0.99% | +0.54% | 0.02 | +0.16% | does not beat random stocks |
| operating_leverage_long | small | FAIL | 732 | +0.83% | +0.68% | 0.00 | +0.17% | not steady across years |
| cash_tax_gap_short | main | FAIL | 1314 | -1.86% | - | nan | -0.39% | pass mark (+0.5%/trade net) |
| cash_tax_gap_short | small | FAIL | 466 | -2.45% | - | nan | -0.46% | pass mark (+0.5%/trade net) |

## Detail

### cash_conversion_cycle_long (main): FAIL
Company accounts (SEC XBRL payables, inventory, receivables, cost of sales; payables and cost of sales not used by any earlier test). Web research (Wang 2019, 'The cash conversion cycle spread'). Each month buy the 10 or 30 non-financial stocks that turn stock and customer bills into cash fastest relative to how slowly they pay suppliers, against their own industry; hold 20 or 40 days. Reason: a short cycle means the business funds itself and needs less outside money; the published spread is about 7% a year. Different from the failed inventory-glut and receivables-bloat shorts (those traded a one-year jump in one line; this ranks the level of the whole cycle). Long-only.

By test year (trades, net/trade): 2021: 191 / +2.78%, 2022: 192 / -2.20%, 2023: 190 / -0.04%, 2024: 174 / +1.87%, 2025: 166 / +2.10%
3-slot ~£1k account: -1.1%/yr, -0.02%/week, worst fall -54%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.34% (390) · normal: -0.04% (453) · hot: -1.63% (66) |
| 20%+ movers (group heat) | cold: +0.97% (87) · normal: +0.15% (622) · hot: +2.92% (204) |
| Movers following through | fading: +1.48% (486) · running: +0.13% (427) |
| VIX | <20: -0.21% (572) · 20-30: +2.28% (256) · 30+: +3.66% (85) |
| S&P trend | up: +1.39% (765) · down: -1.94% (148) |
| S&P volatility vs normal | quiet: +2.85% (337) · normal: +0.33% (472) · stormy: -3.28% (104) |

### cash_conversion_cycle_long (small): FAIL
Company accounts (SEC XBRL payables, inventory, receivables, cost of sales; payables and cost of sales not used by any earlier test). Web research (Wang 2019, 'The cash conversion cycle spread'). Each month buy the 10 or 30 non-financial stocks that turn stock and customer bills into cash fastest relative to how slowly they pay suppliers, against their own industry; hold 20 or 40 days. Reason: a short cycle means the business funds itself and needs less outside money; the published spread is about 7% a year. Different from the failed inventory-glut and receivables-bloat shorts (those traded a one-year jump in one line; this ranks the level of the whole cycle). Long-only.

By test year (trades, net/trade): 2021: 211 / -6.15%, 2022: 208 / -6.13%, 2023: 210 / -2.41%, 2024: 210 / +2.69%, 2025: 183 / +4.06%
3-slot ~£1k account: -5.9%/yr, -0.12%/week, worst fall -73%, 86 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -1.58% (491) · normal: -2.16% (460) · hot: +2.86% (58) |
| 20%+ movers (group heat) | cold: -0.25% (120) · normal: -1.77% (676) · hot: -2.41% (226) |
| Movers following through | fading: -2.39% (576) · running: -0.89% (446) |
| VIX | <20: -3.82% (661) · 20-30: +5.06% (288) · 30+: -9.64% (73) |
| S&P trend | up: -2.82% (850) · down: +3.64% (172) |
| S&P volatility vs normal | quiet: -2.86% (401) · normal: -1.43% (505) · stormy: +0.85% (116) |

### operating_leverage_long (main): FAIL
Company accounts (SEC XBRL cost of sales, not used by any earlier test, plus SG&A and assets). Web research (Novy-Marx 2011, 'Operating leverage'). Each month buy the 10 or 30 non-financial stocks with the highest annual running costs over total assets, against their own industry; hold 20 or 40 days. Reason: companies that push the most cost through each dollar of assets are riskier in a downturn and have been paid for it. Shares the SG&A line with the failed organisation-capital test, but that one built a five-year stock of spending; this ranks one year of all running costs. Long-only.

By test year (trades, net/trade): 2021: 67 / +1.51%, 2022: 194 / -1.60%, 2023: 193 / +0.87%, 2024: 54 / +2.12%, 2025: 160 / +3.66%
3-slot ~£1k account: +8.5%/yr, +0.16%/week, worst fall -31%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.27% (286) · normal: +0.80% (333) · hot: +0.97% (45) |
| 20%+ movers (group heat) | cold: -2.06% (65) · normal: +1.57% (477) · hot: +0.35% (126) |
| Movers following through | fading: +1.17% (322) · running: +0.81% (346) |
| VIX | <20: +0.72% (415) · 20-30: +0.26% (201) · 30+: +5.98% (52) |
| S&P trend | up: +0.61% (516) · down: +2.26% (152) |
| S&P volatility vs normal | quiet: +1.83% (251) · normal: +0.52% (315) · stormy: +0.35% (102) |

### operating_leverage_long (small): FAIL
Company accounts (SEC XBRL cost of sales, not used by any earlier test, plus SG&A and assets). Web research (Novy-Marx 2011, 'Operating leverage'). Each month buy the 10 or 30 non-financial stocks with the highest annual running costs over total assets, against their own industry; hold 20 or 40 days. Reason: companies that push the most cost through each dollar of assets are riskier in a downturn and have been paid for it. Shares the SG&A line with the failed organisation-capital test, but that one built a five-year stock of spending; this ranks one year of all running costs. Long-only.

By test year (trades, net/trade): 2021: 72 / +5.22%, 2022: 67 / -3.91%, 2023: 212 / -1.83%, 2024: 197 / +2.10%, 2025: 184 / +2.56%
3-slot ~£1k account: +9.4%/yr, +0.17%/week, worst fall -45%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.24% (365) · normal: -0.46% (317) · hot: +1.17% (47) |
| 20%+ movers (group heat) | cold: +3.93% (63) · normal: +0.74% (508) · hot: -0.08% (161) |
| Movers following through | fading: +2.03% (379) · running: -0.45% (353) |
| VIX | <20: -0.28% (533) · 20-30: +5.44% (169) · 30+: -5.34% (30) |
| S&P trend | up: +0.27% (647) · down: +5.13% (85) |
| S&P volatility vs normal | quiet: +0.66% (315) · normal: +0.26% (359) · stormy: +5.30% (58) |

### cash_tax_gap_short (main): FAIL
Company accounts (SEC XBRL cash taxes paid and pre-tax profit, neither used by any earlier test). Web research (Lev and Nissim 2004, 'Taxable income, future earnings, and equity values'; Hanlon 2005). Each month short the 10 or 30 non-financial stocks reporting a pre-tax profit of 2%+ of assets while paying under 10% of it in cash tax, ranked by the unpaid part over assets; hold 20 or 40 days. Reason: profit that the tax return does not show tends not to last. Different from the failed tax-momentum test (that bought a rise in the tax charge at results). Needs a margin account.

By test year (trades, net/trade): 2021: 304 / -2.11%, 2022: 273 / +0.62%, 2023: 245 / -2.84%, 2024: 218 / -3.23%, 2025: 274 / -2.07%
3-slot ~£1k account: -18.3%/yr, -0.39%/week, worst fall -68%, 143 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.33% (569) · normal: -1.44% (673) · hot: -2.45% (69) |
| 20%+ movers (group heat) | cold: -2.76% (155) · normal: -1.31% (815) · hot: -2.74% (344) |
| Movers following through | fading: -1.59% (845) · running: -2.34% (469) |
| VIX | <20: -0.29% (773) · 20-30: -3.76% (448) · 30+: -5.69% (93) |
| S&P trend | up: -1.25% (1042) · down: -4.16% (272) |
| S&P volatility vs normal | quiet: -2.04% (463) · normal: -2.11% (671) · stormy: -0.44% (180) |

### cash_tax_gap_short (small): FAIL
Company accounts (SEC XBRL cash taxes paid and pre-tax profit, neither used by any earlier test). Web research (Lev and Nissim 2004, 'Taxable income, future earnings, and equity values'; Hanlon 2005). Each month short the 10 or 30 non-financial stocks reporting a pre-tax profit of 2%+ of assets while paying under 10% of it in cash tax, ranked by the unpaid part over assets; hold 20 or 40 days. Reason: profit that the tax return does not show tends not to last. Different from the failed tax-momentum test (that bought a rise in the tax charge at results). Needs a margin account.

By test year (trades, net/trade): 2021: 103 / -1.18%, 2022: 97 / -1.04%, 2023: 88 / -3.07%, 2024: 84 / -4.37%, 2025: 94 / -2.98%
3-slot ~£1k account: -21.2%/yr, -0.46%/week, worst fall -76%, 144 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -3.01% (219) · normal: -2.20% (213) · hot: +0.00% (29*) |
| 20%+ movers (group heat) | cold: -3.15% (56) · normal: -2.83% (293) · hot: -1.14% (117) |
| Movers following through | fading: -2.55% (290) · running: -2.28% (176) |
| VIX | <20: -0.90% (279) · 20-30: -4.74% (151) · 30+: -4.83% (36) |
| S&P trend | up: -1.54% (372) · down: -6.02% (94) |
| S&P volatility vs normal | quiet: -0.63% (166) · normal: -3.77% (238) · stormy: -2.25% (62) |
