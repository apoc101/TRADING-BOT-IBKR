# Post-day analysis, 2026-12-22

Written 23 Dec 2026 00:41 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 4 week(s). Too early to judge (4 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |
| 2026-12-14 | 0 | $+0.00 | +0.00% |
| 2026-12-21 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 4 week(s). Too early to judge (4 of 8 weeks).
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
- SWITCHER (records only): conditions VIX <20, S&P trend down, movers normal; 13 of 24 strategies on; 1 pick(s) lined up for the next open: CGEM buy (new_low_capitulation_long small).
- SWITCHER account: £2,015 on £2,000 paid in (+15 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 28 open, 22 closed at -0.20% a trade.
- SWITCHER 10-slot account (recorded only): £1,946 (-54 since 4 Dec), 10 of 10 slots in use, against £2,015 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-14', '2026-12-18']; indexes SPY 0.0346942, QQQ 0.0582762, IWM 0.0176208; moves with no news 64%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-22: CGEM
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, size under $300m: -6.1% d5 vs -2.0% for the type (1039 events); offering, own_history big movers before (5%+): -6.1% d5 vs -2.0% for the type (570 events); offering, price under $5: -6.1% d5 vs -2.0% for the type (1078 events)
- SIGNALS (research loop, records only): 35 new signal(s) on the 2026-12-22 close from 14 idea(s), 1 from ideas that passed or nearly passed; 4936 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is overnight_momentum_long main at +7.62% a trade over 20 closed (11 wins) [FAIL].
- BOOK RISK (records only): the forward-test account is over name NOV 10.03% (cap 10%).
- SITUATIONS: held or set up today and in a named event: SF (earnings).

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
| Executor (fill quality) | 0 fills today costing $0.00 against the quote. All 1 fills: n/a% against the mid, n/a% beyond the bid or ask, stops slipped n/a% |
| Overseer | 30 of 30 checks clear |


## News lab: what prices did after each kind of news

34973 of 35922 stored signals measured over 14 day(s) from 2026-12-03; 16391 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 6205 | -0.07% | -0.21% (5833) | -1.06% (3710) | 44% | 0.28% | yes |
| other news | 1146 | -0.12% | -0.33% (1083) | -1.24% (716) | 43% | 0.28% | yes |
| insider sell | 1050 | -0.19% | -0.35% (979) | -0.38% (559) | 43% | 0.28% | yes |
| sec 8k | 762 | -0.15% | -0.27% (717) | -1.12% (435) | 42% | 0.28% | yes |
| legal | 295 | +0.13% | +0.06% (271) | +0.43% (174) | 45% | 0.28% | yes |
| sec 6k | 266 | -0.02% | -0.05% (245) | -1.03% (145) | 52% | 0.28% | yes |
| 8 k 5.02 | 261 | -0.36% | -0.35% (248) | -1.50% (158) | 40% | 0.28% | yes |
| 8 k 7.01 | 253 | +0.03% | -0.05% (237) | -2.18% (146) | 43% | 0.28% | yes |
| 8 k 8.01 | 216 | +0.33% | +0.03% (203) | +0.30% (139) | 47% | 0.28% | yes |
| insider buy | 142 | -0.07% | -0.37% (132) | -1.68% (81) | 41% | 0.28% | yes |
| dividend | 140 | -0.14% | -0.40% (139) | -1.75% (101) | 39% | 0.28% | yes |
| product launch | 129 | -0.24% | -0.31% (129) | -1.91% (100) | 47% | 0.28% | yes |
| merger acquisition | 106 | -0.43% | -0.44% (95) | -2.65% (47) | 44% | 0.28% | yes |
| 8 k 1.01 | 100 | -0.21% | -0.18% (90) | -0.74% (53) | 46% | 0.28% | yes |
| offering | 88 | -0.31% | +0.02% (82) | +1.88% (55) | 51% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 10157 | -0.20% | +1.65% (9563) | +0.45% (6290) | 44% | 0.52% | yes |
| other news | 2644 | -0.31% | +3.98% (2494) | +18.90% (1686) | 44% | 0.88% | yes |
| sec 8k | 2123 | -0.60% | +6.87% (1977) | +14.12% (1266) | 42% | 1.03% | yes |
| insider sell | 1627 | -0.22% | -0.35% (1532) | +3.13% (968) | 44% | 0.36% | yes |
| sec 6k | 1146 | -0.29% | +22.66% (1068) | +50.75% (696) | 48% | 1.31% | yes |
| mover 10% | 1062 | -0.02% | +1.19% (990) | +24.42% (704) | 39% | 1.57% | yes |
| mover 25% | 683 | +0.03% | +1.26% (638) | +29.39% (404) | 38% | 1.54% | yes |
| insider buy | 664 | +0.37% | +0.62% (619) | -1.47% (390) | 47% | 0.69% | yes |
| 8 k 7.01 | 654 | -0.75% | +29.03% (601) | +35.79% (402) | 42% | 0.98% | yes |
| 8 k 8.01 | 628 | -0.54% | -0.38% (577) | +4.79% (363) | 43% | 0.87% | yes |
| legal | 616 | -0.18% | -0.64% (571) | -0.77% (383) | 44% | 0.74% | yes |
| 8 k 5.02 | 561 | -0.98% | -1.71% (519) | -3.78% (335) | 40% | 0.78% | yes |
| offering | 393 | -1.06% | +19.01% (366) | +33.72% (241) | 39% | 1.82% | yes |
| 8 k 1.01 | 363 | -0.58% | -1.13% (332) | +3.15% (196) | 43% | 1.17% | yes |
| volatility pause | 308 | +0.43% | -4.46% (289) | -7.12% (201) | 38% | 0.66% | yes |

By market mood (next day, against SPY): market up over 5 days +11.34% over 7455 events; market down over 5 days +2.46% over 25354 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 660. Last publish 2026-12-22.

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
| accounts_event_long_book | main | +2.52% | 1 | +1.17% | 0 |
| book_to_market_long | main | +2.93% | 0 |  | 0 |
| buyback_shrink_long | small | +1.55% | 0 |  | 0 |
| crash_drift_short | small | +0.52% | 0 |  | 0 |
| crash_odds_short | main | +8.35% | 0 |  | 0 |
| crash_odds_short | small | +3.91% | 0 |  | 0 |
| daytime_reversal_short | small | -1.22% | 0 |  | 0 |
| deadcat_short | small | +4.13% | 0 |  | 0 |
| earnings_acceleration_long | small | +1.22% | 0 |  | 0 |
| ext_volume_gap_fade_short | small | +5.84% | 1 | -0.59% | 0 |
| foreign_ipo_short | small | +21.81% | 0 |  | 0 |
| gap_hold_follow_long | main | +4.68% | 0 |  | 0 |
| gap_hold_long | main | +3.13% | 0 |  | 0 |
| lottery_short | small | +2.42% | 0 |  | 0 |
| offering_gapdown_short | main | +2.24% | 0 |  | 0 |
| pr_pump_fade_short | small | +2.40% | 0 |  | 0 |
| registration_spike_short | main | +10.31% | 0 |  | 0 |
| revenue_inflection_long | main | +3.72% | 0 |  | 0 |
| revenue_inflection_long | small | +2.86% | 0 |  | 0 |
| reverse_split_short | small | +8.31% | 3 | +7.68% | 0 |
| short_into_rally_short | main | +2.28% | 0 |  | 0 |
| smooth_momentum_long | main | +1.56% | 0 |  | 0 |
| smooth_momentum_long | small | +1.89% | 0 |  | 0 |
| tax_momentum_long | main | +2.76% | 0 |  | 0 |
| tax_momentum_long | small | +1.68% | 0 |  | 0 |
| smallcap_fade_short_book | small | +5.96% | 6 | +0.89% | 0 |
| strategy_switch_book | main | +2.27% | 19 | -5.66% | 0 |
| strategy_switch_book | small | +2.27% | 19 | -5.66% | 0 |
| strategy_switch_v12 | main | +2.34% | 20 | -2.11% | 0 |
| strategy_switch_v13 | main | +2.35% | 17 | -4.00% | 0 |
| strategy_switch_v13 | small | +2.35% | 17 | -4.00% | 0 |
| strategy_switch_v2 | main | +2.28% | 16 | -6.60% | 0 |
| strategy_switch_v2 | small | +2.28% | 16 | -6.60% | 0 |
| strategy_switch_v5 | main | +2.32% | 19 | -4.88% | 0 |
| strategy_switch_v7 | main | +2.39% | 18 | -6.97% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-22: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | JBL, MBX, WOLF | - |
| reverse_split_short | small | short | 1 | +0.89% | 1 | +8.31% | RETO | - |
| deadcat_short | small | short | 0 | - | 0 | +4.13% | - | - |

Waiting: news_insider_buy_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_insider_buy_dip_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); buyback_shrink_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_8k_dilution_short (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); ext_volume_gap_fade_short (ext_volume_gap_fade_short uses its own simulator and data, which the nightly step can't run yet).

## Weekly patterns (live daily review, suggestions only)

Week ['2026-12-14', '2026-12-18'].

- Indexes: SPY 0.0346942, QQQ 0.0582762, IWM 0.0176208, DIA 0.0128202, VIXY -0.135021, TLT -0.013628
- Breadth: 0.542231
- Biggest risers: 502
- Biggest fallers: 164
- By news tag: no news, filing/other news, insider/stake, ai/tech theme, contract/deal, analyst
- By extension: {'ext_b': 'no data', 'movers': 329, 'avg day move': 0.243378021599881, 'closed near high': 0.7264437689969605, 'next day long net (o2c)': 0.009639172506360932, 'next day close-to-close': 0.002044146325999492, 'n with next day': 235, 'up by Fri': 0.3768996960486322, 'history next day long net': -0.009286141012049614, 'history n': 52007}, {'ext_b': '5-20%', 'movers': 94, 'avg day move': 0.1449543305301562, 'closed near high': 0.8829787234042553, 'next day long net (o2c)': 0.023336013469297527, 'next day close-to-close': 0.026442513933295386, 'n with next day': 94, 'up by Fri': 0.6808510638297872, 'history next day long net': -0.007296105636705346, 'history n': 19031}, {'ext_b': '20-50%', 'movers': 57, 'avg day move': 0.14310035446730734, 'closed near high': 0.8421052631578947, 'next day long net (o2c)': 0.004416844441584036, 'next day close-to-close': 0.009530290313524828, 'n with next day': 57, 'up by Fri': 0.6491228070175439, 'history next day long net': -0.0073866389912318735, 'history n': 9760}, {'ext_b': '50%+', 'movers': 20, 'avg day move': 0.15782833412070846, 'closed near high': 0.65, 'next day long net (o2c)': -0.013309649978107652, 'next day close-to-close': -0.001033225419174788, 'n with next day': 20, 'up by Fri': 0.7, 'history next day long net': -0.004227082488758383, 'history n': 3819}, {'ext_b': '<5%', 'movers': 2, 'avg day move': 0.11913709739329803, 'closed near high': 1.0, 'next day long net (o2c)': 0.08754685259081917, 'next day close-to-close': 0.14341534534683842, 'n with next day': 2, 'up by Fri': 1.0, 'history next day long net': -0.007308947496745634, 'history n': 5124}
- By chart shape: {'shape': 'intraday run', 'movers': 350, 'avg day move': 0.1666336337345044, 'closed near high': 0.8457142857142858, 'next day long net (o2c)': 0.005761931657286782, 'next day close-to-close': 0.0030068234805142487, 'n with next day': 269, 'up by Fri': 0.44285714285714284, 'history next day long net': -0.008559231287723556, 'history n': 58380}, {'shape': 'gap & go', 'movers': 138, 'avg day move': 0.28902019831097864, 'closed near high': 0.644927536231884, 'next day long net (o2c)': 0.026567736924331297, 'next day close-to-close': 0.03039324548570247, 'n with next day': 128, 'up by Fri': 0.6014492753623188, 'history next day long net': -0.0075647090695567095, 'history n': 26075}, {'shape': 'gap & fade', 'movers': 14, 'avg day move': 0.5030055774315155, 'closed near high': 0.0, 'next day long net (o2c)': -0.030107118020544422, 'next day close-to-close': -0.08398250108250056, 'n with next day': 11, 'up by Fri': 0.21428571428571427, 'history next day long net': -0.00956236889370551, 'history n': 5286}
- Share the crawler flagged: 0.364542
- Crawler lead, median minutes: 499.561
- Moves with no news: 0.635458
- Themes: machines, lost, rosenblatt, bloom, growing, seeks

Nightly (2026-12-22): 35 new signals, 122 closed, 1300 open, 511 closed in total.

Ideas sent to the research loop so far: 8.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-22 close. Conditions: VIX <20, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,015 on £2,000 paid in, +15 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £1,946, -54 since 4 Dec, 10 of 10 slots in use, 2 closed.

Full record (every pick, no cap): started with 27 positions; 28 open, 22 closed at -0.20% a trade (12 wins); picks made live: 23, closed 5 at -9.65%.

Picks for the next open: CGEM buy from new_low_capitulation_long small (expected +2.30%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| MEI | short | deadcat_short small | 2026-12-14 | -34.18% | 3 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -23.31% | 4 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -5.25% | 4 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -1.09% | 4 |  |
| RETO | short | reverse_split_short small | 2026-12-22 | +18.70% | 4 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +14.06% | 4 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -2.76% | 6 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | -0.80% | 8 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -6.11% | 10 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -13.03% | 10 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | +4.54% | 11 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | +2.87% | 12 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -1.51% | 12 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -7.03% | 12 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | -7.20% | 13 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | +1.64% | 13 |  |
| WOR | buy | gap_hold_long small | 2026-12-17 | +1.99% | 16 | yes |
| MLKN | buy | new_low_capitulation_long small | 2026-12-18 | +3.43% | 17 |  |
| PWP | buy | new_low_capitulation_long small | 2026-12-18 | -8.41% | 17 |  |
| WOLF | buy | gap_hold_long main | 2026-12-18 | -6.94% | 17 |  |
| MLYS | buy | new_low_capitulation_long small | 2026-12-21 | -8.71% | 18 |  |
| NOV | buy | insider_buyback_book_long main | 2026-12-22 | -0.17% | 19 | yes |
| SNY | buy | first_new_high_long main | 2026-11-25 | -0.85% | 21 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +32.47% | 24 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -4.84% | 24 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.69% | 37 |  |
| BEP | buy | first_new_high_long main | 2026-12-21 | +0.16% | 38 |  |
| CSCO | buy | first_new_high_long main | 2026-12-21 | +0.15% | 38 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 4 at +3.59%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 3 at +7.10%; gap_hold_long 2 at -0.54%; new_low_capitulation_long 5 at +5.69%; reverse_split_short 3 at -19.68%; squeeze_short_live_rule 1 at -24.62%.

## News-type tracker (how stocks move after each kind of news; descriptive)

208,107 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 81974 | +0.03% | -0.07% | -0.11% | -0.65% |
| earnings | 25621 | -0.02% | -0.11% | -0.11% | -0.65% |
| contract/deal | 21132 | +0.25% | +0.08% | -0.18% | -0.74% |
| m&a | 9017 | +0.32% | -0.01% | -0.26% | -1.20% |
| analyst up | 8589 | +0.67% | +0.66% | -0.07% | -0.26% |
| ai/tech theme | 7720 | +0.21% | -0.04% | -0.21% | -0.97% |
| fda/clinical | 6059 | +0.09% | -0.30% | -0.31% | -1.14% |
| guidance up | 5730 | +0.30% | +0.36% | -0.08% | -0.20% |
| offering | 4311 | -1.18% | -1.51% | -0.76% | -2.01% |
| legal | 4204 | -0.14% | -0.18% | +0.03% | -0.15% |
| buyback/dividend | 3994 | +0.33% | +0.32% | -0.06% | -0.44% |
| analyst down | 3800 | -0.86% | -0.85% | -0.08% | -0.00% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, size under $300m: -6.11% (x_d5) vs -1.98% for the type, 1039 events
- offering, own_history big movers before (5%+): -6.07% (x_d5) vs -2.01% for the type, 570 events
- offering, price under $5: -6.07% (x_d5) vs -2.01% for the type, 1078 events
- ai/tech theme, price under $5: -4.48% (x_d5) vs -0.97% for the type, 1507 events
- ai/tech theme, size under $300m: -4.29% (x_d5) vs -0.92% for the type, 1280 events
- offering, run_up_20d down 15%+: -5.40% (x_d5) vs -2.06% for the type, 765 events
- ai/tech theme, traded_value under $3m/day: -4.07% (x_d5) vs -0.98% for the type, 1494 events
- offering, traded_value under $3m/day: -5.10% (x_d5) vs -2.05% for the type, 1366 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-22 close: 35 new, 4936 open, 271 closed today, 4309 closed in the last 45 days.

New signals (entered at the next open if an idea were live): CGEM short (crash_drift_short small, FAIL, near miss); TAC long (bear_market_leader_long small, FAIL); FLO short (bear_rally_fade_short main, FAIL); MP short (bear_rally_fade_short main, FAIL); CSR long (dividend_month_long small, FAIL); HTLD long (dividend_month_long small, FAIL); NOG long (dividend_month_long main, FAIL); ROP long (dividend_month_long main, FAIL); AZZ long (earnings_premium_long main, FAIL); BAC long (earnings_premium_long main, FAIL); BLK long (earnings_premium_long main, FAIL); FAST long (earnings_premium_long main, FAIL); MS long (earnings_premium_long main, FAIL); PGR long (earnings_premium_long main, FAIL); STT long (earnings_premium_long main, FAIL); VSTM long (earnings_premium_long main, FAIL); WINA long (earnings_premium_long small, FAIL); CAMT long (industry_relative_dip_long main, FAIL); DSP long (industry_relative_dip_long small, FAIL); NVMI long (industry_relative_dip_long main, FAIL); RLJ long (industry_relative_dip_long main, FAIL); YEXT long (industry_relative_dip_long small, FAIL); DXC long (leader_pullback_long main, FAIL); CGEM long (new_low_capitulation_long small, FAIL); INMD long (volume_quiet_long small, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| overnight_momentum_long | main | FAIL | 0 | 19 | 20 | +7.62% | 11 |
| inplay_crash_short | small | FAIL | 0 | 0 | 18 | +7.06% | 12 |
| leader_pullback_long | main | FAIL | 1 | 26 | 13 | +6.15% | 9 |
| crash_drift_short | small | FAIL | 1 | 5 | 28 | +5.67% | 21 |
| inplay_crash_short | main | FAIL | 0 | 0 | 13 | +3.48% | 5 |
| dtc_short | small | FAIL | 0 | 17 | 30 | +3.46% | 21 |
| leader_shock_long | main | FAIL | 0 | 3 | 14 | +3.28% | 7 |
| deadcat_short | main | FAIL | 0 | 1 | 21 | +2.84% | 12 |
| intraday_reversal_long | small | FAIL | 0 | 70 | 55 | +2.25% | 27 |
| crash_drift_short | main | FAIL | 0 | 6 | 31 | +2.20% | 22 |
| dtc_short | main | FAIL | 0 | 20 | 30 | +1.57% | 18 |
| overnight_momentum_long | small | FAIL | 0 | 5 | 45 | +1.53% | 21 |
| newsless_reversal_long | main | FAIL | 0 | 55 | 139 | +1.31% | 67 |
| cash_runway_short | small | FAIL | 0 | 4 | 33 | +1.29% | 19 |
| intraday_reversal_long | main | FAIL | 0 | 65 | 71 | +1.04% | 31 |
| short_capitulation_long | small | FAIL | 0 | 10 | 31 | +0.95% | 16 |
| volume_quiet_long | main | FAIL | 0 | 202 | 27 | +0.93% | 15 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | +0.75% | 36 |
| theme_laggard_long | small | FAIL | 0 | 31 | 188 | +0.52% | 86 |
| post_exdiv_rebound_long | small | FAIL | 0 | 1 | 10 | +0.50% | 6 |
| new_low_capitulation_long | main | FAIL | 0 | 5 | 15 | +0.43% | 5 |
| pre_holiday_long | small | FAIL | 0 | 0 | 20 | +0.02% | 8 |
| lottery_short | main | FAIL | 0 | 0 | 10 | -0.29% | 5 |
| theme_laggard_long | main | FAIL | 0 | 96 | 479 | -0.29% | 229 |
| post_exdiv_rebound_long | main | FAIL | 0 | 2 | 49 | -0.37% | 23 |
| short_capitulation_long | main | FAIL | 0 | 18 | 40 | -0.54% | 20 |
| close_location_long | small | FAIL | 0 | 52 | 62 | -0.84% | 28 |
| newsless_reversal_long | small | FAIL | 0 | 55 | 140 | -0.98% | 60 |
| follow_through_long | main | FAIL | 0 | 14 | 294 | -1.23% | 127 |
| dividend_capture_long | main | FAIL | 0 | 19 | 452 | -1.34% | 166 |

## Situations and book risk (records only)

185 stocks labelled on 2026-12-22; market cell <20|down|normal. halt_reopen 7, offering 3, reverse_split 1, earnings 2, news_gap_up 4, news_gap_down 14, no_news_gap_up 6, no_news_gap_down 18, news_mover_up 11, news_mover_down 4, no_news_mover_up 25, no_news_mover_down 27, news_no_move 14, quiet 49.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| SF | forward_book | insider_buyback_book_long | earnings | earnings |  |  |
| RETO | forward_book | reverse_split_short | no_news_gap_down | no news | down 15%+ |  |
| CYPH | forward_book | reverse_split_short | no_news_mover_up | no news | up 15%+ | bull |
| BEP | forward_book | first_new_high_long | news_no_move | filing/other news |  |  |
| DEO | forward_book | first_new_high_long | news_no_move | insider/stake | up 0-5% |  |
| FLXS | forward_book | buyback_shrink_long | news_no_move | filing/other news |  |  |
| NOV | forward_book | insider_buyback_book_long | news_no_move | filing/other news | up 0-5% | bull |
| SMMT | forward_book | gap_hold_long | news_no_move | contract/deal |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | fda/clinical |  |  |
| YEXT | forward_book | insider_buyback_book_long | news_no_move | filing/other news |  |  |

- forward_account: 5 positions, long 26.67%, short 0%. Over: name NOV 10.03% against a cap of 10%.
- forward_all: 28 positions, long 125.0%, short 15.0%. Over: gross 140.0% against a cap of 100%; long 125.0% against a cap of 80%; situation news_no_move (long) 35.0% against a cap of 30%.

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
