# Research loop round, 2026-12-09

Project-wide count: 359 ideas and about 29,681 settings tested (202 ideas / 2115 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| issuer_tender_long | main | FAIL | 54 | -1.88% | - | nan | -0.08% | pass mark (+0.5%/trade net) |
| issuer_tender_long | small | FAIL | 31 | +9.70% | +3.15% | 0.35 | +0.39% | too few out-of-sample trades |
| resale_effective_short | main | FAIL | 113 | +4.60% | -0.90% | 0.02 | -0.00% | too few out-of-sample trades |
| resale_effective_short | small | FAIL | 154 | +1.87% | -2.30% | 0.02 | -0.04% | too few out-of-sample trades |

## Detail

### issuer_tender_long (main): FAIL
Crawler project's SEC form history. Buy the next open after a company files an issuer tender offer for its own shares (Schedule TO-I, often a Dutch auction buyback; fund names dropped); hold 20 or 60 days. Reason: buying back stock at a premium signals management thinks it is cheap and shrinks supply (Lakonishok and Vermaelen 1990); risk: many are small odd-lot or debt-linked offers. Long-only.

By test year (trades, net/trade): 2021: 10 / -4.37%, 2022: 10 / -2.04%, 2023: 8 / +0.64%, 2024: 15 / -4.60%, 2025: 11 / +2.40%
3-slot ~£1k account: -4.0%/yr, -0.08%/week, worst fall -34%, 41 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +0.72% (13*) · normal: -0.80% (27*) · hot: -4.29% (12*) |
| 20%+ movers (group heat) | cold: -9.24% (9*) · normal: +2.84% (32) · hot: -8.41% (13*) |
| Movers following through | fading: -0.99% (31) · running: -3.09% (23*) |
| VIX | <20: -3.02% (33) · 20-30: +3.44% (19*) · 30+: -33.79% (2*) |
| S&P trend | up: -3.26% (44) · down: +4.18% (10*) |
| S&P volatility vs normal | quiet: -5.36% (13*) · normal: -0.29% (37) · stormy: -5.34% (4*) |

### issuer_tender_long (small): FAIL
Crawler project's SEC form history. Buy the next open after a company files an issuer tender offer for its own shares (Schedule TO-I, often a Dutch auction buyback; fund names dropped); hold 20 or 60 days. Reason: buying back stock at a premium signals management thinks it is cheap and shrinks supply (Lakonishok and Vermaelen 1990); risk: many are small odd-lot or debt-linked offers. Long-only.

By test year (trades, net/trade): 2022: 10 / +3.11%, 2023: 8 / +18.44%, 2024: 8 / +14.94%, 2025: 5 / +0.51%
3-slot ~£1k account: +22.4%/yr, +0.39%/week, worst fall -9%, 27 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +6.97% (7*) · normal: +14.54% (14*) · hot: +4.83% (10*) |
| 20%+ movers (group heat) | cold: +11.72% (17*) · normal: +9.05% (7*) · hot: +5.44% (7*) |
| Movers following through | fading: +12.95% (18*) · running: +5.20% (13*) |
| VIX | <20: +14.11% (19*) · 20-30: +2.72% (12*) · 30+: n/a (0) |
| S&P trend | up: +13.20% (19*) · down: +4.15% (12*) |
| S&P volatility vs normal | quiet: +16.79% (8*) · normal: +4.42% (15*) · stormy: +12.51% (8*) |

### resale_effective_short (main): FAIL
Crawler project's SEC form history. Short the next open after a registration goes effective (SEC EFFECT notice) at a seasoned company that filed an S-1 in the 60 or 120 sessions before; hold 10 or 20 days. Reason: resale registrations free PIPE and warrant shares, and holders sell as soon as they can; risk: costly borrow on small caps. Needs a margin account.

By test year (trades, net/trade): 2021: 65 / +7.54%, 2022: 10 / +3.36%, 2023: 6 / +3.20%, 2024: 12 / -1.30%, 2025: 20 / -0.38%
3-slot ~£1k account: -0.2%/yr, -0.00%/week, worst fall -48%, 74 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +4.75% (37) · normal: -0.09% (56) · hot: +17.46% (20*) |
| 20%+ movers (group heat) | cold: +3.98% (23*) · normal: +6.55% (55) · hot: +1.94% (35) |
| Movers following through | fading: +5.02% (52) · running: +4.24% (61) |
| VIX | <20: +3.21% (63) · 20-30: +6.95% (44) · 30+: +1.98% (6*) |
| S&P trend | up: +4.70% (102) · down: +3.70% (11*) |
| S&P volatility vs normal | quiet: +5.39% (60) · normal: +1.66% (45) · stormy: +15.19% (8*) |

### resale_effective_short (small): FAIL
Crawler project's SEC form history. Short the next open after a registration goes effective (SEC EFFECT notice) at a seasoned company that filed an S-1 in the 60 or 120 sessions before; hold 10 or 20 days. Reason: resale registrations free PIPE and warrant shares, and holders sell as soon as they can; risk: costly borrow on small caps. Needs a margin account.

By test year (trades, net/trade): 2021: 84 / +2.25%, 2022: 29 / +8.24%, 2023: 10 / +2.08%, 2024: 16 / -6.85%, 2025: 15 / -3.41%
3-slot ~£1k account: -2.3%/yr, -0.04%/week, worst fall -77%, 85 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: -2.02% (44) · normal: +3.74% (69) · hot: +2.88% (41) |
| 20%+ movers (group heat) | cold: +1.12% (38) · normal: -0.86% (89) · hot: +11.92% (27*) |
| Movers following through | fading: +1.06% (78) · running: +2.70% (76) |
| VIX | <20: +2.41% (96) · 20-30: +2.12% (51) · 30+: -7.43% (7*) |
| S&P trend | up: +2.32% (129) · down: -0.45% (25*) |
| S&P volatility vs normal | quiet: +3.02% (54) · normal: +0.45% (76) · stormy: +3.77% (24*) |
