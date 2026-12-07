# What the loop knows, 2026-12-07

## Market (daily bars to 2026-12-04)
- Regime: downtrend, stressed volatility. S&P 500 fund -0.6% vs its 200-day average, -0.7% over 20 days, volatility 27.8% a year (higher than 92% of the last 5 years).
- 56% of liquid stocks are above their 50-day average.

Signals the market is producing now (last 5 sessions vs a usual 5 sessions):

| Idea | Last 5 days | Usual |
|---|---|---|
| gap_fail_short@main | 6 | 11.2 |
| gap_fail_short@small | 4 | 5.7 |
| gap_hold_long@main | 10 | 7.3 |
| gap_hold_long@small | 2 | 4.2 |
| gap_down_reclaim_long@main | 6 | 10.1 |
| gap_down_reclaim_long@small | 3 | 4.0 |
| crash_drift_short@main | 10 | 9.6 |
| crash_drift_short@small | 1 | 6.1 |
| deadcat_short@main | 2 | 3.2 |
| deadcat_short@small | 0 | 2.2 |
| washout_long@main | 241 | 104.5 |
| washout_long@small | 92 | 58.3 |
| reverse_split_short@main | 0 | 0.2 |
| reverse_split_short@small | 1 | 1.3 |
| forward_split_long@main | 0 | 0.4 |
| forward_split_long@small | 0 | 0.1 |
| lockup_short@main | 2 | 1.1 |
| lockup_short@small | 2 | 1.2 |
| extension_short@main | 5 | 3.7 |
| extension_short@small | 1 | 3.4 |
| coil_breakout_long@main | 1 | 4.7 |
| coil_breakout_long@small | 1 | 2.7 |
| first_new_high_long@main | 4 | 6.0 |
| first_new_high_long@small | 3 | 4.0 |
| new_low_capitulation_long@main | 10 | 13.8 |
| new_low_capitulation_long@small | 5 | 7.1 |
| tax_loss_rebound_long@main | 0 | 1.5 |
| tax_loss_rebound_long@small | 0 | 1.2 |
| same_month_seasonality_long@main | 10 | 2.4 |
| same_month_seasonality_long@small | 10 | 2.4 |
| volume_quiet_long@main | 17 | 18.2 |
| volume_quiet_long@small | 10 | 14.9 |
| lottery_short@main | 10 | 2.4 |
| lottery_short@small | 10 | 2.4 |
| ipo_base_breakout_long@main | 0 | 1.6 |
| ipo_base_breakout_long@small | 3 | 2.3 |
| accumulation_breakout_long@main | 7 | 18.8 |
| accumulation_breakout_long@small | 3 | 9.4 |
| ipo_breakdown_short@main | 0 | 1.2 |
| ipo_breakdown_short@small | 2 | 2.3 |
| follow_through_long@main | 100 | 42.9 |
| follow_through_long@small | 67 | 28.1 |
| theme_laggard_long@main | 113 | 70.9 |
| theme_laggard_long@small | 25 | 29.0 |
| si_cover_long@main | 0 | 2.1 |
| si_cover_long@small | 0 | 1.4 |
| dtc_short@main | 0 | 4.8 |
| dtc_short@small | 0 | 4.8 |
| russell_climbers_long@main | 0 | 0.6 |
| russell_climbers_long@small | 0 | 0.6 |
| spike_raise_short@main | 0 | 0.1 |
| spike_raise_short@small | 0 | 0.2 |
| short_ratio_low_long@main | 10 | 10.3 |
| short_ratio_low_long@small | 10 | 10.3 |
| insider_cluster_long@main | 0 | 0.0 |
| insider_cluster_long@small | 0 | 0.0 |
| rsplit_weak_mkt_short@main | 0 | 0.1 |
| rsplit_weak_mkt_short@small | 0 | 0.4 |
| insider_crowded_long@main | 0 | 0.0 |
| insider_crowded_long@small | 0 | 0.0 |
| catalyst_8k_long@main | 1 | 0.7 |
| catalyst_8k_long@small | 1 | 0.5 |
| delisting_notice_short@main | 0 | 0.6 |
| delisting_notice_short@small | 3 | 0.6 |
| despac_short@main | 0 | 0.0 |
| despac_short@small | 0 | 0.1 |
| default_short@main | 0 | 0.2 |
| default_short@small | 0 | 0.1 |
| new_boss_turnaround_long@main | 4 | 3.4 |
| new_boss_turnaround_long@small | 2 | 1.6 |
| earn_second_leg_long@main | 7 | 4.0 |
| earn_second_leg_long@small | 4 | 1.6 |
| bear_rally_fade_short@main | 0 | 0.5 |
| bear_rally_fade_short@small | 3 | 0.4 |
| washout_leaders_bull_long@main | 20 | 0.4 |
| washout_leaders_bull_long@small | 20 | 0.4 |
| lev_etf_trend_dip_long@main | 0 | 5.6 |
| lev_etf_trend_dip_long@small | 1 | 2.5 |
| leader_pullback_long@main | 9 | 10.4 |
| leader_pullback_long@small | 2 | 7.5 |
| lev_etf_panic_long@main | 0 | 0.5 |
| lev_etf_panic_long@small | 0 | 0.1 |
| washout_leaders_long@main | 20 | 0.8 |
| washout_leaders_long@small | 20 | 0.8 |
| si_breakout_long@main | 3 | 10.6 |
| si_breakout_long@small | 1 | 4.6 |
| earn_gapdown_rebound_long@main | 13 | 22.7 |
| earn_gapdown_rebound_long@small | 2 | 10.1 |
| restatement_short@main | 0 | 0.2 |
| restatement_short@small | 0 | 0.1 |
| exec_exit_short@main | 6 | 4.3 |
| exec_exit_short@small | 1 | 1.8 |
| buyback_shrink_long@main | 10 | 2.4 |
| buyback_shrink_long@small | 10 | 2.4 |
| dilution_short@main | 10 | 2.4 |
| dilution_short@small | 10 | 2.4 |
| inplay_crash_short@main | 5 | 5.0 |
| inplay_crash_short@small | 5 | 5.0 |

## Paper trading (branch paper-log)
- reclaim: 0 trades, 0 closed, net $0
- squeeze: 0 trades, 0 closed, net $0
- Nightly reviewer (2026-12-04): go-live gate too early to judge (1 of 8 weeks); 0 proposals.
  - GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 1 week(s). Too early to judge (1 of 8 weeks).
  - Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
  - Signal ledger: 1 reclaim signal(s) recorded today, 3 in all.
  - Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
  - No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
  - RESEARCH: no idea has passed yet (106 tested project-wide). Last round 18 tested, best reverse_split_short.
- Crawler news, 2026-12-05, 2026-12-06, 2026-12-07: news 586, insider sell 292, legal 218, other news 209, volatility pause 135, sec-8k 87, 8-K 8.01 70, 8-K 5.02 68, insider buy 67, 8-K 7.01 67, sec-6k 66, mover 10% 63

## Past research to read before choosing ideas
- Vault: /mnt/project-files/obsidian-vault-seed (24 notes)
- Earlier backtests (project files backtesting-data/): 2026-11-24 alpaca intraday candidate; 2026-11-25 axiom retest; 2026-12-01 axiom momentum retest; 2026-12-02 rsi fear greed; 2026-12-02 stat arb; 2026-12-02 tsmom; 2026-12-02 vol arb; 2026-12-02 weekly target; 2026-12-03 ema retest; 2026-12-04 news history; 2026-12-04 smart money patterns; raw-alpaca-bars
- `FAILED_ALREADY.md`, `reports/scoreboard.md`, `reports/forward.md`, `ledger/idea_backlog.jsonl`
