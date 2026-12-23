# Research loop round, 2026-12-23

Project-wide count: 666 ideas and about 31,678 settings tested (409 ideas / 3029 settings by this loop, 189 / 1955 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| insider_sell_silence_long | main | FAIL | 4615 | +1.14% | +0.74% | 0.04 | +0.02% | does not beat random stocks of the same volatility and liquidity |
| insider_sell_silence_long | small | FAIL | 2158 | +0.69% | -0.06% | 0.01 | +0.04% | does not beat random stocks |

## Detail

### insider_sell_silence_long (main): FAIL
SEC insider store. Web research (Hong and Li 2019, 'The information content of sudden insider silence', Journal of Financial and Quantitative Analysis). Each month buy stocks whose insiders sold in the same calendar month in each of the last 2 or 3 years but did not sell in it this year; hold 20 or 40 days. Reason: insiders who sell on a routine go quiet when they expect good news, and investors under-react to a trade that did not happen (the paper's long-short return is 6-10% a year). The store has no person ids, so the routine is the company's, not each insider's. Different from every earlier insider test, which all traded on filings that were made. Long-only.

By test year (trades, net/trade): 2021: 785 / +3.06%, 2022: 1224 / -1.77%, 2023: 953 / +1.42%, 2024: 739 / +1.61%, 2025: 914 / +2.68%
3-slot ~£1k account: +1.0%/yr, +0.02%/week, worst fall -47%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.51% (1985) · normal: +1.06% (2352) · hot: -0.77% (275) |
| 20%+ movers (group heat) | cold: -0.40% (611) · normal: +1.12% (3061) · hot: +2.19% (943) |
| Movers following through | fading: +1.15% (2542) · running: +1.12% (2073) |
| VIX | <20: +0.75% (2769) · 20-30: +2.55% (1426) · 30+: -1.10% (420) |
| S&P trend | up: +1.38% (3570) · down: +0.29% (1045) |
| S&P volatility vs normal | quiet: +2.86% (1677) · normal: +0.22% (2236) · stormy: -0.05% (702) |

### insider_sell_silence_long (small): FAIL
SEC insider store. Web research (Hong and Li 2019, 'The information content of sudden insider silence', Journal of Financial and Quantitative Analysis). Each month buy stocks whose insiders sold in the same calendar month in each of the last 2 or 3 years but did not sell in it this year; hold 20 or 40 days. Reason: insiders who sell on a routine go quiet when they expect good news, and investors under-react to a trade that did not happen (the paper's long-short return is 6-10% a year). The store has no person ids, so the routine is the company's, not each insider's. Different from every earlier insider test, which all traded on filings that were made. Long-only.

By test year (trades, net/trade): 2021: 320 / +0.90%, 2022: 569 / -0.95%, 2023: 561 / +0.05%, 2024: 385 / +1.97%, 2025: 323 / +2.99%
3-slot ~£1k account: +2.2%/yr, +0.04%/week, worst fall -50%, 87 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.10% (1000) · normal: +0.48% (1069) · hot: -1.03% (88) |
| 20%+ movers (group heat) | cold: -1.43% (320) · normal: +1.12% (1450) · hot: +0.85% (388) |
| Movers following through | fading: -1.15% (1108) · running: +2.64% (1050) |
| VIX | <20: +0.85% (1333) · 20-30: +1.34% (632) · 30+: -2.52% (193) |
| S&P trend | up: +0.76% (1687) · down: +0.48% (471) |
| S&P volatility vs normal | quiet: +1.39% (767) · normal: +0.40% (1101) · stormy: -0.03% (290) |
