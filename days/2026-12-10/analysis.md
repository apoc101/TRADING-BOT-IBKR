# Post-day analysis, 2026-12-10

Written 10 Dec 2026 21:29 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).
- PLUMBING: 1 of 25 passes did not run
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 0 reclaim signal(s) recorded today, 9 in all.
- Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
- PIPELINE: Overseer alert: Only 0 of 26 passes ran today (0%)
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
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers hot; 10 of 24 strategies on; 3 pick(s) lined up for the next open: ASIX buy (new_low_capitulation_long small), DAKT buy (new_low_capitulation_long small), FG buy (new_low_capitulation_long small).
- SWITCHER account: £2,021 on £2,000 paid in (+21 since the forward test began on 4 Dec), 5 of 5 slots in use; full record 26 open, 9 closed at +2.17% a trade.
- SWITCHER 10-slot account (recorded only): £2,021 (+21 since 4 Dec), 5 of 10 slots in use, against £2,021 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-11-30', '2026-12-04']; indexes SPY -0.000329512, QQQ 0.00525351, IWM 0.00734132; moves with no news 73%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-09: MBX
- NEWS TRACKER (descriptive): biggest differences within a news type: ai/tech theme, price under $5: -4.7% d5 vs -1.0% for the type (1351 events); offering, size under $300m: -5.0% d5 vs -1.5% for the type (885 events); ai/tech theme, size under $300m: -4.3% d5 vs -0.9% for the type (1149 events)

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 25 of 25; missed bars [10]
- Live signals seen by the bot: 0, bought 0
- Problems: none

## The whole pipeline

- Overseer alert: Only 0 of 26 passes ran today (0%)

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 0 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 28 of 29 checks clear; 1 alert(s) |

- Overseer alert: Only 0 of 26 passes ran today (0%)


## News lab: what prices did after each kind of news

13423 of 13853 stored signals measured over 6 day(s) from 2026-12-03; 5486 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 2000 | -0.12% | -0.07% (1473) | n/a% (0) | 46% | 0.28% | yes |
| other news | 432 | -0.11% | -0.02% (309) | -2.31% (4) | 46% | 0.28% | yes |
| insider sell | 342 | -0.28% | -0.68% (256) | +2.80% (1) | 43% | 0.28% | yes |
| sec 8k | 253 | +0.03% | +0.05% (200) | n/a% (0) | 48% | 0.28% | yes |
| legal | 94 | +0.21% | +0.16% (72) | -6.88% (2) | 44% | 0.28% | yes |
| 8 k 8.01 | 90 | +0.08% | -0.39% (67) | n/a% (0) | 46% | 0.27% | yes |
| 8 k 5.02 | 86 | -0.18% | +0.05% (71) | n/a% (0) | 46% | 0.28% | yes |
| 8 k 7.01 | 86 | +0.00% | +0.22% (71) | n/a% (0) | 49% | 0.28% | yes |
| sec 6k | 65 | +0.04% | +0.11% (42) | n/a% (0) | 52% | 0.27% | yes |
| product launch | 61 | -0.66% | -0.72% (45) | n/a% (0) | 40% | 0.28% | yes |
| dividend | 58 | +0.01% | -0.38% (41) | n/a% (0) | 51% | 0.28% | yes |
| insider buy | 37 | -0.17% | -1.30% (25) | n/a% (0) | 28% | 0.28% | no |
| expansion | 32 | -0.14% | -0.52% (23) | n/a% (0) | 52% | 0.28% | no |
| merger acquisition | 32 | -0.09% | +0.53% (27) | n/a% (0) | 59% | 0.29% | no |
| 8 k 1.01 | 31 | -0.98% | -1.74% (27) | n/a% (0) | 37% | 0.28% | no |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 3653 | -0.28% | -0.05% (2826) | n/a% (0) | 47% | 0.47% | yes |
| other news | 1097 | -0.13% | +0.32% (836) | -1.78% (49) | 47% | 0.76% | yes |
| sec 8k | 784 | -0.61% | +24.54% (616) | -2.04% (2) | 46% | 1.19% | yes |
| insider sell | 656 | -0.30% | -0.65% (525) | +1.78% (10) | 45% | 0.39% | yes |
| sec 6k | 433 | -0.57% | +3.07% (342) | +0.75% (5) | 49% | 1.04% | yes |
| mover 10% | 399 | +0.58% | +7.86% (303) | n/a% (0) | 36% | 1.59% | yes |
| mover 25% | 263 | +1.22% | +10.40% (212) | +1.08% (25) | 32% | 1.51% | yes |
| 8 k 7.01 | 249 | -1.04% | +89.79% (194) | +3.28% (1) | 43% | 1.24% | yes |
| legal | 237 | -0.47% | -1.30% (192) | -2.33% (10) | 41% | 0.67% | yes |
| 8 k 8.01 | 232 | -1.07% | +1.28% (180) | n/a% (0) | 45% | 0.81% | yes |
| insider buy | 220 | -0.23% | -0.67% (172) | +1.28% (4) | 42% | 0.56% | yes |
| 8 k 5.02 | 204 | -1.47% | -2.26% (167) | +3.28% (1) | 42% | 0.83% | yes |
| offering | 148 | -1.31% | -6.09% (111) | +4.77% (2) | 34% | 1.46% | yes |
| volatility pause | 126 | +6.56% | -2.55% (98) | n/a% (0) | 39% | 0.68% | yes |
| product launch | 120 | +1.21% | +0.31% (90) | n/a% (0) | 48% | 0.81% | yes |

By market mood (next day, against SPY): market up over 5 days +37.60% over 1963 events; market down over 5 days -1.02% over 8584 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 391. Last publish 2026-12-10.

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
| smallcap_fade_short_book | small | +5.96% | 2 | +10.42% | 0 |
| strategy_switch_book | main | +2.27% | 4 | -5.07% | 0 |
| strategy_switch_book | small | +2.27% | 4 | -5.07% | 0 |
| strategy_switch_v12 | main | +2.34% | 4 | +7.69% | 0 |
| strategy_switch_v13 | main | +2.35% | 2 | +10.42% | 0 |
| strategy_switch_v13 | small | +2.35% | 2 | +10.42% | 0 |
| strategy_switch_v2 | main | +2.28% | 4 | -5.07% | 0 |
| strategy_switch_v2 | small | +2.28% | 4 | -5.07% | 0 |
| strategy_switch_v5 | main | +2.32% | 4 | -5.07% | 0 |
| strategy_switch_v7 | main | +2.39% | 4 | -5.07% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-10: 3 running, 6 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | MBX | - |
| reverse_split_short | small | short | 0 | - | 0 | +8.31% | VIVS | - |
| deadcat_short | small | short | 0 | - | 0 | +4.13% | - | - |

Waiting: news_insider_buy_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_insider_buy_dip_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); buyback_shrink_long (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); news_8k_dilution_short (waiting for a live SEC filings feed (insider Form 4s, 8-K items, shares outstanding)); ext_volume_gap_fade_short (ext_volume_gap_fade_short uses its own simulator and data, which the nightly step can't run yet); smallcap_fade_short_book (smallcap_fade_short_book uses its own simulator and data, which the nightly step can't run yet).

## Weekly patterns (live daily review, suggestions only)

Week ['2026-11-30', '2026-12-04'].

- Indexes: SPY -0.000329512, QQQ 0.00525351, IWM 0.00734132, DIA -7.8819e-05, VIXY -0.0870982, TLT -0.00543539
- Breadth: 0.582027
- Biggest risers: 458
- Biggest fallers: 209
- By news tag: no news, filing/other news, contract/deal, earnings, analyst, fda/clinical
- By extension: {'ext_b': 'no data', 'movers': 295, 'avg day move': 0.3014849190832607, 'closed near high': 0.6305084745762712, 'next day long net (o2c)': 0.008948089340140198, 'next day close-to-close': 0.007202927352666697, 'n with next day': 267, 'up by Fri': 0.3220338983050847, 'history next day long net': -0.009141554454631835, 'history n': 38547}, {'ext_b': '5-20%', 'movers': 58, 'avg day move': 0.14738384544317557, 'closed near high': 0.7586206896551724, 'next day long net (o2c)': 0.01339872680187048, 'next day close-to-close': 0.0181220359840608, 'n with next day': 53, 'up by Fri': 0.43103448275862066, 'history next day long net': -0.007372720444104504, 'history n': 18955}, {'ext_b': '20-50%', 'movers': 51, 'avg day move': 0.14774676135631468, 'closed near high': 0.6862745098039216, 'next day long net (o2c)': 0.017411713446584442, 'next day close-to-close': 0.007642437556840274, 'n with next day': 50, 'up by Fri': 0.4117647058823529, 'history next day long net': -0.007490089963964552, 'history n': 9705}, {'ext_b': '<5%', 'movers': 29, 'avg day move': 0.18432551574348058, 'closed near high': 0.8620689655172413, 'next day long net (o2c)': -0.004146726805912457, 'next day close-to-close': 0.01665261269395561, 'n with next day': 28, 'up by Fri': 0.4482758620689655, 'history next day long net': -0.007300965799502022, 'history n': 5136}, {'ext_b': '50%+', 'movers': 25, 'avg day move': 0.20549835546649478, 'closed near high': 0.56, 'next day long net (o2c)': 0.03680890596786408, 'next day close-to-close': 0.02214728804419937, 'n with next day': 21, 'up by Fri': 0.32, 'history next day long net': -0.004471557346169694, 'history n': 3777}
- By chart shape: {'shape': 'intraday run', 'movers': 327, 'avg day move': 0.18997839868307043, 'closed near high': 0.7706422018348624, 'next day long net (o2c)': 0.005481459186625779, 'next day close-to-close': 0.008040653061364911, 'n with next day': 298, 'up by Fri': 0.37003058103975534, 'history next day long net': -0.008256082722810915, 'history n': 49317}, {'shape': 'gap & go', 'movers': 111, 'avg day move': 0.4354684117257636, 'closed near high': 0.46846846846846846, 'next day long net (o2c)': 0.023808511208170794, 'next day close-to-close': 0.013371097174429872, 'n with next day': 107, 'up by Fri': 0.3153153153153153, 'history next day long net': -0.007573924592975519, 'history n': 22426}, {'shape': 'gap & fade', 'movers': 20, 'avg day move': 0.252218388336882, 'closed near high': 0.0, 'next day long net (o2c)': 0.031839370322616474, 'next day close-to-close': 0.026451113040532, 'n with next day': 14, 'up by Fri': 0.3, 'history next day long net': -0.009638909426721647, 'history n': 4377}
- Share the crawler flagged: 0.0829493
- Crawler lead, median minutes: -4.43843
- Moves with no news: 0.727074
- Themes: commissioning, endpoint, threat, proceeds, resumes, surge

Nightly (2026-12-09): 46 new signals, 0 closed, 186 open, 0 closed in total.

Ideas sent to the research loop so far: 4.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-10 close. Conditions: VIX 20-30, S&P trend down, movers hot (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,021 on £2,000 paid in, +21 since 4 Dec, 5 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,021, +21 since 4 Dec, 5 of 10 slots in use, 0 closed.

Full record (every pick, no cap): started with 27 positions; 26 open, 9 closed at +2.17% a trade (6 wins); picks made live: 8, closed 0 at -.

Picks for the next open: ASIX buy from new_low_capitulation_long small (expected +1.24%); DAKT buy from new_low_capitulation_long small (expected +1.24%); FG buy from new_low_capitulation_long small (expected +1.24%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| SA | short | deadcat_short small | 2026-11-30 | -1.47% | 1 |  |
| VIVS | short | reverse_split_short small | 2026-12-08 | -7.95% | 2 |  |
| RC | short | reverse_split_short small | 2026-12-09 | +27.24% | 3 | yes |
| HAS | buy | first_new_high_long main | 2026-10-21 | +7.03% | 4 |  |
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | -0.45% | 6 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -40.22% | 6 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +14.25% | 6 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +21.10% | 6 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | +4.95% | 6 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -3.87% | 6 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | +0.26% | 7 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -26.26% | 7 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -14.72% | 12 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -2.19% | 12 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | -1.68% | 12 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +23.91% | 12 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | -1.67% | 14 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +4.06% | 16 |  |
| AUGO | buy | insider_buyback_book_long main | 2026-12-09 | -4.27% | 18 | yes |
| BHVN | buy | insider_buyback_book_long main | 2026-12-09 | -7.55% | 18 | yes |
| MAMA | buy | new_low_capitulation_long small | 2026-12-10 | -7.38% | 19 | yes |
| MBX | buy | gap_hold_long main | 2026-12-10 | +4.33% | 19 | yes |
| SNY | buy | first_new_high_long main | 2026-11-25 | -2.64% | 29 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +0.47% | 32 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | -1.83% | 32 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.92% | 45 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 2 at +2.17%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 1 at +22.19%; gap_hold_long 1 at +9.18%; reverse_split_short 1 at -85.88%.

## News-type tracker (how stocks move after each kind of news; descriptive)

195,999 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 76635 | +0.04% | -0.06% | -0.08% | -0.54% |
| earnings | 25225 | -0.03% | -0.11% | -0.10% | -0.63% |
| contract/deal | 20117 | +0.23% | +0.09% | -0.15% | -0.67% |
| m&a | 8373 | +0.31% | -0.01% | -0.25% | -1.06% |
| analyst up | 8128 | +0.67% | +0.67% | -0.05% | -0.23% |
| ai/tech theme | 7295 | +0.23% | -0.07% | -0.17% | -0.97% |
| fda/clinical | 5615 | +0.07% | -0.28% | -0.24% | -0.97% |
| guidance up | 5555 | +0.31% | +0.39% | -0.07% | -0.19% |
| offering | 3927 | -1.11% | -1.37% | -0.60% | -1.66% |
| legal | 3725 | -0.15% | -0.21% | +0.04% | -0.02% |
| buyback/dividend | 3721 | +0.33% | +0.28% | -0.01% | -0.36% |
| analyst down | 3550 | -0.84% | -0.81% | -0.05% | +0.07% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- ai/tech theme, price under $5: -4.67% (x_d5) vs -0.97% for the type, 1351 events
- offering, size under $300m: -4.98% (x_d5) vs -1.54% for the type, 885 events
- ai/tech theme, size under $300m: -4.28% (x_d5) vs -0.89% for the type, 1149 events
- offering, price under $5: -4.98% (x_d5) vs -1.66% for the type, 918 events
- ai/tech theme, traded_value under $3m/day: -4.22% (x_d5) vs -0.98% for the type, 1342 events
- ai/tech theme, own_history big movers before (5%+): -4.13% (x_d5) vs -0.97% for the type, 749 events
- offering, own_history big movers before (5%+): -4.81% (x_d5) vs -1.66% for the type, 466 events
- contract/deal, price under $5: -3.35% (x_d5) vs -0.67% for the type, 2954 events

## Signal ledger: 9 reclaim signals recorded over 4 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

No reclaim signals today.

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 7 | +0.56% | 71% | -0.32% | +0.89 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 9 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-09: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (9 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (8 shadow signals with full features; the model starts at 300).
