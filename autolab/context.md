# What the loop knows, 2026-12-11

## Market (daily bars to 2026-12-10)
- Regime: downtrend, stressed volatility. S&P 500 fund -4.0% vs its 200-day average, -7.4% over 20 days, volatility 27.6% a year (higher than 92% of the last 5 years).
- 40% of liquid stocks are above their 50-day average.

Signals the market is producing now (last 5 sessions vs a usual 5 sessions):

| Idea | Last 5 days | Usual |
|---|---|---|
| gap_fail_short@main | 4 | 11.2 |
| gap_fail_short@small | 3 | 5.6 |
| gap_hold_long@main | 7 | 7.2 |
| gap_hold_long@small | 1 | 4.1 |
| gap_down_reclaim_long@main | 3 | 10.1 |
| gap_down_reclaim_long@small | 1 | 3.9 |
| crash_drift_short@main | 6 | 9.7 |
| crash_drift_short@small | 3 | 6.0 |
| deadcat_short@main | 1 | 3.2 |
| deadcat_short@small | 0 | 2.2 |
| washout_long@main | 38 | 104.4 |
| washout_long@small | 23 | 58.1 |
| reverse_split_short@main | 0 | 0.2 |
| reverse_split_short@small | 2 | 1.3 |
| forward_split_long@main | 1 | 0.4 |
| forward_split_long@small | 0 | 0.1 |
| lockup_short@main | 2 | 1.1 |
| lockup_short@small | 0 | 1.2 |
| extension_short@main | 2 | 3.7 |
| extension_short@small | 0 | 3.3 |
| coil_breakout_long@main | 0 | 4.7 |
| coil_breakout_long@small | 0 | 2.7 |
| first_new_high_long@main | 2 | 5.9 |
| first_new_high_long@small | 1 | 4.0 |
| new_low_capitulation_long@main | 17 | 13.9 |
| new_low_capitulation_long@small | 6 | 7.2 |
| tax_loss_rebound_long@main | 0 | 1.5 |
| tax_loss_rebound_long@small | 0 | 1.2 |
| same_month_seasonality_long@main | 0 | 2.4 |
| same_month_seasonality_long@small | 0 | 2.4 |
| volume_quiet_long@main | 6 | 18.1 |
| volume_quiet_long@small | 7 | 14.9 |
| lottery_short@main | 0 | 2.4 |
| lottery_short@small | 0 | 2.4 |
| ipo_base_breakout_long@main | 0 | 1.6 |
| ipo_base_breakout_long@small | 0 | 2.3 |
| accumulation_breakout_long@main | 3 | 18.5 |
| accumulation_breakout_long@small | 0 | 9.3 |
| ipo_breakdown_short@main | 2 | 1.2 |
| ipo_breakdown_short@small | 7 | 2.4 |
| follow_through_long@main | 12 | 42.1 |
| follow_through_long@small | 16 | 27.5 |
| theme_laggard_long@main | 30 | 70.2 |
| theme_laggard_long@small | 3 | 28.3 |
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
| rsplit_weak_mkt_short@small | 2 | 0.5 |
| insider_crowded_long@main | 0 | 0.0 |
| insider_crowded_long@small | 0 | 0.0 |
| catalyst_8k_long@main | 0 | 0.7 |
| catalyst_8k_long@small | 0 | 0.4 |
| delisting_notice_short@main | 0 | 0.6 |
| delisting_notice_short@small | 0 | 0.6 |
| leader_shock_long@main | 7 | 9.3 |
| leader_shock_long@small | 6 | 4.4 |
| despac_short@main | 0 | 0.0 |
| despac_short@small | 0 | 0.1 |
| default_short@main | 0 | 0.2 |
| default_short@small | 0 | 0.1 |
| new_boss_turnaround_long@main | 1 | 3.3 |
| new_boss_turnaround_long@small | 0 | 1.5 |
| earn_second_leg_long@main | 3 | 4.0 |
| earn_second_leg_long@small | 0 | 1.6 |
| bear_rally_fade_short@main | 3 | 0.5 |
| bear_rally_fade_short@small | 8 | 0.5 |
| washout_leaders_bull_long@main | 0 | 0.4 |
| washout_leaders_bull_long@small | 0 | 0.4 |
| lev_etf_trend_dip_long@main | 2 | 5.6 |
| lev_etf_trend_dip_long@small | 1 | 2.4 |
| leader_pullback_long@main | 4 | 10.3 |
| leader_pullback_long@small | 2 | 7.4 |
| lev_etf_panic_long@main | 3 | 0.6 |
| lev_etf_panic_long@small | 1 | 0.1 |
| washout_leaders_long@main | 0 | 0.8 |
| washout_leaders_long@small | 0 | 0.8 |
| si_breakout_long@main | 2 | 10.6 |
| si_breakout_long@small | 2 | 4.6 |
| turn_of_month_momentum_long@main | 10 | 2.6 |
| turn_of_month_momentum_long@small | 10 | 2.6 |
| insider_sell_cluster_short@main | 0 | 0.0 |
| insider_sell_cluster_short@small | 0 | 0.0 |
| bear_market_leader_long@main | 24 | 1.9 |
| bear_market_leader_long@small | 14 | 1.4 |
| earnings_premium_long@main | 11 | 104.4 |
| earnings_premium_long@small | 3 | 42.2 |
| late_results_short@main | 1 | 1.7 |
| late_results_short@small | 2 | 2.1 |
| issuer_tender_long@main | 0 | 0.2 |
| issuer_tender_long@small | 0 | 0.1 |
| resale_effective_short@main | 0 | 0.5 |
| resale_effective_short@small | 0 | 0.7 |
| low_vol_long@main | 10 | 10.3 |
| low_vol_long@small | 10 | 10.3 |
| followon_discount_long@main | 0 | 0.0 |
| followon_discount_long@small | 0 | 0.0 |
| upsized_ipo_long@main | 0 | 0.1 |
| upsized_ipo_long@small | 0 | 0.5 |
| foreign_ipo_short@main | 0 | 0.1 |
| foreign_ipo_short@small | 0 | 0.0 |
| fee_collapse_long@main | 0 | 1.1 |
| fee_collapse_long@small | 0 | 0.7 |
| russell_deletion_long@main | 0 | 0.1 |
| russell_deletion_long@small | 0 | 0.1 |
| rights_plan_long@main | 0 | 0.4 |
| rights_plan_long@small | 0 | 0.3 |
| agreement_termination_short@main | 0 | 1.1 |
| agreement_termination_short@small | 0 | 0.5 |
| pre_holiday_long@main | 10 | 2.2 |
| pre_holiday_long@small | 10 | 2.2 |
| ipo_followon_short@main | 0 | 0.3 |
| ipo_followon_short@small | 0 | 0.2 |
| shelf_takedown_absorbed_long@main | 2 | 8.9 |
| shelf_takedown_absorbed_long@small | 1 | 2.6 |
| overnight_momentum_long@main | 10 | 10.3 |
| overnight_momentum_long@small | 10 | 10.3 |
| smooth_momentum_long@main | 0 | 2.4 |
| smooth_momentum_long@small | 0 | 2.4 |
| long_term_reversal_long@main | 0 | 2.4 |
| long_term_reversal_long@small | 0 | 2.4 |
| price_cross_long@main | 0 | 0.1 |
| price_cross_long@small | 0 | 0.6 |
| dividend_initiation_long@main | 0 | 0.4 |
| dividend_initiation_long@small | 0 | 0.2 |
| breadth_thrust_long@main | 0 | 0.0 |
| breadth_thrust_long@small | 0 | 0.0 |
| up_streak_long@main | 10 | 17.5 |
| up_streak_long@small | 4 | 9.1 |
| crash_reclaim_long@main | 0 | 1.4 |
| crash_reclaim_long@small | 0 | 0.5 |
| quiet_period_long@main | 0 | 0.8 |
| quiet_period_long@small | 2 | 1.2 |
| s8_young_short@main | 0 | 0.0 |
| s8_young_short@small | 0 | 0.0 |
| rs_crash_day_long@main | 11 | 2.8 |
| rs_crash_day_long@small | 9 | 1.5 |
| down_resilience_long@main | 0 | 2.4 |
| down_resilience_long@small | 0 | 2.4 |
| month_end_losers_long@main | 10 | 2.6 |
| month_end_losers_long@small | 10 | 2.6 |
| momentum_acceleration_long@main | 0 | 2.4 |
| momentum_acceleration_long@small | 0 | 2.4 |
| earn_gapup_from_low_long@main | 0 | 1.7 |
| earn_gapup_from_low_long@small | 0 | 0.6 |
| close_spike_nonews_short@main | 2 | 0.4 |
| close_spike_nonews_short@small | 0 | 0.5 |
| low_turnover_momentum_long@main | 0 | 2.4 |
| low_turnover_momentum_long@small | 0 | 2.4 |
| intraday_reversal_long@main | 10 | 10.3 |
| intraday_reversal_long@small | 10 | 10.3 |
| low_skew_long@main | 0 | 2.4 |
| low_skew_long@small | 0 | 2.4 |
| close_location_long@main | 10 | 10.3 |
| close_location_long@small | 10 | 10.3 |
| high52_proximity_long@main | 10 | 10.3 |
| high52_proximity_long@small | 10 | 10.3 |
| newsless_reversal_long@main | 10 | 10.3 |
| newsless_reversal_long@small | 10 | 10.3 |
| borrow_squeeze_long@main | 0 | 0.8 |
| borrow_squeeze_long@small | 4 | 2.2 |
| ipo_first_results_long@main | 0 | 0.2 |
| ipo_first_results_long@small | 0 | 0.5 |
| offering_withdrawn_long@main | 0 | 0.2 |
| offering_withdrawn_long@small | 0 | 0.1 |
| stock_deal_acquirer_short@main | 1 | 1.5 |
| stock_deal_acquirer_short@small | 1 | 0.9 |
| passive_13g_long@main | 2 | 62.7 |
| passive_13g_long@small | 2 | 24.3 |
| deregistration_short@main | 0 | 0.7 |
| deregistration_short@small | 0 | 0.3 |
| tender_target_long@main | 0 | 0.2 |
| tender_target_long@small | 0 | 0.1 |
| despac_close_short@main | 0 | 0.2 |
| despac_close_short@small | 0 | 0.2 |
| insider_after_offering_long@main | 0 | 0.0 |
| insider_after_offering_long@small | 0 | 0.0 |
| insider_big_bite_long@main | 0 | 0.0 |
| insider_big_bite_long@small | 0 | 0.0 |
| quiet_catalyst_long@main | 0 | 0.4 |
| quiet_catalyst_long@small | 0 | 0.2 |
| registration_spike_short@main | 1 | 1.5 |
| registration_spike_short@small | 1 | 1.0 |
| activist_13d_long@main | 1 | 1.7 |
| activist_13d_long@small | 4 | 1.6 |
| impairment_short@main | 0 | 0.5 |
| impairment_short@small | 0 | 0.1 |
| short_capitulation_long@main | 8 | 29.5 |
| short_capitulation_long@small | 2 | 32.4 |
| auditor_change_short@main | 0 | 1.0 |
| auditor_change_short@small | 0 | 0.7 |
| restructure_turnaround_long@main | 0 | 0.5 |
| restructure_turnaround_long@small | 0 | 0.1 |
| earn_gapdown_rebound_long@main | 2 | 22.5 |
| earn_gapdown_rebound_long@small | 0 | 10.0 |
| restatement_short@main | 0 | 0.2 |
| restatement_short@small | 0 | 0.1 |
| exec_exit_short@main | 0 | 4.2 |
| exec_exit_short@small | 0 | 1.7 |
| buyback_shrink_long@main | 0 | 2.4 |
| buyback_shrink_long@small | 0 | 2.4 |
| dilution_short@main | 0 | 2.4 |
| dilution_short@small | 0 | 2.4 |
| inplay_crash_short@main | 1 | 4.9 |
| inplay_crash_short@small | 1 | 4.9 |

## Paper trading (branch paper-log)
- reclaim: 0 trades, 0 closed, net $0
- squeeze: 0 trades, 0 closed, net $0
- Nightly reviewer (2026-12-11): go-live gate too early to judge (2 of 8 weeks); 0 proposals.
  - GO-LIVE GATE (2-5% a week after fees): +0.00% a week on average over 2 week(s). Too early to judge (2 of 8 weeks).
  - Paper trades so far: strategy 0 ($+0.00), random benchmark 0 ($+0.00). No matched pairs yet (30 needed to judge).
  - Signal ledger: 0 reclaim signal(s) recorded today, 9 in all.
  - Live vs history: too few (1 live shadow signals of the current rule; judging needs 20).
  - No rule change proposed (best challenger failed: beats current rule by enough, probably not luck, re-tuning has helped before).
  - PIPELINE: Overseer alert: Only 0 of 26 passes ran today (0%)
- Crawler news, 2026-12-09, 2026-12-10, 2026-12-11: news 2942, other news 603, sec-8k 392, legal 298, insider sell 290, mover 10% 287, sec-6k 233, volatility pause 209, insider buy 142, mover 25% 131, 8-K 7.01 130, 8-K 8.01 120

## Past research to read before choosing ideas
- Vault: /mnt/project-files/obsidian-vault-seed (24 notes)
- Earlier backtests (project files backtesting-data/): 2026-11-24 alpaca intraday candidate; 2026-11-25 axiom retest; 2026-12-01 axiom momentum retest; 2026-12-02 rsi fear greed; 2026-12-02 stat arb; 2026-12-02 tsmom; 2026-12-02 vol arb; 2026-12-02 weekly target; 2026-12-03 ema retest; 2026-12-04 news history; 2026-12-04 smart money patterns; raw-alpaca-bars
- `FAILED_ALREADY.md`, `reports/scoreboard.md`, `reports/forward.md`, `ledger/idea_backlog.jsonl`
