# Research log

Every idea that gets tested is written down here, including the failures. The more
ideas are tried on the same data, the more likely one looks good by luck, so the
count matters.

Data splits (daily prices from Yahoo Finance):

| Period | Use | Status |
| --- | --- | --- |
| 2015-11-23 to 2020-12-31 | Design: rules may be shaped on this | Used |
| 2021-01-01 to 2025-11-21 | Check: run a finished rule set on it | Seen once, by rulebook v1 only |
| 2025-11-22 onwards | Hidden year: one final run, no changes afterwards | Never used |

## 1. Rulebook v1, swing module (23 Nov 2026): failed

`python -m tradebot.backtest.run`, 2015-11-23 to 2025-11-21, £1,000 start.

| Pass mark | Needed | Result |
| --- | --- | --- |
| Average profit per trade after costs | at least 0.5% | -0.16% |
| Money won per $1 lost | at least 1.3 | 0.92 |
| Versus random buying | better than 95 in 100 | better than 36 in 100 |
| Worst fall from a high | under 25% | 32.5% |

Across every possible trade (over a million), a higher score did not mean a better
trade. Trend, market health and relative strength pointed slightly the wrong way
over a 10-day hold. A £250 trade costs about 0.32% against an average gain of 0.37%
before costs.

## 2. Design-period study of entries and exits (23 Nov 2026)

On 2015-11 to 2020-12 only, every possible trade, 0.32% cost.

- With the v1 exits (stop 2, target 3, 10 days) no entry filter tried beat buying any
  stock on any day: uptrend, RSI(2) dips, 2 or 3 ATR pullbacks, relative strength.
- Longer holds raise the average trade (40 days, stop 4, target 8: +1.75% for any
  stock on any day), but that is the market's own rise, which random buying gets too.
- Volatile stocks (daily range 2.5% to 6%) and beaten-down stocks showed bigger
  percentage gains. Measured per unit of risk the gap disappears.

## 3. "v2 pullback" rules (23 Nov 2026): rejected at the design stage

`config/experiments/v2_pullback_rejected.yaml`: volatile stock, 1 to 3 ATR pullback,
room up to the 60-day high, recent fall; stop 4 ATR, target 8 ATR, 40 days.

- Per trade: +3.8% against +1.75% for any stock. In units of risk: 0.21 against
  0.15, not distinguishable from zero difference (t = 0.2 on monthly blocks).
- £1,000 account, design period: 78 trades, -6.5%, beaten by 91% of random-entry
  runs. Picking at random among qualifying signals averaged about 0% over 100 runs.
- Not run on the check period, because it failed before getting there.

## Conclusion so far

Three rule families on daily prices (trend plus setup, short-term dips, pullbacks in
volatile stocks) show no stock-picking edge over random buying once costs and risk
are counted. Returns in the longer-hold tests come from being in the market.
