# Post-day analysis, 2026-12-14

Written 14 Dec 2026 21:38 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 3 week(s). Too early to judge (3 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |
| 2026-12-14 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 3 week(s). Too early to judge (3 of 8 weeks).
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 2 reclaim signal(s) recorded today, 11 in all.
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
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 11 of 24 strategies on; 1 pick(s) lined up for the next open: SKYD buy (insider_buyback_book_long main).
- SWITCHER account: £2,018 on £2,000 paid in (+18 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 30 open, 11 closed at +1.25% a trade.
- SWITCHER 10-slot account (recorded only): £2,018 (+18 since 4 Dec), 10 of 10 slots in use, against £2,018 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-07', '2026-12-11']; indexes SPY -0.0313016, QQQ -0.0211488, IWM -0.0455039; moves with no news 57%
- DAILY REVIEW: 2 near-miss signal(s) on 2026-12-11: MEI, CYPH
- NEWS TRACKER (descriptive): biggest differences within a news type: ai/tech theme, price under $5: -4.6% d5 vs -1.0% for the type (1383 events); offering, own_history big movers before (5%+): -5.3% d5 vs -1.8% for the type (487 events); offering, size under $300m: -5.1% d5 vs -1.6% for the type (934 events)
- SIGNALS (research loop, records only): 80 new signal(s) on the 2026-12-11 close from 22 idea(s), 2 from ideas that passed or nearly passed; 2561 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is inplay_crash_short small at +6.75% a trade over 25 closed (15 wins) [FAIL].
- SITUATIONS: held or set up today and in a named event: MBX (offering).

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 26 of 25
- Live signals seen by the bot: 2, bought 0
  - skipped, score N below N: 2
- Problems: none

## The whole pipeline

Nothing needs your attention from the other bots.

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 2 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 28 of 29 checks clear; 1 warning(s) |

- Overseer warn: Broker and records differ (check 1 of 2 before acting): CYPH: records say +0 shares, broker holds -14; MEI: records say +0 shares, broker holds -26


## News lab: what prices did after each kind of news

18929 of 19491 stored signals measured over 8 day(s) from 2026-12-03; 8211 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 3099 | -0.14% | -0.25% (2514) | -0.55% (395) | 45% | 0.28% | yes |
| other news | 605 | -0.06% | -0.17% (496) | +0.04% (120) | 45% | 0.28% | yes |
| insider sell | 494 | -0.24% | -0.65% (414) | -0.77% (158) | 41% | 0.28% | yes |
| sec 8k | 371 | -0.07% | -0.12% (314) | -1.11% (77) | 47% | 0.28% | yes |
| legal | 148 | +0.05% | -0.07% (115) | -0.97% (39) | 43% | 0.28% | yes |
| 8 k 5.02 | 136 | -0.22% | -0.26% (111) | -0.94% (34) | 44% | 0.28% | yes |
| 8 k 7.01 | 123 | +0.06% | +0.14% (101) | -3.49% (21) | 48% | 0.28% | yes |
| 8 k 8.01 | 120 | +0.15% | -0.26% (103) | -1.14% (34) | 48% | 0.28% | yes |
| sec 6k | 118 | +0.01% | +0.32% (94) | +4.60% (5) | 55% | 0.28% | yes |
| dividend | 90 | -0.15% | -0.03% (84) | -0.26% (14) | 49% | 0.28% | yes |
| product launch | 78 | -0.65% | -0.39% (69) | -0.52% (9) | 48% | 0.28% | yes |
| insider buy | 65 | -0.27% | -0.63% (53) | -4.05% (10) | 38% | 0.28% | yes |
| offering | 47 | -0.45% | -0.97% (35) | -7.43% (6) | 49% | 0.28% | yes |
| 8 k 1.01 | 44 | -0.66% | -0.88% (38) | -2.18% (20) | 42% | 0.28% | yes |
| merger acquisition | 42 | -0.24% | +0.20% (37) | -2.12% (12) | 57% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 5406 | -0.32% | -0.08% (4494) | +2.86% (977) | 46% | 0.50% | yes |
| other news | 1447 | -0.14% | +0.10% (1220) | -3.10% (417) | 46% | 0.77% | yes |
| sec 8k | 1118 | -0.69% | +16.12% (927) | +46.22% (297) | 45% | 1.11% | yes |
| insider sell | 874 | -0.28% | -0.58% (752) | -1.11% (355) | 43% | 0.38% | yes |
| mover 10% | 618 | +0.27% | +4.14% (510) | +34.08% (121) | 38% | 1.60% | yes |
| sec 6k | 603 | -0.17% | +6.58% (505) | +26.31% (175) | 50% | 1.06% | yes |
| mover 25% | 368 | +0.48% | +5.75% (312) | +5.68% (121) | 32% | 1.53% | yes |
| 8 k 7.01 | 352 | -0.88% | +60.34% (293) | +187.30% (79) | 43% | 1.11% | yes |
| legal | 335 | -0.53% | -1.15% (279) | -3.36% (120) | 42% | 0.69% | yes |
| insider buy | 328 | -0.21% | -0.28% (274) | -1.66% (78) | 44% | 0.58% | yes |
| 8 k 8.01 | 324 | -0.65% | +0.65% (275) | +5.06% (87) | 46% | 0.81% | yes |
| 8 k 5.02 | 301 | -1.27% | -2.58% (247) | -3.79% (85) | 41% | 0.81% | yes |
| offering | 213 | -1.39% | -4.41% (176) | +62.34% (57) | 43% | 1.40% | yes |
| volatility pause | 175 | +4.46% | +0.56% (146) | -9.46% (59) | 44% | 0.65% | yes |
| 8 k 1.01 | 173 | -0.57% | -1.15% (142) | +3.23% (52) | 42% | 1.18% | yes |

By market mood (next day, against SPY): market up over 5 days +37.60% over 1963 events; market down over 5 days -0.73% over 13858 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 464. Last publish 2026-12-14.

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
| buyback_shrink_long | small | +1.55% | 0 |  | 0 |
| crash_odds_short | main | +8.35% | 0 |  | 0 |
| deadcat_short | small | +4.13% | 0 |  | 0 |
| ext_volume_gap_fade_short | small | +5.84% | 0 |  | 0 |
| gap_hold_long | main | +3.13% | 0 |  | 0 |
| lottery_short | small | +2.42% | 0 |  | 0 |
| reverse_split_short | small | +8.31% | 0 |  | 0 |
| smallcap_fade_short_book | small | +5.96% | 2 | +8.00% | 0 |
| strategy_switch_book | main | +2.27% | 8 | -3.45% | 0 |
| strategy_switch_book | small | +2.27% | 8 | -3.45% | 0 |
| strategy_switch_v12 | main | +2.34% | 8 | +0.98% | 0 |
| strategy_switch_v13 | main | +2.35% | 6 | +0.28% | 0 |
| strategy_switch_v13 | small | +2.35% | 6 | +0.28% | 0 |
| strategy_switch_v2 | main | +2.28% | 7 | -2.96% | 0 |
| strategy_switch_v2 | small | +2.28% | 7 | -2.96% | 0 |
| strategy_switch_v5 | main | +2.32% | 8 | -4.24% | 0 |
| strategy_switch_v7 | main | +2.39% | 8 | -3.45% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-14: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | MBX | - |
| reverse_split_short | small | short | 1 | +0.89% | 1 | +8.31% | - | - |
| deadcat_short | small | short | 0 | - | 0 | +4.13% | - | - |

Waiting: news_insider_buy_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_insider_buy_dip_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); buyback_shrink_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_8k_dilution_short (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); ext_volume_gap_fade_short (ext_volume_gap_fade_short uses its own simulator and data, which the nightly step can't run yet).

## Weekly patterns (live daily review, suggestions only)

Week ['2026-12-07', '2026-12-11'].

- Indexes: SPY -0.0313016, QQQ -0.0211488, IWM -0.0455039, DIA -0.0341832, VIXY 0.0882653, TLT 0.0157744
- Breadth: 0.169652
- Biggest risers: 240
- Biggest fallers: 288
- By news tag: no news, filing/other news, earnings, contract/deal, m&a, analyst
- By extension: {'ext_b': 'no data', 'movers': 169, 'avg day move': 0.47329379578446, 'closed near high': 0.6390532544378699, 'next day long net (o2c)': -0.05174750760553341, 'next day close-to-close': -0.07013743726265007, 'n with next day': 129, 'up by Fri': 0.20118343195266272, 'history next day long net': -0.009106754577955211, 'history n': 52036}, {'ext_b': '5-20%', 'movers': 40, 'avg day move': 0.1308800960822186, 'closed near high': 0.7, 'next day long net (o2c)': -0.026708065958306965, 'next day close-to-close': -0.03337033008995981, 'n with next day': 28, 'up by Fri': 0.25, 'history next day long net': -0.0072807527599393134, 'history n': 19006}, {'ext_b': '20-50%', 'movers': 13, 'avg day move': 0.15304271444309153, 'closed near high': 0.5384615384615384, 'next day long net (o2c)': -0.024542195566984365, 'next day close-to-close': -0.034698210445348765, 'n with next day': 12, 'up by Fri': 0.23076923076923078, 'history next day long net': -0.007376168676483434, 'history n': 9746}, {'ext_b': '<5%', 'movers': 11, 'avg day move': 0.16248696812128155, 'closed near high': 0.9090909090909091, 'next day long net (o2c)': -0.023272778940788313, 'next day close-to-close': -0.03528036184369818, 'n with next day': 9, 'up by Fri': 0.18181818181818182, 'history next day long net': -0.007291607678741265, 'history n': 5141}, {'ext_b': '50%+', 'movers': 7, 'avg day move': 0.34321382588488253, 'closed near high': 0.42857142857142855, 'next day long net (o2c)': 0.01740894598176867, 'next day close-to-close': 0.029746960761626345, 'n with next day': 6, 'up by Fri': 0.5714285714285714, 'history next day long net': -0.004223434016377361, 'history n': 3812}
- By chart shape: {'shape': 'intraday run', 'movers': 168, 'avg day move': 0.2688488210181284, 'closed near high': 0.7738095238095238, 'next day long net (o2c)': -0.03825548875186291, 'next day close-to-close': -0.05412304069393884, 'n with next day': 130, 'up by Fri': 0.22023809523809523, 'history next day long net': -0.008422238118696551, 'history n': 58378}, {'shape': 'gap & go', 'movers': 55, 'avg day move': 0.5464695954720964, 'closed near high': 0.45454545454545453, 'next day long net (o2c)': -0.07046818154246169, 'next day close-to-close': -0.06330405194514488, 'n with next day': 40, 'up by Fri': 0.2, 'history next day long net': -0.007564945688292857, 'history n': 26079}, {'shape': 'gap & fade', 'movers': 17, 'avg day move': 0.9516961392435337, 'closed near high': 0.058823529411764705, 'next day long net (o2c)': -0.002201514991861068, 'next day close-to-close': -0.06924009276789997, 'n with next day': 14, 'up by Fri': 0.29411764705882354, 'history next day long net': -0.009230026143730913, 'history n': 5284}
- Share the crawler flagged: 0.420833
- Crawler lead, median minutes: 134.561
- Moves with no news: 0.575
- Themes: accelerating, resumes, flight, halt, bringing, momentum

Nightly (2026-12-11): 80 new signals, 42 closed, 208 open, 49 closed in total.

Ideas sent to the research loop so far: 6.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-14 close. Conditions: VIX 20-30, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,018 on £2,000 paid in, +18 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,018, +18 since 4 Dec, 10 of 10 slots in use, 0 closed.

Full record (every pick, no cap): started with 27 positions; 30 open, 11 closed at +1.25% a trade (6 wins); picks made live: 14, closed 1 at -2.55%.

Picks for the next open: SKYD buy from insider_buyback_book_long main (expected +0.80%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| RC | short | reverse_split_short small | 2026-12-09 | +27.24% | 1 | yes |
| HAS | buy | first_new_high_long main | 2026-10-21 | +7.40% | 2 |  |
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | +0.34% | 4 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -15.64% | 4 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +15.24% | 4 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +17.81% | 4 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | -0.86% | 4 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -6.64% | 4 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | -2.08% | 5 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -27.57% | 5 |  |
| MEI | short | deadcat_short small | 2026-12-14 | -1.09% | 9 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -19.86% | 10 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -3.25% | 10 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -2.10% | 10 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +15.06% | 10 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -2.20% | 12 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +3.56% | 14 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -6.50% | 16 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -11.90% | 16 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | -2.46% | 17 | yes |
| MBX | buy | gap_hold_long main | 2026-12-10 | +1.04% | 17 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | -0.85% | 18 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | +2.60% | 18 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -4.17% | 18 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | +7.05% | 19 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | -0.76% | 19 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | -1.33% | 27 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +2.66% | 30 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -6.41% | 30 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.01% | 43 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 1 at +22.19%; gap_hold_long 1 at +9.18%; reverse_split_short 2 at -44.22%.

## News-type tracker (how stocks move after each kind of news; descriptive)

198,583 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 77711 | +0.04% | -0.06% | -0.08% | -0.56% |
| earnings | 25220 | -0.03% | -0.12% | -0.10% | -0.64% |
| contract/deal | 20303 | +0.24% | +0.09% | -0.15% | -0.69% |
| m&a | 8494 | +0.32% | +0.00% | -0.26% | -1.05% |
| analyst up | 8268 | +0.68% | +0.66% | -0.06% | -0.25% |
| ai/tech theme | 7376 | +0.22% | -0.08% | -0.18% | -0.98% |
| fda/clinical | 5738 | +0.08% | -0.30% | -0.25% | -0.98% |
| guidance up | 5612 | +0.31% | +0.38% | -0.08% | -0.20% |
| offering | 4014 | -1.10% | -1.38% | -0.62% | -1.75% |
| legal | 3841 | -0.13% | -0.21% | +0.04% | -0.10% |
| buyback/dividend | 3761 | +0.36% | +0.29% | -0.00% | -0.34% |
| analyst down | 3613 | -0.84% | -0.83% | -0.06% | +0.07% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- ai/tech theme, price under $5: -4.62% (x_d5) vs -0.98% for the type, 1383 events
- offering, own_history big movers before (5%+): -5.26% (x_d5) vs -1.75% for the type, 487 events
- offering, size under $300m: -5.08% (x_d5) vs -1.64% for the type, 934 events
- offering, price under $5: -5.18% (x_d5) vs -1.75% for the type, 960 events
- ai/tech theme, size under $300m: -4.29% (x_d5) vs -0.89% for the type, 1172 events
- ai/tech theme, traded_value under $3m/day: -4.14% (x_d5) vs -0.98% for the type, 1377 events
- ai/tech theme, own_history big movers before (5%+): -4.02% (x_d5) vs -0.98% for the type, 768 events
- contract/deal, price under $5: -3.48% (x_d5) vs -0.69% for the type, 3024 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-11 close: 80 new, 2561 open, 122 closed today, 4232 closed in the last 45 days.

New signals (entered at the next open if an idea were live): MEI short (deadcat_short small, FAIL, near miss); CYPH short (reverse_split_short small, FAIL, near miss); AWR long (accumulation_breakout_long small, FAIL); CARS long (bear_market_leader_long small, FAIL); CPA long (bear_market_leader_long main, FAIL); DDI long (bear_market_leader_long small, FAIL); FENC long (bear_market_leader_long small, FAIL); IBEX long (bear_market_leader_long small, FAIL); LLYVK long (bear_market_leader_long main, FAIL); LYV long (bear_market_leader_long main, FAIL); MLAB long (bear_market_leader_long small, FAIL); TLS long (bear_market_leader_long small, FAIL); ULCC long (bear_market_leader_long main, FAIL); CAL short (bear_rally_fade_short small, FAIL); QFIN short (bear_rally_fade_short small, FAIL); VSEC short (bear_rally_fade_short main, FAIL); GME short (crash_drift_short main, FAIL); RH short (crash_drift_short main, FAIL); WSBC long (earnings_premium_long main, FAIL); OBX short (ipo_breakdown_short small, FAIL); TOL short (late_results_short main, FAIL); LIFE long (leader_pullback_long main, FAIL); GME long (leader_shock_long main, FAIL); BSP short (lockup_short main, FAIL); MBGL short (lockup_short main, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| inplay_crash_short | small | FAIL | 0 | 0 | 25 | +6.75% | 15 |
| dtc_short | small | FAIL | 0 | 24 | 47 | +6.37% | 31 |
| lottery_short | small | FAIL | 0 | 10 | 10 | +6.02% | 4 |
| deadcat_short | main | FAIL | 0 | 2 | 31 | +4.96% | 21 |
| inplay_crash_short | main | FAIL | 0 | 3 | 17 | +4.93% | 10 |
| crash_drift_short | small | FAIL | 0 | 1 | 22 | +4.72% | 13 |
| new_low_capitulation_long | main | FAIL | 2 | 10 | 34 | +4.67% | 19 |
| dilution_short | main | FAIL | 0 | 5 | 10 | +4.42% | 6 |
| rs_crash_day_long | main | FAIL | 0 | 23 | 59 | +3.40% | 36 |
| dilution_short | small | FAIL | 0 | 7 | 24 | +3.06% | 15 |
| overnight_momentum_long | main | FAIL | 0 | 22 | 13 | +2.95% | 7 |
| lottery_short | main | FAIL | 0 | 10 | 10 | +2.89% | 4 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | +0.91% | 38 |
| theme_laggard_long | main | FAIL | 8 | 5 | 570 | +0.85% | 305 |
| same_month_seasonality_long | small | FAIL | 0 | 10 | 10 | +0.55% | 6 |
| dtc_short | main | FAIL | 0 | 25 | 47 | +0.52% | 25 |
| rs_crash_day_long | small | FAIL | 0 | 9 | 39 | +0.48% | 19 |
| pre_holiday_long | small | FAIL | 0 | 0 | 20 | +0.45% | 10 |
| short_ratio_low_long | small | FAIL | 0 | 45 | 97 | +0.36% | 39 |
| short_capitulation_long | small | FAIL | 0 | 3 | 40 | +0.32% | 20 |
| leader_shock_long | main | FAIL | 1 | 6 | 24 | +0.20% | 13 |
| volume_quiet_long | main | FAIL | 22 | 64 | 57 | +0.14% | 34 |
| theme_laggard_long | small | FAIL | 2 | 0 | 235 | +0.06% | 110 |
| overnight_momentum_long | small | FAIL | 0 | 8 | 36 | +0.06% | 13 |
| gap_hold_long | small | FAIL | 0 | 6 | 15 | +0.03% | 7 |
| si_breakout_long | main | FAIL | 0 | 1 | 27 | -0.09% | 13 |
| crash_drift_short | main | FAIL | 2 | 15 | 77 | -0.33% | 43 |
| follow_through_long | main | FAIL | 0 | 0 | 477 | -0.52% | 230 |
| close_location_long | main | FAIL | 0 | 29 | 18 | -0.70% | 9 |
| newsless_reversal_long | small | FAIL | 0 | 56 | 109 | -0.94% | 48 |

## Situations and book risk (records only)

240 stocks labelled on 2026-12-14; market cell 20-30|down|normal. halt_reopen 11, offering 8, reverse_split 1, earnings 2, news_gap_up 10, news_gap_down 3, no_news_gap_up 12, no_news_gap_down 2, news_mover_up 23, news_mover_down 20, no_news_mover_up 58, no_news_mover_down 27, news_no_move 17, quiet 46.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| MBX | forward_book | gap_hold_long | offering | offering |  |  |
| BNAI | forward_book | crash_odds_short | news_mover_down | listing/compliance | down 15%+ | mixed |
| CYPH | forward_book | reverse_split_short | no_news_mover_down | no news | down 5-10% | bear |
| RC | forward_book | reverse_split_short | no_news_mover_down | no news | down 10-15% | bear |
| APP | setup | reclaim | news_no_move | guidance | down 0-5% |  |
| BHVN | forward_book | insider_buyback_book_long | news_no_move | analyst |  |  |
| DEO | forward_book | first_new_high_long | news_no_move | filing/other news |  |  |
| EXPE | setup | reclaim | news_no_move | analyst | down 0-5% |  |
| IPX | forward_book | new_low_capitulation_long | news_no_move | filing/other news |  |  |
| SF | forward_book | insider_buyback_book_long | news_no_move | analyst |  |  |
| SLGL | forward_book | squeeze_short_live_rule | news_no_move | filing/other news |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | fda/clinical |  |  |

- forward_account: 5 positions, long 12.86%, short 4.96%. Inside every cap.
- forward_all: 30 positions, long 125.0%, short 25.0%. Over: gross 150.0% against a cap of 100%; long 125.0% against a cap of 80%.

Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on.

## Signal ledger: 11 reclaim signals recorded over 5 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |
|---|---|---|---|---|---|---|---|
| APP | 29 | 29 | 17 | -2.57% | -1.21% | -0.95% | skip (score 29.0 below 70) |
| EXPE | 26 | 26 | 13 | -2.64% | -1.24% | +0.08% | skip (score 26.0 below 70) |

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 9 | +0.17% | 56% | -0.35% | +0.51 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 11 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-14: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (11 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (10 shadow signals with full features; the model starts at 300).
