# What turns the "something big may happen" flag into a buy? (5 Dec 2026)

James asked: among stocks flagged "in play" (likely to make a big move soon), what decides whether the move is
up or down, and can that give a buy signal?

## Short answer

- **No reliable buy signal.** The clues mostly tell you which in-play names are about to *crash*. They are much
  weaker at telling you which ones will *rocket*.
- If you buy the best-scored names, you beat buying in-play names at random. But the profit rests on a handful of
  lottery winners. Take out the best 1% of trades and it turns into a loss, -0.6% a trade. Verdict: **FAIL**.
- **The mirror image works much better: short the in-play names the score rates most crash-prone.**
  - Results ($5+, $3m+/day names, all trading costs included): +1.5% a trade over 2,942 test trades (2022 to Nov 2025).
  - The median trade made +2.1%, it won 57% of the time, and all four test years were positive.
  - It beats shorting random in-play names, which loses -0.6% a trade.
  - It is weaker in the design years: 2017-19 were slightly negative, and 2020-21 positive (including the 2021 mania).
  - It needs a margin account and borrow.
  - It is a **lead for the research loop**, not a strategy yet.

## What I tested

- **Sample.** 232,539 "in play" stock-days from 2017 to Nov 2025. "In play" means all three of:
  - 50%+ below the 52-week high
  - 2+ days with a 10% range in the last 20
  - a +15% day in the last 60

  Every name is $1+ and trades $1m+/day. Funds and TJX are excluded.
- **Base rates.**
  - Next day up 15%+: 3.2% of days (2017-21), 2.5% (2022-25).
  - Next day down 15%+: 1.4% and 1.5%.
  - So the flag leans up, about 2 big up days for every big down day. The average next-day return is still about 0, because the ordinary days drift down.
- **Clues, all known at the close.**
  - The 28 chart features from the setups study.
  - Market mood: SPY trend and volatility, small-cap trend, how many stocks jumped 15% that day and that week.
  - The stock's last spike: how long ago, how big, whether it followed through, how much has been given back.
  - SEC 8-K filings by type: 3.02 share sales (dilution), 1.01 agreements, 2.02 results, 7.01/8.01 news, 5.07 votes, 3.01 listing notices, 5.02 executive changes, 2.03 debt.
  - Insider open-market buys and sells (30/90 days).
  - A reverse split in the last 60 sessions.
- **Method.**
  - Two boosted-tree models, P(up 15%) and P(down 15%), trained on 2017-21 only. Score = up odds / down odds.
  - Tested on 2022 to Nov 2025. The locked holdout from Dec 2025 was not opened.
- **Trades.**
  - Enter at the next open (the score uses the close).
  - IBKR Tiered fees plus spread (0.05% a side for $20m+/day, 0.15% for $3m-20m), borrow 3-10% a year on shorts.
  - Every pick counted. Each result is compared with picking the same number of random in-play names on the same days.

## What tilts big moves up vs down

| Clue | Effect (both periods agree unless noted) |
|---|---|
| Quiet day before (small move, low relative volume, tight 20-day range) | Fewer crashes, so big moves lean up (ratio 2.3-5x vs 2x). Big moves are rarer overall |
| Results 8-K (2.02) in the last 5 days | Ratio 2.5x, a slight lean up |
| Insider buying in the last 90 days | Ratio 2.2-2.4x; 3-day drift +0.5% (test) |
| Last spike already faded (gave back 10-20%) | Ratio 2.2x, a slight lean up |
| **Dilution 8-K (3.02) in the last 20 days** | **3-day drift -1.2% (1 filing) to -2.2% (2 filings)**, crash odds 2-3x. 2022-25 only; flat in 2017-21 |
| **Reverse split in the last 60 sessions** | **3-day drift -1.0% to -1.2%**, crash odds 2.3-3x |
| Already ran 2x+ off the 52-week low | Crash odds 2.5x and 3-day drift -0.9% in 2022-25 (weaker in 2017-21) |
| Very busy day (top 20% relative volume) or 12+ wild days in 20 | Both tails fatten: more breakouts AND more crashes |
| Market stress (SPY high volatility / below its 200-day) | Best 3-day drift in 2017-21 (+3.7-4.2%), smaller in 2022-25 (+0.6-2.2%). This is a market-wide rebound, not a stock signal |

The combined score separates tomorrow's +15% days from tomorrow's -15% days with an AUC of 0.60 in the test
years. That is real but weak. The single most important clue is how many wild days the stock had recently, which
only says the move will be big, not which way.

## Buying the best-scored names: FAIL

Buy the top 1/3/5 liquid in-play names each day by score, holding 3/5/10 days.

| Test 2022 to Nov 2025 | Trades | Net/trade | Median | Random picks | Years |
|---|---|---|---|---|---|
| Top 5, hold 5 (best row) | 4,905 | +0.58% | -1.46% | -0.41% | 2022 -0.6%, 2023 +1.9%, 2024 +0.4%, 2025 +0.5% |
| Top 3, hold 5 | 2,943 | +0.33% | -1.62% | -0.41% | 3 of 4 positive |
| Top 1, hold 5 | 981 | -0.02% | -1.71% | -0.35% | 2 of 4 positive |

- The score does pick better than chance (p < 0.01 against random draws). But the mean is carried by rare huge winners.
  - Without the best 1% of trades: -0.6% a trade.
  - With the extremes capped at the 1%/99% levels: +0.09%.
- In the design years the same rule made +0.26%, with 2017, 2018, 2019 and 2021 negative and only 2020 positive.
- The median trade loses 1.5-2% in every version.
- Not a buy signal.

## The mirror image: short the most crash-prone names (lead)

Short the 3/5/10 lowest-scored liquid in-play names each day at the next open. Costs are fees, spread and borrow.

| Test 2022 to Nov 2025 | Trades | Net/trade | Median | Win | Capped 1% | Random shorts | Years |
|---|---|---|---|---|---|---|---|
| Bottom 3, hold 5 | 2,942 | **+1.54%** | +2.06% | 57% | +1.68% | -0.59% | 2022 +1.9%, 2023 +2.0%, 2024 +0.1%, 2025 +2.2% |
| Bottom 3, hold 10 | 2,942 | +1.94% | +3.15% | 56% | +2.27% | -0.57% | all 4 positive |
| Bottom 5, hold 5 | 4,903 | +0.86% | +1.46% | 55% | +0.97% | -0.57% | 3 of 4 |
| Bottom 10, hold 5 | 9,801 | +0.29% | +1.16% | 54% | +0.56% | -0.58% | 2 of 4 |

- Design years (2017-21), bottom 3, hold 5: +0.71% a trade. 2017 and 2019 were slightly negative, 2018 slightly
  positive, and 2020 and 2021 positive (+1.9%, +2.2%). Unlike the extension short, it **made money in the 2021 mania**.
- The edge is concentrated in the very worst few names each day. It fades quickly from 3 to 10 names.
- Risks:
  - The worst single trade lost 176% (a squeeze), and the bottom-10 version has a -1,600% outlier.
  - Holding 3 new shorts a day for 5 days means about 15 open shorts. That is far more than a £1k account can carry.
  - Borrow availability is untested.
- It has been through 18 settings here plus the 72 long settings, so it needs the research loop's full gates
  (walk-forward, deflated Sharpe, account simulation, then the locked holdout once).

## What the two ends look like (2022-25 medians)

| | All liquid in-play | Crash-prone (bottom 3) | Best-scored (top 3) |
|---|---|---|---|
| Sessions since the last +15% day | 17 | **5** | 20 |
| Above the 52-week low | +52% | **+119%** | +58% |
| vs 50-day average | -7.5% | **+1.6%** | -9.0% |
| 20-day return (mean) | +2.5% | **+50%** | -3.8% |
| Relative volume today | 0.94x | **1.64x** | 0.78x |
| 5-day vs 60-day volume | 0.89x | **1.41x** | 0.79x |
| Recent range vs normal | 0.94x | **1.16x** | 0.81x |
| Reverse split in the last 60 sessions | 3.5% | **11.4%** | 6.2% |
| Dilution 8-K in the last 20 days (mean count) | 0.06 | **0.14** | 0.06 |
| Insider buying in the last 30 days (log $) | 1.8 | 1.2 | **3.3** |

**In words:** the crash-prone profile is a broken stock (still about 65% below its high) that has just been pumped
again. It spiked within the last week, has doubled off its lows, is back above its 50-day average and volume is
swelling, often with a recent reverse split or share sale around it. The best-scored profile is a quiet, beaten-down
name with shrinking volume, tight ranges and some insider buying. It crashes less, but its upside is a lottery.

## Next

- **Research loop:** lead handed over as one idea, "inplay_crash_short", for the full gates. It counts in the
  project-wide trial count from today.
- **Nightly movers round:** no change yet. The research loop's forward log scores every tested idea on new days.
- **Code:** research/movers/direction.py (clue tilts, models, first economics) and research/movers/direction_check.py
  (honest check, random benchmark, short side, profile).
