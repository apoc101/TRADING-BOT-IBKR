# Post-day analysis, 2026-12-21

Written 22 Dec 2026 02:21 UK.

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
- SHADOW: new setups tonight (records only, not traded): reverse_split_short RETO
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers hot; 11 of 24 strategies on; no new picks.
- SWITCHER account: £2,020 on £2,000 paid in (+20 since the forward test began on 4 Dec), 4 of 5 slots in use; full record 26 open, 22 closed at -0.20% a trade.
- SWITCHER 10-slot account (recorded only): £1,959 (-41 since 4 Dec), 9 of 10 slots in use, against £2,020 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-14', '2026-12-18']; indexes SPY 0.0346942, QQQ 0.0582762, IWM 0.0176208; moves with no news 64%
- DAILY REVIEW: 2 near-miss signal(s) on 2026-12-21: RETO, TXG
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, own_history big movers before (5%+): -6.1% d5 vs -1.9% for the type (549 events); offering, size under $300m: -5.9% d5 vs -1.9% for the type (1014 events); offering, price under $5: -6.0% d5 vs -1.9% for the type (1048 events)
- SIGNALS (research loop, records only): 301 new signal(s) on the 2026-12-21 close from 44 idea(s), 2 from ideas that passed or nearly passed; 4864 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is inplay_crash_short small at +6.21% a trade over 19 closed (12 wins) [FAIL].
- SITUATIONS: held or set up today and in a named event: RETO (halt_reopen), MLKN (earnings).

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

32849 of 33767 stored signals measured over 13 day(s) from 2026-12-03; 15411 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 5834 | -0.07% | -0.24% (5361) | -1.03% (3099) | 42% | 0.28% | yes |
| other news | 1083 | -0.10% | -0.35% (1007) | -1.29% (605) | 41% | 0.28% | yes |
| insider sell | 979 | -0.17% | -0.29% (884) | -0.30% (494) | 42% | 0.28% | yes |
| sec 8k | 718 | -0.12% | -0.33% (656) | -1.24% (371) | 41% | 0.28% | yes |
| legal | 271 | +0.11% | +0.08% (242) | +0.44% (148) | 45% | 0.28% | yes |
| 8 k 5.02 | 248 | -0.33% | -0.38% (222) | -1.43% (136) | 39% | 0.28% | yes |
| sec 6k | 245 | -0.04% | -0.17% (215) | -0.84% (118) | 48% | 0.28% | yes |
| 8 k 7.01 | 237 | +0.07% | -0.11% (219) | -2.56% (123) | 41% | 0.28% | yes |
| 8 k 8.01 | 204 | +0.32% | -0.01% (187) | -0.18% (120) | 46% | 0.28% | yes |
| dividend | 139 | -0.16% | -0.42% (134) | -1.84% (90) | 39% | 0.28% | yes |
| insider buy | 132 | -0.05% | -0.28% (126) | -2.20% (65) | 41% | 0.28% | yes |
| product launch | 129 | -0.24% | -0.28% (126) | -2.10% (78) | 48% | 0.28% | yes |
| merger acquisition | 95 | -0.38% | -0.40% (85) | -2.50% (42) | 46% | 0.28% | yes |
| 8 k 1.01 | 90 | -0.18% | -0.34% (80) | -2.01% (44) | 45% | 0.28% | yes |
| offering | 82 | -0.27% | +0.18% (79) | +2.29% (47) | 52% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 9566 | -0.20% | +1.79% (8733) | +0.69% (5402) | 43% | 0.53% | yes |
| other news | 2496 | -0.28% | +4.28% (2304) | +11.94% (1444) | 43% | 0.88% | yes |
| sec 8k | 1984 | -0.69% | +7.75% (1781) | +16.39% (1108) | 42% | 1.04% | yes |
| insider sell | 1532 | -0.22% | -0.30% (1398) | +3.69% (874) | 44% | 0.36% | yes |
| sec 6k | 1069 | -0.29% | +25.10% (954) | +50.87% (601) | 47% | 1.26% | yes |
| mover 10% | 993 | -0.04% | +1.77% (912) | +22.67% (614) | 40% | 1.57% | yes |
| mover 25% | 639 | +0.11% | +2.01% (579) | +25.67% (365) | 38% | 1.53% | yes |
| insider buy | 620 | +0.37% | +0.44% (580) | -2.15% (327) | 46% | 0.65% | yes |
| 8 k 7.01 | 604 | -0.76% | +31.93% (545) | +41.48% (350) | 41% | 1.00% | yes |
| 8 k 8.01 | 582 | -0.68% | -0.30% (517) | +5.40% (320) | 42% | 0.86% | yes |
| legal | 571 | -0.17% | -0.56% (519) | -0.98% (335) | 45% | 0.74% | yes |
| 8 k 5.02 | 520 | -1.10% | -1.90% (461) | -3.80% (299) | 39% | 0.76% | yes |
| offering | 366 | -1.19% | +21.65% (331) | +22.14% (213) | 39% | 1.85% | yes |
| 8 k 1.01 | 332 | -0.92% | -1.01% (282) | +3.77% (173) | 43% | 1.18% | yes |
| volatility pause | 292 | +0.28% | -3.76% (260) | -8.19% (173) | 40% | 0.67% | yes |

By market mood (next day, against SPY): market up over 5 days +18.82% over 4566 events; market down over 5 days +2.46% over 25354 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 648. Last publish 2026-12-21.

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
| accounts_event_long_book | main | +2.52% | 1 | +0.33% | 0 |
| book_to_market_long | main | +2.93% | 0 |  | 0 |
| buyback_shrink_long | small | +1.55% | 0 |  | 0 |
| crash_drift_short | small | +0.52% | 0 |  | 0 |
| crash_odds_short | main | +8.35% | 0 |  | 0 |
| crash_odds_short | small | +3.91% | 0 |  | 0 |
| daytime_reversal_short | small | -1.22% | 0 |  | 0 |
| deadcat_short | small | +4.13% | 0 |  | 0 |
| earnings_acceleration_long | small | +1.22% | 0 |  | 0 |
| ext_volume_gap_fade_short | small | +5.84% | 0 |  | 0 |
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
| smallcap_fade_short_book | small | +5.96% | 4 | -4.12% | 0 |
| strategy_switch_book | main | +2.27% | 17 | -4.41% | 0 |
| strategy_switch_book | small | +2.27% | 17 | -4.41% | 0 |
| strategy_switch_v12 | main | +2.34% | 18 | -0.21% | 0 |
| strategy_switch_v13 | main | +2.35% | 15 | -2.50% | 0 |
| strategy_switch_v13 | small | +2.35% | 15 | -2.50% | 0 |
| strategy_switch_v2 | main | +2.28% | 14 | -5.10% | 0 |
| strategy_switch_v2 | small | +2.28% | 14 | -5.10% | 0 |
| strategy_switch_v5 | main | +2.32% | 17 | -5.33% | 0 |
| strategy_switch_v7 | main | +2.39% | 17 | -4.41% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-21: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | JBL, MBX, WOLF | - |
| reverse_split_short | small | short | 1 | +0.89% | 1 | +8.31% | RETO | RETO |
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

Nightly (2026-12-21): 301 new signals, 92 closed, 1080 open, 389 closed in total.

Ideas sent to the research loop so far: 8.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-21 close. Conditions: VIX 20-30, S&P trend down, movers hot (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,020 on £2,000 paid in, +20 since 4 Dec, 4 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £1,959, -41 since 4 Dec, 9 of 10 slots in use, 2 closed.

Full record (every pick, no cap): started with 27 positions; 26 open, 22 closed at -0.20% a trade (12 wins); picks made live: 21, closed 5 at -9.65%.

Picks for the next open: none.

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| MEI | short | deadcat_short small | 2026-12-14 | -38.73% | 4 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -21.64% | 5 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -5.38% | 5 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -2.35% | 5 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +12.61% | 5 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -2.61% | 7 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | -1.56% | 9 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -5.05% | 11 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -10.56% | 11 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | +7.71% | 12 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | +4.03% | 13 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -2.95% | 13 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -6.79% | 13 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | +7.45% | 14 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | +1.59% | 14 |  |
| WOR | buy | gap_hold_long small | 2026-12-17 | +2.63% | 17 | yes |
| MLKN | buy | new_low_capitulation_long small | 2026-12-18 | +0.92% | 18 |  |
| PWP | buy | new_low_capitulation_long small | 2026-12-18 | -10.80% | 18 |  |
| WOLF | buy | gap_hold_long main | 2026-12-18 | +0.24% | 18 |  |
| MLYS | buy | new_low_capitulation_long small | 2026-12-21 | -4.67% | 19 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | -2.51% | 22 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +32.47% | 25 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -4.32% | 25 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.80% | 38 |  |
| BEP | buy | first_new_high_long main | 2026-12-21 | -0.30% | 39 |  |
| CSCO | buy | first_new_high_long main | 2026-12-21 | +0.82% | 39 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 4 at +3.59%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 3 at +7.10%; gap_hold_long 2 at -0.54%; new_low_capitulation_long 5 at +5.69%; reverse_split_short 3 at -19.68%; squeeze_short_live_rule 1 at -24.62%.

## News-type tracker (how stocks move after each kind of news; descriptive)

206,907 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 81399 | +0.03% | -0.08% | -0.10% | -0.63% |
| earnings | 25593 | -0.02% | -0.11% | -0.11% | -0.65% |
| contract/deal | 21042 | +0.24% | +0.08% | -0.17% | -0.73% |
| m&a | 8948 | +0.31% | -0.03% | -0.26% | -1.17% |
| analyst up | 8570 | +0.67% | +0.66% | -0.07% | -0.23% |
| ai/tech theme | 7681 | +0.23% | -0.03% | -0.19% | -0.97% |
| fda/clinical | 6021 | +0.08% | -0.30% | -0.30% | -1.07% |
| guidance up | 5718 | +0.30% | +0.37% | -0.09% | -0.20% |
| offering | 4285 | -1.15% | -1.50% | -0.73% | -1.94% |
| legal | 4149 | -0.13% | -0.18% | +0.04% | -0.11% |
| buyback/dividend | 3951 | +0.32% | +0.30% | -0.06% | -0.41% |
| analyst down | 3777 | -0.86% | -0.85% | -0.07% | +0.01% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, own_history big movers before (5%+): -6.06% (x_d5) vs -1.94% for the type, 549 events
- offering, size under $300m: -5.94% (x_d5) vs -1.92% for the type, 1014 events
- offering, price under $5: -5.95% (x_d5) vs -1.94% for the type, 1048 events
- ai/tech theme, price under $5: -4.44% (x_d5) vs -0.97% for the type, 1478 events
- ai/tech theme, size under $300m: -4.31% (x_d5) vs -0.92% for the type, 1254 events
- offering, run_up_20d down 15%+: -5.15% (x_d5) vs -1.99% for the type, 742 events
- ai/tech theme, traded_value under $3m/day: -4.07% (x_d5) vs -0.97% for the type, 1464 events
- offering, traded_value under $3m/day: -4.99% (x_d5) vs -1.98% for the type, 1333 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-21 close: 301 new, 4864 open, 205 closed today, 4690 closed in the last 45 days.

New signals (entered at the next open if an idea were live): RETO short (reverse_split_short small, FAIL, near miss); TXG short (short_into_rally_short main, FAIL, near miss); CHPT long (bear_market_leader_long small, FAIL); JOYY long (bear_market_leader_long main, FAIL); PAYS long (bear_market_leader_long small, FAIL); RAL long (bear_market_leader_long main, FAIL); SONO long (bear_market_leader_long main, FAIL); AMSF short (bear_rally_fade_short small, FAIL); ASTS short (bear_rally_fade_short main, FAIL); MLYS short (bear_rally_fade_short main, FAIL); ABX long (close_location_long small, FAIL); ANGI long (close_location_long small, FAIL); ARQT long (close_location_long main, FAIL); AVO long (close_location_long small, FAIL); BGSI long (close_location_long small, FAIL); BH long (close_location_long small, FAIL); BRVE long (close_location_long small, FAIL); CPNG long (close_location_long main, FAIL); DSP long (close_location_long small, FAIL); ESLT long (close_location_long main, FAIL); IMMR long (close_location_long small, FAIL); LBTYK long (close_location_long small, FAIL); LYNX long (close_location_long small, FAIL); MOBI long (close_location_long small, FAIL); MRAM long (close_location_long small, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| inplay_crash_short | small | FAIL | 0 | 0 | 19 | +6.21% | 12 |
| crash_drift_short | small | FAIL | 0 | 5 | 37 | +5.23% | 29 |
| leader_pullback_long | main | FAIL | 1 | 26 | 14 | +4.44% | 9 |
| inplay_crash_short | main | FAIL | 0 | 0 | 14 | +4.29% | 6 |
| dtc_short | small | FAIL | 0 | 17 | 30 | +3.46% | 21 |
| leader_shock_long | main | FAIL | 2 | 1 | 14 | +3.28% | 7 |
| crash_drift_short | main | FAIL | 1 | 6 | 35 | +2.99% | 26 |
| cash_runway_short | small | FAIL | 0 | 4 | 43 | +2.92% | 26 |
| deadcat_short | main | FAIL | 0 | 1 | 24 | +2.45% | 14 |
| dtc_short | main | FAIL | 0 | 20 | 30 | +1.57% | 18 |
| follow_through_long | main | FAIL | 3 | 64 | 295 | +1.55% | 167 |
| overnight_momentum_long | small | FAIL | 5 | 0 | 45 | +1.53% | 21 |
| overnight_momentum_long | main | FAIL | 4 | 22 | 13 | +1.51% | 6 |
| theme_laggard_long | small | FAIL | 1 | 31 | 191 | +1.39% | 96 |
| newsless_reversal_long | main | FAIL | 28 | 27 | 139 | +1.31% | 67 |
| theme_laggard_long | main | FAIL | 4 | 93 | 497 | +1.14% | 278 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | +1.01% | 39 |
| pre_holiday_long | small | FAIL | 0 | 0 | 20 | +0.58% | 11 |
| short_capitulation_long | small | FAIL | 0 | 10 | 33 | +0.40% | 17 |
| volume_quiet_long | main | FAIL | 4 | 197 | 32 | -0.10% | 16 |
| lottery_short | main | FAIL | 0 | 0 | 10 | -0.29% | 5 |
| short_capitulation_long | main | FAIL | 0 | 20 | 39 | -0.50% | 19 |
| new_low_capitulation_long | main | FAIL | 0 | 6 | 17 | -0.56% | 6 |
| eps_streak_long | main | FAIL | 0 | 5 | 17 | -0.67% | 9 |
| newsless_reversal_long | small | FAIL | 28 | 27 | 140 | -0.98% | 60 |
| early_filer_long | main | FAIL | 0 | 5 | 10 | -1.21% | 5 |
| dividend_capture_long | main | FAIL | 0 | 22 | 471 | -1.29% | 179 |
| post_exdiv_rebound_long | main | FAIL | 0 | 16 | 36 | -1.57% | 10 |
| short_ratio_low_long | small | FAIL | 20 | 21 | 120 | -1.69% | 40 |
| follow_through_long | small | FAIL | 0 | 0 | 132 | -1.72% | 50 |

## Situations and book risk (records only)

216 stocks labelled on 2026-12-21; market cell <20|down|normal. halt_reopen 10, offering 7, earnings 2, news_gap_up 16, news_gap_down 2, no_news_gap_up 6, no_news_gap_down 1, news_mover_up 23, news_mover_down 11, no_news_mover_up 36, no_news_mover_down 35, news_no_move 16, quiet 51.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| RETO | setup | reverse_split_short | halt_reopen | no news | down 0-5% | mixed |
| MLKN | forward_book | new_low_capitulation_long | earnings | earnings |  |  |
| CARS | forward_book | insider_buyback_book_long | news_gap_up | m&a | up 15%+ |  |
| CYPH | forward_book | reverse_split_short | no_news_mover_down | no news | down 5-10% | mixed |
| MBX | forward_book | gap_hold_long | no_news_mover_down | no news | down 10-15% | bear |
| WOLF | forward_book | gap_hold_long | no_news_mover_down | no news | down 5-10% | bear |
| AUGO | forward_book | insider_buyback_book_long | news_no_move | filing/other news |  |  |
| DD | forward_book | first_new_high_long | news_no_move | m&a | down 0-5% |  |
| MEI | forward_book | deadcat_short | news_no_move | filing/other news |  |  |
| MLYS | forward_book | new_low_capitulation_long | news_no_move | fda/clinical |  |  |
| PWP | forward_book | new_low_capitulation_long | news_no_move | contract/deal |  |  |
| SF | forward_book | insider_buyback_book_long | news_no_move | m&a |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | filing/other news |  |  |

- forward_account: 4 positions, long 16.61%, short 0%. Inside every cap.
- forward_all: 26 positions, long 120.0%, short 10.0%. Over: gross 130.0% against a cap of 100%; long 120.0% against a cap of 80%.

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
