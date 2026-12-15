# Post-day analysis, 2026-12-15

Written 15 Dec 2026 21:38 UK.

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
- Signal ledger: 1 reclaim signal(s) recorded today, 12 in all.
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
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 10 of 24 strategies on; no new picks.
- SWITCHER account: £2,022 on £2,000 paid in (+22 since the forward test began on 4 Dec), 4 of 5 slots in use; full record 29 open, 12 closed at +3.60% a trade.
- SWITCHER 10-slot account (recorded only): £2,015 (+15 since 4 Dec), 9 of 10 slots in use, against £2,022 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-07', '2026-12-11']; indexes SPY -0.0313016, QQQ -0.0211488, IWM -0.0455039; moves with no news 57%
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, own_history big movers before (5%+): -5.6% d5 vs -1.8% for the type (498 events); offering, price under $5: -5.4% d5 vs -1.8% for the type (976 events); offering, size under $300m: -5.3% d5 vs -1.7% for the type (951 events)
- SIGNALS (research loop, records only): 203 new signal(s) on the 2026-12-14 close from 38 idea(s), 0 from ideas that passed or nearly passed; 3467 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is inplay_crash_short small at +6.76% a trade over 23 closed (13 wins) [FAIL].
- SITUATIONS: held or set up today and in a named event: MBX (offering), ELE (earnings).

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 26 of 25
- Live signals seen by the bot: 1, bought 0
  - skipped, score N below N: 1
- Problems: none

## The whole pipeline

Nothing needs your attention from the other bots.

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 1 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 30 of 30 checks clear |


## News lab: what prices did after each kind of news

21716 of 22341 stored signals measured over 9 day(s) from 2026-12-03; 9732 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 3710 | -0.04% | -0.17% (3099) | -0.37% (913) | 46% | 0.28% | yes |
| other news | 716 | -0.01% | -0.14% (605) | -0.39% (214) | 46% | 0.28% | yes |
| insider sell | 559 | -0.20% | -0.46% (494) | -0.63% (184) | 43% | 0.28% | yes |
| sec 8k | 435 | +0.08% | -0.07% (371) | -0.84% (141) | 48% | 0.28% | yes |
| legal | 174 | +0.15% | -0.01% (148) | -0.41% (54) | 44% | 0.28% | yes |
| 8 k 5.02 | 158 | -0.19% | -0.00% (136) | -0.89% (51) | 48% | 0.28% | yes |
| 8 k 7.01 | 146 | +0.14% | -0.08% (123) | -2.83% (50) | 46% | 0.28% | yes |
| sec 6k | 145 | +0.22% | +0.38% (118) | +2.68% (21) | 56% | 0.28% | yes |
| 8 k 8.01 | 139 | +0.61% | -0.28% (120) | -0.65% (47) | 48% | 0.28% | yes |
| dividend | 101 | -0.19% | -0.13% (90) | -0.21% (25) | 49% | 0.27% | yes |
| product launch | 100 | -0.32% | -0.38% (78) | -1.28% (31) | 49% | 0.28% | yes |
| insider buy | 81 | +0.02% | -0.47% (65) | -3.42% (15) | 40% | 0.28% | yes |
| offering | 55 | -0.17% | -0.19% (47) | -3.42% (14) | 57% | 0.28% | yes |
| 8 k 1.01 | 53 | -0.17% | -0.87% (44) | -2.25% (25) | 43% | 0.28% | yes |
| merger acquisition | 47 | -0.17% | -0.04% (42) | -1.96% (19) | 55% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 6296 | -0.21% | +0.13% (5405) | +1.11% (1858) | 47% | 0.50% | yes |
| other news | 1690 | -0.10% | +0.69% (1446) | -0.97% (647) | 46% | 0.79% | yes |
| sec 8k | 1278 | -0.50% | +13.01% (1116) | +39.30% (461) | 45% | 1.07% | yes |
| insider sell | 968 | -0.24% | -0.44% (874) | -1.02% (406) | 45% | 0.37% | yes |
| mover 10% | 708 | +0.61% | +3.14% (616) | +28.24% (220) | 40% | 1.61% | yes |
| sec 6k | 697 | +0.16% | +8.12% (603) | +23.58% (266) | 51% | 1.09% | yes |
| mover 25% | 406 | +0.79% | +4.21% (367) | +17.45% (166) | 34% | 1.59% | yes |
| 8 k 7.01 | 404 | -0.71% | +50.08% (350) | +98.74% (146) | 41% | 1.08% | yes |
| insider buy | 391 | -0.01% | -0.20% (327) | -1.17% (110) | 46% | 0.61% | yes |
| legal | 383 | -0.42% | -1.18% (335) | -2.50% (154) | 42% | 0.71% | yes |
| 8 k 8.01 | 369 | -0.29% | +0.08% (323) | +14.82% (128) | 45% | 0.81% | yes |
| 8 k 5.02 | 338 | -1.28% | -2.35% (301) | -3.63% (126) | 42% | 0.80% | yes |
| offering | 241 | -1.44% | -3.61% (213) | +36.27% (87) | 45% | 1.54% | yes |
| volatility pause | 202 | +3.45% | -1.00% (175) | -6.05% (80) | 44% | 0.66% | yes |
| 8 k 1.01 | 196 | -0.59% | -1.47% (173) | +16.93% (74) | 42% | 1.18% | yes |

By market mood (next day, against SPY): market up over 5 days +37.60% over 1963 events; market down over 5 days -0.63% over 16954 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 485. Last publish 2026-12-15.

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
| reverse_split_short | small | +8.31% | 1 | +0.89% | 0 |
| smallcap_fade_short_book | small | +5.96% | 4 | +7.81% | 0 |
| strategy_switch_book | main | +2.27% | 9 | +2.35% | 0 |
| strategy_switch_book | small | +2.27% | 9 | +2.35% | 0 |
| strategy_switch_v12 | main | +2.34% | 10 | +2.57% | 0 |
| strategy_switch_v13 | main | +2.35% | 8 | +3.12% | 0 |
| strategy_switch_v13 | small | +2.35% | 8 | +3.12% | 0 |
| strategy_switch_v2 | main | +2.28% | 8 | +3.02% | 0 |
| strategy_switch_v2 | small | +2.28% | 8 | +3.02% | 0 |
| strategy_switch_v5 | main | +2.32% | 9 | +0.53% | 0 |
| strategy_switch_v7 | main | +2.39% | 9 | +2.35% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-15: 3 running, 5 waiting for data or code.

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

Nightly (2026-12-14): 203 new signals, 46 closed, 317 open, 95 closed in total.

Ideas sent to the research loop so far: 6.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-15 close. Conditions: VIX 20-30, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,022 on £2,000 paid in, +22 since 4 Dec, 4 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,015, +15 since 4 Dec, 9 of 10 slots in use, 1 closed.

Full record (every pick, no cap): started with 27 positions; 29 open, 12 closed at +3.60% a trade (7 wins); picks made live: 14, closed 2 at +13.43%.

Picks for the next open: none.

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| HAS | buy | first_new_high_long main | 2026-10-21 | +5.93% | 1 |  |
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | +4.37% | 3 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -22.43% | 3 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +21.27% | 3 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +18.66% | 3 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | -7.63% | 3 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -7.58% | 3 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | -4.33% | 4 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -29.26% | 4 |  |
| MEI | short | deadcat_short small | 2026-12-14 | -3.27% | 8 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -24.02% | 9 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -6.18% | 9 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -2.35% | 9 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +13.06% | 9 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -3.79% | 11 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +2.33% | 13 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -8.30% | 15 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -10.76% | 15 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | -2.79% | 16 | yes |
| MBX | buy | gap_hold_long main | 2026-12-10 | +4.19% | 16 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | -0.47% | 17 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -0.75% | 17 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -4.80% | 17 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | +9.33% | 18 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | -1.64% | 18 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | -1.26% | 26 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | -2.19% | 29 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -8.51% | 29 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.09% | 42 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 1 at +22.19%; gap_hold_long 1 at +9.18%; reverse_split_short 3 at -19.68%.

## News-type tracker (how stocks move after each kind of news; descriptive)

200,626 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 78602 | +0.04% | -0.05% | -0.08% | -0.56% |
| earnings | 25303 | -0.03% | -0.11% | -0.10% | -0.64% |
| contract/deal | 20491 | +0.23% | +0.09% | -0.16% | -0.69% |
| m&a | 8562 | +0.31% | -0.01% | -0.28% | -1.07% |
| analyst up | 8339 | +0.67% | +0.67% | -0.05% | -0.24% |
| ai/tech theme | 7463 | +0.21% | -0.07% | -0.18% | -0.95% |
| fda/clinical | 5822 | +0.07% | -0.29% | -0.25% | -0.99% |
| guidance up | 5635 | +0.31% | +0.38% | -0.08% | -0.18% |
| offering | 4071 | -1.11% | -1.42% | -0.61% | -1.81% |
| legal | 3915 | -0.14% | -0.21% | +0.04% | -0.10% |
| buyback/dividend | 3835 | +0.35% | +0.30% | -0.02% | -0.34% |
| analyst down | 3675 | -0.85% | -0.83% | -0.07% | +0.06% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, own_history big movers before (5%+): -5.60% (x_d5) vs -1.81% for the type, 498 events
- offering, price under $5: -5.40% (x_d5) vs -1.81% for the type, 976 events
- offering, size under $300m: -5.30% (x_d5) vs -1.73% for the type, 951 events
- ai/tech theme, price under $5: -4.46% (x_d5) vs -0.95% for the type, 1402 events
- ai/tech theme, size under $300m: -4.23% (x_d5) vs -0.88% for the type, 1185 events
- ai/tech theme, traded_value under $3m/day: -3.98% (x_d5) vs -0.95% for the type, 1394 events
- ai/tech theme, own_history big movers before (5%+): -3.94% (x_d5) vs -0.95% for the type, 777 events
- contract/deal, price under $5: -3.47% (x_d5) vs -0.69% for the type, 3059 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-14 close: 203 new, 3467 open, 246 closed today, 4270 closed in the last 45 days.

New signals (entered at the next open if an idea were live): MICC long (bear_market_leader_long small, FAIL); PERI long (bear_market_leader_long small, FAIL); RYTM long (bear_market_leader_long main, FAIL); VSTS long (bear_market_leader_long main, FAIL); XRN long (bear_market_leader_long small, FAIL); YUM long (bear_market_leader_long main, FAIL); BHF short (bear_rally_fade_short main, FAIL); PSQL short (bear_rally_fade_short small, FAIL); AXGN long (close_location_long main, FAIL); BATRK long (close_location_long main, FAIL); BH long (close_location_long main, FAIL); ESRT long (close_location_long small, FAIL); FRHC long (close_location_long main, FAIL); FWRG long (close_location_long small, FAIL); IRD long (close_location_long small, FAIL); MSEX long (close_location_long small, FAIL); OOMA long (close_location_long small, FAIL); OSS long (close_location_long small, FAIL); PAYS long (close_location_long small, FAIL); SXT long (close_location_long main, FAIL); ZIM long (close_location_long main, FAIL); PERI long (coil_breakout_long small, FAIL); APH long (dividend_month_long main, FAIL); HLNE long (dividend_month_long main, FAIL); SGHC long (dividend_month_long main, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| inplay_crash_short | small | FAIL | 0 | 0 | 23 | +6.76% | 13 |
| lottery_short | small | FAIL | 0 | 10 | 10 | +6.02% | 4 |
| crash_drift_short | small | FAIL | 0 | 1 | 21 | +5.35% | 13 |
| inplay_crash_short | main | FAIL | 0 | 2 | 16 | +5.16% | 9 |
| new_low_capitulation_long | main | FAIL | 0 | 12 | 26 | +4.44% | 12 |
| dilution_short | main | FAIL | 0 | 5 | 10 | +4.42% | 6 |
| cash_runway_short | small | FAIL | 0 | 6 | 56 | +4.08% | 33 |
| deadcat_short | main | FAIL | 0 | 2 | 28 | +3.83% | 18 |
| daytime_reversal_short | main | FAIL | 0 | 9 | 10 | +3.52% | 4 |
| dtc_short | small | FAIL | 0 | 17 | 30 | +3.47% | 21 |
| rs_crash_day_long | main | FAIL | 0 | 23 | 59 | +3.40% | 36 |
| dilution_short | small | FAIL | 0 | 7 | 24 | +3.06% | 15 |
| overnight_momentum_long | main | FAIL | 3 | 22 | 13 | +2.95% | 7 |
| accruals_long | main | FAIL | 0 | 5 | 30 | +2.10% | 15 |
| leader_pullback_long | small | FAIL | 0 | 7 | 11 | +1.96% | 7 |
| dtc_short | main | FAIL | 0 | 20 | 30 | +1.57% | 18 |
| volume_quiet_long | main | FAIL | 2 | 84 | 49 | +1.48% | 30 |
| lottery_short | main | FAIL | 0 | 0 | 20 | +1.30% | 9 |
| theme_laggard_long | main | FAIL | 0 | 13 | 552 | +0.98% | 301 |
| leader_shock_long | main | FAIL | 0 | 5 | 20 | +0.58% | 11 |
| same_month_seasonality_long | small | FAIL | 0 | 10 | 10 | +0.55% | 6 |
| rs_crash_day_long | small | FAIL | 0 | 9 | 39 | +0.48% | 19 |
| theme_laggard_long | small | FAIL | 0 | 2 | 226 | +0.33% | 108 |
| dividend_stop_short | main | FAIL | 0 | 2 | 11 | +0.27% | 6 |
| short_capitulation_long | small | FAIL | 3 | 3 | 38 | +0.19% | 20 |
| follow_through_long | main | FAIL | 0 | 0 | 398 | +0.06% | 201 |
| short_capitulation_long | main | FAIL | 6 | 8 | 40 | +0.03% | 20 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | -0.03% | 30 |
| leader_pullback_long | main | FAIL | 1 | 21 | 20 | -0.30% | 11 |
| overnight_momentum_long | small | FAIL | 8 | 0 | 44 | -0.37% | 17 |

## Situations and book risk (records only)

182 stocks labelled on 2026-12-15; market cell 20-30|down|normal. halt_reopen 8, offering 5, earnings 5, news_gap_up 10, news_gap_down 6, no_news_gap_up 3, no_news_gap_down 7, news_mover_up 11, news_mover_down 12, no_news_mover_up 32, no_news_mover_down 31, news_no_move 15, quiet 37.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| MBX | forward_book | gap_hold_long | offering | offering |  |  |
| ELE | forward_book | new_low_capitulation_long | earnings | earnings |  |  |
| BNAI | forward_book | crash_odds_short | no_news_gap_down | no news | up 0-5% | bull |
| SLGL | forward_book | squeeze_short_live_rule | no_news_mover_up | no news | up 5-10% | bull |
| BHVN | forward_book | insider_buyback_book_long | news_no_move | fda/clinical | up 0-5% |  |
| COIN | setup | reclaim | news_no_move | filing/other news | down 0-5% | bear |
| DAKT | forward_book | new_low_capitulation_long | news_no_move | insider/stake |  |  |
| HAS | forward_book | first_new_high_long | news_no_move | contract/deal | down 0-5% |  |
| MD | forward_book | buyback_shrink_long | news_no_move | filing/other news |  |  |
| SF | forward_book | insider_buyback_book_long | news_no_move | analyst |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | filing/other news | up 0-5% |  |
| WCN | forward_book | first_new_high_long | news_no_move | analyst |  |  |

- forward_account: 4 positions, long 12.83%, short 0%. Inside every cap.
- forward_all: 29 positions, long 125.0%, short 20.0%. Over: gross 145.0% against a cap of 100%; long 125.0% against a cap of 80%; situation news_no_move (long) 35.0% against a cap of 30%.

Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on.

## Signal ledger: 12 reclaim signals recorded over 6 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |
|---|---|---|---|---|---|---|---|
| COIN | 10 | 10 | 20 | -2.53% | -0.10% | +0.34% | skip (score 10.0 below 70) |

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 10 | +0.14% | 50% | -0.28% | +0.42 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 12 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-15: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (12 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (11 shadow signals with full features; the model starts at 300).
