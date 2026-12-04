# What the loop knows, 2026-12-04

## Market (daily bars to 2026-12-03)
- Regime: uptrend, stressed volatility. S&P 500 fund 1.0% vs its 200-day average, -3.6% over 20 days, volatility 31.5% a year (higher than 97% of the last 5 years).
- 57% of liquid stocks are above their 50-day average.

Signals the market is producing now (last 5 sessions vs a usual 5 sessions):

| Idea | Last 5 days | Usual |
|---|---|---|
| gap_fail_short@main | 6 | 11.2 |
| gap_fail_short@small | 2 | 5.7 |
| gap_hold_long@main | 8 | 7.3 |
| gap_hold_long@small | 2 | 4.2 |
| gap_down_reclaim_long@main | 5 | 10.1 |
| gap_down_reclaim_long@small | 3 | 4.0 |
| crash_drift_short@main | 9 | 9.6 |
| crash_drift_short@small | 1 | 6.1 |
| deadcat_short@main | 1 | 3.2 |
| deadcat_short@small | 0 | 2.2 |
| washout_long@main | 249 | 104.5 |
| washout_long@small | 100 | 58.4 |
| reverse_split_short@main | 0 | 0.2 |
| reverse_split_short@small | 1 | 1.3 |
| forward_split_long@main | 0 | 0.4 |
| forward_split_long@small | 0 | 0.1 |
| lockup_short@main | 5 | 1.1 |
| lockup_short@small | 3 | 1.2 |

## Paper trading (branch paper-log)
- reclaim: 0 trades, 0 closed, net $0
- squeeze: 0 trades, 0 closed, net $0
- Nightly reviewer (2026-12-03): go-live gate too early to judge (1 of 8 weeks); 0 proposals.
  - GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).
  - PLUMBING: 1 error(s) today: TypeError: bad operand type for unary -: 'NoneType'
  - PLUMBING: 2 of 25 passes did not run
  - Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
  - Signal ledger: 0 reclaim signal(s) recorded today, 2 in all.
  - Live vs history: too few (0 live shadow signals of the current rule; judging needs 20).
- Crawler news, 2026-12-02, 2026-12-03, 2026-12-04: news 321, other news 224, volatility pause 161, insider sell 154, sec-8k 116, legal 95, sec-6k 84, mover 25% 59, mover 10% 32, dividend 27, other halt 27, earnings 22

## Past research to read before choosing ideas
- Vault: /mnt/project-files/obsidian-vault-seed (23 notes)
- Earlier backtests (project files backtesting-data/): 2026-11-24 alpaca intraday candidate; 2026-11-25 axiom retest; 2026-12-01 axiom momentum retest; 2026-12-02 rsi fear greed; 2026-12-02 stat arb; 2026-12-02 tsmom; 2026-12-02 vol arb; 2026-12-02 weekly target; 2026-12-03 ema retest; 2026-12-04 news history; 2026-12-04 smart money patterns; raw-alpaca-bars
- `FAILED_ALREADY.md`, `reports/scoreboard.md`, `reports/forward.md`, `ledger/idea_backlog.jsonl`
