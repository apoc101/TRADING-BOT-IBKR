# Post-day analysis, 2026-12-29

Written 30 Dec 2026 01:29 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 5 week(s). Too early to judge (5 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |
| 2026-12-14 | 0 | $+0.00 | +0.00% |
| 2026-12-21 | 0 | $+0.00 | +0.00% |
| 2026-12-28 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 5 week(s). Too early to judge (5 of 8 weeks).
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 0 reclaim signal(s) recorded today, 18 in all.
- Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
- RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)
- RESEARCH PROPOSAL (awaiting James): smallcap_fade_short_book small, +5.96%/trade on 535 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_book main, +2.27%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v2 main, +2.28%/trade on 2474 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_book small, +2.27%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v2 small, +2.28%/trade on 2474 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v5 main, +2.32%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v7 main, +2.39%/trade on 2253 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v12 main, +2.34%/trade on 2742 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v13 main, +2.35%/trade on 2650 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v13 small, +2.35%/trade on 2650 test trades
- SHADOW: new setups tonight (records only, not traded): reverse_split_short FFAI, JEM, SES
- SWITCHER (records only): conditions VIX <20, S&P trend up, movers cold; 10 of 24 strategies on; 3 pick(s) lined up for the next open: FFAI short (reverse_split_short small), JEM short (reverse_split_short small), SES short (reverse_split_short small).
- SWITCHER account: £2,015 on £2,000 paid in (+15 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 25 open, 30 closed at -0.90% a trade.
- SWITCHER 10-slot account (recorded only): £1,915 (-85 since 4 Dec), 8 of 10 slots in use, against £2,015 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-21', '2026-12-25']; indexes SPY 0.0176521, QQQ 0.00608827, IWM 0.0047225; moves with no news 58%
- DAILY REVIEW: 3 near-miss signal(s) on 2026-12-29: FFAI, JEM, SES
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, own_history big movers before (5%+): -6.7% d5 vs -2.2% for the type (630 events); offering, price under $5: -6.5% d5 vs -2.2% for the type (1178 events); offering, size under $300m: -6.3% d5 vs -2.2% for the type (1139 events)
- SIGNALS (research loop, records only): 88 new signal(s) on the 2026-12-29 close from 16 idea(s), 3 from ideas that passed or nearly passed; 4461 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is overnight_momentum_long main at +9.46% a trade over 24 closed (15 wins) [FAIL].
- BOOK RISK (records only): the forward-test account is over name NOV 10.03% (cap 10%).
- SITUATIONS: held or set up today and in a named event: FFAI (halt_reopen), JEM (halt_reopen), SES (reverse_split), NOV (earnings).
- 2026-12-25: signals not recorded (no scores, or the day's bars are not complete)

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 26 of 25
- Live signals seen by the bot: 0, bought 0
- Problems: none

## The whole pipeline

Nothing needs your attention from the other bots.

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 0 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | 0 fills today costing $0.00 against the quote. All 2 fills: +0.128% against the mid, +0.000% beyond the bid or ask, stops slipped n/a% |
| Overseer | 31 of 31 checks clear |


## News lab: what prices did after each kind of news

41144 of 42371 stored signals measured over 18 day(s) from 2026-12-03; 18901 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 7122 | -0.07% | -0.21% (6927) | -0.88% (5833) | 44% | 0.28% | yes |
| other news | 1254 | -0.12% | -0.37% (1227) | -1.03% (1083) | 42% | 0.28% | yes |
| insider sell | 1233 | -0.19% | -0.40% (1195) | -0.90% (979) | 43% | 0.28% | yes |
| sec 8k | 865 | -0.17% | -0.35% (842) | -1.07% (717) | 41% | 0.28% | yes |
| legal | 404 | +0.09% | -0.04% (384) | -0.11% (271) | 47% | 0.28% | yes |
| sec 6k | 329 | -0.00% | -0.09% (312) | -0.83% (245) | 50% | 0.28% | yes |
| 8 k 5.02 | 293 | -0.36% | -0.44% (289) | -1.39% (248) | 39% | 0.28% | yes |
| 8 k 7.01 | 272 | -0.02% | -0.17% (269) | -1.40% (237) | 41% | 0.28% | yes |
| 8 k 8.01 | 247 | +0.29% | +0.02% (238) | -0.03% (203) | 46% | 0.28% | yes |
| insider buy | 158 | +0.00% | -0.34% (154) | -1.40% (132) | 43% | 0.28% | yes |
| dividend | 145 | -0.16% | -0.41% (145) | -1.54% (139) | 38% | 0.28% | yes |
| product launch | 133 | -0.24% | -0.33% (131) | -2.12% (129) | 47% | 0.28% | yes |
| 8 k 1.01 | 121 | -0.28% | -0.35% (116) | -0.25% (90) | 41% | 0.28% | yes |
| merger acquisition | 119 | -0.39% | -0.53% (119) | -1.71% (95) | 41% | 0.28% | yes |
| investor event | 104 | +0.15% | +0.01% (88) | -1.27% (61) | 47% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 11789 | -0.19% | +2.79% (11440) | +3.52% (9553) | 44% | 0.56% | yes |
| other news | 2969 | -0.35% | +5.43% (2893) | +20.23% (2487) | 43% | 0.91% | yes |
| sec 8k | 2501 | -0.62% | +7.69% (2397) | +17.50% (1964) | 41% | 1.07% | yes |
| insider sell | 1894 | -0.22% | -0.39% (1838) | +1.44% (1530) | 43% | 0.36% | yes |
| mover 10% | 1425 | -0.03% | +3.79% (1335) | +27.27% (989) | 39% | 1.58% | yes |
| sec 6k | 1389 | -0.36% | +32.10% (1315) | +60.07% (1063) | 46% | 1.38% | yes |
| mover 25% | 884 | -0.34% | +5.27% (821) | +28.83% (635) | 37% | 1.57% | yes |
| legal | 816 | -0.16% | -0.54% (780) | -0.78% (571) | 45% | 0.74% | yes |
| 8 k 7.01 | 746 | -0.89% | +31.31% (723) | +35.20% (599) | 41% | 1.04% | yes |
| insider buy | 743 | +0.37% | +0.42% (722) | -0.42% (619) | 47% | 0.70% | yes |
| 8 k 8.01 | 724 | -0.59% | -0.44% (698) | +23.54% (572) | 42% | 0.90% | yes |
| 8 k 5.02 | 657 | -0.99% | -1.68% (630) | -3.00% (517) | 39% | 0.78% | yes |
| offering | 467 | -1.22% | +54.95% (444) | +90.61% (366) | 38% | 1.98% | yes |
| 8 k 1.01 | 461 | -0.79% | -1.33% (436) | +1.39% (329) | 41% | 1.20% | yes |
| volatility pause | 372 | -0.43% | -5.31% (352) | -9.11% (285) | 38% | 0.65% | yes |

By market mood (next day, against SPY): market up over 5 days +11.65% over 14351 events; market down over 5 days +2.46% over 25354 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 704. Last publish 2026-12-29.

| Proposal | Tier | Test trades | Net/trade | Status |
|---|---|---|---|---|
| smallcap_fade_short_book | small | 535 | +5.96% | awaiting James |
| strategy_switch_book | main | 2612 | +2.27% | awaiting James |
| strategy_switch_v2 | main | 2474 | +2.28% | awaiting James |
| strategy_switch_book | small | 2612 | +2.27% | awaiting James |
| strategy_switch_v2 | small | 2474 | +2.28% | awaiting James |
| strategy_switch_v5 | main | 2612 | +2.32% | awaiting James |
| strategy_switch_v7 | main | 2253 | +2.39% | awaiting James |
| strategy_switch_v12 | main | 2742 | +2.34% | awaiting James |
| strategy_switch_v13 | main | 2650 | +2.35% | awaiting James |
| strategy_switch_v13 | small | 2650 | +2.35% | awaiting James |

Near misses followed on new data (records only):

| Idea | Tier | Backtest net/trade | New trades closed | New net/trade | Signals today |
|---|---|---|---|---|---|
| accounts_event_long_book | main | +2.52% | 1 | +3.38% | 0 |
| book_to_market_long | main | +2.93% | 0 |  | 0 |
| buyback_shrink_long | small | +1.55% | 0 |  | 0 |
| crash_drift_short | small | +0.52% | 0 |  | 0 |
| crash_odds_short | main | +8.35% | 0 |  | 0 |
| crash_odds_short | small | +3.91% | 0 |  | 0 |
| daytime_reversal_short | small | -1.22% | 0 |  | 0 |
| deadcat_short | small | +4.13% | 1 | -45.69% | 0 |
| earnings_acceleration_long | small | +1.22% | 0 |  | 0 |
| ext_volume_gap_fade_short | small | +5.84% | 2 | -0.73% | 0 |
| foreign_ipo_short | small | +21.81% | 0 |  | 0 |
| gap_hold_follow_long | main | +4.68% | 0 |  | 0 |
| gap_hold_long | main | +3.13% | 0 |  | 0 |
| lottery_short | small | +2.42% | 0 |  | 0 |
| offering_gapdown_short | main | +2.24% | 0 |  | 0 |
| pr_pump_fade_short | small | +2.40% | 0 |  | 0 |
| registration_spike_short | main | +10.31% | 0 |  | 0 |
| revenue_inflection_long | main | +3.72% | 0 |  | 0 |
| revenue_inflection_long | small | +2.86% | 0 |  | 0 |
| reverse_split_short | small | +8.31% | 4 | +29.79% | 0 |
| short_into_rally_short | main | +2.28% | 2 | +2.60% | 0 |
| smooth_momentum_long | main | +1.56% | 0 |  | 0 |
| smooth_momentum_long | small | +1.89% | 0 |  | 0 |
| tax_momentum_long | main | +2.76% | 0 |  | 0 |
| tax_momentum_long | small | +1.68% | 0 |  | 0 |
| smallcap_fade_short_book | small | +5.96% | 8 | +8.92% | 0 |
| strategy_switch_book | main | +2.27% | 24 | -1.52% | 0 |
| strategy_switch_book | small | +2.27% | 24 | -1.52% | 0 |
| strategy_switch_v12 | main | +2.34% | 25 | +0.25% | 0 |
| strategy_switch_v13 | main | +2.35% | 22 | +0.07% | 0 |
| strategy_switch_v13 | small | +2.35% | 22 | +0.07% | 0 |
| strategy_switch_v2 | main | +2.28% | 24 | -1.52% | 0 |
| strategy_switch_v2 | small | +2.28% | 24 | -1.52% | 0 |
| strategy_switch_v5 | main | +2.32% | 24 | -1.07% | 0 |
| strategy_switch_v7 | main | +2.39% | 23 | -5.76% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-29: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | JBL, MBX, WOLF | - |
| reverse_split_short | small | short | 2 | +48.52% | 2 | +8.31% | FFAI, JEM, SES, SMX | FFAI, JEM, SES |
| deadcat_short | small | short | 0 | - | 0 | +4.13% | - | - |

Waiting: news_insider_buy_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_insider_buy_dip_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); buyback_shrink_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_8k_dilution_short (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); ext_volume_gap_fade_short (ext_volume_gap_fade_short uses its own simulator and data, which the nightly step can't run yet).

## Weekly patterns (live daily review, suggestions only)

Week ['2026-12-21', '2026-12-25'].

- Indexes: SPY 0.0176521, QQQ 0.00608827, IWM 0.0047225, DIA 0.0185529, VIXY -0.0509485, TLT -0.00833953
- Breadth: 0.721078
- Biggest risers: 171
- Biggest fallers: 90
- By news tag: no news, filing/other news, contract/deal, insider/stake, m&a, fda/clinical
- By extension: {'ext_b': 'no data', 'movers': 139, 'avg day move': 0.2575150123277183, 'closed near high': 0.5251798561151079, 'next day long net (o2c)': -0.015449853710530943, 'next day close-to-close': -0.02159053051695672, 'n with next day': 106, 'up by Fri': 0.2949640287769784, 'history next day long net': -0.00914064975899759, 'history n': 52227}, {'ext_b': '50%+', 'movers': 13, 'avg day move': 0.2182603737271034, 'closed near high': 0.6923076923076923, 'next day long net (o2c)': -0.03569350675037436, 'next day close-to-close': -0.039131573722386175, 'n with next day': 12, 'up by Fri': 0.23076923076923078, 'history next day long net': -0.0042975862895831655, 'history n': 3841}, {'ext_b': '5-20%', 'movers': 12, 'avg day move': 0.137803177229876, 'closed near high': 0.75, 'next day long net (o2c)': -0.027334391799770617, 'next day close-to-close': -0.017494665562135317, 'n with next day': 8, 'up by Fri': 0.3333333333333333, 'history next day long net': -0.007159987455451952, 'history n': 19136}, {'ext_b': '20-50%', 'movers': 7, 'avg day move': 0.13349439882106326, 'closed near high': 0.8571428571428571, 'next day long net (o2c)': -0.037666809604936104, 'next day close-to-close': -0.040162530500218306, 'n with next day': 6, 'up by Fri': 0.14285714285714285, 'history next day long net': -0.0073077876159800895, 'history n': 9818}
- By chart shape: {'shape': 'intraday run', 'movers': 114, 'avg day move': 0.17958871908274582, 'closed near high': 0.7105263157894737, 'next day long net (o2c)': -0.008339063736416014, 'next day close-to-close': -0.013168744792903302, 'n with next day': 86, 'up by Fri': 0.2982456140350877, 'history next day long net': -0.008467793469077778, 'history n': 58658}, {'shape': 'gap & go', 'movers': 45, 'avg day move': 0.3758744138075572, 'closed near high': 0.35555555555555557, 'next day long net (o2c)': -0.049059026823720556, 'next day close-to-close': -0.05185623038279291, 'n with next day': 38, 'up by Fri': 0.2222222222222222, 'history next day long net': -0.0074086308090129055, 'history n': 26200}, {'shape': 'gap & fade', 'movers': 12, 'avg day move': 0.31938399114483657, 'closed near high': 0.0, 'next day long net (o2c)': 0.008839991785575535, 'next day close-to-close': -0.004507352528578035, 'n with next day': 8, 'up by Fri': 0.4166666666666667, 'history next day long net': -0.00931046078269501, 'history n': 5291}
- Share the crawler flagged: 0.415205
- Crawler lead, median minutes: 162.562
- Moves with no news: 0.584795
- Themes: halper, sadeh, acquired, commitment, campus, materials

Nightly (2026-12-29): 88 new signals, 162 closed, 1407 open, 976 closed in total.

Ideas sent to the research loop so far: 9.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-29 close. Conditions: VIX <20, S&P trend up, movers cold (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,015 on £2,000 paid in, +15 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £1,915, -85 since 4 Dec, 8 of 10 slots in use, 4 closed.

Full record (every pick, no cap): started with 27 positions; 25 open, 30 closed at -0.90% a trade (15 wins); picks made live: 28, closed 9 at -5.10%.

Picks for the next open: FFAI short from reverse_split_short small (expected +3.25%); JEM short from reverse_split_short small (expected +3.25%); SES short from reverse_split_short small (expected +3.25%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| DD | buy | first_new_high_long main | 2026-11-04 | -0.99% | 2 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | -0.63% | 4 |  |
| SMX | short | reverse_split_short small | 2026-12-29 | +0.12% | 4 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -8.76% | 6 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -18.25% | 6 | yes |
| ABVX | buy | tax_loss_rebound_long main | 2026-12-24 | -4.43% | 7 |  |
| ADBE | buy | tax_loss_rebound_long main | 2026-12-24 | -0.90% | 7 |  |
| ALB | buy | tax_loss_rebound_long main | 2026-12-24 | +0.33% | 7 |  |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | +7.60% | 7 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | +10.39% | 8 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -2.81% | 8 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -6.55% | 8 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | +1.10% | 9 |  |
| WOR | buy | gap_hold_long small | 2026-12-17 | +2.20% | 12 | yes |
| MLKN | buy | new_low_capitulation_long small | 2026-12-18 | +5.78% | 13 |  |
| PWP | buy | new_low_capitulation_long small | 2026-12-18 | -7.50% | 13 |  |
| MLYS | buy | new_low_capitulation_long small | 2026-12-21 | -9.83% | 14 |  |
| NOV | buy | insider_buyback_book_long main | 2026-12-22 | +0.62% | 15 | yes |
| CGEM | buy | new_low_capitulation_long small | 2026-12-23 | -4.24% | 16 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | +0.10% | 17 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +33.65% | 20 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -5.37% | 20 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -8.60% | 33 |  |
| BEP | buy | first_new_high_long main | 2026-12-21 | +1.84% | 34 |  |
| CSCO | buy | first_new_high_long main | 2026-12-21 | +3.47% | 34 |  |

Not computed by the bot yet: crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: buyback_shrink_long 3 at -10.75%; crash_odds_short 4 at +3.59%; deadcat_short 4 at -11.14%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 3 at +7.10%; gap_hold_long 4 at -1.02%; new_low_capitulation_long 5 at +5.69%; reverse_split_short 5 at -0.14%; squeeze_short_live_rule 1 at -24.62%.

## News-type tracker (how stocks move after each kind of news; descriptive)

210,662 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 83290 | +0.02% | -0.08% | -0.12% | -0.71% |
| earnings | 25638 | -0.02% | -0.10% | -0.12% | -0.69% |
| contract/deal | 21230 | +0.25% | +0.08% | -0.18% | -0.78% |
| m&a | 9229 | +0.35% | +0.01% | -0.28% | -1.20% |
| analyst up | 8579 | +0.67% | +0.66% | -0.07% | -0.31% |
| ai/tech theme | 7792 | +0.21% | -0.05% | -0.20% | -1.08% |
| fda/clinical | 6118 | +0.08% | -0.31% | -0.30% | -1.21% |
| guidance up | 5722 | +0.30% | +0.36% | -0.08% | -0.22% |
| legal | 4473 | -0.15% | -0.19% | +0.02% | -0.21% |
| offering | 4423 | -1.19% | -1.56% | -0.80% | -2.23% |
| buyback/dividend | 4024 | +0.33% | +0.32% | -0.07% | -0.45% |
| analyst down | 3805 | -0.86% | -0.84% | -0.08% | -0.03% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, own_history big movers before (5%+): -6.70% (x_d5) vs -2.23% for the type, 630 events
- offering, price under $5: -6.52% (x_d5) vs -2.23% for the type, 1178 events
- offering, size under $300m: -6.34% (x_d5) vs -2.23% for the type, 1139 events
- ai/tech theme, price under $5: -4.76% (x_d5) vs -1.08% for the type, 1584 events
- offering, run_up_20d down 15%+: -5.93% (x_d5) vs -2.28% for the type, 829 events
- ai/tech theme, size under $300m: -4.62% (x_d5) vs -1.05% for the type, 1340 events
- ai/tech theme, traded_value under $3m/day: -4.38% (x_d5) vs -1.08% for the type, 1561 events
- ai/tech theme, own_history big movers before (5%+): -4.33% (x_d5) vs -1.08% for the type, 885 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-29 close: 88 new, 4461 open, 355 closed today, 3576 closed in the last 45 days.

New signals (entered at the next open if an idea were live): FFAI short (reverse_split_short small, FAIL, near miss); JEM short (reverse_split_short small, FAIL, near miss); SES short (reverse_split_short small, FAIL, near miss); MPTI long (coil_breakout_long small, FAIL); CUZ long (dividend_month_long main, FAIL); DGX long (dividend_month_long main, FAIL); GL long (dividend_month_long main, FAIL); LEN long (dividend_month_long main, FAIL); MRP long (dividend_month_long main, FAIL); OGE long (dividend_month_long main, FAIL); WERN long (dividend_month_long main, FAIL); ZBH long (dividend_month_long main, FAIL); TEN short (dividend_stop_short small, FAIL); AGNC long (earnings_premium_long main, FAIL); ALLY long (earnings_premium_long main, FAIL); AUB long (earnings_premium_long main, FAIL); BOKF long (earnings_premium_long main, FAIL); CBSH long (earnings_premium_long main, FAIL); CCBG long (earnings_premium_long small, FAIL); CCK long (earnings_premium_long main, FAIL); DCOM long (earnings_premium_long small, FAIL); EFX long (earnings_premium_long main, FAIL); FNB long (earnings_premium_long main, FAIL); GE long (earnings_premium_long main, FAIL); GM long (earnings_premium_long main, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| overnight_momentum_long | main | FAIL | 0 | 18 | 24 | +9.46% | 15 |
| trend_factor_long | small | FAIL | 0 | 0 | 10 | +5.46% | 5 |
| dilution_short | small | FAIL | 0 | 0 | 23 | +4.84% | 16 |
| inplay_crash_short | small | FAIL | 0 | 0 | 13 | +4.83% | 8 |
| theme_laggard_long | small | FAIL | 0 | 0 | 139 | +4.77% | 89 |
| turn_of_month_momentum_long | small | FAIL | 0 | 14 | 30 | +4.40% | 16 |
| rs_crash_day_long | small | FAIL | 0 | 0 | 16 | +4.30% | 10 |
| leader_shock_long | main | FAIL | 0 | 1 | 15 | +3.84% | 9 |
| intraday_reversal_long | small | FAIL | 0 | 73 | 58 | +3.59% | 26 |
| same_month_seasonality_long | main | FAIL | 0 | 0 | 10 | +3.48% | 6 |
| theme_laggard_long | main | FAIL | 0 | 0 | 361 | +3.25% | 230 |
| follow_through_long | small | FAIL | 0 | 0 | 54 | +3.20% | 28 |
| newsless_reversal_long | main | FAIL | 0 | 54 | 137 | +3.11% | 77 |
| short_capitulation_long | small | FAIL | 1 | 12 | 30 | +3.04% | 18 |
| results_volume_long | main | FAIL | 0 | 14 | 20 | +2.88% | 11 |
| close_location_long | small | FAIL | 0 | 51 | 60 | +2.75% | 29 |
| dilution_short | main | FAIL | 0 | 0 | 10 | +2.72% | 6 |
| leader_pullback_long | main | FAIL | 0 | 19 | 18 | +2.32% | 9 |
| washout_long | main | FAIL | 12 | 332 | 150 | +2.09% | 72 |
| dtc_short | main | FAIL | 0 | 0 | 30 | +2.06% | 20 |
| turn_of_month_momentum_long | main | FAIL | 0 | 19 | 30 | +2.04% | 18 |
| newsless_reversal_long | small | FAIL | 0 | 49 | 138 | +1.91% | 73 |
| short_capitulation_long | main | FAIL | 0 | 9 | 41 | +1.77% | 25 |
| inplay_crash_short | main | FAIL | 0 | 0 | 10 | +1.54% | 3 |
| post_exdiv_rebound_long | small | FAIL | 0 | 1 | 10 | +1.32% | 6 |
| bear_market_leader_long | small | FAIL | 0 | 43 | 10 | +1.26% | 4 |
| intraday_reversal_long | main | FAIL | 0 | 73 | 67 | +1.16% | 29 |
| new_low_capitulation_long | main | FAIL | 0 | 1 | 18 | +1.06% | 7 |
| dividend_capture_long | small | FAIL | 0 | 1 | 11 | +0.97% | 6 |
| dtc_short | small | FAIL | 0 | 0 | 30 | +0.65% | 17 |

## Situations and book risk (records only)

139 stocks labelled on 2026-12-29; market cell <20|up|cold. halt_reopen 9, offering 3, reverse_split 1, earnings 2, news_gap_up 4, no_news_gap_up 7, no_news_gap_down 2, news_mover_up 6, news_mover_down 5, no_news_mover_up 29, no_news_mover_down 16, news_no_move 8, quiet 47.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| FFAI | setup | reverse_split_short | halt_reopen | ai/tech theme | down 10-15% | bear |
| JEM | setup | reverse_split_short | halt_reopen | no news | up 15%+ | bear |
| SES | setup | reverse_split_short | reverse_split | reverse split | up 10-15% | mixed |
| NOV | forward_book | insider_buyback_book_long | earnings | earnings |  |  |
| AUGO | forward_book | insider_buyback_book_long | news_no_move | filing/other news |  |  |
| BEP | forward_book | first_new_high_long | news_no_move | filing/other news |  |  |
| CSCO | forward_book | first_new_high_long | news_no_move | filing/other news | up 0-5% |  |
| MLYS | forward_book | new_low_capitulation_long | news_no_move | fda/clinical |  |  |
| RETO | forward_book | reverse_split_short | news_no_move | filing/other news |  |  |

- forward_account: 5 positions, long 26.67%, short 0%. Over: name NOV 10.03% against a cap of 10%.
- forward_all: 25 positions, long 120.0%, short 5.0%. Over: gross 125.0% against a cap of 100%; long 120.0% against a cap of 80%.

Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on.

## Signal ledger: 18 reclaim signals recorded over 8 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

No reclaim signals today.

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 16 | +0.34% | 56% | -0.17% | +0.51 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 18 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

**Is the live rule still behaving like its history?** Too few: 1 live shadow signals of the current rule; judging needs 20. History +0.11% a trade after costs over 199 trades.

**Has re-tuning ever helped?** Picking the best setting each year from earlier years only made -0.04% a trade (2675 trades) against +0.13% (164 trades) for simply keeping the current rule. Re-tuning did NOT help, so no change can be proposed.

| Year | Setting picked from earlier years | Its trades | Its result | Current rule trades | Current rule result |
|---|---|---|---|---|---|
| 2019 | score 0+, ratchet exit, buy bars 4-22 | 67 | -0.17% | 3 | -1.88% |
| 2020 | score 0+, ratchet exit, buy bars 4-22 | 2371 | -0.07% | 30 | -0.10% |
| 2021 | score 0+, ratchet exit, buy bars 4-14 | 120 | +0.58% | 27 | +0.72% |
| 2022 | score 60+, close exit, buy bars 4-14 | 8 | -0.41% | 9 | +0.58% |
| 2023 | score 60+, close exit, buy bars 4-14 | 5 | -0.02% | 5 | -0.45% |
| 2024 | score 60+, close exit, buy bars 4-14 | 18 | +0.75% | 8 | +0.47% |
| 2025 | score 60+, close exit, buy bars 4-14 | 37 | -0.11% | 19 | +0.10% |
| 2026 | score 60+, close exit, buy bars 8-14 | 49 | +0.02% | 63 | +0.04% |

**Best challenger** (found without looking at the last 24 months): score 60+, close exit, buy bars 4-14.
On the unseen months from 2024-12-18: challenger +0.06% over 103 trades, current rule +0.05% over 82.

| Guard rail | Passed | Detail |
|---|---|---|
| enough history trades | yes | 210 (need 150) |
| enough holdout trades | yes | 103 (need 60) |
| profitable after costs in holdout | yes | 0.06% a trade |
| beats current rule by enough | NO | 0.06% vs 0.053% (need +0.1 pts) |
| probably not luck | NO | 51% (need 90%) |
| wins most recent years | yes | 2 of last 3 (need 2) |
| re-tuning has helped before | NO | walk-forward pick -0.042% vs current 0.134% |

**No change proposed.** The rules stay as they are.

**What lines up with results?** (90% range for the rank link; a range that crosses zero is no evidence)

| Feature | Data | Signals | Link | Range | Reading |
|---|---|---|---|---|---|
| score | 10-year history | 4672 | -0.030 | -0.055 to -0.008 | linked (lower is better) |
| buy_bar | 10-year history | 4672 | -0.116 | -0.138 to -0.093 | linked (lower is better) |

Waiting for more live signals (18 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (17 shadow signals with full features; the model starts at 300).
