# Nightly strategy review: 2026-12-22

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -0.4% | QQQ -1.3% | IWM -0.8% | VIXY +1.1%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | -1 | 7.47 | fda/clinical | Cullinan Therapeutics Showcases Deep and Durable Clinical Responses Across Three Autoimmune Diseases |  | easy_to_borrow | 0.3815 | 600000.0 |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (8)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 7 | -35.0% | analyst |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 4 | +7.8% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 4 | +2.2% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 3 | -7.2% | offering |
| reverse_split_short * (small) | RETO | 2026-12-21 | 1 | +17.9% | filing/other news |
| short_into_rally_short * (main) | FLEX | 2026-12-18 | 2 | +5.6% | filing/other news |
| short_into_rally_short * (main) | UTI | 2026-12-18 | 2 | +0.8% | filing/other news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -5.7% |
| activist_13d_long | small | 0 | 0 |  | 1 | -0.8% |
| bear_market_leader_long | main | 0 | 0 |  | 32 | -1.3% |
| bear_market_leader_long | small | 1 | 0 |  | 36 | +1.4% |
| bear_rally_fade_short | main | 2 | 1 | -5.2% | 11 | +3.7% |
| bear_rally_fade_short | small | 0 | 3 | -7.9% | 6 | +5.0% |
| cash_runway_short | small | 0 | 0 |  | 2 | -15.9% |
| close_location_long | main | 0 | 0 |  | 11 | +0.8% |
| close_location_long | small | 0 | 0 |  | 23 | +0.1% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +5.4% |
| close_spike_nonews_short | small | 0 | 1 | -9.8% | 1 | -0.5% |
| coil_breakout_long | main | 0 | 0 |  | 1 | -2.5% |
| coil_breakout_long | small | 0 | 0 |  | 3 | -2.3% |
| crash_drift_short | main | 0 | 1 | -0.1% | 6 | -2.6% |
| deadcat_short | main | 0 | 0 |  | 1 | -5.3% |
| dividend_capture_long | main | 0 | 0 |  | 12 | -0.7% |
| dividend_capture_long | small | 0 | 0 |  | 1 | -1.3% |
| dividend_month_long | main | 2 | 0 |  | 27 | +1.0% |
| dividend_month_long | small | 2 | 0 |  | 13 | +2.1% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -6.3% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +0.2% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +1.2% |
| earnings_premium_long | main | 8 | 0 |  | 24 | -1.5% |
| earnings_premium_long | small | 1 | 0 |  | 9 | -1.9% |
| extension_short | small | 0 | 1 | +32.5% | 0 |  |
| first_new_high_long | main | 0 | 0 |  | 2 | -0.1% |
| first_new_high_long | small | 0 | 0 |  | 2 | +3.1% |
| follow_through_long | main | 0 | 53 | -1.7% | 14 | -7.3% |
| forward_split_long | main | 0 | 0 |  | 1 | +22.8% |
| gap_down_reclaim_long | main | 0 | 0 |  | 1 | -6.9% |
| gap_down_reclaim_long | small | 0 | 0 |  | 2 | +0.7% |
| gap_fail_short | small | 0 | 0 |  | 1 | -0.5% |
| gap_hold_long | small | 0 | 0 |  | 2 | -3.0% |
| high52_proximity_long | main | 0 | 0 |  | 16 | -0.4% |
| high52_proximity_long | small | 0 | 0 |  | 16 | -0.2% |
| industry_leadlag_long | main | 0 | 0 |  | 17 | -1.1% |
| industry_leadlag_long | small | 0 | 0 |  | 8 | +1.5% |
| industry_relative_dip_long | main | 3 | 0 |  | 19 | -0.5% |
| industry_relative_dip_long | small | 2 | 0 |  | 3 | +3.1% |
| intraday_reversal_long | main | 0 | 0 |  | 36 | +2.3% |
| intraday_reversal_long | small | 0 | 0 |  | 41 | +0.6% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | -3.0% |
| ipo_base_breakout_long | small | 0 | 0 |  | 5 | -2.8% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | +2.9% |
| late_results_short | main | 0 | 0 |  | 6 | +8.1% |
| leader_pullback_long | main | 1 | 0 |  | 12 | +1.9% |
| leader_pullback_long | small | 0 | 0 |  | 4 | -0.9% |
| leader_shock_long | main | 0 | 0 |  | 3 | +2.1% |
| lev_etf_panic_long | main | 0 | 0 |  | 5 | +5.5% |
| lockup_short | main | 0 | 0 |  | 3 | -3.6% |
| lockup_short | small | 0 | 1 | -5.5% | 1 | -20.7% |
| low_vol_long | main | 0 | 0 |  | 11 | -0.1% |
| low_vol_long | small | 0 | 0 |  | 5 | -0.2% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -0.1% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +0.1% |
| new_low_capitulation_long | main | 0 | 1 | -0.5% | 5 | +1.5% |
| new_low_capitulation_long | small | 1 | 0 |  | 15 | +3.2% |
| newsless_reversal_long | main | 0 | 0 |  | 55 | +1.4% |
| newsless_reversal_long | small | 0 | 0 |  | 55 | +1.4% |
| overnight_momentum_long | main | 0 | 0 |  | 7 | -0.2% |
| overnight_momentum_long | small | 0 | 0 |  | 5 | -0.4% |
| post_exdiv_rebound_long | main | 0 | 14 | +2.5% | 2 | +0.8% |
| post_exdiv_rebound_long | small | 0 | 2 | +1.6% | 1 | -3.1% |
| pre_holiday_long | main | 0 | 30 | -0.8% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.9% | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | -4.2% |
| quiet_period_long | small | 0 | 0 |  | 3 | -1.3% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +0.7% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -7.7% |
| reverse_split_short | main | 0 | 0 |  | 1 | -8.2% |
| short_capitulation_long | main | 0 | 2 | -2.8% | 18 | -0.1% |
| short_capitulation_long | small | 0 | 0 |  | 10 | +1.0% |
| short_into_rally_short | small | 0 | 0 |  | 1 | +17.6% |
| short_ratio_low_long | main | 0 | 0 |  | 13 | +1.6% |
| short_ratio_low_long | small | 0 | 0 |  | 42 | -0.1% |
| si_breakout_long | main | 0 | 0 |  | 8 | -0.5% |
| si_breakout_long | small | 0 | 0 |  | 1 | -0.5% |
| sue_drift_long | main | 0 | 0 |  | 1 | +2.0% |
| theme_laggard_long | main | 0 | 1 | +0.9% | 96 | -1.6% |
| theme_laggard_long | small | 0 | 1 | -1.4% | 31 | -1.0% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 17 | -0.5% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 14 | -2.7% |
| up_streak_long | main | 0 | 0 |  | 2 | +1.1% |
| up_streak_long | small | 0 | 0 |  | 1 | -1.7% |
| volume_quiet_long | main | 0 | 0 |  | 170 | +0.3% |
| volume_quiet_long | small | 1 | 0 |  | 74 | -0.2% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +2.4% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.6% |
| washout_long | main | 8 | 0 |  | 113 | -0.2% |
| washout_long | small | 2 | 0 |  | 3 | -6.1% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (small) | TAC | 1 | 15.42 | no news |  |  |
| bear_rally_fade_short (main) | FLO | -1 | 5.33 | contract/deal | Flowers Foods Announces Amendments to Credit Agreements | filing_same |
| bear_rally_fade_short (main) | MP | -1 | 40.830002 | no news |  |  |
| dividend_month_long (main) | NOG | 1 | 20.49 | no news |  |  |
| dividend_month_long (main) | ROP | 1 | 452.820007 | no news |  |  |
| dividend_month_long (small) | CSR | 1 | 58.73 | no news |  |  |
| dividend_month_long (small) | HTLD | 1 | 9.72 | no news |  |  |
| earnings_premium_long (main) | AZZ | 1 | 126.129997 | no news |  |  |
| earnings_premium_long (main) | BAC | 1 | 46.529999 | guidance | Bank of America CEO Brian Moynihan Discusses Congressional Outlook for Banking |  |
| earnings_premium_long (main) | BLK | 1 | 1118.569946 | crypto/treasury | BlackRock's iShares Bitcoin Trust Transfers Assets to Coinbase Prime |  |
| earnings_premium_long (main) | FAST | 1 | 51.220001 | no news |  |  |
| earnings_premium_long (main) | MS | 1 | 167.289993 | guidance | Morgan Stanley Updates 2026 Shipment Forecast for Humanoid Robots in China |  |
| earnings_premium_long (main) | PGR | 1 | 227.429993 | no news |  |  |
| earnings_premium_long (main) | STT | 1 | 156.330002 | no news |  |  |
| earnings_premium_long (main) | VSTM | 1 | 8.18 | no news |  |  |
| earnings_premium_long (small) | WINA | 1 | 237.369995 | no news |  |  |
| industry_relative_dip_long (main) | CAMT | 1 | 80.415001 | no news |  |  |
| industry_relative_dip_long (main) | NVMI | 1 | 287.140015 | no news |  |  |
| industry_relative_dip_long (main) | RLJ | 1 | 11.84 | no news |  |  |
| industry_relative_dip_long (small) | DSP | 1 | 10.05 | filing/other news | DSP filed 8-K |  |
| industry_relative_dip_long (small) | YEXT | 1 | 7.27 | filing/other news | YEXT See Remarks Bond Darryl sold 20,000 shares at about $7.31 |  |
| leader_pullback_long (main) | DXC | 1 | 14.89 | no news |  |  |
| new_low_capitulation_long (small) | CGEM | 1 | 7.47 | fda/clinical | Cullinan Therapeutics Showcases Deep and Durable Clinical Responses Across Three Autoimmune Diseases |  |
| volume_quiet_long (small) | INMD | 1 | 12.11 | no news |  |  |
| washout_long (main) | ACI | 1 | 10.96 | contract/deal | Albertsons Deploys AI Shopping Agents via Google Cloud |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 7 | -0.4% |
| analyst | 7 | -2.8% |
| buyback/dividend | 1 | -0.6% |
| contract/deal | 3 | -3.3% |
| crypto/treasury | 2 | +1.2% |
| earnings | 6 | -10.3% |
| fda/clinical | 6 | -1.0% |
| filing/other news | 10 | -5.9% |
| guidance | 2 | +1.9% |
| insider/stake | 2 | -6.6% |
| m&a | 2 | +1.7% |
| no news | 72 | +0.9% |
| offering | 2 | -3.1% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 6 | -3.9% | +50.0% | -0.6% | -3.3% |
| bear_rally_fade_short | small | 11 | -0.1% | +63.6% | -1.2% | +1.2% |
| close_spike_nonews_short | small | 1 | -9.8% | +0.0% | -0.1% | -9.6% |
| crash_drift_short | main | 4 | -5.0% | +50.0% | -1.4% | -3.7% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| extension_short | small | 1 | +32.5% | +100.0% | -0.3% | +32.8% |
| follow_through_long | main | 56 | -1.2% | +33.9% | -0.2% | -1.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 7 | -0.5% | +57.1% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 1 | -13.0% | +0.0% | +2.1% | -15.1% |
| lockup_short | small | 3 | -10.5% | +0.0% | -1.0% | -9.5% |
| new_low_capitulation_long | main | 3 | -13.0% | +0.0% | +0.6% | -13.5% |
| overnight_momentum_long | small | 8 | +12.7% | +75.0% | -0.4% | +13.1% |
| post_exdiv_rebound_long | main | 17 | +2.7% | +94.1% | -0.1% | +2.8% |
| post_exdiv_rebound_long | small | 2 | +1.6% | +100.0% | -0.4% | +2.1% |
| pre_holiday_long | main | 240 | -0.4% | +42.9% | -0.3% | -0.1% |
| pre_holiday_long | small | 80 | -0.4% | +33.8% | -0.3% | -0.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 2 | -2.8% | +50.0% | +1.3% | -4.1% |
| short_ratio_low_long | main | 8 | -1.2% | +25.0% | -0.1% | -1.0% |
| short_ratio_low_long | small | 23 | -6.2% | +13.0% | -0.2% | -6.0% |
| si_breakout_long | small | 3 | -5.5% | +33.3% | -0.6% | -4.9% |
| theme_laggard_long | main | 14 | -5.1% | +14.3% | -0.8% | -4.3% |
| theme_laggard_long | small | 3 | -4.2% | +0.0% | -1.0% | -3.3% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 8 | -1.4% | 50% |
| analyst | 22 | -2.1% | 32% |
| buyback/dividend | 2 | +0.3% | 50% |
| contract/deal | 11 | -1.1% | 36% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 13 | -3.1% | 54% |
| fda/clinical | 10 | -3.1% | 10% |
| filing/other news | 43 | -2.4% | 35% |
| guidance | 5 | +0.1% | 40% |
| insider/stake | 6 | -2.2% | 17% |
| legal | 4 | -14.8% | 0% |
| m&a | 18 | -1.3% | 50% |
| no news | 358 | -0.2% | 42% |
| offering | 8 | -0.8% | 62% |
| reverse split | 1 | +29.4% | 100% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 1 | -7.2% | 0% |
| kept | 59 | -0.9% | 36% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Near-miss signal: crash_drift_short small on CGEM (Cullinan Therapeutics, $7.47), after a fall on its autoimmune trial data update. It's easy to borrow at IBKR (~0.38%/yr, 600k shares). As with FRHC on 8 Dec, the headline reads positive (the company calls the responses "deep and durable"), so this tests whether the market's reading or the headline wins.
- RETO (reverse_split_short) is +17.9% after day 1 on paper. But it was hard to borrow at Alpaca and not on IBKR's list, so this gain most likely couldn't be captured. That's the second paper-only winner after VIVS.
- MBX has held at -10.3% since its 10% stop. WOLF (gap_hold_long) has turned to -7.2%, MEI (deadcat_short) is recovering to -35.0%, and FLEX (short_into_rally) is +5.6%.
