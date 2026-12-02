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

## 4. Intraday VWAP swings, exploratory (23 Nov 2026): no edge after costs

Scripts in `research/intraday_vwap/` (run 1 to 4 in order). Free Yahoo 15-minute
prices, 31 Aug to 23 Nov 2026 (60 trading days, 50 usable after a 10-day warm-up),
518 stocks: 52 AI infrastructure names plus the S&P 500 by sector. The AI basket
fell 40% from 6 Oct to 20 Nov, so about two thirds of the window is a sell-off.

Stretch = distance of price from the session VWAP, in units of the stock's average
daily range. One trade per stock per day, entries 10:00 to 15:00 New York, flat by
the close, 0.32% round-trip cost (a £250 trade).

| Trade | AI infrastructure, all days | Before the sell-off | During it |
| --- | --- | --- | --- |
| Fade: buy 0.3 below VWAP, sell at VWAP, stop 0.3 lower | -0.51% (1,050 trades) | -0.01% (274) | -0.68% (776) |
| Fade: buy 0.5 below VWAP | -0.60% (421) | +0.14% (50) | -0.70% (371) |
| Fade 0.3 after a green bar | -0.65% | -0.06% | -0.77% |
| Fade 0.3 only when the S&P is near its own VWAP | -0.41% | -0.10% | -0.59% |
| Fade 0.3 with a stop twice as wide | -0.64% | +0.13% | -0.91% |
| Follow: buy 0.3 above VWAP, hold to close, stop at VWAP | -0.46% | -0.38% | -0.51% |

Every other sector lost 0.3% to 0.5% a trade on the fade and on the follow, in both
halves of the window. Before costs the average trade was about zero everywhere.
The one cell that covered its costs (AI names before the sell-off) rests on about
16 trading days and is not distinguishable from chance.

Not a verdict on the intraday module: 60 days, one regime, long only, no bid/ask
data. The proper test needs years of IBKR 15-minute history.

## 5. Fixed take-profit exits (23 Nov 2026): no change to the outcome

`research/take_profit_swing.py` and `research/intraday_vwap/5_take_profit.py`.

- Swing, every possible trade 2015-11 to 2025-11: with +5% or +10% targets (stops of
  2 or 4 ATR or none, 10 or 40 days) the v1 signals did the same as any stock on any
  day or slightly worse in every variant. Hit rates rise (63% for +5% in 40 days) but
  losers grow to match (-8.0% against +4.7%).
- £1,000 account, +10% target, 4 ATR stop, 40 days: +30% in 10 years, worst fall 33%,
  better than 66 of 100 random runs. +5% target with the v1 stop: -27%.
- Intraday +2.5% target, -2.5% stop: hit on under 20% of trades even in AI names.
  Only AI names before the sell-off covered costs (+0.11%); -0.81% during it.

A target decides when to stop holding. It does not make the entries better.

## 6. 60-day account logs and target/stop grids (23 Nov 2026)

Scripts 6 to 9 in `research/intraday_vwap/`, `research/swing_last_60_days.py`,
`research/swing_5pct_target_2_5pct_stop.py`. These runs used the last 60 days, which
sit inside the hidden final year of daily data.

- Intraday account (AI names, 0.3 ranges below VWAP, market filter, +2.5% / -2.5%):
  46 trades, -3.4%, most of the loss is fees.
- Scored swing account, rulebook exits: 30 trades, -2.3%, about equal to random.
  With +5% / -2.5%: 63 trades, -1.8%.
- 72 target/stop combinations on the intraday trades: all negative (-0.37% to -0.51%
  a trade). Ranking of combinations flipped between the two halves of the period.
- Same grid buying only drops of 2.5% or more below VWAP: all negative, best -0.10%
  (+1.5% target, no stop). Positive only before the sell-off (30 trades, 9 days).

Count of ideas tried on this 60-day window is now large (over 200 combinations), so
any single good cell in it should be treated as noise until IBKR history confirms it.

## 7. Market-wide 2.5% VWAP drops split by evening score (23 Nov 2026): a lead, not a result

`research/intraday_vwap/10_market_wide_scored.py`. 833 drops of 2.5% or more below VWAP
across 518 stocks in the 60 days. By rulebook v1 score at the previous close:

| Score | Trades | Best cell | +5% / -2.5% |
| --- | --- | --- | --- |
| 70+ | 56 on 18 days | +0.18% (+1.5% target, 4% stop) | -0.14% |
| 50 to 69 | 152 | -0.30% | -0.44% |
| under 50 | 625 | -0.39% | -0.95% |

First test where the score orders results the right way. But 22 of the 56 trades are
one day (5 Nov), only 4 fall before the sell-off, and it is the best of 250+ cells on
this window. Candidate settings saved in `config/experiments/intraday_candidate.yaml`
for the IBKR history test and paper trading.

## 8. Entry time, fees split and trailing stop (23 Nov 2026)

`research/intraday_vwap/11_entry_time_windows.py`, `12_fees_split_and_trailing_stop.py`,
`research/trailing_stop_swing.py`.

- **Entry time.** Score 70+, +1.5% target, 4% stop, after fees: any time -0.09% (67 trades),
  skip first half hour -0.01%, skip last hour -0.12%, skip both -0.02%, skip first hour and
  last hour (10:30 to 15:00 New York, used so far) +0.18% (56). Buys at 10:00 to 10:15 New
  York are the worst slot (-1.12%, 121 trades, all scores). Candidate keeps 10:30 to 15:00.
- **Before and after fees.** Intraday account (46 trades): +$17 before, -$43 after
  ($33 commission, $27 buy/sell gap). Scored swing account (30 trades): -$1 before, -$30
  after. Candidate 70+: +0.50% before, +0.18% after at £250 a trade, +0.35% at £1,000.
  Scores under 70 lose before fees too.
- **Trailing stop after the target is reached.** Intraday: worse than selling at the target
  in every row (all scores, +1.5% target: -0.48% sell at target, -0.56% to -0.78% with trails
  of 0.5 to 2.5 points); 62% of trades that reach +1.5% end the day below it. Swing, design
  period, 23,663 signals: no difference (+0.24% either way at +5% / -2.5%).

Roughly 300 combinations now tried on the 60-day window.

## 9. Ratchet on the target (23 Nov 2026)

`research/intraday_vwap/13_ratchet_target.py`. James's rule: at the target do not sell; the
selling level steps up 0.5 points with the price and never comes down; sell on a fall back
to the last step. Never sells below the target, so in this model it cannot lose to the plain
target. Score 70+, +1.5% / -4%: +0.18% plain, +0.24% cautious (steps counted on bar closes),
+0.39% best case (steps counted on bar highs). All scores: -0.48%, -0.41%, -0.32%.
The gain depends on moves inside 15-minute bars and on stop-order fills; needs IBKR
1-minute data. Recorded as a variant in the candidate, not adopted.

## 10. Calm versus volatile names, small and mid caps (23 Nov 2026)

`research/intraday_vwap/14_download_small_mid.py`, `15_calm_vs_volatile_and_small_mid.py`.
Added 975 US small and mid caps ($1bn to $15bn, rulebook filters) to the 514 stocks: 1,489
stocks, 2,643 trades of the candidate rule (+1.5% target, 4% stop), after fees of 0.32%.

- Score 70+ across everything: 174 trades, +0.09% before fees, -0.23% after (first list
  alone was +0.50% / +0.18% on 56 trades). The earlier lead shrinks out of sample.
- By size, 70+: small -0.49% (73), mid -0.27% (49), large +0.48% (23), mega -0.07% (29).
  Score does not order results in small and mid caps.
- By 10-day average daily range, 70+: under 2.5% -0.15% (5), 2.5 to 4% -0.47% (71),
  4 to 6% -0.28% (72), 6%+ +0.57% (26 trades, 16 stocks, 18 days). All scores, 6%+: -0.41%.
- Calm names are 103 of 2,643 trades; excluding them changes nothing.

Size groups use market values at the end of the window (look-ahead in grouping).
Small-cap bid/ask is probably wider than the 0.05% a side assumed.

## 11. Intraday candidate on 10 years of Alpaca history (24 Nov 2026): failed

`research/alpaca/1_download.py`, `1b_download_signal_days.py`, `2_candidate_test.py`. Alpaca free plan,
15-minute bars, Oct 2016 to 20 Nov 2026, point-in-time S&P 500 (760 of 769 symbols, delisted included).
Only days with a high-to-low range of 2.5%+ were fetched (a close 2.5% below VWAP is impossible otherwise).
Report: https://claude.ai/artifact/JWgRmLLMarAJtxthqW2e3r

| Evening score | Trades | Before fees | After £250 fees | After £1,000 fees |
| --- | --- | --- | --- | --- |
| 70+ | 894 | +0.23% | -0.09% | +0.08% |
| 50 to 69 | 3,710 | +0.14% | -0.18% | -0.01% |
| under 50 | 13,679 | +0.14% | -0.18% | -0.01% |

- 70+ vs the rest: +0.09 points, t = 1.6 (not significant).
- Exits for 70+ after £250 fees: ratchet (cautious, 15-min) -0.02%, +5%/-2.5% 0.00%, hold to close -0.01%,
  +1.5%/-4% -0.09%, +2.5%/-2.5% -0.12%. Ratchet helps in every score band (all: +0.15% -> +0.27% before fees).
- Market filter (SPY above -0.15 daily ranges from its VWAP) makes it worse: 70+ -0.13% before fees.
- Last 12 months +0.21% before fees vs +0.24% for 2016 to Nov 2025. Years range -0.69% to +0.64%.
- £1,000 account, a quarter per trade, max four a day: £718 (£250 fees), £979 (£1,000 fee level),
  £1,286 with no fees; with the ratchet £819 / £1,116 / £1,466.

Conclusion: a small gross edge on 2.5% VWAP dips (~+0.15%/trade) that fees at this account size take.
The 60-day +0.50% for score 70+ was mostly the window.

## 12. VWAP reclaim and RSI oversold bounce on the same Alpaca data (24 Nov 2026)

`research/alpaca/3_reclaim_and_bounce.py`. Same universe, window, exits and fees as item 11.
Reclaim: 2.5%+ below VWAP, buy on first close back at/above VWAP ("half": within 1.25%).
RSI bounce: RSI(7) on 15-min bars (from the open) below 25, buy on close back above 30 ("deep": 20/25).

| Score 70+ | Trades | Before fees | Ratchet after £250 | Ratchet after £1,000 | £1,000 acct, ratchet, £250 fees |
| --- | --- | --- | --- | --- | --- |
| VWAP dip (item 11) | 894 | +0.23% | -0.02% | +0.15% | £819 |
| Reclaim | 199 | +0.28% | +0.04% | +0.21% | £1,022 |
| Reclaim half | 482 | +0.16% | -0.10% | +0.07% | £814 |
| RSI 25/30 | 8,175 | -0.10% | -0.41% | -0.24% | £7 |
| RSI 20/25 | 6,235 | -0.08% | -0.39% | -0.22% | £22 |

Reclaim under 50: -0.12% before fees (score sorts it). Reclaim 70+ ~20 trades/yr, t = -0.4 after fees,
2025 -0.43%. RSI bounce wins 46%, ~15k signals/yr, loses before fees in every band. Only 2.5%+ range days
were downloaded, so calm-day RSI signals are missing. Conclusion: drop RSI bounce; reclaim 70+ is break-even,
worth only as a paper-trading variant.

## 14. Statistical arbitrage on S&P 500 stocks, daily (2 Dec 2026)

`research/statarb/` (`1_download.py`, `2_signals.py`, `3_evaluate.py`, `4_account_sim.py`, results in `out/`).
Alpaca daily bars, split and dividend adjusted, 2016 to Nov 2026, point-in-time S&P 500 (742 stocks,
delisted included, TJX excluded) plus sector SPDRs and inverse ETFs. Sector = the sector ETF a stock tracked
best over the last year. Design 2017-2021, check 2022 to 21 Nov 2025, later data untouched.
Fees: IBKR $1 minimum per order plus 0.05% slippage per side. Fills at the signal day's close
(next-day open gives the same picture).

Four families: distance pairs (closest 20 or 50 same-sector pairs over 12 months, traded 6 months, open at
2 sd, close at the mean, stop at 4 sd), cointegrated pairs (Engle-Granger), Avellaneda-Lee sector-residual
s-score (60 days, buy below -1.25/-2/-2.5, sell above -0.5), and a 5-day sector-relative loser.
Three ways to trade each: long/short (needs margin), cheap leg only, cheap leg plus SH as the hedge.

| Variant, cheap leg only | Trades/yr | Hold days | Before fees, design / check | Same-day random stocks | Edge over random | After fees at £300 |
| --- | --- | --- | --- | --- | --- | --- |
| s-score -1.25 | 2,100 | 12 | +0.80% / +0.61% | +0.61% / +0.53% | +0.19 / +0.09 | +0.18% / -0.01% |
| s-score -2.0 | 670 | 13 | +0.39% / +0.54% | +0.28% / +0.52% | +0.11 / +0.02 | -0.24% / -0.08% |
| 5-day loser -3 sd | 250 | 5 | -0.56% / +0.64% | -0.79% / +0.40% | +0.23 / +0.24 | -1.19% / +0.01% |
| Distance pairs, top 20 | 65 | 24 | +1.79% / +0.92% | +1.02% / +0.80% | +0.76 / +0.12 | +1.16% / +0.29% |
| Cointegrated pairs, top 20 | 70 | 21 | +1.35% / +0.59% | +0.87% / +0.65% | +0.47 / -0.06 | +0.72% / -0.03% |

- Long/short, before fees: s-score -1.25 +0.18% design (t 2.2), -0.06% check; distance top 20 +0.55% (t 1.9),
  +0.09% check; cointegrated +0.12%, +0.27%. Four orders cost 1.25% of a £300 leg, 0.36% of a £2,000 leg.
- With SH as the hedge: +0.14% / +0.19% (s-score), four orders, so -1.1% after fees at £300.
- The edge over the average universe stock is not significant in the check period for any variant (t under 1.1).
- £1,000 account, three slots, s-score -1.25, most stretched first: design $1,270 -> $3,136 (19.8%/yr,
  SPY 18.1%/yr); check $1,270 -> $935 (-7.6%/yr, SPY +10.1%/yr), fees $515.

Conclusion: FAIL. The long-only "profit" is the market's own drift over the holding period; the stat arb
part is 0.1 to 0.2% a trade in design and about zero in the check years, below the +0.5% pass mark and below
fees at every size tested. Not handed to the paper trader.

### 14b. News proxy on the stat arb signals (2 Dec 2026)

`research/statarb/5_news_proxy.py`, `out/news_proxy.csv`. James asked whether a news crawler would help.
Proxy: a signal is "loud" if, in the five days up to it, the stock moved 3+ sd against its sector ETF on 2x+
usual volume; otherwise "quiet". Edge = return minus the average universe stock over the same days.

| Variant | Quiet share | Quiet edge, design / check | Loud edge, design / check |
| --- | --- | --- | --- |
| s-score -1.25 | 88% | +0.17 / +0.08 | +0.31 / +0.19 |
| s-score -2.0 | 83% | +0.16 / +0.10 | -0.18 / -0.27 |
| s-score -2.5 | 74% | +0.59 / +0.29 | -0.28 / -0.04 |
| 5-day loser -2 sd | 66% | +0.18 / +0.16 | -0.11 / -0.03 |
| 5-day loser -3 sd | 34% | +0.38 / +0.48 | +0.19 / +0.07 |
| Distance pairs top 20 | 87% | +1.02 / +0.14 | -0.98 / -0.31 |

Quiet drops bounce better than loud ones in most variants (as the literature says), by 0.1 to 0.5 points, but
no quiet group is significant (best t 1.85) or reaches the +0.5% pass mark in both periods. A news filter is
the right direction and too small on its own at £300 trades.

### 14c. Peer groups and the short side (2 Dec 2026)

`research/statarb/6_peers.py`, `out/peers.csv`. James's idea: measure a stock against similar stocks (same
sector; same sector and similar size; same sector and most similar daily moves) rather than the sector ETF,
keep only quiet drops, and trade it both ways. Size proxy = 60-day median dollar volume (no point-in-time
share counts in free data). Signal: 5-day return minus peers' in sd; buy below -2/-3, short above +2/+3,
close inside 0.5 or after 10 days (about 5 days held). Edge = side-adjusted return minus the average stock.

| Peers, 2 sd, quiet only | Buy edge, design / check (t) | Short edge, design / check (t) | Buy after $1 fees at £300 |
| --- | --- | --- | --- |
| Whole sector | +0.26 (3.0) / +0.12 (0.6) | +0.11 (0.0) / +0.08 (-0.3) | -0.30% / -0.38% |
| Sector, similar size | +0.18 (2.3) / +0.15 (1.8) | +0.13 (0.5) / +0.04 (-0.9) | -0.35% / -0.34% |
| Sector, most similar | +0.20 (2.2) / +0.10 (-0.2) | +0.10 (-0.2) / +0.15 (0.4) | -0.35% / -0.33% |

- 3 sd: buy edge +0.03 to +0.24, short edge +0.16 to +0.39 (quiet), none significant in the check years.
- Raw short returns in the check years are negative (-0.07% to -0.26% a trade): the rising market eats the edge.
- Peer definition makes little difference. Similar-size peers are the steadiest across the two periods.

Conclusion: the reversal effect is real in direction and worth about +0.1 to +0.2% per five-day trade,
whichever peers are used and in either direction. Round-trip cost at £300 is 0.6% on IBKR fixed pricing
(about 0.3% on tiered pricing, $0.35 minimum). Still FAIL.

### 14d. Drift after news-like days (2 Dec 2026)

`research/statarb/7_drift.py`, `out/drift.csv`. Event = a 3+ sd move against the sector ETF on 2x+ volume
(also 4 sd / 3x, and loud days that opened with a 2+ sd gap). Buy at that close, hold 5 to 60 days.
Edge = return minus the average universe stock, t clustered by month. About 550 jumps and 650 drops a year.

| Loud jumps, hold | Edge, design | Edge, check |
| --- | --- | --- |
| 5 days | -0.21% | -0.01% |
| 20 days | -0.31% (t -1.9) | +0.40% (t 2.2) |
| 60 days | -0.55% (t -2.1) | +0.67% (t 1.6) |

Loud drops: edge between -0.24% and +0.22% at every hold, never significant in both periods. Gap and
very-loud versions give the same picture. Conclusion: no consistent drift after news-like days in S&P 500
stocks; the sign flips between the two periods. A price/volume proxy cannot tell good news from a squeeze,
so real earnings dates and surprises (SEC filings) remain the proper test.

### 14e. Fee plans and account size, 1 to 3 day holds, small and mid caps (2 Dec 2026)

Candidate throughout: quiet 5-day drop of 2+ sd against same-sector, similar-size peers (14c), about 5 days held.

**Account level** (`8_fees_sizes.py`, `out/fees_sizes.csv`, `fees_sizes_smid.csv`): three equal slots, about
140 trades a year, signals taken in random order. Per cent a year, design 2017-2021 / check 2022-Nov 2025.
SPY 18.1 / 10.1.

| Account, fee plan | S&P 500 stocks | Small and mid caps | Random stocks, same days (S&P) |
| --- | --- | --- | --- |
| Any size, no fees | +21.7 / +16.3 | +25.8 / +22.2 | +11 / +5 |
| £1,000, fixed $1 minimum | -30.4 / -14.5 | -35.0 / -15.5 | -35 / -43 |
| £1,000, tiered $0.35 minimum | +6.8 / +3.3 | +4.3 / +3.7 | -4 / -11 |
| £2,000, tiered | +11.5 / +7.0 | | +1 / -5 |
| £5,000, tiered | +14.0 / +9.0 | | +4 / -2 |
| £10,000, tiered | +14.8 / +9.6 | +12.9 / +10.2 | +4 / -1 |

Slippage 0.05% a side (0.10% for small and mid caps) costs about 5 to 10% of the account a year on its own.

**1 to 3 day holds** (`9_short_holds.py`, `out/short_holds.csv`), S&P 500, edge over the average stock,
design / check: overnight +0.01 / +0.04; next day open to close +0.01 / +0.04; 1 day +0.01 / +0.07; up to
2 days +0.05 / +0.13; up to 3 days +0.10 / +0.17 (buy side, 2 sd). Short side +0.02 to +0.08. The bounce
builds at about 0.03 to 0.05% a day, so shorter holds earn less against the same fee.

**Small and mid caps** (`10_download_small_mid.py`, `6_peers.py` with STATARB_PANEL=smid, `out/peers_smid.csv`):
1,117 profitable stocks above $1bn from today's list (no delisted names, so flattered), same price and
turnover screen. Quiet buy edge +0.42 to +0.58 design (t 3.5 to 4.0), +0.17 to +0.25 check (t 1.1 to 1.9);
quiet short edge +0.22 to +0.26 design, +0.14 to +0.23 check.

Conclusion: the signal is real (10 to 15 points a year above random entries before costs, both periods, both
universes) but about 140 round trips a year cost more than that at £1,000 and leave it at or below SPY at
£10,000 on the cheapest fee plan. Shorter holds are worse. Small and mid caps are not clearly better once
the wider spread is charged. FAIL at this account size; revisit only with fewer, stronger trades or far
more capital.

### 14f. When the bounce is strongest, longer holds, crowded days (2 Dec 2026, IBKR tiered fees)

`11_conditions.py` (`out/conditions.csv`), `12_crowded_days.py` (`out/crowded_*.csv`). Same signal as 14c/14e,
one trade per stock at a time, fixed 5, 10 or 20 day holds. Edge over the average stock, design / check.

| Condition at entry (5-day hold) | Edge | Trades a year |
| --- | --- | --- |
| All signals | +0.23 / +0.18 | ~1,000 |
| Market volatility in top 15% of the last year | +0.72 / +0.30 | ~260 |
| SPY fell 2%+ in the last 5 days | +0.02 / +0.13 | ~200 |
| Stretch beyond 3 sd | +0.71 / +0.18 | ~45 |
| Under 10 stocks signalling that day | +0.04 / +0.06 | ~450 |
| 25+ stocks signalling that day ("crowded") | +0.87 / +0.75 | ~130, on 8 to 9 days a year |

- Longer holds do not help: all signals +0.24 / +0.04 at 10 days and +0.28 / +0.05 at 20 days.
- Crowded days at 10 and 20 days: +0.59 / +1.25 and +1.23 / +1.07. Positive in 8 of 9 years at 5 days
  (2017-2025). The by-year print also showed 2026, which is mostly holdout; treat the holdout as seen for
  this one cut.
- Account level, crowded days only, three slots, tiered fees: -1.8 to +1.0%/yr in design and -3.7 to +0.3%/yr
  in check at every account size and hold, against SPY 18.1 / 10.1. The days cluster inside sell-offs, three
  slots take 3 of 25+ signals, and the account sits in cash the rest of the year. Results swing with which
  three names are drawn (it beats 20 to 90% of random-stock runs depending on the setting).

Conclusion: the edge sits in a handful of market-stress days a year. It passes the per-trade mark there
(+0.75 to +1.2%) but cannot be harvested by a small three-slot account on its own. Possible use: a switch on
top of an always-invested core, or a regime input for the daily volatility model.

### 14g. Index core plus stress-day bounces (2 Dec 2026, IBKR tiered fees)

`13_core_overlay.py` (`out/core_overlay.csv`), `14_vix_switch.py` (`out/vix_switch.csv`). The account holds SPY,
and on stress days swaps a slice per free slot into a quiet peer-bounce stock for H days, then back to SPY.
Cash-account rule applied (sale money usable next day). Stocks drawn at random from the day's signals, 30 runs;
control = random universe stocks on the same days. Per cent a year, median run, £1,000 account, three slots.

| Stress switch, hold | Design: strategy / control / SPY | Check: strategy / control / SPY | Switches a year |
| --- | --- | --- | --- |
| 25+ signals, 5 days | 16.7 / 15.0 / 18.2 | 11.3 / 10.1 / 9.9 | 9 |
| 25+ signals, 20 days | 15.1 / 13.6 / 18.2 | 12.4 / 9.5 / 9.9 | 6 to 8 |
| SPY vol top 15%, 10 days | 28.2 / 23.5 / 18.2 | 6.3 / 7.4 / 9.9 | 10 to 18 |
| VIX 30+, 5 days | 14.1 / 14.4 / 18.2 | 13.0 / 8.7 / 9.8 | 10 |
| VIX 30+, 10 days | 23.4 / 19.2 / 18.2 | 7.9 / 7.0 / 9.8 | 7 to 9 |
| Any signal day, 5 days | 9.0 / -0.9 / 18.2 | -21.7 / -15.4 / 9.9 | 105 |

- Single runs range about 6 to 23%/yr around those medians: with three slots and ~10 trades a year, which
  names are drawn matters more than the rule. Worst falls match or exceed SPY's (-35 to -45% vs -34% in design).
- The signal stocks beat the random-stock control by about 1.5 to 4 points a year in most rows, so the
  selection edge is there, but no switch beats SPY in both periods; which hold wins flips between periods.
- The volatility thread's rebuild (real earnings filter, VIX 30+) found the same shape: SPY core 15.8 / 18.0
  vs SPY 15.3 / 13.9 with deeper falls.

Conclusion: about level with the index, not clearly better. Not a real-money strategy at this account size.
Fit for a free paper sleeve only.

### 14h. Intraday stat arb and a stat arb score (2 Dec 2026, IBKR tiered fees)

`15_intraday_panel.py`, `16_intraday_events.py`, `17_intraday_score.py`; `out/intraday_base.csv`,
`intraday_features.csv`, `intraday_score.csv`. 5-minute Alpaca bars, 697 point-in-time S&P 500 stocks,
2017 to 21 Nov 2025. At each 15-minute mark from 10:00 to 15:00 New York: the stock's 30-minute return minus
its sector's, in units of the stock's usual 30-minute move; event beyond 2.5 sd either way, first per stock
per side per day, entry one 5-minute bar later. Edge = side-adjusted return minus the sector's.

| Side, hold | Events a day | Edge, design / check | Win rate | After fees at £1,000 |
| --- | --- | --- | --- | --- |
| Buy, 30 minutes | 61 / 56 | 0.00% / 0.00% | 50% / 51% | -0.15% / -0.16% |
| Buy, 60 minutes | | 0.00% / 0.00% | 50% / 51% | -0.16% / -0.15% |
| Buy, to the close | | +0.01% / +0.01% | 51% / 52% | -0.13% / -0.14% |
| Short, to the close | 64 / 57 | +0.02% / +0.02% | 50% / 51% | -0.15% / -0.15% |

Score: nine features known at the mark (gap size, gap since the open, volume against usual for the time of
day, market's 30-minute move, number of stocks out of line, time of day, yesterday's daily peer gap,
yesterday's volatility rank, share price), each in five bands, points = band's 60-minute edge in the design
years. Top 1% of scores: +0.33% to the close in design, +0.04% in check. Top 5%: +0.12% / +0.02%. No single
feature band is worth more than 0.02% in both periods. The score does not survive the check years.

Note: the first run showed +0.9% a trade with 73% winners. That was a look-ahead error (the 10:00 mark
compared the price with that day's close); fixed before reporting.

Conclusion: about 115 opportunities a session, each worth about 0.01% before costs of 0.16 to 0.31%. No
intraday stat arb edge in S&P 500 stocks at 30-minute to same-day horizons; agrees with the volatility
thread's 680-cell intraday test.

### 14i. Six stat arb scoring systems (2 Dec 2026, IBKR tiered fees)

`21_scores.py`; `out/scores_bands.csv`, `scores_account.csv`, `scores_regression_weights.csv`. Pool: S&P 500
member-days 1+ sd below same-sector, similar-size peers over 5 days; buy at the close, hold 5 days.
13 features known at the close (stretch, 20-day gap, today's share, quiet, volume, stocks out of line,
market volatility, SPY 5-day return, own volatility, beta, size, distance from one-year high, earnings window).
Fitted 2017-2021, scored 0-100 by design rank, tested 2022 to 21 Nov 2025. Edge over the average stock.

| System | Top band edge, design / check | £1,000 account, score 95+, %/yr design / check | Random stocks same days | SPY |
| --- | --- | --- | --- | --- |
| A hand points | 95-99: +1.33 / +0.62 | -5.0 / -2.1 | -3.5 / -4.4 | 18.1 / 10.1 |
| B band points | 99+: +3.79 / +2.30 | -1.5 / -6.6 | -3.9 / +6.3 | |
| C ridge regression | 95-99: +1.67 / +0.34 | +9.3 / +2.5 (£10k: 13.1 / 8.5) | -1.8 / -5.1 | |
| D boosted trees | 99+: +11.7 / +1.8 | +11.5 / -1.1 | -1.6 / -1.0 | |
| E stress only | 90-95: +1.36 / +0.47 | -3.3 / -3.7 | -5.7 / -2.0 | |
| F stretch only | 99+: +1.67 / +0.06 | -12.8 / -10.3 | -4.0 / -1.5 | |

- Every fitted system shrinks sharply out of sample (trees: +11.7% to +1.8% in the top band).
- Ridge weights: distance below the one-year high (-0.30 per sd: stocks near highs bounce better),
  own volatility (-0.19), stocks out of line (+0.13), SPY 5-day return (+0.11). Stretch itself adds 0.02.
- Best account result is the ridge score: 2.5%/yr at £1,000 and 8.5% at £10,000 in the check years, against SPY 10.1%.
- The volatility thread's four intraday scores (points, ridge, LightGBM; 8M stock moments) also fail.

Conclusion: no scoring system turns the daily bounce into a strategy that beats the index after fees.

### 14j. Intraday stat arb on higher-beta and smaller stocks (2 Dec 2026, IBKR tiered fees)

**S&P 500 split** (`18_intraday_by_stock_type.py`, `out/intraday_by_stock_type.csv`), 5-minute events from
14h, edge to the close, design / check: highest-beta fifth +0.02 / 0.00; beta above 1.5 +0.03 / -0.01;
most volatile fifth +0.03 / 0.00; smallest fifth +0.02 / +0.01; smallest and wildest +0.01 / +0.03.

**250 highest-beta, most volatile small and mid caps** (`19_download_smid_30min.py`, `20_intraday_smid.py`,
`out/intraday_smid.csv`): 30-minute bars Jan 2019 to Nov 2026 (Alpaca's free plan returns about a month of
intraday bars per request, so the full list would take nine hours). Names like UPST, IONQ, RUN, PTON.
Half-hour marks 10:00 to 15:00, gap to the group's sector beyond 2.5 sd, about 46 events a day.
Design Jun 2019-2022, check 2023 to 21 Nov 2025. "Now" = filled at the signal price itself (not achievable);
"late" = 30 minutes later.

| Group, side | Edge to close, entry now | Edge to close, entry late | Winners |
| --- | --- | --- | --- |
| All 250, buy | +0.03 / +0.03 | +0.01 / +0.02 | 50% / 51% |
| All 250, short | +0.08 / +0.06 | +0.03 / +0.02 | 51% / 51% |
| Highest-beta fifth, buy | +0.09 / +0.06 | +0.07 / +0.06 | 50% / 51% |
| Beta above 2, buy | +0.08 / +0.19 | 0.00 / +0.16 | 49% / 52% |
| Gap beyond 4 sd, buy | +0.02 / 0.00 | +0.03 / +0.04 | 49% / 51% |

Costs with 0.10% slippage a side: 0.26% a round trip at £1,000, 0.41% at £300. Universe is today's list
picked on full-period beta, so results are flattered if anything.

Conclusion: bigger moves, same coin flip. The best cell is a tenth to a quarter of the cost. FAIL.

### 14k. Split and corporate-action check on the stat arb data (2 Dec 2026)

Prompted by another thread finding the 5-minute archive is not split-adjusted (128 splits).
- All multi-day stat arb results (14 to 14g, 14i) use the Alpaca daily panel downloaded with adjustment=all,
  which is split and dividend adjusted (TSLA Aug 2020 and NVDA Jun 2024 checked: no jump).
- The intraday tests (14h, 14j) use unadjusted bars only inside one session, so splits cannot enter.
- The daily panel does hold seven corporate-action artefacts that Alpaca's adjustment misses (spin-offs and
  reused tickers): UA 8 Apr 2016, WRK 16 May 2016, EVHC 2 Dec 2016, TGNA 1 Jun 2017, EQT 13 Nov 2018,
  ARNC 1 Apr 2020, RTX 3 Apr 2020. None of the 9,393 trades of the main candidate (quiet peer bounce) touches
  one; edge unchanged at +0.176 / +0.150. One ARNC trade with a false -89% sits in the 10 and 20 day
  "crowded day" cells of 14f, which understates those design-period cells by about 0.15 points.
Nothing reported changes. Any future daily work on this panel should drop those seven stock-days.
