# EMA retest test (3 Dec 2026)

Question: does buying a pullback to a moving average in an uptrend (or shorting a rally to it in a downtrend) make money after IBKR Tiered costs at about £400 a trade?

## Rules tested
- **Timeframes:** 5-min, 15-min and 1-hour bars closed out by the end of the day; 1-hour bars held up to 10 days; daily bars held up to 20 days.
- **Retest EMA:** 9, 20, 21, 50, 100, 200.
- **Trend filter:** EMA rising; stacked EMAs (for example 9 > 21 > 50); price above a rising 200 EMA; fresh crossover (within 30 bars); daily uptrend (yesterday's close > daily 20 EMA > daily 50 EMA).
- **Entry:** "bounce close" (bar dips to the EMA after at least 3 bars clear of it, closes back above it and up on the bar; buy the next open) or "limit at EMA" (resting buy order at the EMA, filled only if price trades through it). A third entry, random bars inside the same trend filter, is the benchmark.
- **Exit:** stop under the pullback low with a 2R or 1R target; 1.5 ATR stop with 3 ATR target; 1.5 ATR stop with exit on a close back through the EMA; fixed holding time.
- **Sides:** long and mirrored short.

## Realism
- Signals on the chosen timeframe, exits walked on 5-minute bars; if a stop and target fall in one bar the stop is taken; gaps fill at the open.
- Costs: Tiered commission max($0.35, $0.0035/share) + $0.003/share exchange and clearing, on $500 trades; half-spread 0.05% a side (0.10% under $100m/day traded) on every market order; resting limits and targets pay no spread.
- Universe each day: price > $5 and 20-day median traded value > $10m, from the archived S&P 500 members since 2016 (688 names), never TJX, plus 22 3x/inverse ETFs.
- 5-minute archive split-adjusted with Alpaca daily raw/split closes (1_download.py).
- Periods: 2022 to 2024 (design), 2025 to Nov 2026 (held back), 2018 to 2021 (extra check).

## Files
1_download.py (split factors, ETF bars), engine.py (rules), 2_run.py (runs every variant), 3_tables.py (per-variant table), 4_earnings_filter.py (earnings filter on daily trades: no help). Results are in docs/research-log.md and https://claude.ai/artifact/L2aKXECAyRP3o2HkswuNZQ.
