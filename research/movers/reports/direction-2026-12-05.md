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

---

## Follow-up 5 Dec evening: stops, borrow, confidence, margin rules, the trades themselves

James asked what was assumed, how confidence per trade works, how this fits a margin account, and for examples.
Code: research/movers/direction_trades.py. Every test trade with its reasons and result is in project files at
movers-research/crash-short-trades-2022-2025.csv.

**What the headline assumed**
- No profit target and no stop. Short at the next open and cover at the close 5 sessions later.
- Borrow at 3% a year for $20m+/day names and 10% a year for $3m-20m. Over 5 days that is 0.06-0.2%.
- IBKR Tiered fees, plus spread of 0.05% or 0.15% a side.

**Stops make it worse.** Bottom 3, hold 5. A stop fills at the stop or at the open if the price gaps through it, plus an extra 1%.

| Stop | Net/trade | Median | Stopped out |
|---|---|---|---|
| none | +1.54% | +2.06% | - |
| 15% above entry | +0.33% | 0.00% | 32% |
| 25% | +0.29% | +1.07% | 17% |
| 40% | +0.71% | +1.81% | 8% |
| 60% | +0.85% | +1.97% | 4% |

These names often spike again before they collapse, so a stop turns a temporary squeeze into a realised loss.

**Borrow cost.** Charging every trade the same rate:

| Rate a year | 3% | 10% | 25% | 50% | 100% | 200% |
|---|---|---|---|---|---|---|
| Net/trade, no stop | +1.62% | +1.48% | +1.18% | +0.69% | -0.30% | -2.29% |
| Net/trade, 40% stop | +0.79% | +0.65% | +0.36% | -0.14% | -1.13% | -3.12% |

- It breaks even at about 90% a year with no stop, or about 45% with a 40% stop.
- Borrow availability, using Alpaca's easy-to-borrow flag on 4 Dec 2026:
  - 88% of the 110 liquid in-play names were easy to borrow.
  - Of today's 10 most crash-prone, 6 were.
  - 68% of the test-period short names that still trade are easy to borrow today. That is a weak proxy, because borrow then was not borrow now.
- IBKR's own fees can't be read from here. Its fee file is blocked from cloud sessions. The pipeline's daily borrow snapshot started on 5 Dec.

**Confidence per trade.**
- The model gives every name two odds: P(+15% tomorrow) and P(-15% tomorrow). Across the test years they are roughly
  calibrated: the top tenth was predicted at 4.8% and 5.5% happened.
- By daily rank:

| Daily rank | Trades | Net/trade | Median | Win |
|---|---|---|---|---|
| 1 (most crash-prone) | 981 | +2.78% | +2.65% | 57% |
| 2 | 981 | +0.97% | +1.39% | 56% |
| 3 | 981 | +0.86% | +1.89% | 57% |
| 4-5 | 1,962 | -0.16% | +0.80% | 53% |
| 6-10 | 4,899 | -0.28% | +0.98% | 53% |

- The absolute score is NOT a clean size dial. The 0.5% most extreme scores overall have a median of -2.1%,
  because those names squeeze hardest (median worst rise while held 16%). The rank within the day works better
  than the raw score.
- The rank-1 finding was spotted after the fact. It counts as a new trial.

**The big caveat: a few collapses carry it.**
- Every signal: 2,943 trades at +1.54%. The 10 best stocks give 84% of the profit.
- No repeat shorts (never short a stock again while a short in it is still open): 1,617 trades at +1.10%. Without
  the best 1% of trades it is +0.45%, and 2024 lost -0.5%.
- Rank 1 only, no repeats: 513 trades at +2.04%, median +2.8%. But the 10 best stocks give 93% of the profit.
- It is in effect a way of catching a handful of pump-and-dump collapses each year (TOP, BETR, HOLO, AXG...), while the
  ordinary trades roughly break even.

**Margin account simulation.** $2,500 start, 2022 to Nov 2025, daily mark-to-market, never two shorts in one stock.

| New shorts a day | Size | Stop | A year | Worst fall | Worst day | Years |
|---|---|---|---|---|---|---|
| 1 (rank 1) | 5% | none | +13% | -16% | -4% | +23% / +14% / +2% / +12% |
| 1 | 10% | none | +25% | -32% | -8% | +49% / +27% / +1% / +23% |
| 1 | 5% | 40% | 0% | -36% | -5% | +10% / +9% / -17% / +1% |
| 3 | 5% | none | +24% | -26% | -8% | +26% / +19% / +4% / +46% |
| 3 | 10% | none | +42% | -48% | -16% | +43% / +33% / +2% / +103% |

**Margin rules**
- Shorting needs a margin account. IBKR's minimum is $2,000.
- FINRA is replacing the $25k pattern-day-trader rule with an intraday margin check (Regulatory Notice 26-10,
  effective 4 June 2026, phase-in until Oct 2027). IBKR's pages say UK (IBUK) accounts stay under the old rule until
  IBKR moves them to the new standard, by Oct 2027 at the latest. A 5-day hold is not a day trade, so this
  strategy is unaffected either way.
- Holding a short needs margin: 50% to open, about 30% maintenance on normal US stocks, more on volatile ones. Alpaca
  lists 30% for most of today's names and 75% for MSTR.
- A short that doubles eats margin fast, and IBKR closes positions automatically rather than giving a margin call.
  Lenders can also recall shares. Short proceeds earn no interest below $100k.
- At 5% a trade and 1 a day there are at most 5 shorts open, worth about 25% of equity, well inside the limits.

**Today's list shows a gap in the rule.** At the close on 4 Dec 2026 the most crash-prone liquid names (MSTR, WYFI,
BYND, UMAC, AGLT...) have only a 1-6% model chance of a 15% drop. That is far from the 8% average of past rank-1 picks.
The rule always shorts something, even on calm days. A minimum crash-odds bar would fix that, but it is a new trial and
has to be fixed before testing.

---

## £2,000 account, 1 Jan 2023 to 4 Dec 2026 (James, 5 Dec evening)

The rule was frozen and written to the trial log before this ran. This run is the one look at Dec 2025 onwards for this
idea. Code: research/movers/crash_short_account.py.

**Frozen rule**
- Each day, short the single lowest-scored liquid in-play name at the next open.
- Never two shorts in one stock, at most 5 open, 5% of equity each.
- No stop. Cover at the close of the 5th session.
- IBKR Tiered fees on the real share count, plus spread.
- Borrow at 3%/10% a year.
- £2k held in USD at a fixed $1.27.

| Version | End value | P/L | 2023 | 2024 | 2025 | 2026 | Worst fall |
|---|---|---|---|---|---|---|---|
| As frozen (cheap borrow) | £4,502 | +£2,502 | +£240 | +£10 | +£164 | +£2,088 | -18.6% |
| 10% per short | £12,943 | +£10,943 | +£747 | +£23 | +£808 | +£9,279 | -31.5% |
| Borrow 100% a year on every short | £2,355 | +£355 | -£52 | -£289 | -£147 | +£835 | -37.4% |
| Hard-to-borrow names (Alpaca today) at 200% a year | £2,484 | +£484 | +£21 | -£231 | -£144 | +£830 | -33.0% |
| Only names Alpaca lets you short today | £1,281 | **-£719** | -£122 | -£304 | -£266 | -£27 | -39.3% |

- Of the frozen run's +£2,502, +£426 came in Jan 2023 to Nov 2025 and +£2,077 from Dec 2025 on.
  - 2026 was full of micro-cap pump-and-dumps: OMH, WCT, WETO, SMX, SDOT.
  - The biggest 2026 trades were checked against Alpaca's raw prices, and they are real moves.
- **The whole profit sits in names Alpaca will not let you short today.**
  - The 292 trades in names flagged not shortable averaged +8.9%. The 367 easy-to-borrow ones averaged -2.3%.
  - Part of that is hindsight: a stock that collapsed often becomes unshortable afterwards. Even so, at a realistic
    borrow fee the 2023-25 years lose money.
  - Whether IBKR could have lent those shares, and at what fee, is unknown until live borrow quotes are logged.

**Last week's trades (frozen rule, 5% size).**

| Shorted (open) | Stock | Shares | Short at | Covered (close) | Cover at | P/L | Alpaca borrow today |
|---|---|---|---|---|---|---|---|
| Mon 23 Nov | KRMN | 8 | $31.63 | Mon 30 Nov | $32.44 | -£6.02 (-3.0%) | easy |
| Tue 24 Nov | SA | 14 | $18.84 | Tue 1 Dec | $21.86 | -£35.00 (-16.9%) | easy |
| Wed 25 Nov | GRRR | 34 | $8.12 | Wed 2 Dec | $7.40 | +£17.63 (+8.1%) | not shortable |
| Mon 30 Nov | CUE | 29 | $9.32 | Fri 4 Dec | $8.14 | +£25.22 (+11.9%) | not shortable |
| Wed 2 Dec | OMH | 27 | $10.04 | due Tue 8 Dec | $2.54 at Fri close | +£158.92 open (+74%) | not shortable |
| Thu 3 Dec | DRUG | 8 | $32.79 | due Wed 9 Dec | $34.50 at Fri close | -£11.55 open (-5.6%) | easy |
| Fri 4 Dec | CHSN | 67 | $4.23 | due Thu 10 Dec | $3.95 at Fri close | +£13.90 open (+6.2%) | not shortable |

Friday's pick for Monday's open is MSTR. Its modelled crash odds are only 2%, which shows the rule always shorts something.

## Exits: trailing stops, take-profits, holding longer (test years 2022-25 only)

Code: research/movers/crash_short_trail.py. Results are for rank 1, no repeat shorts, 513 trades.

| Exit | Net/trade | Median | Worst year |
|---|---|---|---|
| Cover at day 5 (the frozen rule) | +2.0% | +2.8% | +1.6% |
| Cover at day 10 | +4.3% | +4.0% | +1.6% |
| Cover at day 20 | +4.5% | +7.8% | -1.4% |
| Trail 30% above the lowest low once 20% in profit, max 10 days | +3.8% | +4.0% | +1.8% |
| Take profit at -30%, max 10 days | +3.0% | +4.6% | +0.9% |
| Trail 10% above the low from day 1, max 10 days | -0.2% | -3.1% | -1.2% |

- The collapses keep going, so holding longer beats any trailing stop tried.
- Tight trails get shaken out by the swings.
- A wide trail only helps once the short is well in profit.
- Longer holds cost more borrow. At 100%+ a year, 10 extra days costs about 4%, which eats the gain.

## Cover or hold when news lands (grid)

Code: research/movers/crash_short_news.py. "Value of covering" = cover at the next open after the news, minus holding to the planned exit.

- **SEC 8-Ks, 2022-25 (565 news events on 1,617 shorts).**
  - Covering on news was worse than holding: -1.7% vs the day-5 exit and -2.4% vs day 10. Covering won only 23-42% of the time.
  - No news type x position cell with a decent sample favours covering.
  - Deal/agreement 8-Ks while the short is flat: covering cost -8%. The promotional news is part of the pump that fades.
  - Small hints (fewer than 10 cases each): results or a share sale while the short is losing 20%+ favoured covering by
    5-18%. A deal 8-K when the short is up 20%+ favoured covering by +3%.
- **Headlines, Apr-Dec 2026 (164 events, descriptive, inside the holdout).** Same picture: covering on a headline was
  -2.1% vs holding, better 38% of the time. Analyst notes (-3.8%) and offerings (-7.7%) were bad reasons to cover.
- **Earnings due during the hold (72 cases).**
  - After a 50%+ run-up, holding through results did better than covering (+5.1% vs -2.4%).
  - For stocks already falling, covering first was better (+3.6% value).
  - These samples are too small to act on yet. Code: research/movers/crash_short_earnings.py.

## Proposed shape: a cover-or-hold judgement with hard limits on top

**Judgement (learned, re-scored each 15-minute pass for every open short).**
- Inputs:
  - P/L so far and days held
  - today's move and volume vs normal
  - crawler news label and trust
  - results due before the planned exit, and the run-up into them
  - borrow fee and its change
  - the model's fresh P(up 15%) / P(down 15%)
- Output: the expected gain of holding one more day vs covering now. Cover when it turns negative.
- It learns from this grid, then from the bot's own forward log. It records every decision and its counterfactual.

**Hard limits (never overridden).**
- 5% of equity per short, at most 5 open (about 25% exposure), never two in one stock, $5+ only, never TJX.
- Catastrophe stop at 2% of the account per short. That is a 40% rise against at 5% size, wide because tight stops lose money here.
- Borrow-fee cap: skip if the fee is above the level that kills the edge (about 50-90% a year), and cover if the fee jumps past it.
- Cover at once on a recall or buy-in notice. Forced exit by day 10.
- The overseer's daily and weekly loss halts stop new shorts. A minimum crash-odds bar for new shorts, fixed before testing.

## Profit targets that free a slot for another short (James, 5 Dec, 7 PM)

Code: research/movers/crash_short_targets.py. Setup:
- Same £2k account. A buy-to-cover limit sits at entry x (1 - target). If the target is never hit, the short covers
  at the normal close.
- Freed slots are either left for the next day's #1 name ("1 a day") or refilled from the day's #2 and #3 ("fill slots").
- Decision years are Jan 2023 to Nov 2025.

**Correction to the frozen run.** The first account run let the bot re-short a stock at the open on the same day an
older short in it was being covered at the close. That happened 62 times, and it breaks "never two shorts in one
stock". Applied strictly, the frozen rule makes **+£2,022**, not +£2,502: +£226 from Jan 2023 to Nov 2025, +£1,797 since
Dec 2025, worst fall -20%.

**P/L from £2k, Jan 2023 to Nov 2025:**

| Max hold | New shorts | No target | 10% | 15% | 20% | 30% | 50% |
|---|---|---|---|---|---|---|---|
| 5 days | 1 a day | +£226 | -£384 | -£125 | -£49 | +£173 | +£204 |
| 5 days | fill slots from #2-3 | -£147 | -£665 | -£88 | +£41 | +£1 | -£241 |
| 10 days | 1 a day | +£287 | -£393 | +£430 | -£204 | +£13 | +£234 |
| 10 days | fill slots from #2-3 | +£221 | -£457 | +£28 | +£280 | +£764 | +£63 |

- Tight targets lose everywhere. The profit comes from a few big collapses, and a target caps those while the losers
  still run to the planned exit.
- Refilling slots adds the day's #2-3 names, which are much weaker.
- The one good-looking cell (30% target, 10-day max, refill) is the best of 24 tries, and its neighbours are far lower. Treat it as noise.

**Last week (1 a day, 5-day max), P/L on trades entered or covered 30 Nov to 4 Dec, including open ones:**
- No target: +£144
- 10%: +£22
- 15%: +£43
- 20%: +£47
- 30%: +£51
- 50%: +£93

OMH would have been covered at -10% to -50% instead of riding to -74%. With refill, last week was worse (-£140 at a 20% target), because the extra
#2/#3 shorts were ARQQ (+51% against), BYND (+33%) and SCZM (+24%).

## Trailing stop on 15-minute bars, biotech filter, biotech news cover (5 Dec, 7:10-7:20 PM)

Shorts: the rank-1 name each day, no repeat shorts. Decision years 2022 to Nov 2025 (634 shorts, 501 without biotech).
Code: crash_short_intraday.py, crash_short_biotech.py, crash_short_biocover.py, crash_short_biocover_april.py.

**Trailing stop once in profit, checked on 15-minute bars.** It does not beat simply holding.

| Exit | All names | No biotech |
|---|---|---|
| Cover at day 10 close | +2.65% | +3.95% |
| Cover at day 5 close | +1.39% | +2.43% |
| Arm at 30% profit, trail 15%, max 10 days (best trail) | +1.65% | +2.90% |
| Arm at 20%, trail 15%, max 10 days (stated before the run) | +0.65% | +1.76% |
| Arm at 10%, trail 10-15% | -0.1 to -0.3% | +0.4 to +1.0% |

These collapses bounce 15-25% within a day on the way down, and the stops get hit on the bounces.

**Excluding biotech/health names.**
- Trade by trade, it improves every exit, and all four years are positive. Since Dec 2025: +8.6% vs +7.7% (day 5).
- In the £2k account with a 5-day hold: +£467 vs +£226 from Jan 2023 to Nov 2025, worst fall -15% vs -20%, end
  value £4,254 vs £4,022.
- With a 10-day hold the account did worse (+£11 vs +£287): with only 5 slots, a different set of trades gets taken.
- Last week it would have been -£36 instead of +£144: ARQQ and BYND came in instead of CUE and DRUG.
- This idea was spotted after the fact, so it counts as its own trial.

**Keeping biotechs but covering on positive trial or FDA headlines (April-Dec 2026 only, as 8-Ks lag the press release).**
- Only 29 of the 279 top-3 shorts since April were biotech, and the rule fired 2-4 times:
  - RGNX: positive Phase III topline at 5:32 PM. It would have cancelled a short that then lost 8%.
  - CUE: FDA IND acceptance. It would have cut a 5.7% loss to 2.2%.
- That is too few to measure. It makes sense as a hard safety rule, not as a source of profit.
- Biotech shorts since April were profitable on average (+6% held 5 days), unlike 2022-25.

## Does the score line up with profit? (James, 5 Dec, 7:18 PM)

Code: `crash_short_score.py` (descriptive) and `crash_short_odds.py` (two variants). Test years 2022 to Nov 2025; Dec 2025 on shown as a check only (already opened for the frozen rule).

**The ratio score is a weak confidence measure. The model's crash odds are a strong one.**

- Daily rank correlation with the 5-day short result, all liquid in-play names: the score (up/down ratio) +0.034 (t 5.2), crash odds P(down 15%) alone +0.061 (t 8.5). Every year positive for both. Dec 2025 on: +0.035 vs +0.112.
- Deciles of the absolute score are nearly flat (decile 1 -0.2%, decile 10 -0.8% at day 5). The score only works through the day's rank: rank 1 +2.8% (day 5) / +4.4% (day 10), ranks 2-3 about +0.9%, rank 4+ loses.
- Within the rank-1 picks (634, no repeats), profit climbs steadily with the pick's own crash odds:

| Crash odds | n | Day 5 | Day 10 | Fell 30%+ within 5 days | Rose 30%+ |
|---|---|---|---|---|---|
| under 3% | 299 | -1.2% | -2.5% | 2% | 6% |
| 3-6% | 130 | +0.6% | +1.9% | 10% | 18% |
| 6-10% | 80 | +1.4% | +8.5% | 18% | 25% |
| 10-20% | 76 | +6.0% | +7.3% | 29% | 26% |
| 20%+ | 49 | +11.3% | +18.1% | 47% | 31% |

  Rank correlation inside the rank-1 picks: +0.19 (day 5), +0.29 (day 10). Dec 2025 on: same order, under 3% loses (-1.1% / -2.7%), +0.37 / +0.47.
- Why: the ratio rewards names that look unlikely to squeeze, which are often calm names with tiny crash odds (Friday's MSTR 2.3%; last week's SA, GRRR, DRUG all under 2.5%). The best shorts are the wild names where both crash and squeeze odds are in the top 10% (+2.2% at day 5, 2,663 cases).
- Sizing the daily bottom-3 book by crash odds instead of equally: +6.7% per dollar vs +1.5% (test years), per-day return/risk 0.149 vs 0.120.
- Biotech: the score works better outside biotech (rank 1 +4.2% vs -2.6% for biotech names).

**Two variants (chosen after seeing the bands above, so exploratory; logged as trials).** £2k account, 5% a short, max 5, no stacking:

| Variant | Hold | 2023-Nov 2025 | Dec 2025 on | End value | Worst fall | Trades to Nov 2025 |
|---|---|---|---|---|---|---|
| Frozen (rank by score) | 5 | +£226 | +£1,797 | £4,022 | -20% | 455 |
| Frozen, skip if crash odds under 3% | 5 | +£916 | +£2,816 | £5,732 | -13% | 256 |
| Rank by crash odds | 5 | +£1,324 | +£3,345 | £6,669 | -16% | 355 |
| Frozen, skip if under 3% | 10 | +£1,483 | +£4,189 | £7,672 | -26% | 213 |
| Rank by crash odds | 10 | +£1,033 | +£4,605 | £7,639 | -27% | 264 |

Trade level 2022 to Nov 2025, day 5: frozen +1.32%, floor +3.49%, crash-odds rank +3.52%; both variants positive every year. Last week (5-day): floor +£242 (skips SA and GRRR), crash-odds rank -£78 (CUE squeeze -£235, BYND -£108).

Caveats: the 3% floor and the switch to crash odds were picked on the test years; Dec 2025 on agrees but is not a clean holdout. High-crash-odds names are the pump-and-dump names that are hardest and dearest to borrow, so borrow is still the deciding unknown. Next: both variants go to the research loop as new trials, and the live records log each pick's crash odds so a clean forward test builds up.

## Price floors, multi-factor picker, weekend gaps (5 Dec, 7:47-8:30 PM)

Code: `crash_short_price.py`, `crash_short_base.py` (scored cache with walk-forward odds, size, turnover), `crash_short_picker.py`. Costs: IBKR Tiered on the real share count, spread 0.05/0.15/0.3/0.6/1.0% a side by band, borrow 3%/10% ($5+) and 50% (under $5). Margin per FINRA 4210 (under $5: max $2.50/share or 100%).

**Price floors (frozen single fit).** Cheaper names cost 2-5% a trade and net about nothing. The $2+ floor looked better in the account (+£1,417 vs +£916) through tougher selection of $5+ names, BUT under walk-forward refits (below) the wider pool does not help: crash odds 3%+, 5-day, 2023-Nov 2025: $5+ +£2,675 (worst fall 11%), $2+ +£1,805 (25%).

**Walk-forward crash odds hold up.** Refit each year on earlier rows only, the day's top crash-odds name ($5+, 3%+ floor): +6.1%/trade at day 5, +9.5% at day 10, every year 2022-25 positive; £2k account +£2,675 (5-day) / +£3,625 (10-day). The old ratio score is what failed the research loop's refit test.

**Multi-factor picker** (walk-forward regressor of 5-day profit after costs on ~77 factors): does not beat crash odds alone (daily IC 0.05 vs 0.076 at $2+), and its 10-day version blew up in 2023 at $2+. More factors fit noise. Borrow fees, short interest and short volume were not in yet (download running).

**Patterns inside the pool** (day's top 10 by crash odds, $2+, 2022-Nov 2025, mean 5-day net by quintile): best when crash odds are top quintile (+3.4% vs -2.7% bottom), the 20-day run-up is 71%+ (+3.3%), the stock is 2.7x+ its 52-week low (+3.2%), the spike day was 36%+ (+3.5%), a reverse split in 60 days (+3.2% vs -0.3%), a share-sale 8-K in 20 days (+3.1%), market cap under ~$65m (+2.7%), the spike was 4-9 sessions ago (+2.0%; 19+ sessions ago -2.6%). The chance of a 30%+ squeeze rises alongside (9% to 25% across crash-odds quintiles).

**News overlay (29 Apr-Nov 2026 only, seen period).** The picker's top 5 a day: with a headline in the 3 days before entry +9.4% vs +2.4% without; offering/dilution headlines +28% (18), listing-risk/reverse-split +13% (54), deals +8% (69), crypto -4% (8). Fewer squeezes with news (13% vs 19%).

**Weekend gaps** (top-3 crash-odds shorts, ~12,000 held nights): weeknight mean -0.3% (for the short), Fri->Mon +0.2% against, 6.6% gap up 10%+ (vs 4.1%); holiday breaks +2.4% against, 10% gap up 10%+. The worst gaps were on weeknights.

## Borrow fees, short interest, days to cover, short volume (5 Dec, 9:15 PM)

Code: `crash_short_borrow.py`; data via `tradebot.data.shortdata` (research-data finra/). Base rule: $5+, top walk-forward crash-odds name if 3%+, hold 5.

- **Borrow is expensive where the edge is.** IBKR's file today: 27 of the 49 recent top-5 crash-odds names cost over 100%/yr (OMH 382%, SMX 359%, AKAN 645%, CUE 137%, CHSN 4,438% with 1,000 shares available). Fee history for past dates was refused by iborrowdesk, so past fees are estimated by a model fitted on today's fees for 8,929 US stocks (R2 0.59; it under-states the extremes, e.g. OMH est. 150%).
- With estimated fees (average ~57%/yr on the picks) the base rule still makes +6.6%/trade 2022-Nov 2025, every year positive; £2k account +£1,350 (vs +£2,675 at 3/10%).
- The profit sits in the dearest-to-borrow names: inside the top-10 pool, the top fee quintile made +3.9% net of the fee vs -1.7% for the cheapest. Skipping fees over 50%/yr cuts the account to +£684; over 20%/yr loses money. Availability, not the fee, is the real constraint.
- Days to cover: low (about 1 day) is best (+2.0%), 3+ days worse (-1.5 to -2.8%) with fewer squeezes. Skipping days to cover over 5: +£1,625, +6.9%/trade (small help). Skipping short interest over 20% of shares hurts.
- Short-volume ratio: a sharp rise vs its 20-day level is a warning (-3.4% in the top quintile); a high level (58%+) also worse (-2.5%).

## Audit of the crash-odds short (5 Dec, late)

Full write-up: https://claude.ai/artifact/8EeRvcJLFQkXJCm6mB5cZ7 (script `crash_short_audit.py`, raw output `audit-2026-12-05.txt` in project files).

- Net per trade, estimated per-stock borrow: 2019-21 +1.5% (289), 2022 to Nov 2025 +5.25% (415), Dec 2025 on +8.5% (114, already seen).
- All of the edge is in stocks under $300m market cap; $300m+ makes -0.5%.
- Tail: SDOT Jun 2026 -341%, GME Jan 2021 -155%; a 5% position can lose about 15% of the account.
- Entering a day late halves the result (+2.6%).
- Leads: size by crash odds, skip days to cover > 5, 100% catastrophe stop, smaller positions, live IBKR borrow check.
