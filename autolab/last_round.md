# Research loop round, 2026-12-05

Project-wide count: 219 ideas and about 29,054 settings tested (62 ideas / 1488 settings by this loop, 89 / 872 by other threads' studies).

Net/trade is out-of-sample (2021-Nov 2025), after IBKR Tiered fees, slippage and borrow. Pass mark +0.5%/trade, 300+ trades. "main" = $20m+/day traded and $5+ (stand-in for >$1bn); "small" = $3m-$20m/day, backtest only.

| Idea | Tier | Verdict | Test trades | Net/trade | Random stocks | Luck score | Account %/wk | Stopped at |
|---|---|---|---|---|---|---|---|---|
| inplay_crash_short | main | FAIL | 644 | +1.47% | -1.07% | 0.15 | +0.30% | not steady across years |
| inplay_crash_short | small | FAIL | 754 | +0.69% | -1.51% | 0.09 | -0.38% | not steady across years |

## Detail

### inplay_crash_short (main): FAIL
Movers lab lead: each day short the 1-3 'in play' names (50%+ below the 52-week high, recent +15% day, wide ranges, $5+) that its boosted-tree model rates most likely to crash -15%, refitted walk-forward here; never re-short a stock while a short in it is open. Tier small = all $3m+/day names. Needs a margin account and borrow.

By test year (trades, net/trade): 2021: 138 / +2.46%, 2022: 143 / +3.13%, 2023: 101 / -1.66%, 2024: 140 / -1.01%, 2025: 122 / +3.81%
3-slot ~£1k account: +16.8%/yr, +0.30%/week, worst fall -77%, 393 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +1.41% (157) · normal: +0.46% (285) · hot: +2.93% (202) |
| 20%+ movers (group heat) | cold: -0.14% (190) · normal: +1.70% (321) · hot: +3.19% (133) |
| Movers following through | fading: +1.79% (337) · running: +1.11% (307) |
| VIX | <20: +2.10% (382) · 20-30: +0.43% (221) · 30+: +1.11% (41) |
| S&P trend | up: +1.83% (492) · down: +0.28% (152) |
| S&P volatility vs normal | quiet: +2.11% (210) · normal: +0.87% (344) · stormy: +2.24% (90) |

### inplay_crash_short (small): FAIL
Movers lab lead: each day short the 1-3 'in play' names (50%+ below the 52-week high, recent +15% day, wide ranges, $5+) that its boosted-tree model rates most likely to crash -15%, refitted walk-forward here; never re-short a stock while a short in it is open. Tier small = all $3m+/day names. Needs a margin account and borrow.

By test year (trades, net/trade): 2021: 155 / +1.80%, 2022: 177 / -0.35%, 2023: 142 / +0.94%, 2024: 144 / -0.71%, 2025: 136 / +2.02%
3-slot ~£1k account: -17.9%/yr, -0.38%/week, worst fall -97%, 520 trades taken.

By scenario (bands fixed in advance; * = under 30 trades):

| Layer | Band: net per trade (trades) |
|---|---|
| Stock's own volatility | calm: +2.10% (158) · normal: -0.02% (285) · hot: +0.61% (310) |
| 20%+ movers (group heat) | cold: -0.99% (244) · normal: +0.61% (358) · hot: +3.60% (152) |
| Movers following through | fading: +1.26% (401) · running: +0.05% (353) |
| VIX | <20: +1.12% (448) · 20-30: +0.04% (257) · 30+: +0.21% (49) |
| S&P trend | up: +1.17% (572) · down: -0.80% (182) |
| S&P volatility vs normal | quiet: +2.03% (260) · normal: +0.05% (389) · stormy: -0.24% (105) |
