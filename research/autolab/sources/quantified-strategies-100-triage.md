# Triage: Quantified Strategies "100 free trading strategies" (James, 4 Dec 2026)

Source: https://quantifiedstrategies.substack.com/p/100-free-trading-strategies (99 links, rules on each linked page;
some are behind the paywall). Sorted against what this project has already tested and what James can trade
(US stocks over $1bn; no US ETFs from the UK, London-listed ETFs only; cash account, shorts need margin).
The nightly loop fetches each "queue" article for its exact rules before coding it.

## Queue for the loop (US stocks, not yet tested here)
| # | Strategy | Why it is worth a test | Backlog |
|---|---|---|---|
| 70/88 | Stocks in Play opening range breakout | Published paper, whole-market version untested here | B008 |
| 69, 75, 26 | NR7 / price compression / Bollinger squeeze, on single stocks | Volatility contraction then expansion: aims for big moves per trade | B009 |
| 85 | Short interest as a signal | New data source (FINRA short interest, twice a month, free) | B010 |
| 87 | End-of-day reversal | Intraday, stocks; different from the failed last-30-min momentum test | B011 |
| 74, 76 | New high / new low strategies, on single stocks | Overlaps B005 (52-week high); new low is a different event | B005, B012 |
| 40 | What happens after a stock gets overbought (short) | Fits the distressed/overextended short theme of the near misses | B013 |
| 21 | Once-a-year small-cap rally | Overlaps B002/B003 (Russell rebalance, January effect) | B002, B003 |

## Already failed here (same family), skip unless the article has a clearly different rule
RSI family (8, 9, 10, 11, 39, 54, 61, 62, 65): RSI + Fear & Greed, RSI bounce, RSI2 3x-ETF dip-buy.
Index calendar effects (16 turn of month, 17 Turnaround Tuesday, 18 OPEX week, 19 Easter): weekly-target round 1.
Trend following / moving averages / momentum / rotation (45-53, 55-58, 78-84, 91): TSMOM, EMA retests, vol-targeted 3x.
Overnight index edge (59): weekly-target round 1. Intraday index trend (86): noise-band momentum failed.
Short-term dip-buying on stocks and index (13, 24, 41, 42, 60, 63, 64, 72, 77): stat arb, vol arb dips, RSI2; the bounce is
real but smaller than fees at $500 trades. One combined stock version may be retried only with a large-move filter.

## Out of scope (not US stocks, or not tradeable by James)
Bonds and TLT (14, 15, 20, 73), gold (89, 90), crude oil (95), Bitcoin (66, 67), forex carry (68), FXI short (22),
VIX/S&P index timing (25, 27, 28), macro ratios (92, 93, 94, 96) and US index ETF strategies in general.

## Indicator recipes (1-7, 23, 29-36, 48, 98)
Keltner, Williams %R, MACD, CCI, TSI, ATR bands, Bollinger breakout, candlesticks, Heikin Ashi, Supertrend: generic
indicator rules of the kind that failed in the EMA and smart-money tests (thousands of versions, no edge before
fees). Not queued. The nightly loop may test ONE combined family if an article reports single-stock results with costs.

## Not strategies
97 (stop-loss article), 99 (limit orders: useful for execution, passed to the pipeline thread's execution work).
