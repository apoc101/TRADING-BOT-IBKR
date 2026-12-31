# Nightly strategy review: 2026-12-31

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -0.8% | QQQ -1.1% | IWM -1.0% | VIXY +2.3%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (0)

None.

## Open trades, marked at today's close (8)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 10 | +2.8% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 10 | -1.8% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) | SMX | 2026-12-28 | 3 | -44.6% | no news |
| reverse_split_short * (small) | FFAI | 2026-12-29 | 2 | +34.0% | ai/tech theme |
| reverse_split_short * (small) | JEM | 2026-12-29 | 2 | -4.0% | no news |
| reverse_split_short * (small) | SES | 2026-12-29 | 2 | +15.8% | reverse split |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -7.9% |
| activist_13d_long | small | 0 | 0 |  | 1 | -3.9% |
| bear_market_leader_long | main | 1 | 0 |  | 36 | -2.3% |
| bear_market_leader_long | small | 0 | 0 |  | 38 | -0.5% |
| bear_rally_fade_short | main | 2 | 0 |  | 0 |  |
| bear_rally_fade_short | small | 3 | 0 |  | 0 |  |
| cash_runway_short | small | 0 | 0 |  | 2 | -41.6% |
| close_location_long | main | 0 | 0 |  | 17 | -1.0% |
| close_location_long | small | 0 | 0 |  | 37 | -2.2% |
| close_spike_nonews_short | main | 0 | 1 | +4.5% | 1 | +10.5% |
| close_spike_nonews_short | small | 1 | 0 |  | 0 |  |
| coil_breakout_long | main | 0 | 0 |  | 1 | -8.3% |
| coil_breakout_long | small | 1 | 0 |  | 5 | -4.9% |
| crash_drift_short | main | 0 | 0 |  | 1 | +1.7% |
| crash_reclaim_long | small | 0 | 0 |  | 2 | +5.3% |
| deadcat_short | main | 0 | 0 |  | 1 | +1.3% |
| dividend_capture_long | main | 0 | 9 | -2.9% | 70 | -2.7% |
| dividend_capture_long | small | 0 | 0 |  | 5 | -3.7% |
| dividend_initiation_long | main | 1 | 0 |  | 0 |  |
| dividend_month_long | main | 4 | 0 |  | 124 | -1.6% |
| dividend_month_long | small | 1 | 0 |  | 45 | -0.6% |
| dividend_stop_short | small | 0 | 0 |  | 2 | -2.4% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +12.7% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +0.6% |
| earnings_premium_long | main | 81 | 3 | -2.7% | 110 | -1.5% |
| earnings_premium_long | small | 30 | 2 | -2.0% | 31 | -1.9% |
| earnings_season_long | main | 1 | 0 |  | 0 |  |
| first_new_high_long | main | 0 | 0 |  | 2 | +1.9% |
| first_new_high_long | small | 0 | 0 |  | 2 | +1.8% |
| forward_split_long | main | 0 | 0 |  | 1 | +11.4% |
| gap_down_reclaim_long | main | 0 | 1 | -9.3% | 1 | -1.3% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | -3.6% |
| gap_fail_short | small | 0 | 1 | +62.4% | 1 | -0.5% |
| gap_hold_long | small | 1 | 0 |  | 2 | -6.8% |
| gap_hold_noholiday_long | small | 1 | 0 |  | 0 |  |
| high52_proximity_long | main | 0 | 0 |  | 27 | +0.5% |
| high52_proximity_long | small | 0 | 0 |  | 21 | -1.0% |
| industry_leadlag_long | main | 0 | 0 |  | 40 | -3.5% |
| industry_leadlag_long | small | 0 | 0 |  | 18 | -3.0% |
| industry_relative_dip_long | main | 2 | 0 |  | 41 | -2.8% |
| industry_relative_dip_long | small | 0 | 0 |  | 7 | -3.1% |
| intraday_reversal_long | main | 0 | 0 |  | 55 | -0.9% |
| intraday_reversal_long | small | 0 | 0 |  | 55 | +0.6% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | -2.4% |
| ipo_base_breakout_long | small | 0 | 0 |  | 4 | -9.3% |
| late_results_short | main | 2 | 0 |  | 17 | +6.4% |
| late_results_short | small | 1 | 0 |  | 6 | +1.1% |
| leader_pullback_long | main | 1 | 0 |  | 14 | -0.3% |
| leader_pullback_long | small | 0 | 0 |  | 6 | -9.0% |
| leader_shock_long | main | 1 | 0 |  | 1 | -14.8% |
| lockup_short | main | 0 | 0 |  | 1 | +6.0% |
| lockup_short | small | 0 | 0 |  | 2 | +0.0% |
| low_vol_long | main | 0 | 0 |  | 13 | -1.0% |
| low_vol_long | small | 0 | 0 |  | 6 | -1.6% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -0.6% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -1.1% |
| new_low_capitulation_long | main | 0 | 0 |  | 1 | -1.3% |
| new_low_capitulation_long | small | 0 | 0 |  | 17 | +4.9% |
| newsless_reversal_long | main | 0 | 0 |  | 54 | -4.5% |
| newsless_reversal_long | small | 0 | 0 |  | 49 | -7.8% |
| overnight_momentum_long | main | 0 | 0 |  | 13 | -0.9% |
| overnight_momentum_long | small | 0 | 0 |  | 7 | -4.3% |
| post_exdiv_rebound_long | main | 24 | 0 |  | 7 | -1.7% |
| post_exdiv_rebound_long | small | 1 | 0 |  | 3 | -1.2% |
| pre_holiday_long | main | 0 | 30 | -0.8% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.9% | 0 |  |
| price_cross_long | small | 0 | 0 |  | 1 | -2.3% |
| quiet_period_long | main | 0 | 0 |  | 1 | +0.6% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +0.4% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -11.2% |
| reverse_split_short | main | 0 | 0 |  | 1 | -31.2% |
| short_capitulation_long | main | 1 | 1 | -5.6% | 2 | -13.2% |
| short_capitulation_long | small | 1 | 5 | -4.0% | 8 | -4.1% |
| short_into_rally_short | small | 0 | 0 |  | 2 | +14.3% |
| short_ratio_low_long | main | 0 | 0 |  | 16 | -2.7% |
| short_ratio_low_long | small | 0 | 0 |  | 41 | -3.4% |
| si_breakout_long | main | 0 | 2 | -7.3% | 3 | +0.2% |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.4% |
| theme_laggard_long | main | 5 | 0 |  | 0 |  |
| theme_laggard_long | small | 3 | 0 |  | 0 |  |
| turn_of_month_momentum_long | main | 0 | 0 |  | 30 | -1.4% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 30 | -0.9% |
| up_streak_long | main | 0 | 0 |  | 11 | +0.0% |
| up_streak_long | small | 0 | 0 |  | 6 | -1.9% |
| volume_quiet_long | main | 7 | 0 |  | 176 | -0.7% |
| volume_quiet_long | small | 2 | 0 |  | 79 | -1.7% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +5.0% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.7% |
| washout_long | main | 0 | 0 |  | 116 | -0.9% |
| washout_long | small | 0 | 0 |  | 8 | +7.0% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | WEN | 1 | 10.2 | no news |  |  |
| bear_rally_fade_short (main) | FCX | -1 | 56.299999 | filing/other news | President Trump Announces 15% Tariff on Refined Copper Imports |  |
| bear_rally_fade_short (main) | HBM | -1 | 20.440001 | no news |  |  |
| bear_rally_fade_short (small) | IE | -1 | 6.16 | filing/other news | U.S. Mining Stocks Rally Following New Copper Import Tariffs | filing_same |
| bear_rally_fade_short (small) | JEM | -1 | 5.83 | no news |  | reverse_split |
| bear_rally_fade_short (small) | TGB | -1 | 7.19 | no news |  | sympathy |
| close_spike_nonews_short (small) | TGB | -1 | 7.19 | no news |  | sympathy |
| coil_breakout_long (small) | TGB | 1 | 7.19 | no news |  | sympathy |
| dividend_initiation_long (main) | BIDU | 1 | 58.009998 | no news |  |  |
| dividend_month_long (main) | GAP | 1 | 18.450001 | no news |  |  |
| dividend_month_long (main) | GNTX | 1 | 19.745001 | no news |  |  |
| dividend_month_long (main) | JPM | 1 | 305.290009 | analyst | Citigroup Adjusts Price Target on JPMorgan Chase & Co. to $332 from $350 |  |
| dividend_month_long (main) | NYT | 1 | 78.260002 | no news |  |  |
| dividend_month_long (small) | SHOE | 1 | 12.15 | no news |  |  |
| earnings_premium_long (main) | AAL | 1 | 11.91 | filing/other news | American Airlines Boeing 737 Stranded in Cuba Following Military Activity |  |
| earnings_premium_long (main) | ALLE | 1 | 180.199997 | no news |  |  |
| earnings_premium_long (main) | ARR | 1 | 11.58 | no news |  |  |
| earnings_premium_long (main) | BANF | 1 | 97.160004 | no news |  |  |
| earnings_premium_long (main) | BANR | 1 | 59.599998 | earnings | Banner Corporation Announces Fourth Quarter 2026 Conference Call and Webcast |  |
| earnings_premium_long (main) | BBT | 1 | 26.860001 | no news |  |  |
| earnings_premium_long (main) | BFH | 1 | 84.260002 | no news |  |  |
| earnings_premium_long (main) | BMI | 1 | 156.929993 | no news |  |  |
| earnings_premium_long (main) | BPOP | 1 | 130.869995 | no news |  |  |
| earnings_premium_long (main) | BX | 1 | 111.440002 | filing/other news | Blackstone Entities Provide $275 Million Credit Facility to ContextLogic Holdings |  |
| earnings_premium_long (main) | CACI | 1 | 719.450012 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 2 | +4.9% |
| analyst | 3 | -7.0% |
| contract/deal | 1 | +2.9% |
| fda/clinical | 4 | -3.9% |
| filing/other news | 5 | -2.3% |
| no news | 49 | -0.2% |
| offering | 1 | -9.3% |

## Live vs backtest drift (all closed review trades so far)

Excludes 4 closed short(s) with no IBKR borrow on the entry day.
| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 18 | +1.4% | +61.1% | -0.6% | +2.1% |
| bear_rally_fade_short | small | 16 | -0.7% | +62.5% | -1.2% | +0.5% |
| close_spike_nonews_short | main | 1 | +4.5% | +100.0% | +0.3% | +4.3% |
| close_spike_nonews_short | small | 3 | -3.8% | +0.0% | -0.1% | -3.7% |
| crash_drift_short | main | 9 | -3.7% | +44.4% | -1.4% | -2.4% |
| crash_drift_short | small | 1 | +4.0% | +100.0% | +0.5% | +3.5% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| deadcat_short | small | 1 | -45.7% | +0.0% | +4.1% | -49.8% |
| dividend_capture_long | main | 32 | -0.5% | +40.6% | -0.1% | -0.4% |
| dividend_capture_long | small | 5 | +1.6% | +80.0% | -0.3% | +1.9% |
| earnings_premium_long | main | 14 | -2.7% | +14.3% | +0.4% | -3.1% |
| earnings_premium_long | small | 5 | -3.4% | +40.0% | +0.5% | -3.9% |
| follow_through_long | main | 72 | -2.2% | +31.9% | -0.2% | -2.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_down_reclaim_long | main | 1 | -9.3% | +0.0% | -0.7% | -8.6% |
| gap_down_reclaim_long | small | 1 | +3.3% | +100.0% | -1.7% | +5.0% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 4 | +20.0% | +75.0% | -1.3% | +21.4% |
| ipo_base_breakout_long | small | 1 | -4.8% | +0.0% | -5.3% | +0.5% |
| ipo_breakdown_short | small | 1 | +6.0% | +100.0% | +0.4% | +5.6% |
| leader_shock_long | main | 10 | -0.3% | +60.0% | -0.3% | -0.0% |
| lev_etf_panic_long | main | 7 | +3.3% | +57.1% | +0.8% | +2.5% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 3 | -8.7% | +0.0% | +2.1% | -10.7% |
| lockup_short | small | 4 | -13.1% | +0.0% | -1.0% | -12.1% |
| new_low_capitulation_long | main | 8 | -3.2% | +37.5% | +0.6% | -3.8% |
| newsless_reversal_long | main | 27 | +5.1% | +66.7% | +0.1% | +5.0% |
| newsless_reversal_long | small | 27 | +4.6% | +63.0% | -0.4% | +5.0% |
| overnight_momentum_long | small | 13 | +6.9% | +61.5% | -0.4% | +7.4% |
| post_exdiv_rebound_long | main | 19 | +2.6% | +94.7% | -0.1% | +2.8% |
| post_exdiv_rebound_long | small | 3 | +0.9% | +66.7% | -0.4% | +1.3% |
| pre_holiday_long | main | 404 | -0.4% | +41.6% | -0.3% | -0.1% |
| pre_holiday_long | small | 138 | -0.4% | +34.1% | -0.3% | -0.1% |
| quiet_period_long | small | 3 | -0.8% | +33.3% | -1.9% | +1.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 18 | -0.1% | +61.1% | +1.3% | -1.4% |
| short_capitulation_long | small | 8 | -2.1% | +50.0% | +0.2% | -2.2% |
| short_into_rally_short | main | 2 | +2.6% | +100.0% | +2.3% | +0.3% |
| short_ratio_low_long | main | 14 | +0.9% | +42.9% | -0.1% | +1.1% |
| short_ratio_low_long | small | 45 | -2.6% | +33.3% | -0.2% | -2.4% |
| si_breakout_long | main | 5 | -3.2% | +40.0% | +0.6% | -3.9% |
| si_breakout_long | small | 4 | -4.0% | +50.0% | -0.6% | -3.4% |
| theme_laggard_long | main | 110 | -1.4% | +37.3% | -0.8% | -0.7% |
| theme_laggard_long | small | 34 | -2.4% | +35.3% | -1.0% | -1.4% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 14 | +0.9% | 57% |
| analyst | 51 | -2.4% | 37% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 34 | +1.3% | 56% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 29 | -1.9% | 48% |
| fda/clinical | 30 | -2.8% | 37% |
| filing/other news | 113 | -0.7% | 40% |
| guidance | 6 | -0.3% | 33% |
| insider/stake | 15 | +0.2% | 47% |
| legal | 9 | -8.3% | 33% |
| m&a | 25 | -0.9% | 48% |
| no news | 754 | -0.2% | 42% |
| offering | 18 | +2.5% | 56% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 2 | -9.4% | 0% |
| kept | 74 | -1.8% | 34% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- No new signals and no closes. Down day (SPY -0.8%, the third in a row).
- JEM (reverse_split_short) swung from +39.8% to -4.0% in one session. The raw SIP bar shows it opening at $4.76 and spiking to $7.49 on 18.5m shares (about 25x the day before), then closing at $5.83, with no headline. That's the micro-float spike pattern from the 3 Dec JEM study, now hitting the short side. Only 100 shares were lendable at IBKR anyway.
- SMX is -44.6% on day 3 (close $11.87 against the $8.28 entry). FFAI is +34.0% and SES +15.8%. Of the four reverse-split shorts this week, two are big winners and two are squeezes. That's the fat-tailed both ways shape the research loop has already flagged for this family.
- JBL (gap_hold_long) has turned to -1.8% on day 10. VVVV is +2.8% on day 10.
