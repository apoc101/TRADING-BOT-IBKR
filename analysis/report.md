# Post-day analysis, 2026-12-17

Written 17 Dec 2026 23:49 UK.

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
- Signal ledger: 0 reclaim signal(s) recorded today, 16 in all.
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
- SHADOW: new setups tonight (records only, not traded): gap_hold_long WOLF
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 10 of 24 strategies on; no new picks.
- SWITCHER account: £2,033 on £2,000 paid in (+33 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 29 open, 13 closed at +3.88% a trade.
- SWITCHER 10-slot account (recorded only): £1,954 (-46 since 4 Dec), 10 of 10 slots in use, against £2,033 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-12-07', '2026-12-11']; indexes SPY -0.0313016, QQQ -0.0211488, IWM -0.0455039; moves with no news 57%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-16: JBL
- NEWS TRACKER (descriptive): biggest differences within a news type: offering, own_history big movers before (5%+): -5.8% d5 vs -1.9% for the type (521 events); offering, price under $5: -5.7% d5 vs -1.9% for the type (1003 events); offering, size under $300m: -5.6% d5 vs -1.8% for the type (974 events)
- SIGNALS (research loop, records only): 223 new signal(s) on the 2026-12-17 close from 36 idea(s), 1 from ideas that passed or nearly passed; 4483 trades open across all tested ideas.
- SIGNALS forward (last 45 days): best is inplay_crash_short main at +6.37% a trade over 17 closed (9 wins) [FAIL].
- SITUATIONS: held or set up today and in a named event: SF (offering), WOLF (offering), MBX (earnings), MEI (earnings), WOR (earnings).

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
| Executor (fill quality) | no fills recorded yet |
| Overseer | 31 of 31 checks clear |


## News lab: what prices did after each kind of news

27338 of 28863 stored signals measured over 11 day(s) from 2026-12-03; 12751 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 4830 | -0.07% | -0.21% (4253) | -0.85% (2000) | 44% | 0.28% | yes |
| other news | 947 | -0.11% | -0.34% (830) | -1.11% (432) | 42% | 0.28% | yes |
| insider sell | 762 | -0.19% | -0.31% (636) | -0.49% (342) | 43% | 0.28% | yes |
| sec 8k | 579 | -0.10% | -0.20% (519) | -0.77% (253) | 44% | 0.28% | yes |
| legal | 218 | +0.15% | +0.20% (196) | -0.11% (94) | 43% | 0.28% | yes |
| 8 k 7.01 | 199 | +0.03% | -0.23% (183) | -2.34% (86) | 41% | 0.28% | yes |
| 8 k 5.02 | 196 | -0.36% | -0.24% (176) | -0.77% (86) | 45% | 0.28% | yes |
| sec 6k | 196 | -0.01% | +0.05% (173) | +0.31% (65) | 50% | 0.28% | yes |
| 8 k 8.01 | 173 | +0.42% | +0.17% (161) | +0.01% (90) | 48% | 0.27% | yes |
| dividend | 127 | -0.10% | -0.18% (118) | -1.32% (58) | 43% | 0.28% | yes |
| product launch | 122 | -0.31% | -0.36% (110) | -1.94% (61) | 47% | 0.28% | yes |
| insider buy | 116 | +0.04% | -0.00% (97) | -2.82% (37) | 45% | 0.28% | yes |
| merger acquisition | 75 | -0.45% | -0.67% (62) | -2.24% (32) | 47% | 0.28% | yes |
| 8 k 1.01 | 71 | -0.35% | -0.55% (64) | -1.14% (31) | 42% | 0.28% | yes |
| offering | 71 | -0.06% | +1.18% (61) | +0.71% (28) | 61% | 0.28% | yes |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 7955 | -0.23% | -0.03% (7079) | +0.62% (3648) | 45% | 0.52% | yes |
| other news | 2157 | -0.22% | +0.11% (1922) | +4.77% (1094) | 44% | 0.88% | yes |
| sec 8k | 1615 | -0.65% | +9.89% (1454) | +24.72% (775) | 44% | 1.07% | yes |
| insider sell | 1245 | -0.28% | -0.39% (1076) | -0.77% (655) | 44% | 0.37% | yes |
| sec 6k | 882 | -0.22% | +5.74% (789) | +33.36% (432) | 48% | 1.27% | yes |
| mover 10% | 814 | +0.48% | +2.69% (777) | +25.07% (396) | 42% | 1.59% | yes |
| insider buy | 532 | +0.12% | +0.12% (459) | -1.64% (219) | 46% | 0.64% | yes |
| mover 25% | 519 | +0.64% | +3.35% (451) | +22.00% (261) | 37% | 1.57% | yes |
| 8 k 7.01 | 502 | -0.95% | +38.46% (456) | +60.60% (248) | 41% | 1.00% | yes |
| 8 k 8.01 | 481 | -0.62% | +0.06% (436) | +6.73% (229) | 43% | 0.85% | yes |
| legal | 474 | -0.27% | -0.81% (430) | -2.00% (237) | 43% | 0.75% | yes |
| 8 k 5.02 | 413 | -1.33% | -2.41% (371) | -3.65% (203) | 41% | 0.78% | yes |
| offering | 298 | -1.27% | -3.83% (271) | +19.34% (148) | 42% | 1.94% | yes |
| 8 k 1.01 | 253 | -0.87% | -0.22% (223) | +9.18% (119) | 45% | 1.17% | yes |
| volatility pause | 238 | +1.95% | -2.20% (217) | -4.58% (124) | 42% | 0.67% | yes |

By market mood (next day, against SPY): market up over 5 days +37.60% over 1963 events; market down over 5 days -0.68% over 22424 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 523. Last publish 2026-12-17.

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
| smallcap_fade_short_book | small | +5.96% | 4 | -4.17% | 0 |
| strategy_switch_book | main | +2.27% | 11 | -1.91% | 0 |
| strategy_switch_book | small | +2.27% | 11 | -1.91% | 0 |
| strategy_switch_v12 | main | +2.34% | 13 | +2.32% | 0 |
| strategy_switch_v13 | main | +2.35% | 10 | -0.16% | 0 |
| strategy_switch_v13 | small | +2.35% | 10 | -0.16% | 0 |
| strategy_switch_v2 | main | +2.28% | 10 | -2.84% | 0 |
| strategy_switch_v2 | small | +2.28% | 10 | -2.84% | 0 |
| strategy_switch_v5 | main | +2.32% | 11 | -4.40% | 0 |
| strategy_switch_v7 | main | +2.39% | 11 | -1.91% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-17: 3 running, 5 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | JBL, MBX, WOLF | WOLF |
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

Signals from the 2026-12-17 close. Conditions: VIX 20-30, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,033 on £2,000 paid in, +33 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £1,954, -46 since 4 Dec, 10 of 10 slots in use, 1 closed.

Full record (every pick, no cap): started with 27 positions; 29 open, 13 closed at +3.88% a trade (8 wins); picks made live: 15, closed 2 at +13.43%.

Picks for the next open: none.

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | +7.62% | 1 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -28.57% | 1 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +28.95% | 1 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +21.84% | 1 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | -15.30% | 1 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -8.01% | 1 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | -0.26% | 2 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -28.28% | 2 |  |
| MEI | short | deadcat_short small | 2026-12-14 | -42.00% | 6 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -21.57% | 7 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -5.01% | 7 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -3.60% | 7 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +17.26% | 7 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -1.64% | 9 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +0.00% | 11 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -5.68% | 13 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -5.68% | 13 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | +7.93% | 14 | yes |
| MBX | buy | gap_hold_long main | 2026-12-10 | +1.65% | 14 | yes |
| ASIX | buy | new_low_capitulation_long small | 2026-12-11 | +0.00% | 15 |  |
| DAKT | buy | new_low_capitulation_long small | 2026-12-11 | -1.23% | 15 |  |
| MATW | buy | gap_hold_long small | 2026-12-11 | -6.11% | 15 |  |
| CYPH | short | reverse_split_short main | 2026-12-14 | -2.78% | 16 |  |
| SF | buy | insider_buyback_book_long main | 2026-12-14 | +0.87% | 16 |  |
| WOR | buy | gap_hold_long small | 2026-12-17 | +1.66% | 19 | yes |
| SNY | buy | first_new_high_long main | 2026-11-25 | -3.57% | 24 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | -0.78% | 27 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -5.89% | 27 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.33% | 40 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 3 at +0.38%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 2 at +14.74%; gap_hold_long 1 at +9.18%; reverse_split_short 3 at -19.68%.

## News-type tracker (how stocks move after each kind of news; descriptive)

203,795 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 79979 | +0.03% | -0.07% | -0.09% | -0.59% |
| earnings | 25444 | -0.03% | -0.11% | -0.11% | -0.64% |
| contract/deal | 20809 | +0.24% | +0.08% | -0.17% | -0.71% |
| m&a | 8726 | +0.30% | -0.02% | -0.25% | -1.11% |
| analyst up | 8454 | +0.67% | +0.66% | -0.06% | -0.24% |
| ai/tech theme | 7590 | +0.23% | -0.03% | -0.18% | -0.96% |
| fda/clinical | 5929 | +0.06% | -0.30% | -0.28% | -1.00% |
| guidance up | 5672 | +0.30% | +0.37% | -0.09% | -0.18% |
| offering | 4162 | -1.14% | -1.45% | -0.68% | -1.87% |
| legal | 4029 | -0.12% | -0.19% | +0.04% | -0.13% |
| buyback/dividend | 3911 | +0.33% | +0.28% | -0.05% | -0.37% |
| analyst down | 3738 | -0.86% | -0.84% | -0.07% | +0.04% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- offering, own_history big movers before (5%+): -5.83% (x_d5) vs -1.87% for the type, 521 events
- offering, price under $5: -5.69% (x_d5) vs -1.87% for the type, 1003 events
- offering, size under $300m: -5.62% (x_d5) vs -1.82% for the type, 974 events
- ai/tech theme, price under $5: -4.46% (x_d5) vs -0.96% for the type, 1444 events
- ai/tech theme, size under $300m: -4.26% (x_d5) vs -0.91% for the type, 1225 events
- ai/tech theme, traded_value under $3m/day: -4.00% (x_d5) vs -0.96% for the type, 1436 events
- offering, run_up_20d down 15%+: -4.82% (x_d5) vs -1.92% for the type, 710 events
- offering, traded_value under $3m/day: -4.79% (x_d5) vs -1.91% for the type, 1277 events

## Research signals of the day (records only)

From the research loop's file for the 2026-12-17 close: 223 new, 4483 open, 153 closed today, 6120 closed in the last 45 days.

New signals (entered at the next open if an idea were live): WOLF long (gap_hold_long main, FAIL, near miss); CDNA long (bear_market_leader_long main, FAIL); IMMR long (bear_market_leader_long small, FAIL); ZIP long (bear_market_leader_long small, FAIL); BXMT short (bear_rally_fade_short main, FAIL); DFH short (bear_rally_fade_short small, FAIL); KYTX short (bear_rally_fade_short small, FAIL); ONTO short (bear_rally_fade_short main, FAIL); TTI short (bear_rally_fade_short small, FAIL); IA short (close_spike_nonews_short small, FAIL); WOLF short (close_spike_nonews_short main, FAIL); BIRK short (deadcat_short main, FAIL); ALRS long (dividend_month_long small, FAIL); CP long (dividend_month_long main, FAIL); ELS long (dividend_month_long main, FAIL); FLS long (dividend_month_long main, FAIL); JCI long (dividend_month_long main, FAIL); MDT long (dividend_month_long main, FAIL); NRC long (dividend_month_long small, FAIL); RL long (dividend_month_long main, FAIL); SYBT long (dividend_month_long small, FAIL); TOWN long (dividend_month_long small, FAIL); VMI long (dividend_month_long main, FAIL); WKC long (dividend_month_long main, FAIL); DAL long (earnings_premium_long main, FAIL); ....

| Idea | Tier | Verdict | New | Open | Closed (45 d) | Net a trade | Wins |
|---|---|---|---|---|---|---|---|
| inplay_crash_short | main | FAIL | 0 | 0 | 17 | +6.37% | 9 |
| inplay_crash_short | small | FAIL | 0 | 0 | 22 | +5.48% | 12 |
| crash_drift_short | small | FAIL | 0 | 1 | 20 | +4.76% | 12 |
| inventory_glut_short | main | FAIL | 0 | 3 | 10 | +4.57% | 7 |
| deadcat_short | main | FAIL | 1 | 1 | 28 | +4.26% | 19 |
| overnight_momentum_long | main | FAIL | 0 | 22 | 16 | +3.65% | 9 |
| daytime_reversal_short | main | FAIL | 0 | 9 | 10 | +3.52% | 4 |
| dtc_short | small | FAIL | 0 | 17 | 30 | +3.46% | 21 |
| rs_crash_day_long | main | FAIL | 0 | 23 | 59 | +3.40% | 36 |
| cash_runway_short | small | FAIL | 0 | 2 | 59 | +2.54% | 33 |
| leader_shock_long | main | FAIL | 0 | 1 | 22 | +2.38% | 13 |
| eps_streak_break_short | small | FAIL | 0 | 1 | 13 | +2.38% | 8 |
| accruals_long | main | FAIL | 0 | 5 | 30 | +2.10% | 15 |
| rd_intensity_long | small | FAIL | 0 | 5 | 10 | +2.00% | 5 |
| earnings_yield_long | small | FAIL | 0 | 1 | 10 | +1.97% | 4 |
| leader_pullback_long | small | FAIL | 2 | 7 | 11 | +1.96% | 7 |
| pre_holiday_long | main | FAIL | 0 | 0 | 60 | +1.69% | 42 |
| new_low_capitulation_long | main | FAIL | 0 | 8 | 27 | +1.68% | 11 |
| dtc_short | main | FAIL | 0 | 20 | 30 | +1.57% | 18 |
| pre_holiday_long | small | FAIL | 0 | 0 | 20 | +1.12% | 13 |
| volume_quiet_long | main | FAIL | 1 | 85 | 51 | +1.04% | 31 |
| theme_laggard_long | main | FAIL | 53 | 19 | 556 | +0.89% | 301 |
| crash_drift_short | main | FAIL | 0 | 9 | 69 | +0.84% | 41 |
| rs_crash_day_long | small | FAIL | 0 | 9 | 39 | +0.48% | 19 |
| theme_laggard_long | small | FAIL | 17 | 5 | 225 | +0.30% | 107 |
| post_exdiv_rebound_long | small | FAIL | 1 | 2 | 10 | +0.17% | 5 |
| leader_pullback_long | main | FAIL | 2 | 22 | 20 | +0.14% | 11 |
| follow_through_long | main | FAIL | 53 | 0 | 388 | +0.02% | 195 |
| eps_streak_break_short | main | FAIL | 0 | 3 | 18 | +0.02% | 10 |
| dividend_stop_short | main | FAIL | 0 | 2 | 10 | -0.02% | 5 |

## Situations and book risk (records only)

208 stocks labelled on 2026-12-17; market cell 20-30|down|hot. halt_reopen 8, offering 8, earnings 11, news_gap_up 12, no_news_gap_up 13, no_news_gap_down 2, news_mover_up 37, news_mover_down 3, no_news_mover_up 72, no_news_mover_down 5, news_no_move 9, quiet 28.

| Stock | Why it is on the list | Strategy | Event | Catalyst | Move | Chart |
|---|---|---|---|---|---|---|
| SF | forward_book | insider_buyback_book_long | offering | offering |  |  |
| WOLF | setup | gap_hold_long | offering | offering |  |  |
| MBX | forward_book | gap_hold_long | earnings | earnings |  |  |
| MEI | forward_book | deadcat_short | earnings | earnings | up 15%+ | mixed |
| WOR | forward_book | gap_hold_long | earnings | earnings |  |  |
| BNAI | forward_book | crash_odds_short | news_mover_up | filing/other news | up 15%+ | bear |
| BBAR | forward_book | new_low_capitulation_long | news_no_move | analyst |  |  |
| ELE | forward_book | new_low_capitulation_long | news_no_move | filing/other news |  |  |
| IPX | forward_book | new_low_capitulation_long | news_no_move | fda/clinical |  |  |
| MAMA | forward_book | new_low_capitulation_long | news_no_move | filing/other news |  |  |
| MD | forward_book | buyback_shrink_long | news_no_move | filing/other news |  |  |
| SNY | forward_book | first_new_high_long | news_no_move | fda/clinical |  |  |

- forward_account: 5 positions, long 21.26%, short 0%. Inside every cap.
- forward_all: 29 positions, long 125.0%, short 20.0%. Over: gross 145.0% against a cap of 100%; long 125.0% against a cap of 80%; sector Materials 35.0% against a cap of 30%.

Nothing is blocked: the caps in config/book_risk.yaml are measured only until James switches them on.

## Signal ledger: 16 reclaim signals recorded over 7 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

No reclaim signals today.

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
