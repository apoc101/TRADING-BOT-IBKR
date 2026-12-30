# Nightly strategy review: 2026-12-30

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -0.9% | QQQ -0.8% | IWM -1.5% | VIXY +2.4%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (1)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | 2026-12-22 | 5 | +4.0% | fda/clinical | Cullinan Therapeutics Showcases Deep and Durable Clinical Responses Across Three Autoimmune Diseases |

## Open trades, marked at today's close (8)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 9 | +3.8% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 9 | +0.6% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) | SMX | 2026-12-28 | 2 | -39.7% | no news |
| reverse_split_short * (small) | FFAI | 2026-12-29 | 1 | +26.3% | ai/tech theme |
| reverse_split_short * (small) | JEM | 2026-12-29 | 1 | +39.8% | no news |
| reverse_split_short * (small) | SES | 2026-12-29 | 1 | +16.0% | reverse split |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -7.7% |
| activist_13d_long | small | 0 | 0 |  | 1 | -3.9% |
| bear_market_leader_long | main | 4 | 0 |  | 32 | -1.0% |
| bear_market_leader_long | small | 1 | 0 |  | 37 | +0.6% |
| bear_rally_fade_short | main | 0 | 2 | +4.0% | 0 |  |
| cash_runway_short | small | 0 | 0 |  | 2 | -36.7% |
| close_location_long | main | 0 | 0 |  | 17 | +0.1% |
| close_location_long | small | 0 | 0 |  | 36 | -1.0% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +4.0% |
| close_spike_nonews_short | small | 0 | 1 | -0.6% | 0 |  |
| coil_breakout_long | main | 0 | 0 |  | 1 | -3.5% |
| coil_breakout_long | small | 0 | 0 |  | 5 | -3.9% |
| crash_drift_short | main | 0 | 1 | -7.9% | 1 | +1.6% |
| crash_reclaim_long | small | 0 | 0 |  | 2 | +1.9% |
| deadcat_short | main | 0 | 0 |  | 1 | -0.6% |
| dividend_capture_long | main | 0 | 5 | +0.9% | 16 | -2.1% |
| dividend_capture_long | small | 0 | 1 | +0.4% | 1 | -8.1% |
| dividend_month_long | main | 2 | 0 |  | 122 | -0.7% |
| dividend_month_long | small | 2 | 0 |  | 42 | +0.0% |
| dividend_stop_short | small | 0 | 0 |  | 2 | -2.0% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +15.7% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +0.7% |
| earnings_premium_long | main | 37 | 3 | -3.7% | 76 | -1.4% |
| earnings_premium_long | small | 13 | 1 | +7.6% | 20 | -1.7% |
| first_new_high_long | main | 0 | 0 |  | 2 | +3.2% |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.0% |
| forward_split_long | main | 0 | 0 |  | 1 | +13.9% |
| gap_down_reclaim_long | main | 0 | 0 |  | 2 | -4.5% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | -1.2% |
| gap_fail_short | small | 0 | 0 |  | 2 | +31.2% |
| gap_hold_long | small | 0 | 0 |  | 2 | -5.6% |
| high52_proximity_long | main | 0 | 0 |  | 26 | -1.3% |
| high52_proximity_long | small | 0 | 0 |  | 20 | -1.2% |
| industry_leadlag_long | main | 0 | 0 |  | 40 | -2.9% |
| industry_leadlag_long | small | 0 | 0 |  | 18 | -2.3% |
| industry_relative_dip_long | main | 2 | 0 |  | 39 | -2.1% |
| industry_relative_dip_long | small | 0 | 0 |  | 7 | -2.7% |
| intraday_reversal_long | main | 0 | 0 |  | 55 | -0.6% |
| intraday_reversal_long | small | 0 | 0 |  | 55 | +2.1% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | +0.2% |
| ipo_base_breakout_long | small | 0 | 0 |  | 4 | -6.6% |
| late_results_short | main | 3 | 0 |  | 14 | +6.1% |
| late_results_short | small | 2 | 0 |  | 4 | +0.2% |
| leader_pullback_long | main | 0 | 0 |  | 14 | +0.8% |
| leader_pullback_long | small | 0 | 0 |  | 6 | -7.0% |
| leader_shock_long | main | 0 | 0 |  | 1 | -18.9% |
| lockup_short | main | 0 | 0 |  | 1 | +5.3% |
| lockup_short | small | 2 | 0 |  | 0 |  |
| low_vol_long | main | 0 | 0 |  | 13 | -0.6% |
| low_vol_long | small | 0 | 0 |  | 6 | -0.7% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -2.0% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -6.3% |
| new_low_capitulation_long | main | 0 | 0 |  | 1 | -1.5% |
| new_low_capitulation_long | small | 1 | 0 |  | 16 | +5.1% |
| newsless_reversal_long | main | 0 | 0 |  | 54 | -3.3% |
| newsless_reversal_long | small | 0 | 0 |  | 49 | -6.5% |
| overnight_momentum_long | main | 0 | 0 |  | 13 | -1.3% |
| overnight_momentum_long | small | 0 | 0 |  | 7 | -1.6% |
| post_exdiv_rebound_long | main | 3 | 0 |  | 4 | -1.7% |
| post_exdiv_rebound_long | small | 2 | 0 |  | 1 | -0.5% |
| pre_holiday_long | main | 0 | 30 | -1.4% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -1.0% | 0 |  |
| price_cross_long | small | 1 | 0 |  | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | +6.6% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +0.7% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -12.8% |
| reverse_split_short | main | 0 | 0 |  | 1 | -31.2% |
| short_capitulation_long | main | 0 | 6 | +0.7% | 3 | -8.5% |
| short_capitulation_long | small | 1 | 1 | +0.7% | 12 | -2.0% |
| short_into_rally_short | small | 0 | 0 |  | 2 | +12.1% |
| short_ratio_low_long | main | 0 | 0 |  | 16 | -1.9% |
| short_ratio_low_long | small | 0 | 0 |  | 41 | -2.8% |
| si_breakout_long | main | 0 | 2 | -0.8% | 5 | -1.4% |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.6% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 30 | +0.3% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 30 | -1.4% |
| up_streak_long | main | 1 | 0 |  | 10 | -0.3% |
| up_streak_long | small | 0 | 0 |  | 6 | -1.4% |
| volume_quiet_long | main | 2 | 0 |  | 174 | -0.0% |
| volume_quiet_long | small | 0 | 0 |  | 79 | -1.0% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +6.4% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.9% |
| washout_long | main | 0 | 0 |  | 116 | -0.3% |
| washout_long | small | 0 | 0 |  | 8 | +8.1% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | APPN | 1 | 58.580002 | no news |  | None |
| bear_market_leader_long (main) | AVPT | 1 | 22.040001 | no news |  | None |
| bear_market_leader_long (main) | OKTA | 1 | 254.050003 | no news |  | None |
| bear_market_leader_long (main) | RBRK | 1 | 164.619995 | no news |  | None |
| bear_market_leader_long (small) | EE | 1 | 44.060001 | no news |  | None |
| dividend_month_long (main) | BNS | 1 | 80.540001 | offering | BNS filed 424B3 | None |
| dividend_month_long (main) | DG | 1 | 141.919998 | buyback/dividend | VINCI Discloses Weekly Share Buyback Transactions | None |
| dividend_month_long (small) | AHRT | 1 | 5.85 | no news |  | None |
| dividend_month_long (small) | DAC | 1 | 154.600006 | no news |  | None |
| earnings_premium_long (main) | ABT | 1 | 111.440002 | analyst | Evercore Maintains Buy Rating for Abbott Laboratories | None |
| earnings_premium_long (main) | ADC | 1 | 72.699997 | buyback/dividend | Agree Realty Corporation Declares Dividend | None |
| earnings_premium_long (main) | ALK | 1 | 36.689999 | no news |  | None |
| earnings_premium_long (main) | BKU | 1 | 36.91 | no news |  | None |
| earnings_premium_long (main) | CB | 1 | 364.230011 | m&a | AM Best Places Credit Ratings of ASSA Compañía de Seguros S.A. Under Review Following Chubb Acquisit | None |
| earnings_premium_long (main) | CME | 1 | 324.220001 | filing/other news | US District Court Rules Against CFTC in Case Involving CME Group | None |
| earnings_premium_long (main) | COF | 1 | 166.789993 | no news |  | None |
| earnings_premium_long (main) | DHR | 1 | 237.229996 | no news |  | None |
| earnings_premium_long (main) | ELS | 1 | 61.970001 | no news |  | None |
| earnings_premium_long (main) | ELV | 1 | 392.070007 | legal | Elevance Health Faces Ongoing Class Action Lawsuits Regarding Data Privacy | None |
| earnings_premium_long (main) | EWBC | 1 | 113.089996 | no news |  | None |
| earnings_premium_long (main) | HWC | 1 | 50.09 | analyst | Citigroup Adjusts Price Target on Hancock Whitney to $72 From $86, Maintains Buy Rating | None |
| earnings_premium_long (main) | ISRG | 1 | 429.76001 | no news |  | None |
| earnings_premium_long (main) | LAD | 1 | 278.450012 | no news |  | None |
| earnings_premium_long (main) | LRN | 1 | 78.199997 | no news |  | None |
| earnings_premium_long (main) | MCO | 1 | 480.679993 | filing/other news | Moody's Ratings Releases Report on Third-Party Cybersecurity Risks | None |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 1 | +2.0% |
| contract/deal | 2 | +5.1% |
| fda/clinical | 2 | +0.2% |
| filing/other news | 3 | -0.6% |
| insider/stake | 1 | -8.1% |
| m&a | 1 | -0.6% |
| no news | 52 | -0.8% |
| offering | 1 | -9.9% |

## Live vs backtest drift (all closed review trades so far)

Excludes 4 closed short(s) with no IBKR borrow on the entry day.
| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 18 | +1.4% | +61.1% | -0.6% | +2.1% |
| bear_rally_fade_short | small | 16 | -0.7% | +62.5% | -1.2% | +0.5% |
| close_spike_nonews_short | small | 3 | -3.8% | +0.0% | -0.1% | -3.7% |
| crash_drift_short | main | 9 | -3.7% | +44.4% | -1.4% | -2.4% |
| crash_drift_short | small | 1 | +4.0% | +100.0% | +0.5% | +3.5% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| deadcat_short | small | 1 | -45.7% | +0.0% | +4.1% | -49.8% |
| dividend_capture_long | main | 23 | +0.4% | +56.5% | -0.1% | +0.6% |
| dividend_capture_long | small | 5 | +1.6% | +80.0% | -0.3% | +1.9% |
| earnings_premium_long | main | 11 | -2.7% | +9.1% | +0.4% | -3.1% |
| earnings_premium_long | small | 3 | -4.3% | +33.3% | +0.5% | -4.8% |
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
| pre_holiday_long | main | 374 | -0.4% | +42.0% | -0.3% | -0.1% |
| pre_holiday_long | small | 128 | -0.3% | +35.2% | -0.3% | -0.0% |
| quiet_period_long | small | 3 | -0.8% | +33.3% | -1.9% | +1.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 17 | +0.2% | +64.7% | +1.3% | -1.1% |
| short_capitulation_long | small | 3 | +1.2% | +66.7% | +0.2% | +1.0% |
| short_into_rally_short | main | 2 | +2.6% | +100.0% | +2.3% | +0.3% |
| short_ratio_low_long | main | 14 | +0.9% | +42.9% | -0.1% | +1.1% |
| short_ratio_low_long | small | 45 | -2.6% | +33.3% | -0.2% | -2.4% |
| si_breakout_long | main | 3 | -0.5% | +66.7% | +0.6% | -1.1% |
| si_breakout_long | small | 4 | -4.0% | +50.0% | -0.6% | -3.4% |
| theme_laggard_long | main | 110 | -1.4% | +37.3% | -0.8% | -0.7% |
| theme_laggard_long | small | 34 | -2.4% | +35.3% | -1.0% | -1.4% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 12 | +0.2% | 58% |
| analyst | 48 | -2.2% | 40% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 34 | +1.4% | 56% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 29 | -1.9% | 48% |
| fda/clinical | 26 | -2.6% | 38% |
| filing/other news | 107 | -0.6% | 41% |
| guidance | 6 | -0.3% | 33% |
| insider/stake | 14 | -0.2% | 43% |
| legal | 9 | -8.3% | 33% |
| m&a | 25 | -0.9% | 48% |
| no news | 706 | -0.3% | 43% |
| offering | 17 | +3.2% | 59% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 2 | -9.4% | 0% |
| kept | 74 | -1.8% | 34% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- No new signals. Closed: CGEM (crash_drift_short small) +4.0% after 5 days. The market sided with the price, not the "deep and durable responses" headline, as FRHC did on 8 Dec.
- The reverse-split shorts had a wild first day. I checked against Alpaca's raw SIP bars, and the moves are real, not split artefacts.
  - FFAI: opened $3.27 and closed $2.38, +26.3%.
  - JEM: opened $5.66 and closed $3.36, +39.8%.
  - SES: opened $7.69 and closed $6.40, +16.0%. That's despite a drone-battery letter of intent this morning.
  - All three were on IBKR's lendable list at entry, so unlike RETO these could have been placed. FFAI and SES are cheap to borrow. JEM had only 100 shares to lend, at about 324%/yr.
- SMX went the other way: up from the $8.28 entry to $11.48 on 1.5m shares (about 13x its recent volume), with no headline. That's -39.7% on day 2 of 5, and the rule has no stop. It's the same squeeze tail that hit MEI.
- Taken together, the four reverse-split shorts opened this week are about +10% on average. But one squeeze takes back most of three winners, which is why sizing and the borrow cap matter more than the hit rate.
