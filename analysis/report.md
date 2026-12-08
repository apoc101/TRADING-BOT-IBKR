# Post-day analysis, 2026-12-08

Written 08 Dec 2026 07:16 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 0 reclaim signal(s) recorded today, 3 in all.
- Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
- PIPELINE: Overseer alert: Only 0 of 26 passes ran today (0%)
- RESEARCH: 8 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE)
- RESEARCH PROPOSAL (awaiting James): smallcap_fade_short_book small, +5.96%/trade on 535 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_book main, +2.27%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v2 main, +2.28%/trade on 2474 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_book small, +2.27%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v2 small, +2.28%/trade on 2474 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v5 main, +2.32%/trade on 2612 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v7 main, +2.39%/trade on 2253 test trades
- RESEARCH PROPOSAL (awaiting James): strategy_switch_v12 main, +2.34%/trade on 2742 test trades
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 13 of 24 strategies on; 1 pick(s) lined up for the next open: VIVS short (reverse_split_short small).
- SWITCHER account: £2,000 on £2,000 paid in (+0 since the forward test began on 4 Dec), 0 of 5 slots in use; full record 26 open, 3 closed at +13.18% a trade.
- SWITCHER 10-slot account (recorded only): £2,000 (+0 since 4 Dec), 0 of 10 slots in use, against £2,000 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-11-30', '2026-12-04']; indexes SPY -0.000329512, QQQ 0.00525351, IWM 0.00734132; moves with no news 73%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-07: VIVS
- NEWS TRACKER (descriptive): biggest differences within a news type: ai/tech theme, price under $5: -4.6% d5 vs -1.0% for the type (1312 events); offering, size under $300m: -4.9% d5 vs -1.5% for the type (871 events); ai/tech theme, size under $300m: -4.2% d5 vs -0.9% for the type (1121 events)
- 2026-12-08: signals not recorded (no scores, or the day's bars are not complete)

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 0 of 25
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
| Overseer | 0 of 1 checks clear; 1 alert(s) |

- Overseer alert: Only 0 of 26 passes ran today (0%)


## News lab: what prices did after each kind of news

4952 of 5685 stored signals measured over 3 day(s) from 2026-12-03; 1395 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 395 | -0.27% | -0.14% (114) | n/a% (0) | 54% | 0.28% | yes |
| insider sell | 158 | -0.36% | -0.45% (39) | n/a% (0) | 59% | 0.27% | yes |
| other news | 120 | +0.08% | +1.44% (38) | n/a% (0) | 66% | 0.28% | yes |
| sec 8k | 77 | -0.50% | +0.39% (17) | n/a% (0) | 59% | 0.28% | no |
| legal | 39 | -0.51% | -2.48% (17) | n/a% (0) | 29% | 0.28% | no |
| 8 k 5.02 | 34 | -0.25% | -0.09% (7) | n/a% (0) | 57% | 0.28% | no |
| 8 k 8.01 | 34 | -0.89% | +1.15% (10) | n/a% (0) | 70% | 0.28% | no |
| 8 k 7.01 | 21 | -0.82% | +0.27% (1) | n/a% (0) | 100% | 0.28% | no |
| 8 k 1.01 | 20 | -1.37% | +4.19% (2) | n/a% (0) | 50% | 0.27% | no |
| dividend | 14 | -0.48% | -0.21% (12) | n/a% (0) | 50% | 0.28% | no |
| merger acquisition | 12 | +0.78% | +0.67% (2) | n/a% (0) | 50% | 0.27% | no |
| insider buy | 10 | -1.14% | -3.39% (4) | n/a% (0) | 0% | 0.28% | no |
| trial results posted | 10 | -0.18% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| buyback | 9 | -0.33% | +0.16% (4) | n/a% (0) | 75% | 0.26% | no |
| investor event | 9 | +1.48% | +1.00% (4) | n/a% (0) | 75% | 0.27% | no |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 981 | -0.30% | +2.82% (369) | n/a% (0) | 55% | 0.48% | yes |
| other news | 419 | -1.11% | -0.69% (200) | n/a% (0) | 58% | 0.71% | yes |
| insider sell | 355 | -0.34% | -0.34% (129) | n/a% (0) | 57% | 0.41% | yes |
| sec 8k | 301 | -0.92% | +142.62% (113) | n/a% (0) | 54% | 1.55% | yes |
| sec 6k | 176 | -0.83% | +1.86% (85) | n/a% (0) | 67% | 0.90% | yes |
| mover 10% | 123 | -2.81% | +26.61% (56) | n/a% (0) | 36% | 1.59% | yes |
| mover 25% | 122 | -2.35% | +19.25% (71) | n/a% (0) | 21% | 1.30% | yes |
| legal | 120 | -0.91% | -2.00% (60) | n/a% (0) | 38% | 0.60% | yes |
| 8 k 8.01 | 88 | -1.22% | +0.06% (24) | n/a% (0) | 58% | 0.70% | no |
| 8 k 5.02 | 85 | -2.00% | -1.58% (20) | n/a% (0) | 45% | 0.74% | no |
| 8 k 7.01 | 79 | -1.86% | +906.76% (19) | n/a% (0) | 58% | 2.02% | no |
| insider buy | 79 | -1.28% | -0.72% (18) | n/a% (0) | 44% | 0.53% | no |
| volatility pause | 62 | +8.95% | +9.92% (32) | n/a% (0) | 47% | 0.61% | yes |
| offering | 57 | -2.76% | -6.71% (17) | n/a% (0) | 59% | 1.25% | no |
| 8 k 1.01 | 52 | +0.23% | +5.62% (10) | n/a% (0) | 50% | 0.86% | no |

By market mood (next day, against SPY): market up over 5 days +37.54% over 1963 events; market down over 5 days n/a% over 0 events.


## Research loop (nightly, proposals only)

RESEARCH: 8 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE)

Ideas tested project-wide: 304. Last publish 2026-12-08.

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
| smallcap_fade_short_book | small | +5.96% | 0 |  | 0 |
| strategy_switch_book | main | +2.27% | 2 | -8.15% | 0 |
| strategy_switch_book | small | +2.27% | 2 | -8.15% | 0 |
| strategy_switch_v12 | main | +2.34% | 0 |  | 0 |
| strategy_switch_v2 | main | +2.28% | 2 | -8.15% | 0 |
| strategy_switch_v2 | small | +2.28% | 2 | -8.15% | 0 |
| strategy_switch_v5 | main | +2.32% | 2 | -8.15% | 0 |
| strategy_switch_v7 | main | +2.39% | 2 | -8.15% | 0 |

## Shadow strategies (research near misses on live data, records only)

As of 2026-12-08: 3 running, 6 waiting for data or code.

| Strategy | Tier | Side | Forward trades | Net/trade | Wins | Backtest | Open | New tonight |
|---|---|---|---|---|---|---|---|---|
| gap_hold_long | main | buy | 0 | - | 0 | +3.13% | - | - |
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

Nightly (2026-12-07): 72 new signals, 0 closed, 0 open, 0 closed in total.

Ideas sent to the research loop so far: 4.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-07 close. Conditions: VIX 20-30, S&P trend down, movers normal.

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,000 on £2,000 paid in, +0 since 4 Dec, 0 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,000, +0 since 4 Dec, 0 of 10 slots in use, 0 closed.

Full record (every pick, no cap): started with 27 positions; 26 open, 3 closed at +13.18% a trade (3 wins); picks made live: 2, closed 0 at -.

Picks for the next open: VIVS short from reverse_split_short small (expected +3.03%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| ABX | short | deadcat_short small | 2026-11-24 | +1.00% | 1 |  |
| CUE | short | crash_odds_short small | 2026-11-24 | -35.96% | 1 |  |
| FIGS | buy | first_new_high_long main | 2026-10-13 | +23.60% | 1 |  |
| KRNT | short | deadcat_short small | 2026-11-24 | +3.78% | 1 |  |
| CHSN | short | reverse_split_short small | 2026-12-04 | -20.09% | 3 |  |
| SA | short | deadcat_short small | 2026-11-30 | -11.74% | 4 |  |
| OMH | short | crash_odds_short main | 2026-12-02 | +76.59% | 6 |  |
| HAS | buy | first_new_high_long main | 2026-10-21 | +4.03% | 7 |  |
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | -4.26% | 9 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | -12.77% | 9 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +19.79% | 9 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +33.35% | 9 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | -1.45% | 9 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -1.98% | 9 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | +1.73% | 10 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -25.67% | 10 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -12.36% | 15 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -0.33% | 15 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | +3.69% | 15 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +42.52% | 15 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | +1.82% | 17 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +7.70% | 19 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | +0.53% | 32 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +1.56% | 35 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | +1.18% | 35 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -6.50% | 48 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); insider_buyback_book_long main (needs a live SEC insider filings feed); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 1 at +15.23%; ext_volume_gap_fade_short 1 at +15.14%; gap_hold_long 1 at +9.18%.

## News-type tracker (how stocks move after each kind of news; descriptive)

192,008 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 74908 | +0.03% | -0.06% | -0.06% | -0.55% |
| earnings | 25128 | -0.03% | -0.12% | -0.10% | -0.64% |
| contract/deal | 19699 | +0.22% | +0.08% | -0.13% | -0.67% |
| m&a | 8195 | +0.26% | -0.03% | -0.23% | -1.08% |
| analyst up | 7954 | +0.67% | +0.66% | -0.03% | -0.25% |
| ai/tech theme | 7106 | +0.20% | -0.07% | -0.17% | -0.98% |
| guidance up | 5486 | +0.31% | +0.38% | -0.08% | -0.21% |
| fda/clinical | 5458 | +0.07% | -0.25% | -0.21% | -0.92% |
| offering | 3845 | -1.07% | -1.35% | -0.52% | -1.67% |
| buyback/dividend | 3626 | +0.31% | +0.27% | -0.02% | -0.31% |
| legal | 3589 | -0.15% | -0.19% | +0.06% | -0.02% |
| analyst down | 3456 | -0.82% | -0.80% | -0.05% | +0.13% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- ai/tech theme, price under $5: -4.59% (x_d5) vs -0.98% for the type, 1312 events
- offering, size under $300m: -4.94% (x_d5) vs -1.53% for the type, 871 events
- ai/tech theme, size under $300m: -4.21% (x_d5) vs -0.89% for the type, 1121 events
- ai/tech theme, own_history big movers before (5%+): -4.25% (x_d5) vs -0.98% for the type, 722 events
- ai/tech theme, traded_value under $3m/day: -4.19% (x_d5) vs -0.98% for the type, 1306 events
- offering, price under $5: -4.88% (x_d5) vs -1.67% for the type, 906 events
- offering, own_history big movers before (5%+): -4.78% (x_d5) vs -1.67% for the type, 455 events
- contract/deal, price under $5: -3.28% (x_d5) vs -0.67% for the type, 2861 events

## Signal ledger: 3 reclaim signals recorded over 2 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

No reclaim signals today.

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 2 | +0.13% | 50% | -0.59% | +0.72 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 3 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-04: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (3 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (3 shadow signals with full features; the model starts at 300).
