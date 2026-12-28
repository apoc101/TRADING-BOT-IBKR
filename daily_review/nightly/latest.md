# Nightly strategy review: 2026-12-28

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -0.2% | QQQ -0.3% | IWM -0.3% | VIXY -3.5%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| reverse_split_short * (small) | SMX | -1 | 7.705 | no news |  | None | hard_to_borrow |  |  |

## Trades that closed today (3)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 10 | -45.7% | analyst | Levi & Korsinsky Initiates Investigation into Methode Electronics |
| short_into_rally_short * (main) | FLEX | 2026-12-18 | 5 | +4.7% | filing/other news | FLEX filed 8-K |
| short_into_rally_short * (main) | UTI | 2026-12-18 | 5 | +0.5% | filing/other news | Universal Technical Institute Announces New Skilled Trades Campus in Columbus, Ohio |

## Open trades, marked at today's close (6)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | 2026-12-22 | 3 | +3.2% | fda/clinical |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 7 | +6.8% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 7 | +2.0% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) (could not be traded: no IBKR borrow at entry) | RETO | 2026-12-21 | 4 | +96.3% | filing/other news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -6.0% |
| activist_13d_long | small | 0 | 0 |  | 1 | -1.9% |
| bear_market_leader_long | main | 0 | 0 |  | 32 | -1.1% |
| bear_market_leader_long | small | 0 | 0 |  | 37 | +0.5% |
| bear_rally_fade_short | main | 0 | 5 | +4.3% | 4 | +6.6% |
| bear_rally_fade_short | small | 0 | 2 | -2.2% | 1 | +6.9% |
| cash_runway_short | small | 0 | 0 |  | 2 | -34.1% |
| close_location_long | main | 6 | 0 |  | 11 | +0.5% |
| close_location_long | small | 13 | 0 |  | 23 | -0.6% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +4.2% |
| close_spike_nonews_short | small | 0 | 0 |  | 1 | -0.2% |
| coil_breakout_long | main | 0 | 0 |  | 1 | -4.5% |
| coil_breakout_long | small | 1 | 0 |  | 3 | -3.9% |
| crash_drift_short | main | 0 | 2 | +4.8% | 2 | -7.8% |
| crash_reclaim_long | small | 1 | 0 |  | 1 | -0.6% |
| deadcat_short | main | 0 | 0 |  | 1 | -6.5% |
| dividend_capture_long | main | 0 | 6 | +1.0% | 20 | +1.7% |
| dividend_capture_long | small | 0 | 1 | -0.2% | 4 | +0.9% |
| dividend_month_long | main | 9 | 0 |  | 105 | +1.0% |
| dividend_month_long | small | 1 | 0 |  | 41 | +1.3% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -6.4% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +4.0% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +4.6% |
| earnings_premium_long | main | 5 | 1 | -4.6% | 46 | +0.4% |
| earnings_premium_long | small | 0 | 0 |  | 15 | +0.5% |
| first_new_high_long | main | 0 | 0 |  | 2 | -2.0% |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.8% |
| follow_through_long | main | 0 | 0 |  | 2 | -2.7% |
| forward_split_long | main | 0 | 0 |  | 1 | +19.1% |
| gap_down_reclaim_long | main | 0 | 0 |  | 2 | -2.4% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | -5.8% |
| gap_fail_short | small | 0 | 0 |  | 3 | +20.4% |
| gap_hold_long | small | 0 | 0 |  | 2 | -2.7% |
| high52_proximity_long | main | 7 | 0 |  | 15 | -0.8% |
| high52_proximity_long | small | 5 | 0 |  | 14 | +0.2% |
| industry_leadlag_long | main | 0 | 0 |  | 40 | -1.0% |
| industry_leadlag_long | small | 0 | 0 |  | 18 | +0.2% |
| industry_relative_dip_long | main | 6 | 0 |  | 31 | -0.0% |
| industry_relative_dip_long | small | 0 | 0 |  | 7 | -1.1% |
| intraday_reversal_long | main | 19 | 0 |  | 36 | +4.0% |
| intraday_reversal_long | small | 15 | 0 |  | 40 | +4.5% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | +0.9% |
| ipo_base_breakout_long | small | 0 | 0 |  | 5 | -6.0% |
| ipo_breakdown_short | small | 0 | 1 | +6.0% | 0 |  |
| late_results_short | main | 2 | 0 |  | 6 | +10.2% |
| late_results_short | small | 2 | 0 |  | 1 | -2.7% |
| leader_pullback_long | main | 0 | 0 |  | 14 | +1.0% |
| leader_pullback_long | small | 0 | 0 |  | 6 | -5.7% |
| leader_shock_long | main | 1 | 1 | +4.2% | 2 | -0.5% |
| lockup_short | main | 0 | 2 | -6.5% | 1 | +1.0% |
| low_vol_long | main | 2 | 0 |  | 11 | +0.8% |
| low_vol_long | small | 1 | 0 |  | 5 | +0.3% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +0.7% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +0.3% |
| new_low_capitulation_long | main | 0 | 2 | -4.6% | 1 | +2.9% |
| new_low_capitulation_long | small | 0 | 0 |  | 16 | +7.3% |
| newsless_reversal_long | main | 26 | 0 |  | 55 | +2.2% |
| newsless_reversal_long | small | 21 | 0 |  | 55 | -1.2% |
| overnight_momentum_long | main | 6 | 0 |  | 7 | -1.4% |
| overnight_momentum_long | small | 7 | 0 |  | 5 | -2.9% |
| post_exdiv_rebound_long | main | 2 | 0 |  | 0 |  |
| post_exdiv_rebound_long | small | 1 | 0 |  | 0 |  |
| pre_holiday_long | main | 0 | 14 | +0.2% | 0 |  |
| pre_holiday_long | small | 0 | 7 | -0.2% | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | +7.2% |
| quiet_period_long | small | 0 | 0 |  | 1 | -1.0% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +1.4% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -6.6% |
| reverse_split_short | main | 0 | 0 |  | 1 | -31.2% |
| short_capitulation_long | main | 0 | 0 |  | 14 | +0.5% |
| short_capitulation_long | small | 0 | 0 |  | 12 | -1.6% |
| short_into_rally_short | small | 0 | 0 |  | 2 | +5.4% |
| short_ratio_low_long | main | 9 | 0 |  | 13 | +1.6% |
| short_ratio_low_long | small | 20 | 0 |  | 42 | +0.2% |
| si_breakout_long | main | 0 | 0 |  | 8 | -0.3% |
| si_breakout_long | small | 0 | 0 |  | 1 | +0.3% |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.5% |
| theme_laggard_long | main | 0 | 29 | -2.5% | 4 | -5.1% |
| theme_laggard_long | small | 0 | 11 | -5.3% | 1 | -1.9% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 18 | +0.3% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 13 | +0.3% |
| up_streak_long | main | 0 | 0 |  | 2 | +1.0% |
| up_streak_long | small | 1 | 0 |  | 2 | -9.0% |
| volume_quiet_long | main | 1 | 0 |  | 171 | +1.7% |
| volume_quiet_long | small | 1 | 0 |  | 77 | +0.9% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +3.5% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.0% |
| washout_long | main | 3 | 0 |  | 108 | +0.7% |
| washout_long | small | 2 | 0 |  | 6 | +1.7% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| close_location_long (main) | ANET | 1 | 234.690002 | no news |  | None |
| close_location_long (main) | ATI | 1 | 223.070007 | no news |  | None |
| close_location_long (main) | P | 1 | 137.759995 | no news |  | None |
| close_location_long (main) | RAL | 1 | 81.029999 | no news |  | None |
| close_location_long (main) | STX | 1 | 606.51001 | no news |  | None |
| close_location_long (main) | VOD | 1 | 16.23 | filing/other news | Vodafone Group Plc Reports Cyberattack Affecting Customer Information | None |
| close_location_long (small) | ACCV | 1 | 14.56 | no news |  | None |
| close_location_long (small) | ATHM | 1 | 23.290001 | no news |  | None |
| close_location_long (small) | BATRA | 1 | 63.650002 | no news |  | None |
| close_location_long (small) | BST | 1 | 44.689999 | no news |  | None |
| close_location_long (small) | CMBT | 1 | 20.83 | no news |  | None |
| close_location_long (small) | EGG | 1 | 13.23 | no news |  | None |
| close_location_long (small) | GTN | 1 | 7.98 | no news |  | None |
| close_location_long (small) | IOND | 1 | 59.029999 | legal | SHAREHOLDER ALERT: Purcell & Lefkowitz LLP Announces Shareholder Investigation of Ionic Digital Inc. | None |
| close_location_long (small) | IQMX | 1 | 12.73 | no news |  | None |
| close_location_long (small) | ITG | 1 | 7.93 | no news |  | None |
| close_location_long (small) | NTGR | 1 | 22.57 | filing/other news | NETGEAR Implements Additional Price Increases on Business Switches | None |
| close_location_long (small) | PKX | 1 | 51.93 | no news |  | None |
| close_location_long (small) | TEN | 1 | 48.509998 | no news |  | None |
| coil_breakout_long (small) | DRTS | 1 | 13.25 | fda/clinical | Alpha Tau Receives Marketing Approval for Alpha DaRT® in Locally Advanced or Metastatic Pancreatic C | None |
| crash_reclaim_long (small) | PLAY | 1 | 10.03 | no news |  | None |
| dividend_month_long (main) | BMY | 1 | 56.93 | no news |  | None |
| dividend_month_long (main) | BRX | 1 | 29.99 | no news |  | None |
| dividend_month_long (main) | ERIE | 1 | 254.710007 | no news |  | None |
| dividend_month_long (main) | HASI | 1 | 37.790001 | no news |  | None |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 1 | +6.6% |
| analyst | 6 | +3.0% |
| contract/deal | 2 | -8.4% |
| earnings | 3 | -3.6% |
| filing/other news | 13 | +0.3% |
| legal | 2 | +4.7% |
| no news | 55 | -2.1% |
| offering | 2 | -4.5% |

## Live vs backtest drift (all closed review trades so far)

Excludes 2 closed short(s) with no IBKR borrow on the entry day.
| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 15 | -0.2% | +53.3% | -0.6% | +0.4% |
| bear_rally_fade_short | small | 15 | -1.3% | +60.0% | -1.2% | -0.1% |
| close_spike_nonews_short | small | 2 | -5.5% | +0.0% | -0.1% | -5.3% |
| crash_drift_short | main | 8 | -3.2% | +50.0% | -1.4% | -1.8% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| deadcat_short | small | 1 | -45.7% | +0.0% | +4.1% | -49.8% |
| dividend_capture_long | main | 12 | -0.2% | +58.3% | -0.1% | -0.0% |
| dividend_capture_long | small | 1 | -0.2% | +0.0% | -0.3% | +0.1% |
| earnings_premium_long | main | 6 | -2.4% | +16.7% | +0.4% | -2.9% |
| earnings_premium_long | small | 1 | -19.6% | +0.0% | +0.5% | -20.1% |
| follow_through_long | main | 70 | -2.2% | +31.4% | -0.2% | -2.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_down_reclaim_long | small | 1 | +3.3% | +100.0% | -1.7% | +5.0% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| ipo_breakdown_short | small | 1 | +6.0% | +100.0% | +0.4% | +5.6% |
| leader_shock_long | main | 8 | +0.1% | +62.5% | -0.3% | +0.3% |
| lev_etf_panic_long | main | 7 | +3.3% | +57.1% | +0.8% | +2.5% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 3 | -8.7% | +0.0% | +2.1% | -10.7% |
| lockup_short | small | 4 | -13.1% | +0.0% | -1.0% | -12.1% |
| new_low_capitulation_long | main | 8 | -3.2% | +37.5% | +0.6% | -3.8% |
| overnight_momentum_long | small | 8 | +12.7% | +75.0% | -0.4% | +13.1% |
| post_exdiv_rebound_long | main | 19 | +2.6% | +94.7% | -0.1% | +2.8% |
| post_exdiv_rebound_long | small | 3 | +0.9% | +66.7% | -0.4% | +1.3% |
| pre_holiday_long | main | 314 | -0.3% | +43.0% | -0.3% | +0.0% |
| pre_holiday_long | small | 107 | -0.3% | +35.5% | -0.3% | -0.0% |
| quiet_period_long | small | 2 | +0.6% | +50.0% | -1.9% | +2.4% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 6 | -0.2% | +50.0% | +1.3% | -1.5% |
| short_capitulation_long | small | 1 | -2.0% | +0.0% | +0.2% | -2.2% |
| short_into_rally_short | main | 2 | +2.6% | +100.0% | +2.3% | +0.3% |
| short_ratio_low_long | main | 8 | -1.2% | +25.0% | -0.1% | -1.0% |
| short_ratio_low_long | small | 24 | -6.0% | +12.5% | -0.2% | -5.8% |
| si_breakout_long | small | 3 | -5.5% | +33.3% | -0.6% | -4.9% |
| theme_laggard_long | main | 106 | -1.3% | +37.7% | -0.8% | -0.5% |
| theme_laggard_long | small | 33 | -2.3% | +36.4% | -1.0% | -1.3% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 12 | +0.2% | 58% |
| analyst | 41 | -2.3% | 39% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 22 | +0.1% | 45% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 29 | -1.8% | 48% |
| fda/clinical | 14 | -1.6% | 36% |
| filing/other news | 87 | -0.8% | 39% |
| guidance | 5 | +0.1% | 40% |
| insider/stake | 11 | -0.2% | 36% |
| legal | 7 | -6.8% | 43% |
| m&a | 21 | -1.0% | 48% |
| no news | 546 | -0.7% | 41% |
| offering | 13 | -0.6% | 54% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 1 | -7.2% | 0% |
| kept | 73 | -1.9% | 33% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Near-miss signal: reverse_split_short small on SMX (Security Matters, $7.71). It announced a 1-for-3.74 reverse split on 23 Dec. Alpaca marks it hard to borrow. The research loop's file has IBKR at about 240%/yr with 40,000 shares as of 25 Dec. That costs about 3.3% over the 5-day hold, so the short is possible at IBKR but expensive. Tonight's IBKR borrow list has no row for it.
- Closed: MEI (deadcat_short small) -45.7% after 10 days. That's the worst near-miss loss so far. The short ran into Methode's sale of its Hetronic business, and there was no stop. Today's headline is a law-firm investor alert, not news. FLEX (short_into_rally) closed +4.7% and UTI +0.5%.
- Open: RETO +96.3% is still paper-only (no IBKR borrow at entry). MBX and WOLF are held at their 10% stops. JBL is +2.0%, CGEM +3.2% and VVVV +6.8%.
