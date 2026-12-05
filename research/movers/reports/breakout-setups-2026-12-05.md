# What the chart looks like the day before a no-catalyst breakout (5 Dec 2026)

James asked for technical and chart analysis of movers with no catalyst, to find the patterns that come before breakouts. The research loop had already tested buying **on** the breakout day (volatility coil / NR7, tight-range accumulation, first new 52-week high, new-listing base breakout), and every one failed. This study looks one day **earlier**: what did the chart show at the close before the move?

**Data:** every US stock-day from 2017 to Nov 2025 with price $1+ and $1m+/day traded (6.2m stock-days; funds and TJX excluded). 10,510 of them were followed by a no-catalyst breakout the next day: +15% close-to-close on 2x+ volume, with no SEC 8-K in the two sessions before. I measured 28 chart features at the prior close. Design years 2017-21, test years 2022 to Nov 2025. Code: `research/movers/setups.py`. Raw output: `setups-output.txt`.

## 1. The textbook breakout setups come before almost none of these moves

Lift = how many times more likely a no-catalyst breakout is the next day than on an average stock-day (base rate about 0.17%, or 1 in 600). Test years shown; design years agree.

| Setup at the prior close | Lift |
|---|---|
| Tight 20-day base (high-low range under 6.6% of price) | **0.01 to 0.03x** (almost never) |
| Tight base **and** narrowest range in 7 days (classic coil) | **0 of 20,458** test stock-days broke out |
| Narrowest range of 7 days (NR7) | 0.75x |
| Volume drying up (5-day vs 60-day volume in the middle deciles) | 0.5x |
| Within 2% of the 52-week high | 0.25x |
| Within 1% of the 20-day high | 0.4x |
| Inside day | 1.15x (barely) |

The setups traders call "coiling" or "a base ready to break out" are the **least** likely to produce a +15% day. Big no-catalyst moves almost never come from quiet, tight charts.

## 2. What does come before them: stocks already "in play"

| Setup at the prior close | Lift (design / test) |
|---|---|
| 20-day range wider than 36% of price | 5.9x / 5.3x |
| 2+ days with a 10%+ intraday range in the last 20 days | 5.3x / 4.9x |
| More than 160% above the 52-week low | 4.1x / 5.1x |
| Price under ~$7.50 | 4.6x / 3.7x |
| A +15% day already in the last 60 days | 4.6x / 4.4x |
| 50%+ below the 52-week high | 4.7x / 3.6x |
| Volume picking up (5-day volume 1.5x+ the 60-day) | 3.4x / 3.6x |
| Volatility expanding (5-day range 1.4x+ the 60-day) | 2.9x / 3.3x |
| Heavy volume the day before (1.9x+ normal) | 3.8x / 3.9x |

In plain terms: a cheap, beaten-down stock that is already swinging wildly, has had a big day recently and is seeing volume pick up. **"In play" rule:** 50%+ below the 52-week high, 2+ days of 10%+ range in the last 20, and a +15% day in the last 60. It covers 3 to 4.5% of stock-days, and a no-catalyst breakout follows 1.3 to 1.4% of the time, **7 to 10x the normal odds**. On 4 Dec it flagged 10 of the 17 no-catalyst movers, EVRL included, the day before.

A boosted-tree score on all 28 features, trained on 2017-21, ranks the test years with AUC 0.91. Its top 0.1% of names each day broke out 7.9% of the time, **45x the base rate**. The main drivers are distance from the 52-week high, recent big-range days, yesterday's volume and the width of the base.

## 3. But buying the setup loses money

Predicting **which** stocks will move big is easy. Predicting **which way** is not. The same setups predict big falls almost as often: for "in play" stock-days, P(+15% next day) is 2.5 to 3.2% and P(-15%) is 1.4 to 1.5%. The average next-day move is about zero (test -0.02%, median -0.46%).

Buying the score's top 1, 3 or 10 names every test day (2022 to Nov 2025), counting every pick, breakout or not, with Tiered fees and spreads:

| Picks per day | Tiers | Entry | Hold | Trades | Hit a breakout | Net per trade | Years positive |
|---|---|---|---|---|---|---|---|
| 1 | all | prior close | 1 day | 981 | 8.2% | -3.2% | 0/4 |
| 3 | all | next open | 1 day | 2,942 | 7.8% | -2.6% | 0/4 |
| 10 | $5+ and $3m+/day | prior close | 1 day | 2,590 | 5.9% | -0.8% | 0/4 |
| 10 | $5+ and $3m+/day | next open | 5 days | 2,590 | 5.9% | -3.2% | 0/4 |

All 36 combinations lose, and **all are negative even before costs** (gross -0.1% to -5.5%). Over 3 to 5 days the picks drift lower, which is the known "lottery stock" effect: wildly volatile cheap stocks underperform. The research loop tested the short side of that on 5 Dec (lottery_short): main tier +0.13%/trade (fail), small tier +2.4% (failed the luck test, now in its forward log).

## 4. What changes from now on

- The nightly movers round now records the chart the day before every mover (`pre_*` columns in the ledger, plus `pre_in_play`). The forward ledger will show over time whether "in play" names that break out without news follow through. So far the backtest says they don't.
- For the crawler and the bot, "in play" works as an **attention flag** (expect a big move either way). It isn't a buy signal. It fits volatility trades (options straddles), which the cash account can't do, or tighter risk limits on names that are already in the book.
- Logged in `movers-research/trials.jsonl`: 28 descriptive features, 1 score, 36 trade combinations.
