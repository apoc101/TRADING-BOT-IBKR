# News and filing event study (2026-12-04)

Each idea went through the autolab referee: settings chosen on past years only, judged on the next year (2021-2025), 300+ trades, +0.5%/trade after IBKR Tiered fees and spread, steady years, beats random stocks, deflated Sharpe, small account, then the locked holdout (Dec 2025 on).

## Verdicts

| Idea | Tier | Verdict | Stopped at | Test trades | Trades/yr | Net/trade | Win rate |
|---|---|---|---|---|---|---|---|
| news_insider_buy_long | main | FAIL | could be luck (deflated Sharpe) | 2151 | 430 | +1.06% | +53.37% |
| news_insider_buy_long | small | FAIL | not steady across years | 319 | 64 | +0.93% | +52.04% |
| news_insider_buy_dip_long | main | FAIL | too few out-of-sample trades | 280 | 56 | +1.59% | +55.71% |
| news_insider_buy_dip_long | small | FAIL | pass mark (+0.5%/trade net) | 102 | 20 | +0.03% | +47.06% |
| news_insider_sell_short | main | FAIL | pass mark (+0.5%/trade net) | 1401 | 280 | -0.73% | +45.75% |
| news_insider_sell_short | small | FAIL | too few out-of-sample trades | 55 | 11 | +1.95% | +60.00% |
| news_8k_material_gap_long | main | FAIL | pass mark (+0.5%/trade net) | 64 | 13 | -0.86% | +48.44% |
| news_8k_material_gap_long | small | FAIL | too few out-of-sample trades | 9 | 2 | +0.74% | +44.44% |
| news_8k_material_fade_short | main | FAIL | too few out-of-sample trades | 73 | 15 | +2.29% | +54.79% |
| news_8k_material_fade_short | small | FAIL | pass mark (+0.5%/trade net) | 24 | 5 | -3.56% | +70.83% |
| news_8k_dilution_short | main | FAIL | pass mark (+0.5%/trade net) | 368 | 74 | +0.21% | +51.63% |
| news_8k_dilution_short | small | FAIL | too few out-of-sample trades | 113 | 23 | +6.12% | +65.49% |
| news_8k_distress_short | main | FAIL | pass mark (+0.5%/trade net) | 256 | 51 | -0.79% | +42.19% |
| news_8k_distress_short | small | FAIL | pass mark (+0.5%/trade net) | 106 | 21 | -0.04% | +50.00% |
| news_8k_exec_exit_short | main | FAIL | pass mark (+0.5%/trade net) | 185 | 37 | -0.77% | +50.81% |
| news_8k_exec_exit_short | small | FAIL | pass mark (+0.5%/trade net) | 132 | 26 | -2.38% | +49.24% |
| news_8k_earnings_big_gap_long | main | FAIL | too few out-of-sample trades | 151 | 30 | +0.94% | +42.38% |
| news_8k_earnings_big_gap_long | small | FAIL | too few out-of-sample trades | 116 | 23 | +2.50% | +56.03% |
| news_8k_earnings_crash_short | main | FAIL | pass mark (+0.5%/trade net) | 529 | 106 | -1.48% | +46.69% |
| news_8k_earnings_crash_short | small | FAIL | pass mark (+0.5%/trade net) | 57 | 11 | -1.34% | +45.61% |

## Every setting, 2017 to Nov 2025, ranked by net % per trade (in-sample, for ranking only)

| Idea | Tier | Settings | Trades | Per year | Net/trade | Gross | Win |
|---|---|---|---|---|---|---|---|
| news_8k_earnings_big_gap_long | small | {"g": 0.2, "hold": 20} | 62 | 7 | +7.43% | +7.92% | 65% |
| news_8k_dilution_short | small | {"max_ret": -0.05, "hold": 20, "stop": null} | 60 | 7 | +5.83% | +7.14% | 62% |
| news_8k_earnings_big_gap_long | main | {"g": 0.2, "hold": 20} | 83 | 9 | +5.72% | +5.99% | 55% |
| news_insider_buy_dip_long | main | {"drop": 0.3, "hold": 20, "stop": null} | 323 | 36 | +4.39% | +4.68% | 62% |
| news_8k_dilution_short | small | {"max_ret": -0.05, "hold": 10, "stop": null} | 60 | 7 | +3.92% | +4.83% | 58% |
| news_8k_dilution_short | small | {"max_ret": 0.0, "hold": 20, "stop": null} | 201 | 23 | +3.81% | +5.11% | 59% |
| news_8k_material_gap_long | small | {"g": 0.05, "hold": 20} | 49 | 5 | +3.39% | +3.89% | 59% |
| news_8k_dilution_short | small | {"max_ret": -0.05, "hold": 20, "stop": 0.2} | 60 | 7 | +3.38% | +4.52% | 53% |
| news_insider_buy_dip_long | small | {"drop": 0.3, "hold": 20, "stop": null} | 222 | 25 | +3.31% | +3.81% | 55% |
| news_8k_dilution_short | small | {"max_ret": 0.0, "hold": 20, "stop": 0.2} | 201 | 23 | +3.15% | +4.34% | 56% |
| news_insider_buy_long | main | {"min_value": 1000000.0, "min_filings": 3, "officer": 1, "hold": 20} | 138 | 15 | +3.00% | +3.28% | 59% |
| news_insider_buy_long | small | {"min_value": 1000000.0, "min_filings": 3, "officer": 0, "hold": 20} | 225 | 25 | +2.62% | +3.12% | 50% |
| news_8k_material_fade_short | main | {"g": 0.2, "hold": 10, "stop": null} | 50 | 6 | +2.57% | +2.97% | 56% |
| news_8k_dilution_short | small | {"max_ret": -0.05, "hold": 10, "stop": 0.2} | 60 | 7 | +1.96% | +2.81% | 53% |
| news_8k_material_fade_short | small | {"g": 0.2, "hold": 10, "stop": null} | 38 | 4 | +1.94% | +2.84% | 55% |
| news_8k_earnings_big_gap_long | small | {"g": 0.1, "hold": 20} | 277 | 31 | +1.92% | +2.41% | 54% |
| news_insider_buy_long | main | {"min_value": 1000000.0, "min_filings": 3, "officer": 0, "hold": 20} | 538 | 60 | +1.91% | +2.19% | 57% |
| news_8k_material_gap_long | small | {"g": 0.05, "hold": 3} | 50 | 6 | +1.89% | +2.39% | 48% |
| news_8k_earnings_big_gap_long | main | {"g": 0.2, "hold": 5} | 83 | 9 | +1.80% | +2.08% | 55% |
| news_insider_buy_long | small | {"min_value": 1000000.0, "min_filings": 1, "officer": 1, "hold": 20} | 86 | 10 | +1.77% | +2.28% | 55% |
| news_insider_buy_long | main | {"min_value": 100000.0, "min_filings": 3, "officer": 1, "hold": 20} | 263 | 30 | +1.76% | +2.04% | 57% |
| news_8k_earnings_big_gap_long | small | {"g": 0.2, "hold": 5} | 62 | 7 | +1.75% | +2.24% | 53% |
| news_insider_sell_short | small | {"min_value": 5000000.0, "min_filings": 1, "hold": 20} | 104 | 12 | +1.58% | +2.86% | 57% |
| news_8k_material_fade_short | main | {"g": 0.1, "hold": 10, "stop": null} | 131 | 15 | +1.58% | +1.98% | 52% |
| news_insider_buy_long | main | {"min_value": 1000000.0, "min_filings": 1, "officer": 0, "hold": 20} | 1522 | 171 | +1.53% | +1.81% | 56% |
| news_8k_earnings_big_gap_long | main | {"g": 0.1, "hold": 20} | 582 | 65 | +1.49% | +1.76% | 52% |
| news_insider_buy_long | main | {"min_value": 1000000.0, "min_filings": 3, "officer": 1, "hold": 5} | 154 | 17 | +1.41% | +1.70% | 55% |
| news_8k_dilution_short | small | {"max_ret": 0.0, "hold": 10, "stop": 0.2} | 207 | 23 | +1.41% | +2.28% | 54% |
| news_8k_material_gap_long | small | {"g": 0.05, "hold": 10} | 49 | 5 | +1.27% | +1.77% | 57% |
| news_insider_buy_long | main | {"min_value": 100000.0, "min_filings": 3, "officer": 0, "hold": 20} | 1018 | 114 | +1.27% | +1.54% | 54% |
| news_8k_material_gap_long | main | {"g": 0.1, "hold": 10} | 58 | 7 | +1.25% | +1.54% | 57% |
| news_insider_buy_long | small | {"min_value": 1000000.0, "min_filings": 1, "officer": 0, "hold": 20} | 487 | 55 | +1.24% | +1.74% | 50% |
| news_insider_buy_dip_long | main | {"drop": 0.15, "hold": 20, "stop": null} | 996 | 112 | +1.23% | +1.51% | 55% |
| news_insider_buy_dip_long | small | {"drop": 0.15, "hold": 20, "stop": null} | 583 | 65 | +1.22% | +1.72% | 51% |
| news_insider_buy_long | main | {"min_value": 1000000.0, "min_filings": 1, "officer": 1, "hold": 20} | 442 | 50 | +1.14% | +1.42% | 57% |
| news_insider_buy_long | small | {"min_value": 100000.0, "min_filings": 1, "officer": 1, "hold": 20} | 568 | 64 | +1.14% | +1.64% | 53% |
| news_8k_dilution_short | small | {"max_ret": 0.0, "hold": 10, "stop": null} | 207 | 23 | +1.12% | +2.03% | 56% |
| news_insider_buy_long | small | {"min_value": 1000000.0, "min_filings": 3, "officer": 1, "hold": 20} | 41 | 5 | +1.11% | +1.62% | 49% |
| news_insider_buy_long | small | {"min_value": 100000.0, "min_filings": 3, "officer": 0, "hold": 20} | 626 | 70 | +1.03% | +1.52% | 50% |
| news_8k_material_gap_long | small | {"g": 0.1, "hold": 20} | 29 | 3 | +1.00% | +1.50% | 59% |

## Notes

- Survivorship: companies that later delisted are kept where their old symbol is known (from their Form 4s) and Alpaca still has its bars; those without insider filings or bars are still missing, which mildly flatters longs and understates shorts.
- Insider data runs to 31 Mar 2026 (SEC has not published later quarters), so insider holdouts are short.
- Timing is point in time: 8-K acceptance time and Form 4 filing date; entry is the next open after the reaction day's close. Daily bars only, so the first-day move is never captured.
- Shorts pay 3%/yr borrow (main) or 10%/yr (small); many small-cap shorts would be hard to borrow in practice.
- Alpaca headline news only goes back to 29 Apr 2026, inside the locked holdout, so headline types are measured going forward by the news lab, not here.
