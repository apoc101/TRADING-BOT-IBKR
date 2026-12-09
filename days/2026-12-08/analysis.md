# Post-day analysis, 2026-12-08

Written 09 Dec 2026 04:57 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |
| 2026-12-07 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 5 reclaim signal(s) recorded today, 8 in all.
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
- SWITCHER (records only): conditions VIX 20-30, S&P trend down, movers normal; 13 of 24 strategies on; 1 pick(s) lined up for the next open: RC short (reverse_split_short small).
- SWITCHER account: £2,000 on £2,000 paid in (+0 since the forward test began on 4 Dec), 0 of 5 slots in use; full record 22 open, 8 closed at +13.18% a trade.
- SWITCHER 10-slot account (recorded only): £2,000 (+0 since 4 Dec), 0 of 10 slots in use, against £2,000 for the 5-slot account.
- WEEKLY PATTERNS: week ['2026-11-30', '2026-12-04']; indexes SPY -0.000329512, QQQ 0.00525351, IWM 0.00734132; moves with no news 73%
- DAILY REVIEW: 1 near-miss signal(s) on 2026-12-08: RC
- NEWS TRACKER (descriptive): biggest differences within a news type: ai/tech theme, price under $5: -4.5% d5 vs -1.0% for the type (1325 events); offering, size under $300m: -5.0% d5 vs -1.6% for the type (878 events); ai/tech theme, size under $300m: -4.1% d5 vs -0.9% for the type (1131 events)

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 26 of 25
- Live signals seen by the bot: 5, bought 0
  - skipped, score N below N: 5
- Problems: none

## The whole pipeline

- Overseer alert: Only 0 of 26 passes ran today (0%)

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 5 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 30 of 31 checks clear; 1 alert(s) |

- Overseer alert: Only 0 of 26 passes ran today (0%)


## News lab: what prices did after each kind of news

7721 of 9021 stored signals measured over 4 day(s) from 2026-12-03; 2674 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 913 | -0.13% | -0.63% (395) | n/a% (0) | 38% | 0.28% | yes |
| other news | 214 | -0.09% | -0.04% (120) | n/a% (0) | 41% | 0.28% | yes |
| insider sell | 184 | -0.28% | -0.89% (158) | n/a% (0) | 43% | 0.28% | yes |
| sec 8k | 141 | -0.25% | -1.34% (77) | n/a% (0) | 35% | 0.28% | yes |
| legal | 54 | -0.24% | -1.04% (39) | n/a% (0) | 26% | 0.28% | yes |
| 8 k 5.02 | 51 | -0.20% | -0.75% (34) | n/a% (0) | 32% | 0.28% | yes |
| 8 k 7.01 | 50 | -0.18% | -2.04% (21) | n/a% (0) | 38% | 0.28% | no |
| 8 k 8.01 | 47 | -0.66% | -1.66% (34) | n/a% (0) | 38% | 0.28% | yes |
| product launch | 31 | -0.75% | -1.70% (9) | n/a% (0) | 44% | 0.29% | no |
| 8 k 1.01 | 25 | -1.63% | -2.22% (20) | n/a% (0) | 30% | 0.28% | no |
| dividend | 25 | -0.45% | -0.24% (14) | n/a% (0) | 43% | 0.28% | no |
| sec 6k | 21 | -0.07% | +0.66% (5) | n/a% (0) | 80% | 0.27% | no |
| merger acquisition | 19 | +0.77% | +0.19% (12) | n/a% (0) | 42% | 0.28% | no |
| insider buy | 15 | -1.33% | -3.19% (10) | n/a% (0) | 20% | 0.28% | no |
| leadership change | 15 | +0.18% | -0.97% (8) | n/a% (0) | 25% | 0.29% | no |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 1864 | -0.35% | -0.08% (979) | n/a% (0) | 42% | 0.44% | yes |
| other news | 649 | -0.93% | -1.98% (418) | n/a% (0) | 44% | 0.72% | yes |
| sec 8k | 468 | -1.02% | +51.95% (298) | n/a% (0) | 42% | 1.38% | yes |
| insider sell | 406 | -0.31% | -0.80% (355) | n/a% (0) | 45% | 0.40% | yes |
| sec 6k | 267 | -0.58% | -1.10% (176) | n/a% (0) | 49% | 0.94% | yes |
| mover 10% | 223 | -1.40% | +9.03% (122) | n/a% (0) | 35% | 1.64% | yes |
| mover 25% | 168 | -1.38% | +8.84% (122) | n/a% (0) | 29% | 1.39% | yes |
| legal | 154 | -0.84% | -2.38% (120) | n/a% (0) | 32% | 0.60% | yes |
| 8 k 7.01 | 148 | -1.90% | +222.05% (79) | n/a% (0) | 35% | 1.43% | yes |
| 8 k 8.01 | 130 | -1.22% | +4.37% (88) | n/a% (0) | 44% | 0.84% | yes |
| 8 k 5.02 | 127 | -1.79% | -2.93% (85) | n/a% (0) | 32% | 0.74% | yes |
| insider buy | 111 | -1.11% | -2.12% (79) | n/a% (0) | 34% | 0.54% | yes |
| offering | 87 | -2.47% | -5.89% (57) | n/a% (0) | 33% | 1.44% | yes |
| volatility pause | 83 | +4.39% | +3.08% (62) | n/a% (0) | 42% | 0.58% | yes |
| 8 k 1.01 | 74 | -1.50% | -1.11% (50) | n/a% (0) | 36% | 1.08% | yes |

By market mood (next day, against SPY): market up over 5 days +37.45% over 1968 events; market down over 5 days -3.67% over 2972 events.


## Research loop (nightly, proposals only)

RESEARCH: 10 idea(s) awaiting James: smallcap_fade_short_book (small, PROPOSE), strategy_switch_book (main, PROPOSE), strategy_switch_v2 (main, PROPOSE), strategy_switch_book (small, PROPOSE), strategy_switch_v2 (small, PROPOSE), strategy_switch_v5 (main, PROPOSE), strategy_switch_v7 (main, PROPOSE), strategy_switch_v12 (main, PROPOSE), strategy_switch_v13 (main, PROPOSE), strategy_switch_v13 (small, PROPOSE)

Ideas tested project-wide: 347. Last publish 2026-12-09.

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
| smallcap_fade_short_book | small | +5.96% | 1 | +3.49% | 0 |
| strategy_switch_book | main | +2.27% | 3 | +0.74% | 0 |
| strategy_switch_book | small | +2.27% | 3 | +0.74% | 0 |
| strategy_switch_v12 | main | +2.34% | 2 | +2.04% | 0 |
| strategy_switch_v13 | main | +2.35% | 1 | +3.49% | 0 |
| strategy_switch_v13 | small | +2.35% | 1 | +3.49% | 0 |
| strategy_switch_v2 | main | +2.28% | 3 | +0.74% | 0 |
| strategy_switch_v2 | small | +2.28% | 3 | +0.74% | 0 |
| strategy_switch_v5 | main | +2.32% | 3 | +0.74% | 0 |
| strategy_switch_v7 | main | +2.39% | 3 | +0.74% | 0 |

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

Nightly (2026-12-08): 48 new signals, 0 closed, 79 open, 0 closed in total.

Ideas sent to the research loop so far: 4.

## Strategy switcher (forward test, records only)

Signals from the 2026-12-08 close. Conditions: VIX 20-30, S&P trend down, movers normal (older research table).

Account (started at £2,000 on 4 Dec; 2.5% to 10% a position by expected result, 5 open at most): £2,000 on £2,000 paid in, +0 since 4 Dec, 0 of 5 slots in use.

10-slot account (recorded only; same start, picks, stakes and skips, up to 10 open): £2,000, +0 since 4 Dec, 0 of 10 slots in use, 0 closed.

Full record (every pick, no cap): started with 27 positions; 22 open, 8 closed at +13.18% a trade (6 wins); picks made live: 3, closed 0 at -.

Picks for the next open: RC short from reverse_split_short small (expected +3.03%).

| Stock | Side | Strategy | Entered | Open result | Sessions left | Account |
|---|---|---|---|---|---|---|
| CHSN | short | reverse_split_short small | 2026-12-04 | +10.87% | 2 |  |
| SA | short | deadcat_short small | 2026-11-30 | -8.70% | 3 |  |
| VIVS | short | reverse_split_short small | 2026-12-08 | +4.38% | 4 |  |
| HAS | buy | first_new_high_long main | 2026-10-21 | +6.81% | 6 |  |
| BBAR | buy | new_low_capitulation_long small | 2026-11-20 | -3.70% | 8 |  |
| BNAI | short | crash_odds_short small | 2026-12-07 | +1.52% | 8 |  |
| ELE | buy | new_low_capitulation_long small | 2026-11-20 | +19.95% | 8 |  |
| SA | buy | new_low_capitulation_long small | 2026-11-20 | +29.72% | 8 |  |
| SLGL | short | squeeze_short_live_rule small | 2026-12-07 | +0.99% | 8 |  |
| WCN | buy | first_new_high_long main | 2026-10-23 | -1.69% | 8 |  |
| IPX | buy | new_low_capitulation_long small | 2026-11-23 | +0.78% | 9 |  |
| MSBT | buy | new_low_capitulation_long small | 2026-11-23 | -25.99% | 9 |  |
| FLXS | buy | buyback_shrink_long small | 2026-11-02 | -12.15% | 14 |  |
| MD | buy | buyback_shrink_long small | 2026-11-02 | -0.93% | 14 |  |
| NOMD | buy | buyback_shrink_long small | 2026-11-02 | +1.84% | 14 |  |
| SMMT | buy | gap_hold_long main | 2026-12-01 | +27.76% | 14 |  |
| DD | buy | first_new_high_long main | 2026-11-04 | +0.86% | 16 |  |
| DEO | buy | first_new_high_long main | 2026-11-06 | +7.32% | 18 |  |
| SNY | buy | first_new_high_long main | 2026-11-25 | +0.16% | 31 |  |
| CARS | buy | insider_buyback_book_long main | 2026-12-01 | +3.60% | 34 |  |
| YEXT | buy | insider_buyback_book_long main | 2026-12-01 | +15.18% | 34 |  |
| JJSF | buy | first_new_high_long small | 2026-11-19 | -7.63% | 47 |  |

Not computed by the bot yet: crash_odds_short main (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); crash_odds_short small (needs the crash-odds model; taken from the research loop's own signals when they are for the same day); ext_volume_gap_fade_short small (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)); insider_buyback_book_long main (needs a live SEC insider filings feed); ext_volume_gap_fade_short main (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)).

Closed so far by strategy: crash_odds_short 3 at +18.19%; deadcat_short 2 at +2.17%; ext_volume_gap_fade_short 1 at +15.14%; first_new_high_long 1 at +22.19%; gap_hold_long 1 at +9.18%.

## News-type tracker (how stocks move after each kind of news; descriptive)

193,493 stock-days with news since 2026-04-29, excess over SPY. Full tables: analysis/news_tracker.md.

| Tag | Events | Gap at open | First day | Next day | 5 days |
|---|---|---|---|---|---|
| filing/other news | 75587 | +0.03% | -0.07% | -0.07% | -0.54% |
| earnings | 25135 | -0.03% | -0.12% | -0.10% | -0.64% |
| contract/deal | 19864 | +0.22% | +0.08% | -0.14% | -0.67% |
| m&a | 8268 | +0.26% | -0.04% | -0.25% | -1.07% |
| analyst up | 8008 | +0.67% | +0.66% | -0.04% | -0.24% |
| ai/tech theme | 7164 | +0.21% | -0.06% | -0.17% | -0.95% |
| guidance up | 5510 | +0.31% | +0.38% | -0.08% | -0.21% |
| fda/clinical | 5501 | +0.05% | -0.27% | -0.24% | -0.94% |
| offering | 3864 | -1.10% | -1.38% | -0.58% | -1.71% |
| buyback/dividend | 3672 | +0.32% | +0.26% | -0.02% | -0.32% |
| legal | 3625 | -0.15% | -0.21% | +0.04% | -0.02% |
| analyst down | 3499 | -0.85% | -0.83% | -0.06% | +0.12% |

Biggest differences within a type (30+ events, shrunk toward the type average):

- ai/tech theme, price under $5: -4.53% (x_d5) vs -0.95% for the type, 1325 events
- offering, size under $300m: -5.05% (x_d5) vs -1.58% for the type, 878 events
- ai/tech theme, size under $300m: -4.15% (x_d5) vs -0.87% for the type, 1131 events
- offering, price under $5: -4.99% (x_d5) vs -1.71% for the type, 915 events
- ai/tech theme, own_history big movers before (5%+): -4.13% (x_d5) vs -0.95% for the type, 734 events
- ai/tech theme, traded_value under $3m/day: -4.11% (x_d5) vs -0.96% for the type, 1318 events
- offering, own_history big movers before (5%+): -4.84% (x_d5) vs -1.71% for the type, 462 events
- contract/deal, price under $5: -3.30% (x_d5) vs -0.67% for the type, 2906 events

## Signal ledger: 8 reclaim signals recorded over 3 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |
|---|---|---|---|---|---|---|---|
| JKHY | 50 | 63 | 15 | -4.94% | +0.81% | +1.25% | skip (score 63.0 below 70) |
| FISV | 39 | 25 | 19 | -2.73% | +0.21% | -0.19% | skip (score 25.0 below 70) |
| RDDT | 25 | 25 | 13 | -2.52% | +1.24% | +0.35% | skip (score 25.0 below 70) |
| SMCI | 15 | 15 | 10 | -3.12% | +1.22% | -1.10% | skip (score 15.0 below 70) |
| SNDK | 15 | 15 | 15 | -3.12% | +1.23% | +0.14% | skip (score 15.0 below 70) |

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| 50-69 | 1 | +0.81% | 100% | +1.25% | -0.44 pts |
| 70+ | 1 | +1.21% | 100% | +1.21% | +0.00 pts |
| under 50 | 6 | +0.69% | 83% | -0.33% | +1.02 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 8 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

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
On the unseen months from 2024-12-08: challenger +0.06% over 103 trades, current rule +0.05% over 82.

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

Waiting for more live signals (8 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (7 shadow signals with full features; the model starts at 300).
