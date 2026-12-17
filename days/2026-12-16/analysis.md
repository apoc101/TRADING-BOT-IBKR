# Post-day analysis, 2026-12-16

Written 17 Dec 2026 01:35 UK.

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
- Signal ledger: 4 reclaim signal(s) recorded today, 16 in all.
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
- SHADOW: new setups tonight (records only, not traded): gap_hold_long JBL
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 10 of 24 strategies on; 1 pick(s) lined up for the next open: WOR buy (gap_hold_long small).
- SWITCHER account: £2,024 on £2,000 paid in (+24 since the forward test began on 4 Dec), 4 of 5 slots in use; full record 28 open, 13 closed at +3.88% a trade.
- SWITCHER 10-slot account (recorded only): £2,010 (+10 since 4 Dec), 9 of 10 slots in use, against £2,024 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-07', '2026-12-11']; indexes SPY -0.0313016, QQQ -0.0211488, IWM -0.0455039; moves with no news 57%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-16: JBL
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, own_history big movers before (5%+): -5.8% d5 vs -1.8% for the type (508 events); offering, price under $5: -5.5% d5 vs -1.8% for the type (988 events); offering, size under $300m: -5.4% d5 vs -1.8% for the type (960 events)
- SIGNALS (research loop, records only): 75 new signal(s) on the 2026-12-16 close from 28 idea(s), 1 from ideas that passed or nearly passed; 4257 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is inplay_crash_short main at +6.37% a trade over 17 closed (9 wins) [FAIL].
- SITUATIONS: held or set up today and in a named event: JBL (earnings).

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 26 of 25
- Live signals seen by the bot: 4, bought 0
  - skipped, score N below N: 4
- Problems: none

## The whole pipeline

Nothing needs your attention from the other bots.

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 4 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 30 of 30 checks clear |


## News lab: what prices did after each kind of news

24406 of 26022 stored signals measured over 10 day(s) from 2026-12-03; 11205 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 4254 | -0.03% | -0.14% (3710) | -0.53% (1473) | 46% | 0.28% | yes |
| other news | 830 | -0.06% | -0.18% (716) | -0.64% (309) | 45% | 0.28% | yes |
| insider sell | 636 | -0.13% | -0.38% (559) | -0.25% (256) | 44% | 0.28% | yes |
| sec 8k | 520 | -0.03% | +0.09% (435) | -0.73% (200) | 48% | 0.28% | yes |
| legal | 196 | +0.15% | +0.14% (174) | -0.39% (72) | 44% | 0.28% | yes |
| 8 k 7.01 | 183 | -0.08% | +0.07% (146) | -2.46% (71) | 46% | 0.28% | yes |
| 8 k 5.02 | 176 | -0.26% | -0.02% (158) | -0.46% (71) | 48% | 0.28% | yes |
| sec 6k | 173 | +0.06% | +0.25% (145) | +0.79% (42) | 54% | 0.28% | yes |
| 8 k 8.01 | 162 | +0.54% | +0.43% (139) | -0.43% (67) | 52% | 0.28% | yes |
| dividend | 118 | -0.09% | -0.05% (101) | -0.79% (41) | 48% | 0.28% | yes |
| product launch | 110 | -0.28% | -0.19% (100) | -1.87% (45) | 50% | 0.28% | yes |
| insider buy | 97 | +0.09% | -0.17% (81) | -2.97% (25) | 43% | 0.28% | yes |
| 8 k 1.01 | 64 | -0.34% | -0.06% (53) | -1.74% (27) | 47% | 0.28% | yes |
| merger acquisition | 62 | -0.51% | -0.17% (47) | -2.11% (27) | 53% | 0.28% | yes |
| offering | 61 | +0.41% | +0.69% (55) | -2.58% (19) | 58% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 7081 | -0.22% | +0.03% (6296) | +0.35% (2822) | 46% | 0.50% | yes |
| other news | 1923 | -0.25% | +0.44% (1689) | +5.76% (834) | 46% | 0.84% | yes |
| sec 8k | 1458 | -0.57% | +11.36% (1275) | +29.47% (612) | 46% | 1.05% | yes |
| insider sell | 1076 | -0.27% | -0.46% (968) | -0.71% (525) | 45% | 0.37% | yes |
| sec 6k | 789 | -0.21% | +7.02% (697) | +36.66% (342) | 51% | 1.15% | yes |
| mover 10% | 779 | +0.54% | +2.88% (705) | +19.51% (302) | 41% | 1.60% | yes |
| insider buy | 460 | -0.13% | +0.08% (390) | -1.18% (172) | 46% | 0.61% | yes |
| 8 k 7.01 | 458 | -0.82% | +43.59% (402) | +75.67% (195) | 42% | 1.02% | yes |
| mover 25% | 452 | +0.76% | +3.57% (405) | +13.11% (210) | 36% | 1.61% | yes |
| 8 k 8.01 | 439 | -0.41% | +0.36% (367) | +9.66% (178) | 47% | 0.85% | yes |
| legal | 430 | -0.43% | -1.13% (383) | -2.37% (192) | 42% | 0.74% | yes |
| 8 k 5.02 | 372 | -1.31% | -2.47% (337) | -3.24% (166) | 43% | 0.79% | yes |
| offering | 271 | -1.24% | -3.72% (241) | +26.14% (111) | 44% | 1.72% | yes |
| 8 k 1.01 | 223 | -0.42% | -1.37% (196) | +11.33% (96) | 44% | 1.23% | yes |
| volatility pause | 217 | +2.71% | -1.69% (202) | -7.51% (97) | 43% | 0.67% | yes |

By market mood (next day, against SPY): market up over 5 days +37.60% over 1963 events; market down over 5 days -0.62% over 19738 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 505. Last publish 2026-12-16.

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
| reverse_split_short | small | +8.31% | 2 | +15.15% | 0 |
| smallcap_fade_short_book | small | +5.96% | 4 | +8.58% | 0 |
| strategy_switch_book | main | +2.27% | 10 | +3.08% | 0 |
| strategy_switch_book | small | +2.27% | 10 | +3.08% | 0 |
| strategy_switch_v12 | main | +2.34% | 12 | +4.77% | 0 |
| strategy_switch_v13 | main | +2.35% | 9 | +4.93% | 0 |
| strategy_switch_v13 | small | +2.35% | 9 | +4.93% | 0 |
| strategy_switch_v2 | main | +2.28% | 9 | +3.58% | 0 |
| strategy_switch_v2 | small | +2.28% | 9 | +3.58% | 0 |
| strategy_switch_v5 | main | +2.32% | 10 | +0.89% | 0 |
| strategy_switch_v7 | main | +2.39% | 10 | +3.08% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-16: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | JBL, MBX | JBL |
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

Nightly (2026-12-16): 75 new signals, 48 closed, 555 open, 187 closed in total.

Ideas sent to the research loop so far: 6.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-16 close. Conditions: VIX 20-30, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,024 on £2,000 paid in, +24 since 4 Dec, 4 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,010, +10 since 4 Dec, 9 of 10 slots in use, 1 closed.

Full record (every pick, no cap): started with 27 positions; 28 open, 13 closed at +3.88% a trade (8 wins); picks made live: 14, closed 2 at +13.43%.

Picks for the next open: WOR buy from gap_hold_long small (expected +3.42%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | +4.60% | 2 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -15.64% | 2 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +21.19% | 2 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +15.88% | 2 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | -9.85% | 2 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -6.95% | 2 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | -2.25% | 3 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -31.76% | 3 |  |
| MEI | short | deadcat_short small | 2026-12-14 | -3.09% | 7 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -21.45% | 8 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -5.25% | 8 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -3.10% | 8 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +13.11% | 8 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -3.69% | 10 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +0.94% | 12 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -7.28% | 14 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -10.70% | 14 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | -0.93% | 15 | yes |
| MBX | buy | gap_hold_long main | 2026-12-10 | +5.01% | 15 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | -4.73% | 16 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | +0.21% | 16 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -5.92% | 16 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | +9.04% | 17 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | -1.09% | 17 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | -3.35% | 25 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | -2.03% | 28 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -6.28% | 28 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -6.95% | 41 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 2 at +14.74%; gap_hold_long 1 at +9.18%; reverse_split_short 3 at -19.68%.

## News-type tracker (how stocks move after each kind of news; descriptive)

202,283 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 79328 | +0.03% | -0.07% | -0.09% | -0.58% |
| earnings | 25350 | -0.03% | -0.11% | -0.10% | -0.64% |
| contract/deal | 20647 | +0.24% | +0.08% | -0.17% | -0.70% |
| m&a | 8648 | +0.31% | -0.01% | -0.27% | -1.07% |
| analyst up | 8400 | +0.67% | +0.66% | -0.06% | -0.24% |
| ai/tech theme | 7531 | +0.22% | -0.06% | -0.19% | -0.97% |
| fda/clinical | 5880 | +0.07% | -0.30% | -0.27% | -0.99% |
| guidance up | 5660 | +0.30% | +0.37% | -0.08% | -0.18% |
| offering | 4102 | -1.12% | -1.42% | -0.65% | -1.85% |
| legal | 3969 | -0.13% | -0.21% | +0.01% | -0.13% |
| buyback/dividend | 3893 | +0.34% | +0.29% | -0.03% | -0.35% |
| analyst down | 3706 | -0.85% | -0.84% | -0.07% | +0.06% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, own_history big movers before (5%+): -5.84% (x_d5) vs -1.85% for the type, 508 events
- offering, price under $5: -5.53% (x_d5) vs -1.85% for the type, 988 events
- offering, size under $300m: -5.44% (x_d5) vs -1.78% for the type, 960 events
- ai/tech theme, price under $5: -4.48% (x_d5) vs -0.97% for the type, 1424 events
- ai/tech theme, size under $300m: -4.26% (x_d5) vs -0.91% for the type, 1208 events
- ai/tech theme, traded_value under $3m/day: -4.03% (x_d5) vs -0.97% for the type, 1415 events
- ai/tech theme, own_history big movers before (5%+): -4.00% (x_d5) vs -0.97% for the type, 788 events
- contract/deal, price under $5: -3.55% (x_d5) vs -0.70% for the type, 3092 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-16 close: 75 new, 4257 open, 157 closed today, 5360 closed in the last 45 days.

New signals (entered at the next open if an idea were live): JBL long (gap_hold_long main, FAIL, near miss); ALKS long (bear_market_leader_long main, FAIL); HAE long (bear_market_leader_long main, FAIL); ORKA long (bear_market_leader_long main, FAIL); PVLA long (bear_market_leader_long main, FAIL); WOR long (bear_market_leader_long small, FAIL); EXK short (bear_rally_fade_short main, FAIL); JBL short (bear_rally_fade_short main, FAIL); ALKS short (close_spike_nonews_short main, FAIL); CINF long (dividend_month_long main, FAIL); GTY long (dividend_month_long small, FAIL); INVH long (dividend_month_long main, FAIL); LAMR long (dividend_month_long main, FAIL); SHIP long (dividend_month_long small, FAIL); ANGO long (earnings_premium_long small, FAIL); APLD long (earnings_premium_long main, FAIL); HELE long (earnings_premium_long small, FAIL); LEVI long (earnings_premium_long main, FAIL); PEP long (earnings_premium_long main, FAIL); VVVV short (foreign_ipo_short small, FAIL); PRAX long (gap_down_reclaim_long main, FAIL); WOR long (gap_hold_long small, FAIL); AMRX long (leader_pullback_long main, FAIL); CERT long (leader_pullback_long main, FAIL); CRL long (leader_pullback_long main, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| inplay_crash_short | main | FAIL | 0 | 0 | 17 | +6.37% | 9 |
| inplay_crash_short | small | FAIL | 0 | 0 | 22 | +5.48% | 12 |
| new_low_capitulation_long | main | FAIL | 0 | 12 | 23 | +5.02% | 11 |
| crash_drift_short | small | FAIL | 0 | 1 | 20 | +4.76% | 12 |
| inventory_glut_short | main | FAIL | 0 | 3 | 10 | +4.57% | 7 |
| deadcat_short | main | FAIL | 0 | 2 | 27 | +4.16% | 18 |
| overnight_momentum_long | main | FAIL | 0 | 22 | 16 | +3.65% | 9 |
| daytime_reversal_short | main | FAIL | 0 | 9 | 10 | +3.52% | 4 |
| dtc_short | small | FAIL | 0 | 17 | 30 | +3.46% | 21 |
| rs_crash_day_long | main | FAIL | 0 | 23 | 59 | +3.40% | 36 |
| leader_shock_long | main | FAIL | 0 | 3 | 20 | +2.86% | 12 |
| cash_runway_short | small | FAIL | 0 | 2 | 59 | +2.54% | 33 |
| accruals_long | main | FAIL | 0 | 5 | 30 | +2.10% | 15 |
| rd_intensity_long | small | FAIL | 0 | 5 | 10 | +2.00% | 5 |
| earnings_yield_long | small | FAIL | 0 | 1 | 10 | +1.97% | 4 |
| leader_pullback_long | small | FAIL | 0 | 7 | 11 | +1.96% | 7 |
| dtc_short | main | FAIL | 0 | 20 | 30 | +1.57% | 18 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | +1.56% | 46 |
| volume_quiet_long | main | FAIL | 6 | 83 | 48 | +0.95% | 29 |
| theme_laggard_long | main | FAIL | 10 | 9 | 556 | +0.89% | 301 |
| rs_crash_day_long | small | FAIL | 0 | 9 | 39 | +0.48% | 19 |
| short_capitulation_long | small | FAIL | 6 | 5 | 36 | +0.31% | 18 |
| theme_laggard_long | small | FAIL | 2 | 3 | 225 | +0.30% | 107 |
| post_exdiv_rebound_long | small | FAIL | 0 | 2 | 10 | +0.17% | 5 |
| pre_holiday_long | small | FAIL | 0 | 0 | 20 | +0.12% | 8 |
| follow_through_long | main | FAIL | 0 | 0 | 388 | +0.02% | 195 |
| dividend_stop_short | main | FAIL | 0 | 2 | 10 | -0.02% | 5 |
| leader_pullback_long | main | FAIL | 3 | 21 | 18 | -0.03% | 10 |
| crash_drift_short | main | FAIL | 0 | 15 | 63 | -0.04% | 37 |
| short_capitulation_long | main | FAIL | 4 | 17 | 39 | -0.19% | 19 |

## Situations and book risk (records only)

210 stocks labelled on 2026-12-16; market cell 20-30|down|normal. halt_reopen 6, offering 8, earnings 7, news_gap_up 22, news_gap_down 4, no_news_gap_up 13, no_news_gap_down 2, news_mover_up 13, news_mover_down 8, no_news_mover_up 29, no_news_mover_down 31, news_no_move 28, quiet 39.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| JBL | setup | gap_hold_long | earnings | earnings | up 15%+ |  |
| TER | setup | reclaim | news_gap_up | analyst | up 5-10% |  |
| FICO | setup | reclaim | news_mover_up | contract/deal | up 5-10% | mixed |
| APP | setup | reclaim | news_no_move | m&a | up 0-5% |  |
| CYPH | forward_book | reverse_split_short | news_no_move | filing/other news |  |  |
| DAKT | forward_book | new_low_capitulation_long | news_no_move | filing/other news |  |  |
| ELE | forward_book | new_low_capitulation_long | news_no_move | guidance |  |  |
| HAS | forward_book | first_new_high_long | news_no_move | contract/deal | up 0-5% |  |
| MAMA | forward_book | new_low_capitulation_long | news_no_move | insider/stake |  |  |
| MBX | forward_book | gap_hold_long | news_no_move | insider/stake |  |  |
| MEI | forward_book | deadcat_short | news_no_move | buyback/dividend |  |  |
| ORCL | setup | reclaim | news_no_move | fda/clinical | up 0-5% |  |
| SF | forward_book | insider_buyback_book_long | news_no_move | analyst |  |  |
| SMMT | forward_book | gap_hold_long | news_no_move | guidance |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | m&a | down 0-5% | mixed |

- forward_account: 4 positions, long 12.81%, short 0%. Inside every cap.
- forward_all: 28 positions, long 120.0%, short 20.0%. Over: gross 140.0% against a cap of 100%; long 120.0% against a cap of 80%; situation news_no_move (long) 35.0% against a cap of 30%.

Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on.

## Signal ledger: 16 reclaim signals recorded over 7 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |
|---|---|---|---|---|---|---|---|
| APP | 29 | 29 | 19 | -3.08% | +0.73% | -0.62% | skip (score 29.0 below 70) |
| FICO | 20 | 20 | 6 | -2.99% | +1.79% | +1.79% | skip (score 20.0 below 70) |
| ORCL | 20 | 20 | 19 | -3.96% | +1.26% | +0.07% | skip (score 20.0 below 70) |
| TER | 10 | 10 | 18 | -2.56% | +1.76% | +0.15% | skip (score 10.0 below 70) |

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 14 | +0.50% | 64% | -0.10% | +0.60 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 16 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-16: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (16 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (15 shadow signals with full features; the model starts at 300).
