# Nightly strategy review: 2026-12-24

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +0.8% | QQQ +0.5% | IWM +0.5% | VIXY -2.6%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (0)

None.

## Open trades, marked at today's close (9)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | 2026-12-22 | 2 | -1.0% | fda/clinical |
| deadcat_short * (small) | MEI | 2026-12-11 | 9 | -44.2% | analyst |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 6 | +7.7% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 6 | +3.1% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) | RETO | 2026-12-21 | 3 | +93.4% | filing/other news |
| short_into_rally_short * (main) | FLEX | 2026-12-18 | 4 | +4.7% | filing/other news |
| short_into_rally_short * (main) | UTI | 2026-12-18 | 4 | +2.4% | filing/other news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -5.1% |
| activist_13d_long | small | 0 | 0 |  | 1 | -1.8% |
| bear_market_leader_long | main | 0 | 0 |  | 32 | -0.3% |
| bear_market_leader_long | small | 0 | 0 |  | 37 | +1.4% |
| bear_rally_fade_short | main | 0 | 2 | +5.8% | 9 | +3.7% |
| bear_rally_fade_short | small | 0 | 3 | +6.3% | 3 | +2.2% |
| cash_runway_short | small | 0 | 0 |  | 2 | -29.1% |
| close_location_long | main | 0 | 0 |  | 11 | +1.2% |
| close_location_long | small | 0 | 0 |  | 23 | +0.5% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +4.3% |
| close_spike_nonews_short | small | 1 | 1 | -1.1% | 0 |  |
| coil_breakout_long | main | 0 | 0 |  | 1 | -2.6% |
| coil_breakout_long | small | 0 | 0 |  | 3 | -3.4% |
| crash_drift_short | main | 0 | 1 | -15.5% | 4 | -5.0% |
| crash_reclaim_long | small | 1 | 0 |  | 0 |  |
| deadcat_short | main | 0 | 0 |  | 1 | -9.2% |
| dividend_capture_long | main | 0 | 6 | -1.3% | 17 | +1.4% |
| dividend_capture_long | small | 0 | 0 |  | 5 | +0.1% |
| dividend_month_long | main | 16 | 0 |  | 89 | +1.1% |
| dividend_month_long | small | 7 | 0 |  | 34 | +1.3% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -8.7% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +3.1% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +3.2% |
| earnings_premium_long | main | 11 | 1 | -3.2% | 36 | +0.6% |
| earnings_premium_long | small | 4 | 0 |  | 11 | +1.0% |
| first_new_high_long | main | 0 | 0 |  | 2 | -1.7% |
| first_new_high_long | small | 0 | 0 |  | 2 | +3.6% |
| follow_through_long | main | 0 | 3 | -2.0% | 2 | -0.3% |
| forward_split_long | main | 0 | 0 |  | 1 | +19.3% |
| gap_down_reclaim_long | main | 0 | 0 |  | 2 | -1.4% |
| gap_down_reclaim_long | small | 0 | 1 | +3.3% | 1 | -3.2% |
| gap_fail_short | small | 1 | 0 |  | 2 | +4.9% |
| gap_hold_long | small | 0 | 0 |  | 2 | -3.2% |
| high52_proximity_long | main | 0 | 0 |  | 17 | -0.3% |
| high52_proximity_long | small | 0 | 0 |  | 17 | -0.5% |
| industry_leadlag_long | main | 23 | 0 |  | 17 | -1.1% |
| industry_leadlag_long | small | 10 | 0 |  | 8 | +2.2% |
| industry_relative_dip_long | main | 6 | 0 |  | 25 | +0.3% |
| industry_relative_dip_long | small | 2 | 0 |  | 5 | -1.4% |
| intraday_reversal_long | main | 0 | 0 |  | 36 | +4.7% |
| intraday_reversal_long | small | 0 | 0 |  | 41 | +5.4% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | +1.3% |
| ipo_base_breakout_long | small | 0 | 0 |  | 5 | -4.2% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | +3.5% |
| late_results_short | main | 0 | 0 |  | 6 | +9.9% |
| late_results_short | small | 1 | 0 |  | 0 |  |
| leader_pullback_long | main | 1 | 0 |  | 13 | +2.0% |
| leader_pullback_long | small | 0 | 0 |  | 5 | -2.2% |
| leader_shock_long | main | 0 | 0 |  | 3 | +2.7% |
| lev_etf_panic_long | main | 0 | 1 | -2.1% | 0 |  |
| lockup_short | main | 0 | 0 |  | 3 | -3.4% |
| low_vol_long | main | 0 | 0 |  | 11 | +0.9% |
| low_vol_long | small | 0 | 0 |  | 5 | +0.1% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +0.6% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -2.8% |
| new_low_capitulation_long | main | 0 | 1 | +14.8% | 3 | -0.7% |
| new_low_capitulation_long | small | 0 | 0 |  | 16 | +6.6% |
| newsless_reversal_long | main | 0 | 0 |  | 55 | +2.7% |
| newsless_reversal_long | small | 0 | 0 |  | 55 | -0.4% |
| overnight_momentum_long | main | 0 | 0 |  | 7 | +1.5% |
| overnight_momentum_long | small | 0 | 0 |  | 5 | -0.0% |
| post_exdiv_rebound_long | main | 0 | 1 | +1.9% | 0 |  |
| post_exdiv_rebound_long | small | 0 | 1 | -0.6% | 0 |  |
| pre_holiday_long | main | 0 | 30 | -0.2% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.3% | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | +9.2% |
| quiet_period_long | small | 0 | 2 | +0.6% | 1 | -0.6% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +1.7% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -6.4% |
| reverse_split_short | main | 0 | 0 |  | 1 | -31.2% |
| short_capitulation_long | main | 0 | 2 | +9.3% | 14 | +0.6% |
| short_capitulation_long | small | 0 | 1 | -2.0% | 11 | -0.7% |
| short_into_rally_short | small | 0 | 0 |  | 2 | +4.3% |
| short_ratio_low_long | main | 0 | 0 |  | 13 | +1.7% |
| short_ratio_low_long | small | 0 | 0 |  | 42 | +0.7% |
| si_breakout_long | main | 0 | 0 |  | 8 | +0.4% |
| si_breakout_long | small | 0 | 0 |  | 1 | -0.1% |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.4% |
| theme_laggard_long | main | 0 | 53 | +0.9% | 33 | -2.0% |
| theme_laggard_long | small | 0 | 17 | -0.2% | 12 | -4.8% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 19 | +0.2% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 16 | -0.8% |
| up_streak_long | main | 0 | 0 |  | 2 | +1.1% |
| up_streak_long | small | 0 | 0 |  | 2 | -2.8% |
| volume_quiet_long | main | 0 | 0 |  | 171 | +1.7% |
| volume_quiet_long | small | 0 | 0 |  | 77 | +1.1% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +4.1% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.4% |
| washout_long | main | 9 | 0 |  | 130 | +2.0% |
| washout_long | small | 0 | 0 |  | 6 | +0.4% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| close_spike_nonews_short (small) | XIFR | -1 | 10.78 | m&a | XPLR Infrastructure to be acquired by Ares for $11.00 per common unit in cash | filing_same |
| crash_reclaim_long (small) | HSAI | 1 | 17.77 | no news |  |  |
| dividend_month_long (main) | APD | 1 | 296.160004 | no news |  |  |
| dividend_month_long (main) | BEN | 1 | 31.389999 | no news |  |  |
| dividend_month_long (main) | CAH | 1 | 278.850006 | no news |  |  |
| dividend_month_long (main) | CHH | 1 | 117.029999 | no news |  |  |
| dividend_month_long (main) | CSCO | 1 | 133.229996 | contract/deal | Etisalat UAE and Cisco Sign Five-Year Strategic Agreement to Advance Digital Infrastructure |  |
| dividend_month_long (main) | CUBE | 1 | 44.32 | no news |  |  |
| dividend_month_long (main) | EHC | 1 | 126.919998 | no news |  |  |
| dividend_month_long (main) | FRT | 1 | 110.400002 | no news |  |  |
| dividend_month_long (main) | FULT | 1 | 20.16 | no news |  |  |
| dividend_month_long (main) | IEX | 1 | 231.419998 | no news |  |  |
| dividend_month_long (main) | INGR | 1 | 87.349998 | no news |  |  |
| dividend_month_long (main) | JOYY | 1 | 86.959999 | no news |  |  |
| dividend_month_long (main) | RJF | 1 | 154.880005 | insider/stake | Raymond James Wealth Management Increases Stake in Billington Holdings |  |
| dividend_month_long (main) | SFBS | 1 | 35.709999 | no news |  |  |
| dividend_month_long (main) | STT | 1 | 158.820007 | filing/other news | State Street Investment Management Launches Four New Actively Managed ETFs |  |
| dividend_month_long (main) | WWW | 1 | 23.27 | no news |  |  |
| dividend_month_long (small) | ANDE | 1 | 41.869999 | no news |  |  |
| dividend_month_long (small) | FPI | 1 | 9.76 | no news |  |  |
| dividend_month_long (small) | PKE | 1 | 24.799999 | no news |  |  |
| dividend_month_long (small) | THFF | 1 | 65.970001 | no news |  |  |
| dividend_month_long (small) | TNET | 1 | 61.110001 | no news |  |  |
| dividend_month_long (small) | WASH | 1 | 32.669998 | no news |  |  |
| dividend_month_long (small) | WFG | 1 | 61.18 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 2 | +8.5% |
| analyst | 5 | -5.5% |
| contract/deal | 8 | +4.8% |
| earnings | 8 | -0.4% |
| fda/clinical | 4 | +2.1% |
| filing/other news | 22 | +1.7% |
| insider/stake | 3 | +3.2% |
| legal | 1 | +2.3% |
| m&a | 2 | +5.9% |
| no news | 80 | -0.3% |
| offering | 2 | -1.0% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 10 | -2.4% | +40.0% | -0.6% | -1.8% |
| bear_rally_fade_short | small | 14 | +1.3% | +64.3% | -1.2% | +2.5% |
| close_spike_nonews_short | small | 2 | -5.5% | +0.0% | -0.1% | -5.3% |
| crash_drift_short | main | 6 | -5.9% | +50.0% | -1.4% | -4.5% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| dividend_capture_long | main | 6 | -1.3% | +50.0% | -0.1% | -1.1% |
| earnings_premium_long | main | 5 | -2.0% | +20.0% | +0.4% | -2.4% |
| earnings_premium_long | small | 1 | -19.6% | +0.0% | +0.5% | -20.1% |
| extension_short | small | 1 | +32.5% | +100.0% | -0.3% | +32.8% |
| follow_through_long | main | 70 | -2.2% | +31.4% | -0.2% | -2.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_down_reclaim_long | small | 1 | +3.3% | +100.0% | -1.7% | +5.0% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 7 | -0.5% | +57.1% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 7 | +3.3% | +57.1% | +0.8% | +2.5% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 1 | -13.0% | +0.0% | +2.1% | -15.1% |
| lockup_short | small | 4 | -13.1% | +0.0% | -1.0% | -12.1% |
| new_low_capitulation_long | main | 6 | -2.7% | +33.3% | +0.6% | -3.3% |
| overnight_momentum_long | small | 8 | +12.7% | +75.0% | -0.4% | +13.1% |
| post_exdiv_rebound_long | main | 19 | +2.6% | +94.7% | -0.1% | +2.8% |
| post_exdiv_rebound_long | small | 3 | +0.9% | +66.7% | -0.4% | +1.3% |
| pre_holiday_long | main | 300 | -0.3% | +43.3% | -0.3% | -0.0% |
| pre_holiday_long | small | 100 | -0.3% | +34.0% | -0.3% | -0.0% |
| quiet_period_long | small | 2 | +0.6% | +50.0% | -1.9% | +2.4% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 6 | -0.2% | +50.0% | +1.3% | -1.5% |
| short_capitulation_long | small | 1 | -2.0% | +0.0% | +0.2% | -2.2% |
| short_ratio_low_long | main | 8 | -1.2% | +25.0% | -0.1% | -1.0% |
| short_ratio_low_long | small | 23 | -6.2% | +13.0% | -0.2% | -6.0% |
| si_breakout_long | small | 3 | -5.5% | +33.3% | -0.6% | -4.9% |
| theme_laggard_long | main | 77 | -0.8% | +41.6% | -0.8% | -0.0% |
| theme_laggard_long | small | 22 | -0.8% | +45.5% | -1.0% | +0.1% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 11 | -0.4% | 55% |
| analyst | 34 | -2.0% | 38% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 20 | +0.9% | 50% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 25 | -2.0% | 48% |
| fda/clinical | 14 | -1.6% | 36% |
| filing/other news | 72 | -1.1% | 38% |
| guidance | 5 | +0.1% | 40% |
| insider/stake | 11 | -0.2% | 36% |
| legal | 5 | -11.4% | 20% |
| m&a | 21 | -1.0% | 48% |
| no news | 493 | -0.4% | 42% |
| offering | 11 | +0.1% | 64% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 1 | -7.2% | 0% |
| kept | 73 | -1.9% | 33% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Half-day session (Christmas Eve). No near-miss signals fired and none closed.
- **RETO (reverse_split_short) shows +93.4%, but treat it as suspect.** The raw SIP bars show the stock closing at $5.00 on 23 Dec and opening at $0.35 on 24 Dec (close $0.31) on 86m shares. That's a 94% overnight gap, two days after its 1-for-50 consolidation took effect. Neither Alpaca nor the crawler has any headline explaining it. A move like that usually means a corporate action or a data error (for example the consolidation being reversed or re-stated), not a real collapse. I'm not counting it until the price history is confirmed. RETO was not borrowable at IBKR in any case, so it was paper-only from the start.
- WOLF and MBX (gap_hold_long, both with share-sale news) are at their 10% stops. JBL is +3.1%. MEI (deadcat_short) is -44.2% on day 9 of 10.
