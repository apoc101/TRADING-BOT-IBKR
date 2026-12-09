# Research loop round, 2026-12-09

Project-wide count: 363 ideas and about 29,697 settings tested (206 ideas / 2131 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| low_vol_long | main | FAIL | 1465 | +1.03% | +1.01% | 0.14 | +0.09% | does not beat random stocks |
| low_vol_long | small | FAIL | 556 | +0.37% | - | nan | +0.10% | pass mark (+0.5%/trade net) |
| followon_discount_long | main | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |
| followon_discount_long | small | FAIL | 0 | n/a | - | nan | - | walk-forward (too few trades to choose settings) |

## Detail

### low_vol_long (main): FAIL
Mainstream anomaly, not tested yet in the loop. Each week buy the 10 or 30 stocks with the lowest 60-day volatility; hold 20 or 40 days. Reason: investors overpay for lottery-like volatile stocks and leave calm ones cheap (Ang et al. 2006, Baker et al. 2011); risk: small per-trade moves that fees eat. Long-only.

By test year (trades, net/trade): 2021: 303 / +1.89%, 2022: 275 / +0.24%, 2023: 284 / +0.19%, 2024: 325 / +2.34%, 2025: 278 / +0.23%
3-slot ~£1k account: +5.0%/yr, +0.09%/week, worst fall -17%, 88 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.74% (858) · normal: +1.51% (567) · hot: +0.11% (39) |
| 20%+ movers (group heat) | cold: +2.06% (507) · normal: +0.32% (632) · hot: +0.82% (326) |
| Movers following through | fading: +1.29% (726) · running: +0.79% (739) |
| VIX | <20: +0.77% (945) · 20-30: +0.94% (411) · 30+: +3.69% (109) |
| S&P trend | up: +1.16% (1171) · down: +0.54% (294) |
| S&P volatility vs normal | quiet: +0.84% (539) · normal: +1.05% (748) · stormy: +1.55% (178) |

### low_vol_long (small): FAIL
Mainstream anomaly, not tested yet in the loop. Each week buy the 10 or 30 stocks with the lowest 60-day volatility; hold 20 or 40 days. Reason: investors overpay for lottery-like volatile stocks and leave calm ones cheap (Ang et al. 2006, Baker et al. 2011); risk: small per-trade moves that fees eat. Long-only.

By test year (trades, net/trade): 2021: 127 / -0.76%, 2022: 111 / +3.06%, 2023: 107 / +0.07%, 2024: 106 / +2.20%, 2025: 105 / -2.66%
3-slot ~£1k account: +5.1%/yr, +0.10%/week, worst fall -32%, 88 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.02% (338) · normal: +0.49% (179) · hot: +4.22% (25*) |
| 20%+ movers (group heat) | cold: +2.71% (188) · normal: -0.71% (247) · hot: -1.08% (121) |
| Movers following through | fading: +0.05% (269) · running: +0.67% (287) |
| VIX | <20: -1.04% (344) · 20-30: +2.36% (169) · 30+: +3.79% (43) |
| S&P trend | up: +0.07% (430) · down: +1.38% (126) |
| S&P volatility vs normal | quiet: -1.13% (213) · normal: +0.87% (270) · stormy: +2.87% (73) |

### followon_discount_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a priced follow-on offering (424B4) at a seasoned company whose stock fell 5% or 10%+ on the filing day; hold 5 or 10 days. Reason: the offer discount is a one-off supply hit that recovers once the deal is placed (Corwin 2003); risk: weak companies keep raising. Long-only.


### followon_discount_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a priced follow-on offering (424B4) at a seasoned company whose stock fell 5% or 10%+ on the filing day; hold 5 or 10 days. Reason: the offer discount is a one-off supply hit that recovers once the deal is placed (Corwin 2003); risk: weak companies keep raising. Long-only.

