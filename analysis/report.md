# Post-day analysis, 2026-12-04

Written 04 Dec 2026 21:13 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 1 reclaim signal(s) recorded today, 3 in all.
- Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
- RESEARCH: no idea has passed yet (106 tested project-wide). Last round 18 tested, best reverse_split_short.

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
| Squeeze shorts | 1 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 34 of 34 checks clear |

Squeeze signals not traded: not shortable at Alpaca (1).


## News lab: what prices did after each kind of news

1970 of 2079 stored signals measured over 2 day(s) from 2026-12-03; 376 were on stocks the bot may trade ($1bn+, $5+, $10m a day). Bought at the first 15-minute bar after the crawler saw the news, results against SPY, before costs. **A news type needs 30 events before it means anything; until then this is a count, not evidence.**

**Stocks the bot may trade**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 114 | +0.38% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| insider sell | 39 | +0.62% | +3.52% (1) | n/a% (0) | 100% | 0.28% | no |
| other news | 38 | +0.95% | +2.22% (4) | n/a% (0) | 75% | 0.28% | no |
| legal | 17 | -0.92% | -3.28% (2) | n/a% (0) | 0% | 0.28% | no |
| sec 8k | 17 | +0.55% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| dividend | 12 | -0.30% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| 8 k 8.01 | 10 | +1.19% | n/a% (0) | n/a% (0) | n/a | 0.26% | no |
| 8 k 5.02 | 7 | -0.54% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| buyback | 4 | +1.40% | -2.96% (1) | n/a% (0) | 0% | 0.25% | no |
| insider buy | 4 | -1.69% | n/a% (0) | n/a% (0) | n/a | 0.28% | no |
| investor event | 4 | +0.95% | n/a% (0) | n/a% (0) | n/a | 0.27% | no |
| leadership change | 3 | -0.10% | n/a% (0) | n/a% (0) | n/a | 0.30% | no |
| partnership | 3 | +0.04% | -2.63% (1) | n/a% (0) | 0% | 0.32% | no |
| recognition | 3 | -0.59% | n/a% (0) | n/a% (0) | n/a | 0.26% | no |
| 8 k 1.01 | 2 | +1.94% | n/a% (0) | n/a% (0) | n/a | 0.26% | no |

**Every stock the crawler covers**

| News type | Events | To the close | Next day | 5 days | Next-day wins | Cost | Enough data |
|---|---|---|---|---|---|---|---|
| news | 369 | +0.68% | n/a% (0) | n/a% (0) | n/a | 0.43% | no |
| other news | 201 | +0.08% | +0.57% (49) | n/a% (0) | 71% | 0.67% | yes |
| insider sell | 129 | +0.29% | +1.72% (10) | n/a% (0) | 90% | 0.35% | no |
| sec 8k | 114 | +0.96% | +0.08% (2) | n/a% (0) | 50% | 1.84% | no |
| sec 6k | 85 | +0.50% | +0.71% (6) | n/a% (0) | 67% | 0.64% | no |
| mover 25% | 71 | -3.86% | -9.18% (25) | n/a% (0) | 24% | 1.09% | no |
| legal | 60 | +0.06% | -0.60% (10) | n/a% (0) | 40% | 0.61% | no |
| mover 10% | 57 | -2.68% | n/a% (0) | n/a% (0) | n/a | 1.20% | no |
| volatility pause | 33 | +4.74% | n/a% (0) | n/a% (0) | n/a | 0.66% | no |
| dividend | 26 | -0.05% | +1.44% (1) | n/a% (0) | 100% | 0.35% | no |
| 8 k 8.01 | 24 | +0.92% | n/a% (0) | n/a% (0) | n/a | 0.93% | no |
| 13d stake | 23 | -0.73% | n/a% (0) | n/a% (0) | n/a | 0.74% | no |
| mover 50% | 22 | -8.62% | -4.57% (10) | n/a% (0) | 40% | 1.35% | no |
| 8 k 5.02 | 20 | -0.20% | +0.28% (1) | n/a% (0) | 100% | 0.66% | no |
| earnings | 20 | -0.50% | -1.25% (5) | n/a% (0) | 40% | 0.49% | no |

By market mood (next day, against SPY): market up over 5 days -0.90% over 154 events; market down over 5 days n/a% over 0 events.


## Research loop (nightly, proposals only)

RESEARCH: no idea has passed yet (106 tested project-wide). Last round 18 tested, best reverse_split_short.

Ideas tested project-wide: 106. Last publish 2026-12-04.

No proposals: nothing has passed every gate.

Near misses followed on new data (records only):

| Idea | Tier | Backtest net/trade | New trades closed | New net/trade | Signals today |
|---|---|---|---|---|---|
| deadcat_short | small | +4.13% | 0 |  | 0 |
| gap_hold_long | main | +3.13% | 0 |  | 0 |
| reverse_split_short | small | +8.31% | 0 |  | 0 |

## Signal ledger: 3 reclaim signals recorded over 2 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

| Today | Evening score | Live score | Buy bar | Deepest drop | Result after costs | Random stock | Bot did |
|---|---|---|---|---|---|---|---|
| FFIV | 85 | 48 | 9 | -2.59% | +1.21% | +1.21% | skip (score 48.0 below 70) |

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
