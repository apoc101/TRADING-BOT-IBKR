# Trading bot backtest summary

Everything tested on free Yahoo data on 23 November 2026, before any IBKR data. All figures are after costs unless they say "before fees".

## The short version

- **Rulebook v1 swing rules failed the 10-year test** on all four pass marks. The score did not pick better stocks than random entries.
- **A reworked swing rule set also failed**, at the design stage. Swing testing on daily data is parked.
- **Intraday VWAP trades lose money after fees** in almost every form tried over the last 60 days.
- **One lead is worth testing on IBKR data**: buy stocks scoring 70+ on their first drop of 2.5% or more below VWAP, sell at +1.5% (with a ratchet) or at a 4% stop. It made +0.18% a trade on the original list, but lost 0.23% once small and mid caps were added, so it is unproven.
- **Fees decide most results.** Most versions were about flat before fees and negative after. Bigger trades keep more: a round trip costs about 0.32% at £250 and 0.15% at £1,000.
- About 300 combinations were tried on one 60-day window, so any good-looking cell should be treated as luck until it repeats on IBKR history and in paper trading.

## Setup and costs

| Item | Value |
| --- | --- |
| Account | £1,000 IBKR cash account, settled cash only, held in dollars at $1.27 |
| Commission | $0.0035 a share, minimum $0.35 each way |
| Buy/sell gap | 0.05% each way |
| Round trip | about 0.32% at £250 a trade, 0.15% at £1,000 |
| Currency | one conversion at the start (about $2). The bot must hold dollars and never convert per trade |
| Excluded | TJX, always |

## 1. Rulebook v1 swing rules, 10 years (Nov 2015 to Nov 2025)

Daily data, S&P 500 members as they were at the time, 730 trades.

| Pass mark | Needed | Result |
| --- | --- | --- |
| Average profit per trade | 0.5% or more | -0.16% |
| Profit factor | 1.3 or more | 0.92 |
| Better than random entries | 95 of 100 runs | 36 of 100 |
| Largest fall | under 25% | 32.5% |

The account fell 27% while buying and holding the S&P 500 made 273%. The score had no predictive power at a 10-day hold. Mild positives only: buying dips, "room to run", and buying in weak markets (which leans on 2020).

Not testable on free data: the earnings rule, about half of delisted former members, and London 3x trackers (bad data, and the £1 minimum fee blocks them at £1,000).

## 2. Reworked swing rules (v2 pullback)

Tested on 2015 to 2020 only. No entry filter beat "any stock, any day" with the v1 exits. The pullback version looked like +3.8% a trade but per unit of risk it was no better than random, and a £1,000 account lost 6.5% over 78 trades. Rejected without using the 2021 to 2025 check period.

## 3. Intraday VWAP tests, last 60 days (31 Aug to 23 Nov 2026)

15-minute data, 518 stocks (52 AI infrastructure names plus the S&P 500). The AI basket fell 40% from 6 October to 20 November, so two thirds of the window is a sell-off.

| Test | Result |
| --- | --- |
| Fade or follow stretches from VWAP, every sector | Loses 0.3% to 0.65% a trade. About zero before fees |
| AI names before the sell-off | Roughly break even, the only group that did |
| Fixed targets (+5%, +10% swing; +2.5% intraday) | Change the win rate, not the average. No better than random |
| 72 target and stop combinations, AI names | All lose, -0.37% to -0.51% |
| Only drops of 2.5% or more below VWAP, AI names | All lose, best -0.10% |

Pattern: stretches snap back on ordinary days and keep going on market-wide crash days.

## 4. Account runs over the 60 days (£1,000)

| Run | Trades | Before fees | Fees | After fees | Account |
| --- | --- | --- | --- | --- | --- |
| Intraday VWAP, AI names, +2.5% / -2.5% | 46 | +$17 | -$60 | -$43 | -3.4% |
| Scored swing, rulebook v1 | 30 | -$1 | -$29 | -$30 | -2.3% (S&P -5.9%) |
| Scored swing with +5% / -2.5% | 63 | | | | -1.8% |

The swing runs used 60 days of the hidden final year, so the final check of any future swing rule should lean on paper trading.

## 5. The lead: score 70+ and 2.5% below VWAP

Whole list, first drop of 2.5% or more below VWAP each day, bought 3:30 PM to 8:00 PM UK, sold 15 minutes before the close.

| Score the evening before | Trades | Before fees | After fees (+1.5% target, 4% stop) |
| --- | --- | --- | --- |
| 70+ | 56 | +0.50% | +0.18% |
| 50 to 69 | 152 | -0.11% | -0.43% |
| Under 50 | 625 | -0.23% | -0.55% |

First test where higher scores did better than lower ones. It is thin: 22 of the 56 trades fell on one day and only 4 came before the sell-off.

### Time of day (score 70+)

| Buying allowed (UK) | Trades | Result |
| --- | --- | --- |
| Any time | 67 | -0.09% |
| Skip first half hour | 67 | -0.01% |
| Skip last hour | 56 | -0.12% |
| Skip first hour and last hour (3:30 PM to 8:00 PM) | 56 | +0.18% |

Buys between 3:00 PM and 3:15 PM UK were the worst of the day (-1.12% across 121 trades, all scores).

### Exits (score 70+, 56 trades)

| Exit | Result |
| --- | --- |
| Sell at +1.5%, 4% stop | +0.18% |
| Sell at +2.5%, 2.5% stop | -0.21% |
| Sell at +5%, 2.5% stop | -0.14% |
| Trailing stop under the peak after +1.5% (0.5 to 2.5 points) | 0.00% to -0.19%, worse in every version |
| Ratchet: selling level steps up 0.5 points with the price, sell on a fall back to the last step | +0.24% to +0.39% |

The ratchet range is because 15-minute bars do not show the path inside a bar. On swing trades (23,663 signals, 2015 to 2020) a trailing stop made no difference.

### Small and mid caps, calm and volatile names

Adding 975 small and mid caps ($1bn to $15bn) gave 1,489 stocks and 2,643 trades.

| Score 70+ group | Trades | Before fees | After fees |
| --- | --- | --- | --- |
| Everything | 174 | +0.09% | -0.23% |
| Small ($1bn to $5bn) | 73 | -0.17% | -0.49% |
| Mid ($5bn to $15bn) | 49 | +0.05% | -0.27% |
| Large ($15bn to $50bn) | 23 | +0.80% | +0.48% |
| Mega ($50bn and over) | 29 | +0.25% | -0.07% |
| Very volatile (daily range 6% or more) | 26 | +0.89% | +0.57% |

Calm names hardly ever drop 2.5% below VWAP (103 of 2,643 trades), so excluding them changes nothing. Small and mid caps did not help. The lead shrank on the wider list, which shows part of the first result came from the list it was found on.

### What it could be worth

If the first-list result repeated all year on £1,000 at £250 a trade: about 109 trades within the two-a-day limit, roughly 5% a year, or 7% to 11% with the ratchet. That is below the 20% to 40% target and could be zero.

## 6. Candidate for the IBKR test and paper trading

Saved in `config/experiments/intraday_candidate.yaml`. Not validated.

| Rule | Setting |
| --- | --- |
| Stocks | Whole rulebook list, score 70+ the evening before |
| Entry | First drop of 2.5% or more below the day's VWAP, 3:30 PM to 8:00 PM UK |
| Exit | +1.5% target, 4% stop, sold 15 minutes before the close |
| Market filter | None |

The bot records every signal, traded or not: score and its seven parts, depth below VWAP, time, the S&P 500 against its own VWAP, sector, company size, daily range, results for other targets and stops, the ratchet, the peak after the target, the overnight result, signals outside the buying window, and profit before and after fees.

What IBKR history must show before this is trusted:

1. The 70+ advantage holds outside the sell-off and on more than 60 days.
2. It survives real buying and selling prices.
3. Whether "70+ and very volatile" or "70+ in large companies" is real or luck.
4. How much the ratchet adds on 1-minute data.

## 7. Where things are

- Results report (10-year test): https://claude.ai/artifact/RY2JodSRsv5CDNk7E9LYSZ
- VWAP check across sectors: https://claude.ai/artifact/2Z45ndLwyrCAVSiyfSVthQ
- Take-profit test and example trades: https://claude.ai/artifact/T7i9RgSHwaGBaTf5GBrtg9
- 60-day review doc with every trade and score: https://claude.ai/artifact/7ibYGFD1yzYXEKGz3RZDgQ
- Code: pull request 1 on the repo, https://github.com/apoc101/TRADING-BOT-IBKR/pull/1 (awaiting merge). Full detail in `docs/research-log.md`, scripts in `research/`.

## 8. Still open

- Merge pull request 1.
- James's feedback on the scoring system.
- The final 12 months of daily data stay unused for the swing rules, apart from the 60-day runs noted above.
- All further testing waits for IBKR 15-minute data.
