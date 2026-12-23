# Post-day analysis, 2026-12-23

Written 23 Dec 2026 22:50 UK.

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
- PLUMBING: 19 of 25 passes did not run
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 0 reclaim signal(s) recorded today, 18 in all.
- Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
- PIPELINE: Overseer alert: Only 7 of 26 passes ran today (27%)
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
- SWITCHER (records only): conditions VIX <20, S&P trend down, movers normal; 13 of 24 strategies on; no new picks.
- SWITCHER account: £2,018 on £2,000 paid in (+18 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 28 open, 23 closed at -0.64% a trade.
- SWITCHER 10-slot account (recorded only): £1,927 (-73 since 4 Dec), 10 of 10 slots in use, against £2,018 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-14', '2026-12-18']; indexes SPY 0.0346942, QQQ 0.0582762, IWM 0.0176208; moves with no news 64%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-22: CGEM
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, price under $5: -6.2% d5 vs -2.1% for the type (1103 events); offering, size under $300m: -6.2% d5 vs -2.1% for the type (1063 events); offering, own_history big movers before (5%+): -6.2% d5 vs -2.1% for the type (584 events)
- SIGNALS (research loop, records only): 35 new signal(s) on the 2026-12-22 close from 14 idea(s), 1 from ideas that passed or nearly passed; 4936 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is overnight_momentum_long main at +7.62% a trade over 20 closed (11 wins) [FAIL].
- BOOK RISK (records only): the forward-test account is over name NOV 10.01% (cap 10%).
- SITUATIONS: held or set up today and in a named event: RETO (halt_reopen).

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 7 of 25; missed bars [6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24]
- Live signals seen by the bot: 0, bought 0
- Problems: none

## The whole pipeline

- Overseer alert: Only 7 of 26 passes ran today (27%)

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 0 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | 0 fills today costing $0.00 against the quote. All 1 fills: n/a% against the mid, n/a% beyond the bid or ask, stops slipped n/a% |
| Overseer | 7 of 8 checks clear; 1 alert(s) |

- Overseer alert: Only 7 of 26 passes ran today (27%)


## News lab: what prices did after each kind of news

36727 of 37707 stored signals measured over 15 day(s) from 2026-12-03; 17105 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 6461 | -0.07% | -0.21% (6204) | -1.06% (4253) | 44% | 0.28% | yes |
| other news | 1182 | -0.12% | -0.37% (1146) | -1.28% (830) | 42% | 0.28% | yes |
| insider sell | 1118 | -0.21% | -0.40% (1050) | -0.47% (636) | 43% | 0.28% | yes |
| sec 8k | 804 | -0.17% | -0.32% (761) | -1.26% (519) | 42% | 0.28% | yes |
| legal | 318 | +0.15% | +0.10% (295) | +0.35% (196) | 47% | 0.28% | yes |
| sec 6k | 282 | +0.01% | -0.07% (266) | -1.09% (173) | 52% | 0.28% | yes |
| 8 k 5.02 | 273 | -0.37% | -0.41% (261) | -1.44% (176) | 40% | 0.28% | yes |
| 8 k 7.01 | 263 | -0.01% | -0.13% (253) | -2.13% (183) | 42% | 0.28% | yes |
| 8 k 8.01 | 231 | +0.30% | +0.05% (215) | -0.02% (161) | 48% | 0.28% | yes |
| insider buy | 150 | -0.04% | -0.42% (142) | -1.23% (97) | 40% | 0.28% | yes |
| dividend | 142 | -0.15% | -0.38% (140) | -1.78% (118) | 39% | 0.28% | yes |
| product launch | 130 | -0.23% | -0.31% (129) | -2.14% (110) | 47% | 0.28% | yes |
| merger acquisition | 112 | -0.43% | -0.58% (106) | -2.45% (62) | 42% | 0.28% | yes |
| 8 k 1.01 | 106 | -0.28% | -0.27% (100) | -0.53% (64) | 43% | 0.28% | yes |
| offering | 94 | -0.23% | +0.06% (88) | +1.79% (61) | 51% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 10691 | -0.21% | +1.53% (10155) | +0.57% (7074) | 44% | 0.54% | yes |
| other news | 2744 | -0.32% | +3.69% (2642) | +22.90% (1916) | 43% | 0.89% | yes |
| sec 8k | 2244 | -0.63% | +6.40% (2117) | +12.80% (1445) | 42% | 1.05% | yes |
| insider sell | 1730 | -0.24% | -0.36% (1627) | +2.70% (1074) | 44% | 0.36% | yes |
| sec 6k | 1208 | -0.36% | +21.04% (1144) | +55.24% (785) | 48% | 1.33% | yes |
| mover 10% | 1147 | -0.27% | +4.25% (1059) | +22.40% (776) | 39% | 1.57% | yes |
| mover 25% | 712 | -0.19% | +5.96% (682) | +27.00% (450) | 37% | 1.53% | yes |
| insider buy | 690 | +0.40% | +0.51% (663) | -1.01% (459) | 47% | 0.68% | yes |
| 8 k 7.01 | 686 | -0.81% | +26.74% (651) | +31.25% (455) | 42% | 1.00% | yes |
| 8 k 8.01 | 664 | -0.59% | -0.47% (624) | +5.89% (433) | 43% | 0.87% | yes |
| legal | 657 | -0.20% | -0.63% (616) | -0.57% (430) | 44% | 0.74% | yes |
| 8 k 5.02 | 592 | -0.99% | -1.64% (560) | -3.57% (369) | 40% | 0.78% | yes |
| offering | 412 | -1.13% | +17.66% (393) | +63.70% (271) | 39% | 1.81% | yes |
| 8 k 1.01 | 390 | -0.83% | -0.91% (363) | +4.46% (222) | 42% | 1.17% | yes |
| volatility pause | 316 | +0.10% | -4.53% (307) | -7.21% (215) | 38% | 0.66% | yes |

By market mood (next day, against SPY): market up over 5 days +9.40% over 9585 events; market down over 5 days +2.46% over 25354 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 666. Last publish 2026-12-23.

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

As of 2026-12-23: 3 running, 5 waiting for data or code.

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

Signals from the 2026-12-23 close. Conditions: VIX <20, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,018 on £2,000 paid in, +18 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £1,927, -73 since 4 Dec, 10 of 10 slots in use, 2 closed.

Full record (every pick, no cap): started with 27 positions; 28 open, 23 closed at -0.64% a trade (12 wins); picks made live: 24, closed 6 at -9.75%.

Picks for the next open: none.

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| MEI | short | deadcat_short small | 2026-12-14 | -37.82% | 2 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -21.80% | 3 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -5.98% | 3 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -0.59% | 3 |  |
| RETO | short | reverse_split_short small | 2026-12-22 | +14.24% | 3 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +13.71% | 3 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -2.29% | 5 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | -0.44% | 7 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -5.26% | 9 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -13.90% | 9 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | +5.85% | 10 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | +2.95% | 11 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -1.51% | 11 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -8.97% | 11 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | -19.96% | 12 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | +2.15% | 12 |  |
| WOR | buy | gap_hold_long small | 2026-12-17 | +3.25% | 15 | yes |
| MLKN | buy | new_low_capitulation_long small | 2026-12-18 | +4.78% | 16 |  |
| PWP | buy | new_low_capitulation_long small | 2026-12-18 | -6.36% | 16 |  |
| MLYS | buy | new_low_capitulation_long small | 2026-12-21 | -5.64% | 17 |  |
| NOV | buy | insider_buyback_book_long main | 2026-12-22 | -0.17% | 18 | yes |
| CGEM | buy | new_low_capitulation_long small | 2026-12-23 | -1.72% | 19 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | +0.33% | 20 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +33.02% | 23 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -11.65% | 23 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.77% | 36 |  |
| BEP | buy | first_new_high_long main | 2026-12-21 | -1.37% | 37 |  |
| CSCO | buy | first_new_high_long main | 2026-12-21 | +0.51% | 37 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 4 at +3.59%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 3 at +7.10%; gap_hold_long 3 at -3.78%; new_low_capitulation_long 5 at +5.69%; reverse_split_short 3 at -19.68%; squeeze_short_live_rule 1 at -24.62%.

## News-type tracker (how stocks move after each kind of news; descriptive)

209,434 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 82641 | +0.03% | -0.08% | -0.11% | -0.66% |
| earnings | 25652 | -0.02% | -0.11% | -0.11% | -0.66% |
| contract/deal | 21236 | +0.25% | +0.09% | -0.18% | -0.76% |
| m&a | 9113 | +0.34% | -0.01% | -0.27% | -1.19% |
| analyst up | 8604 | +0.67% | +0.66% | -0.07% | -0.27% |
| ai/tech theme | 7752 | +0.20% | -0.05% | -0.21% | -0.99% |
| fda/clinical | 6090 | +0.08% | -0.31% | -0.30% | -1.17% |
| guidance up | 5742 | +0.30% | +0.36% | -0.09% | -0.21% |
| offering | 4377 | -1.17% | -1.53% | -0.77% | -2.08% |
| legal | 4257 | -0.14% | -0.19% | +0.02% | -0.17% |
| buyback/dividend | 4023 | +0.33% | +0.31% | -0.07% | -0.46% |
| analyst down | 3822 | -0.86% | -0.84% | -0.08% | +0.00% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, price under $5: -6.25% (x_d5) vs -2.08% for the type, 1103 events
- offering, size under $300m: -6.19% (x_d5) vs -2.06% for the type, 1063 events
- offering, own_history big movers before (5%+): -6.17% (x_d5) vs -2.08% for the type, 584 events
- ai/tech theme, price under $5: -4.53% (x_d5) vs -0.99% for the type, 1528 events
- ai/tech theme, size under $300m: -4.37% (x_d5) vs -0.94% for the type, 1299 events
- offering, run_up_20d down 15%+: -5.50% (x_d5) vs -2.13% for the type, 786 events
- ai/tech theme, traded_value under $3m/day: -4.14% (x_d5) vs -0.99% for the type, 1518 events
- offering, traded_value under $3m/day: -5.22% (x_d5) vs -2.12% for the type, 1395 events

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

125 stocks labelled on 2026-12-23; market cell <20|down|normal. halt_reopen 4, offering 4, reverse_split 1, earnings 1, news_gap_up 4, no_news_gap_up 11, no_news_gap_down 3, news_mover_up 6, news_mover_down 6, no_news_mover_up 22, no_news_mover_down 19, news_no_move 13, quiet 31.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| RETO | forward_book | reverse_split_short | halt_reopen | no news | up 5-10% | bull |
| AUGO | forward_book | insider_buyback_book_long | news_no_move | filing/other news |  |  |
| CARS | forward_book | insider_buyback_book_long | news_no_move | m&a |  |  |
| CGEM | forward_book | new_low_capitulation_long | news_no_move | filing/other news | down 0-5% | bull |
| CSCO | forward_book | first_new_high_long | news_no_move | ai/tech theme | up 0-5% | bull |
| DEO | forward_book | first_new_high_long | news_no_move | guidance |  |  |
| MEI | forward_book | deadcat_short | news_no_move | guidance |  |  |
| SF | forward_book | insider_buyback_book_long | news_no_move | analyst |  |  |
| WOLF | forward_book | gap_hold_long | news_no_move | contract/deal |  |  |
| YEXT | forward_book | insider_buyback_book_long | news_no_move | filing/other news |  |  |

- forward_account: 5 positions, long 26.63%, short 0%. Over: name NOV 10.01% against a cap of 10%.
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
