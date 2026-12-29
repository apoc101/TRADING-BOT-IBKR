# Nightly strategy review: 2026-12-29

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -0.3% | QQQ -0.6% | IWM -0.2% | VIXY +1.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (3)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| reverse_split_short * (small) | FFAI | -1 | 3.42 | ai/tech theme | Faraday Future Announces FFR Embodied AI Ecosystem Acceleration and CES 2027 Product Debuts | None | hard_to_borrow | 23.8218 | 150000.0 |
| reverse_split_short * (small) | JEM | -1 | 5.88 | no news |  | None | hard_to_borrow | 324.2918 | 100.0 |
| reverse_split_short * (small) | SES | -1 | 8.29 | reverse split | SES 8-K Item 5.03: Amendments to Articles of Incorporation or Bylaws | None | hard_to_borrow | 20.8725 | 1700000.0 |

## Trades that closed today (1)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| reverse_split_short * (small) (could not be traded: no IBKR borrow at entry) | RETO | 2026-12-21 | 5 | +96.1% | filing/other news | ReTo Eco-Solutions, Inc. Announces Share Consolidation |

## Open trades, marked at today's close (6)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | 2026-12-22 | 4 | +3.5% | fda/clinical |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 8 | +1.6% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 8 | +1.4% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) | SMX | 2026-12-28 | 1 | -0.6% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -6.4% |
| activist_13d_long | small | 0 | 0 |  | 1 | -0.8% |
| bear_market_leader_long | main | 0 | 0 |  | 32 | -0.8% |
| bear_market_leader_long | small | 0 | 0 |  | 37 | +1.0% |
| bear_rally_fade_short | main | 0 | 2 | +11.4% | 2 | +1.7% |
| bear_rally_fade_short | small | 0 | 1 | +7.4% | 0 |  |
| cash_runway_short | small | 0 | 0 |  | 2 | -33.3% |
| close_location_long | main | 0 | 0 |  | 17 | -0.3% |
| close_location_long | small | 0 | 0 |  | 36 | -0.3% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +6.1% |
| close_spike_nonews_short | small | 0 | 0 |  | 1 | -0.5% |
| coil_breakout_long | main | 0 | 0 |  | 1 | -4.7% |
| coil_breakout_long | small | 1 | 0 |  | 4 | -4.3% |
| crash_drift_short | main | 0 | 0 |  | 2 | -6.0% |
| crash_reclaim_long | small | 0 | 0 |  | 2 | -1.7% |
| deadcat_short | main | 0 | 0 |  | 1 | -2.2% |
| dividend_capture_long | main | 0 | 6 | +1.2% | 16 | +0.8% |
| dividend_capture_long | small | 0 | 3 | +2.6% | 1 | +1.9% |
| dividend_month_long | main | 8 | 0 |  | 114 | +0.7% |
| dividend_month_long | small | 0 | 0 |  | 42 | +1.4% |
| dividend_stop_short | small | 1 | 0 |  | 1 | -6.6% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +6.9% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +3.4% |
| earnings_premium_long | main | 30 | 2 | -1.9% | 49 | -0.0% |
| earnings_premium_long | small | 7 | 1 | -1.0% | 14 | +0.9% |
| first_new_high_long | main | 0 | 0 |  | 2 | +2.4% |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.2% |
| follow_through_long | main | 0 | 2 | -2.6% | 0 |  |
| forward_split_long | main | 0 | 0 |  | 1 | +12.9% |
| gap_down_reclaim_long | main | 0 | 0 |  | 2 | -4.4% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +1.4% |
| gap_fail_short | small | 0 | 1 | -1.5% | 2 | +31.8% |
| gap_hold_long | small | 0 | 0 |  | 2 | -2.6% |
| high52_proximity_long | main | 0 | 0 |  | 23 | +0.4% |
| high52_proximity_long | small | 0 | 0 |  | 21 | -0.5% |
| industry_leadlag_long | main | 0 | 0 |  | 40 | -1.3% |
| industry_leadlag_long | small | 0 | 0 |  | 18 | -1.1% |
| industry_relative_dip_long | main | 2 | 0 |  | 37 | -0.3% |
| industry_relative_dip_long | small | 0 | 0 |  | 7 | -0.6% |
| intraday_reversal_long | main | 0 | 0 |  | 55 | +1.6% |
| intraday_reversal_long | small | 0 | 0 |  | 55 | +3.3% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | -0.4% |
| ipo_base_breakout_long | small | 0 | 1 | -4.8% | 4 | -7.2% |
| late_results_short | main | 6 | 0 |  | 8 | +8.5% |
| late_results_short | small | 1 | 0 |  | 3 | -2.1% |
| leader_pullback_long | main | 0 | 0 |  | 14 | +1.2% |
| leader_pullback_long | small | 0 | 0 |  | 6 | -5.9% |
| leader_shock_long | main | 0 | 2 | -1.6% | 1 | -10.3% |
| lockup_short | main | 0 | 0 |  | 1 | +4.3% |
| low_vol_long | main | 0 | 0 |  | 13 | +0.4% |
| low_vol_long | small | 0 | 0 |  | 6 | -0.5% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -0.7% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +0.1% |
| new_low_capitulation_long | main | 0 | 0 |  | 1 | +0.4% |
| new_low_capitulation_long | small | 0 | 0 |  | 16 | +7.1% |
| newsless_reversal_long | main | 0 | 27 | +5.1% | 54 | -1.5% |
| newsless_reversal_long | small | 0 | 27 | +4.6% | 49 | -4.7% |
| overnight_momentum_long | main | 0 | 0 |  | 13 | -0.3% |
| overnight_momentum_long | small | 0 | 5 | -2.3% | 7 | -0.8% |
| post_exdiv_rebound_long | main | 2 | 0 |  | 2 | -1.2% |
| post_exdiv_rebound_long | small | 0 | 0 |  | 1 | +1.0% |
| pre_holiday_long | main | 0 | 30 | -0.5% | 0 |  |
| pre_holiday_long | small | 0 | 10 | +0.4% | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | +4.5% |
| quiet_period_long | small | 0 | 1 | -3.4% | 0 |  |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +1.3% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -6.9% |
| reverse_split_short | main | 0 | 0 |  | 1 | -31.2% |
| short_capitulation_long | main | 0 | 5 | +0.1% | 9 | -0.6% |
| short_capitulation_long | small | 1 | 1 | +4.9% | 12 | -2.4% |
| short_into_rally_short | small | 0 | 0 |  | 2 | +8.3% |
| short_ratio_low_long | main | 0 | 6 | +3.8% | 16 | -0.9% |
| short_ratio_low_long | small | 0 | 21 | +1.3% | 41 | -1.0% |
| si_breakout_long | main | 0 | 1 | +0.2% | 7 | +0.0% |
| si_breakout_long | small | 0 | 1 | +0.3% | 0 |  |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.9% |
| theme_laggard_long | main | 0 | 4 | -6.1% | 0 |  |
| theme_laggard_long | small | 0 | 1 | -6.0% | 0 |  |
| turn_of_month_momentum_long | main | 0 | 0 |  | 19 | +0.7% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 14 | +0.2% |
| up_streak_long | main | 8 | 0 |  | 2 | +1.5% |
| up_streak_long | small | 3 | 0 |  | 3 | -2.8% |
| volume_quiet_long | main | 2 | 0 |  | 172 | +1.3% |
| volume_quiet_long | small | 1 | 0 |  | 78 | +0.4% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +5.3% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +4.4% |
| washout_long | main | 12 | 0 |  | 104 | +0.7% |
| washout_long | small | 0 | 0 |  | 8 | +4.5% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| coil_breakout_long (small) | MPTI | 1 | 70.370003 | no news |  | None |
| dividend_month_long (main) | CUZ | 1 | 29.950001 | no news |  | None |
| dividend_month_long (main) | DGX | 1 | 273.309998 | no news |  | None |
| dividend_month_long (main) | GL | 1 | 142.970001 | no news |  | None |
| dividend_month_long (main) | LEN | 1 | 63.290001 | legal | LEN DEADLINE: ROSEN, SKILLED INVESTOR COUNSEL, Encourages Lennar Corporation Investors to Secure Cou | None |
| dividend_month_long (main) | MRP | 1 | 22.65 | no news |  | None |
| dividend_month_long (main) | OGE | 1 | 50.450001 | no news |  | None |
| dividend_month_long (main) | WERN | 1 | 26.25 | no news |  | None |
| dividend_month_long (main) | ZBH | 1 | 105.339996 | filing/other news | Zimmer Biomet to Present at the 45th Annual J.P. Morgan Healthcare Conference | None |
| dividend_stop_short (small) | TEN | -1 | 50.220001 | no news |  | None |
| earnings_premium_long (main) | AGNC | 1 | 8.15 | no news |  | None |
| earnings_premium_long (main) | ALLY | 1 | 37.59 | no news |  | None |
| earnings_premium_long (main) | AUB | 1 | 32.669998 | earnings | Atlantic Union Bankshares Corporation Announces Fourth Quarter and Full Year 2026 Earnings Webcast | None |
| earnings_premium_long (main) | BOKF | 1 | 113.07 | filing/other news | BOK Financial Executive Comments on Oil Market Impact of Recent Geopolitical Events | None |
| earnings_premium_long (main) | CBSH | 1 | 45.009998 | no news |  | None |
| earnings_premium_long (main) | CCK | 1 | 122.269997 | no news |  | None |
| earnings_premium_long (main) | EFX | 1 | 172.720001 | no news |  | None |
| earnings_premium_long (main) | FNB | 1 | 15.1 | no news |  | None |
| earnings_premium_long (main) | GE | 1 | 354.470001 | no news |  | None |
| earnings_premium_long (main) | GM | 1 | 90.620003 | filing/other news | General Motors Reaches $52.5 Million Settlement with Texas Attorney General | None |
| earnings_premium_long (main) | GPC | 1 | 118.220001 | filing/other news | GPC EVP and Chief People Officer Hulett Jennifer sold 2,420 shares at about $119.08 | None |
| earnings_premium_long (main) | HAL | 1 | 31.52 | no news |  | None |
| earnings_premium_long (main) | HAS | 1 | 106.370003 | no news |  | None |
| earnings_premium_long (main) | KEY | 1 | 18.120001 | no news |  | None |
| earnings_premium_long (main) | MLI | 1 | 52.299999 | no news |  | None |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 6 | -1.9% |
| contract/deal | 10 | +3.6% |
| earnings | 1 | +5.8% |
| fda/clinical | 9 | -5.5% |
| filing/other news | 17 | +0.8% |
| guidance | 1 | -2.3% |
| insider/stake | 2 | +3.6% |
| legal | 2 | -13.7% |
| m&a | 3 | -0.3% |
| no news | 107 | +2.3% |
| offering | 3 | +24.1% |

## Live vs backtest drift (all closed review trades so far)

Excludes 3 closed short(s) with no IBKR borrow on the entry day.
| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 17 | +1.2% | +58.8% | -0.6% | +1.8% |
| bear_rally_fade_short | small | 16 | -0.7% | +62.5% | -1.2% | +0.5% |
| close_spike_nonews_short | small | 2 | -5.5% | +0.0% | -0.1% | -5.3% |
| crash_drift_short | main | 8 | -3.2% | +50.0% | -1.4% | -1.8% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| deadcat_short | small | 1 | -45.7% | +0.0% | +4.1% | -49.8% |
| dividend_capture_long | main | 18 | +0.3% | +61.1% | -0.1% | +0.4% |
| dividend_capture_long | small | 4 | +1.9% | +75.0% | -0.3% | +2.2% |
| earnings_premium_long | main | 8 | -2.3% | +12.5% | +0.4% | -2.7% |
| earnings_premium_long | small | 2 | -10.3% | +0.0% | +0.5% | -10.8% |
| follow_through_long | main | 72 | -2.2% | +31.9% | -0.2% | -2.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_down_reclaim_long | small | 1 | +3.3% | +100.0% | -1.7% | +5.0% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 3 | +5.9% | +66.7% | -1.3% | +7.2% |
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
| pre_holiday_long | main | 344 | -0.3% | +43.6% | -0.3% | -0.0% |
| pre_holiday_long | small | 117 | -0.3% | +36.8% | -0.3% | +0.0% |
| quiet_period_long | small | 3 | -0.8% | +33.3% | -1.9% | +1.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 11 | -0.1% | +54.5% | +1.3% | -1.4% |
| short_capitulation_long | small | 2 | +1.4% | +50.0% | +0.2% | +1.3% |
| short_into_rally_short | main | 2 | +2.6% | +100.0% | +2.3% | +0.3% |
| short_ratio_low_long | main | 14 | +0.9% | +42.9% | -0.1% | +1.1% |
| short_ratio_low_long | small | 45 | -2.6% | +33.3% | -0.2% | -2.4% |
| si_breakout_long | main | 1 | +0.2% | +100.0% | +0.6% | -0.5% |
| si_breakout_long | small | 4 | -4.0% | +50.0% | -0.6% | -3.4% |
| theme_laggard_long | main | 110 | -1.4% | +37.3% | -0.8% | -0.7% |
| theme_laggard_long | small | 34 | -2.4% | +35.3% | -1.0% | -1.4% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 12 | +0.2% | 58% |
| analyst | 47 | -2.2% | 38% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 32 | +1.2% | 53% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 29 | -1.9% | 48% |
| fda/clinical | 23 | -3.1% | 35% |
| filing/other news | 105 | -0.6% | 41% |
| guidance | 6 | -0.3% | 33% |
| insider/stake | 13 | +0.4% | 46% |
| legal | 9 | -8.3% | 33% |
| m&a | 24 | -0.9% | 50% |
| no news | 653 | -0.2% | 44% |
| offering | 16 | +4.0% | 62% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 2 | -9.4% | 0% |
| kept | 74 | -1.8% | 34% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Three new near-miss signals, all reverse_split_short small. Each is hard to borrow at Alpaca, but tonight's IBKR list has all three:
  - SES (8-K 5.03 charter change for its reverse split): about 21%/yr, 1.7m shares, so it's easily shortable at IBKR.
  - FFAI (Faraday Future; today's headline is an AI/CES product release): about 24%/yr, 150k shares.
  - JEM (707 Cayman, the micro-float spike from the 3 Dec study): about 324%/yr with only 100 shares, so it can't really be traded at a $500 stake ($5.88 a share needs about 85 shares, and the fee is about 4.4% over 5 days).
- RETO closed +96.1% after 5 days, paper only (no IBKR borrow at entry). It isn't counted in live results.
- SMX (yesterday's signal, about 240%/yr) is -0.6% after day 1. CGEM is +3.5%, VVVV has slipped to +1.6%, JBL is +1.4%, and MBX and WOLF are held at their 10% stops.
