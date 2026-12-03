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

## 14. Volatility arbitrage: index ETFs, stocks and stock options (2 Dec 2026)

`research/volarb/` (1 download, 2 index signals, 3 stock signals, 4 stock option straddles). Signals at the
close, trade next open, 0.1% a side (3% of premium for options). Holdout after 21 Nov 2025 untouched.
Doc: https://claude.ai/artifact/GLL2L7km6fLLSXMGRNGFaJ

- Index, short-vol ETP held only when VIX < VIX3M and VIX > 10-day realised: -0.5x 16.1%/yr, worst fall -33%,
  Sharpe 0.69, +1.4%/trade, 184 trades 2011-Nov 2025 (always short -0.5x: 12.7%, -68%; SPY 13.7%, -32%, 0.85).
  16% in both design (2011-18) and check (2019-25); random timing median 9% / 3%. Alpha vs SPY 5%/yr, t = 0.9;
  gone at 0.3% a side. -1x: 29%/yr, -57%. 2024 +2%, 2025 -13%.
- Timing SPY/SSO/UPRO with the same signals: below buy-and-hold in every version.
- Stocks (694, 2016-Nov 2025): own-volatility spike (5-day vs 60-day, 2x/3x, with or without an 8% drop) adds
  nothing over a random stock the same day. Market fear (VIX > VIX3M) + 8% drop, 5-day hold: +0.5% (2016-20),
  +3.0% (2021-25) net, but 182 fear days in ~5 episodes and the 10-day hold lost in 2016-20. Low-vol 30: 9-11%/yr.
- Stock options (Alpaca bars, 40 stocks, Mar 2024-Nov 2025, 759 one-month ATM straddles): IV 28.9% vs 27.8%
  realised; buying loses 5% of premium, wins 38%; IV/RV ratio does not sort outcomes; one straddle ~$925.

Conclusion: no credible edge after costs; not plugged into the paper trader. Timed short vol is the near miss
(real timing value, no proven edge over SPY, and UK retail access to SVXY unconfirmed).

### 14-vol round 2: earnings split, peer groups, sector fear and account simulation (2 Dec 2026)

`research/volarb/5_round2.py` (30 signals) and `6_account_sim.py`. Real earnings dates: SEC 8-K item 2.02 filing
dates for 515 current S&P 500 / Nasdaq 100 names, 2015 to Aug 2025 (project files
reference-data/earnings_dates_2015_2025.csv, from github AlbertPerez7/stocks-earnings-dates); delisted names use a
3-sigma, double-volume day as the stand-in. 694 stocks incl. delisted, 0.1% a side, periods 2016-2020 / 2021-Jul 2025.
Peers = same sector and same size third (value traded).

Per trade (net, and edge over the average stock bought the same day):
- Drop 8% in 5 days, no earnings behind or due: 5d +0.44% / +1.00% (edge +0.35 / +0.36); with earnings -0.18% / +0.39%
  (edge -0.08 / -0.03). The earnings split is worth about half a point.
- 8% behind sector-and-size peers, no earnings: 5d +1.69% / +0.47% (edge fades from +1.30 to +0.37).
- Own vol 2x peers (stock-specific shock) + 8% behind peers: edge ~0 / +0.3. Sector vol 2x: no edge beyond market fear.
- Fear day (VIX > VIX3M) + drop 8%, no earnings: 5d +0.54% / +3.13%.
- Squeeze breakout, 20-day highs, VIX 20% above average, earnings run-up, post-earnings jumps and falls: no edge.

£1,000 account, 3 slots, IBKR $0.35 minimum, 60 random-pick runs (median yearly return, 2016-20 / 2021-Jul25; SPY 15.6% / 14.1%):
- No-earnings dip, 10d: -4.9% / +8.4%, worst fall -75% / -50%; beats random stocks on the same days in 17% / 58% of runs.
- Behind peers, 10d: +12.8% / +8.6%, worst fall -62% / -58%; beats random in 72% / 63%.
- Fear day dip, 5d: +1.3% / +10.7%, worst fall -53% / -20%, 23 / 12 trades a year; beats random in 93% / 93%.
- $1 minimum fee turns every frequent rule negative.

Conclusion: the pooled per-trade averages pass the +0.5% mark, but they are carried by days when hundreds of stocks
signal at once; a three-slot account does not capture them, loses to SPY in both periods and falls 50%+.
No rule goes to paper trading. Useful as filters for the bot: skip dips with earnings behind or due.

(Round 2 figures above are after a fix: the earnings stand-in for delisted names is no longer used for days ahead.)

### 14-vol round 3: day trading, same day to 3-day holds (2 Dec 2026)

`7_intraday_features.py` (prices at 9:35, 9:45, 10:00, 10:30, 11:30, 13:00, 15:00 from the 5-min archive),
`8_daytrade.py` (17 signals x 8 entry times x 4 exits = 680 cells), `9_daytrade_sim.py`, `10_earnings_winner_checks.py`.
694 stocks, 0.2% round trip (IBKR Tiered), 2016-2020 / 2021-Jul 2025, day-averaged net per trade.

- Same-day exits: every dip, peer-gap, VWAP and range-spike rule is about zero before costs, -0.1% to -0.7% after.
- Intraday peer gaps (3-5% behind peers at 10:00): -0.2% to -0.7% at every hold; no bounce inside 3 days.
- Earnings winners (gapped up 3%+ on earnings, above the open at 10:00, sold 3 days later): +0.51% / +0.49% day-averaged,
  +0.33% / +0.38% pooled (1,911 trades); account sim 18.5% / 18.5% a year, worst fall -22% / -18%.
  Broken by point-in-time membership: S&P members at the time -0.06% / +0.26%, not-yet-members +1.27% (the earnings
  file lists today's members only). +0.2% worse fills: +0.13% / +0.18%. 2019, 2020, 2021, 2024 flat.
- First pass had a look-ahead (stand-in earnings flag used the same day's close); fixed. "5% behind peers at the open,
  sold same day" went from +0.9% to -0.4%.

Conclusion: no day-trading rule passes. Earnings drift is the most consistent effect (0.1-0.4% a trade) but below the mark.

### 14-vol round 4: daily volatility state as the switch for the stat arb bounce (2 Dec 2026)

`11_daily_vol_statarb.py` (768 cells), `6_account_sim.py` (now takes rule/hold arguments), `12_vol_switch.py`.
Universe: S&P 500 members on the day (point-in-time), 2016-2020 / 2021-Jul 2025, IBKR Tiered, 0.2% round trip.
Stat arb signal (from 14c): 5-day move 2+ sd behind same-sector, similar-size peers, no earnings behind (5 days) or due (3 days).

- Day-averaged net per trade, 5-day hold, by VIX at the signal: under 15 +0.01% / +0.12%; 15-20 +0.40% / -0.10%;
  20-25 +0.59% / +0.19%; 25-30 +0.71% / -0.08%; over 30 +1.63% / +2.21% (edge over random stock +1.52 / +0.72, t 2.8 / 2.0).
  3-day hold over 30: +0.47% / +1.15%. Any day: 3d +0.02% / +0.03%, 5d +0.31% / +0.15%.
- 1-day drops of 2.5 or 4 sd behind peers, range position and wide-range days: no bounce within 3 days.
- Account, 3 slots, next-open entry, VIX over 30, 5-day hold: cash between trades +3.4% / +9.0% a year, worst fall -45% / -17%,
  12 trades a year, average trade +1.5% / +2.3%, beats random same-day picks in 73% / 100% of runs.
  SPY between trades: +15.8% / +18.0% (SPY +15.3% / +13.9%), worst fall -48% / -26% (SPY -34% / -24%); random stocks instead: +13.6% / +10.8%.
- VIX >= 30 on 152 days since mid-2016: 2018 5, 2020 80, 2021 6, 2022 48, 2024 1, 2025 12.
- Daily regime series: project files reference-data/volatility_regime_daily.csv (calm / elevated / stress / panic).

Conclusion: the first rule to clear +0.5% a trade after fees in both periods and beat random picks, but rare, episodic and
needing a 5-day hold. Candidate for a paper sleeve; James to decide.

### 14-vol round 5: exits for the VIX-over-30 bounce rule (2 Dec 2026)

`13_exits.py`, `out_exits.csv`. 22 exits; next-open entry; targets/stops on daily high/low, stop first if both touched.
Day-averaged net per trade and cash-core account %/yr, 2016-20 / 2021-Jul25:
hold 3d +0.42 / +0.92 (1.1 / 5.0); hold 5d +1.59 / +1.98 (4.5 / 9.0); hold 10d +2.48 / +3.21 (5.9 / 14.5);
3-5 days by score +0.69 / +1.50; sell within 1 sd of peers -0.37 / +0.45; sell level with peers (max 10d) +0.57 / +1.44;
target +5% +0.31 / +1.33; stop -8% +1.27 / +1.73; +5%/-5% +0.31 / +0.72; +3%/-3% in 3 days -0.54 / -0.06;
trailing 8% (max 10d) +2.08 / +2.07 (4.8 / 9.3).
Conclusion: time exits win; targets and score-recovery exits sell the rebound early; only a wide trailing stop matches a fixed hold.
Pooled (per-trade) averages for 2016-20 are negative for every exit (-0.2% to -2.5%): March 2020 signals dominate the count.
Stat arb thread cross-check (its 14g): VIX 30+ switch about level with SPY, a few points over random picks.

### 14-vol round 6: volatility scoring systems for intraday trades (2 Dec 2026)

`14_score_table.py` (8M rows: S&P members x 7 times a day, 22 volatility measures, 3 horizons), `15_scores.py`, `out_scores.csv`.
Four scores: points-bounce, points-momentum, weighted (ridge), pattern-learning (LightGBM). Fitted 2016-2020, tested untouched 2021-Jul 2025.
Picks: top 1%, top 0.1%, best 3 at each time (21/day), best 3 of the day. Cost 0.2% round trip.

- Untouched, after costs per trade: every system and horizon between -0.10% and -0.56% for best-3 picks; before costs -0.36% to +0.09%.
- Best: weighted, best 3 of the day held to the close: +0.09% before, -0.11% after, edge over random +0.21 (t 3.9). Real but fee-sized.
- Momentum points score is significantly worse than random (t -3 to -7).
- LightGBM stopped after 2-5 trees and used almost only VIX level, 5-day VIX change and term structure: market state, no stock-level signal.
- Fitted-period results (weighted to close top 1% +1.1%) vanish out of sample (-0.2%).

Conclusion: FAIL. No volatility score produces an intraday edge after fees; consistent with rounds 3-5 (edge is rare, market-wide, multi-day).
