# Post-day analysis, 2026-12-03

Written 03 Dec 2026 22:09 UK.

## Go-live gate: 2-5% a week after fees

**+0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).** This week so far +0.00%. The low end of the band needs about $25.40 a week on this balance. Random benchmark: +0.00% a week. For scale, the current rule made about +0.02% a week in the 10-year test.

| Week starting | Trades | Net | Return |
|---|---|---|---|
| 2026-11-30 | 0 | $+0.00 | +0.00% |

## Verdict

- GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).
- PLUMBING: 1 error(s) today: TypeError: bad operand type for unary -: 'NoneType'
- PLUMBING: 2 of 25 passes did not run
- Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
- Signal ledger: 0 reclaim signal(s) recorded today, 2 in all.
- Live vs history: too few (0 live shadow signals of the current rule; judging needs 20).
- No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).

## Scorecard (real paper trades, IBKR Tiered fees taken off)

| Sleeve | Balance | Today | Trades | All-time net | Avg per trade | Wins |
|---|---|---|---|---|---|---|
| reclaim70 | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |
| random | $1270.00 | $+0.00 (0) | 0 | $+0.00 | n/a% | n/a% |

Strategy against its matched random trades: 0 pairs, average edge n/a points. No matched pairs yet (30 needed to judge).

## Plumbing

- Passes run: 24 of 25; missed bars [0, 19]
- Live signals seen by the bot: 0, bought 0
- Problems: {'error': 1}
  - TypeError: bad operand type for unary -: 'NoneType': 1

## The whole pipeline

Nothing needs your attention from the other bots.

| Bot | Today |
|---|---|
| Crawler | healthy |
| Setup and decision (reclaim) | 0 setups, 0 buy decisions, 0 filled |
| Squeeze shorts | 0 signals, 0 new, 0 open. All time: squeeze 0 trades $+0.00; squeeze_random 0 trades $+0.00 |
| Executor (fill quality) | no fills recorded yet |
| Overseer | 0 of 1 checks clear; 1 warning(s) |

- Overseer warn: 1 new error(s) in the bots' logs: trader: TypeError: bad operand type for unary -: 'NoneType'


## Signal ledger: 2 reclaim signals recorded over 1 days

Every reclaim at any score, replayed with the bot's exits and costs, next to a random stock bought at the same time.

No reclaim signals today.

| Score band (all days so far) | Signals | Avg after costs | Wins | Random | Edge over random |
|---|---|---|---|---|---|
| under 50 | 2 | +0.13% | 50% | -0.59% | +0.72 pts |

## Learning loop

Data: 4672 history signals (2016-10-24 on) plus 2 live shadow signals. Current rule: score 70+, ratchet exit, buy bars 4-22. Settings tried: 192.

**Is the live rule still behaving like its history?** Too few: 0 live shadow signals of the current rule; judging needs 20. History +0.11% a trade after costs over 199 trades.

**Has re-tuning ever helped?** Picking the best setting each year from earlier years only made -0.04% a trade (2674 trades) against +0.13% (163 trades) for simply keeping the current rule. Re-tuning did NOT help, so no change can be proposed.

| Year | Setting picked from earlier years | Its trades | Its result | Current rule trades | Current rule result |
|---|---|---|---|---|---|
| 2019 | score 0+, ratchet exit, buy bars 4-22 | 67 | -0.17% | 3 | -1.88% |
| 2020 | score 0+, ratchet exit, buy bars 4-22 | 2371 | -0.07% | 30 | -0.10% |
| 2021 | score 0+, ratchet exit, buy bars 4-14 | 120 | +0.58% | 27 | +0.72% |
| 2022 | score 60+, close exit, buy bars 4-14 | 8 | -0.41% | 9 | +0.58% |
| 2023 | score 60+, close exit, buy bars 4-14 | 5 | -0.02% | 5 | -0.45% |
| 2024 | score 60+, close exit, buy bars 4-14 | 18 | +0.75% | 8 | +0.47% |
| 2025 | score 60+, close exit, buy bars 4-14 | 37 | -0.11% | 19 | +0.10% |
| 2026 | score 60+, close exit, buy bars 8-14 | 48 | -0.04% | 62 | +0.02% |

**Best challenger** (found without looking at the last 24 months): score 60+, close exit, buy bars 4-14.
On the unseen months from 2024-12-02: challenger +0.05% over 103 trades, current rule +0.04% over 81.

| Guard rail | Passed | Detail |
|---|---|---|
| enough history trades | yes | 209 (need 150) |
| enough holdout trades | yes | 103 (need 60) |
| profitable after costs in holdout | yes | 0.046% a trade |
| beats current rule by enough | NO | 0.046% vs 0.039% (need +0.1 pts) |
| probably not luck | NO | 51% (need 90%) |
| wins most recent years | yes | 2 of last 3 (need 2) |
| re-tuning has helped before | NO | walk-forward pick -0.043% vs current 0.127% |

**No change proposed.** The rules stay as they are.

**What lines up with results?** (90% range for the rank link; a range that crosses zero is no evidence)

| Feature | Data | Signals | Link | Range | Reading |
|---|---|---|---|---|---|
| score | 10-year history | 4672 | -0.030 | -0.055 to -0.008 | linked (lower is better) |
| buy_bar | 10-year history | 4672 | -0.116 | -0.138 to -0.093 | linked (lower is better) |

Waiting for more live signals (2 so far, 100 needed): score, live_score, drop_depth_pct, bars_below, day_change_pct, gap_open_pct, rvol, spy_day_pct, spy_vs_vwap_pct, buy_bar, liq_q.

**Small model on the logged features:** not trained yet (2 shadow signals with full features; the model starts at 300).
