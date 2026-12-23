# Nightly strategy review: 2026-12-23

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +0.8% | QQQ +1.2% | IWM +0.4% | VIXY -2.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (0)

None.

## Open trades, marked at today's close (9)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| crash_drift_short * (small) | CGEM | 2026-12-22 | 1 | +1.2% | fda/clinical |
| deadcat_short * (small) | MEI | 2026-12-11 | 8 | -38.7% | analyst |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 5 | +8.4% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 5 | +3.7% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 4 | -10.3% | offering |
| reverse_split_short * (small) | RETO | 2026-12-21 | 2 | +13.2% | filing/other news |
| short_into_rally_short * (main) | FLEX | 2026-12-18 | 3 | +4.8% | filing/other news |
| short_into_rally_short * (main) | UTI | 2026-12-18 | 3 | +2.7% | filing/other news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -5.9% |
| activist_13d_long | small | 0 | 0 |  | 1 | -1.4% |
| bear_market_leader_long | main | 0 | 0 |  | 32 | -1.2% |
| bear_market_leader_long | small | 0 | 0 |  | 37 | +1.0% |
| bear_rally_fade_short | main | 0 | 2 | -6.2% | 11 | +4.6% |
| bear_rally_fade_short | small | 0 | 0 |  | 6 | +4.8% |
| cash_runway_short | small | 0 | 0 |  | 2 | -23.5% |
| close_location_long | main | 0 | 0 |  | 11 | +1.2% |
| close_location_long | small | 0 | 0 |  | 23 | +0.0% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +4.3% |
| close_spike_nonews_short | small | 0 | 0 |  | 1 | -1.0% |
| coil_breakout_long | main | 0 | 0 |  | 1 | -3.0% |
| coil_breakout_long | small | 0 | 0 |  | 3 | -3.4% |
| crash_drift_short | main | 0 | 1 | +0.5% | 5 | -4.9% |
| deadcat_short | main | 0 | 0 |  | 1 | -6.1% |
| dividend_capture_long | main | 0 | 0 |  | 18 | +0.0% |
| dividend_capture_long | small | 0 | 0 |  | 4 | -0.4% |
| dividend_month_long | main | 60 | 0 |  | 29 | +1.6% |
| dividend_month_long | small | 19 | 0 |  | 15 | +2.1% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -5.6% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | +0.5% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +0.9% |
| earnings_premium_long | main | 9 | 4 | -1.7% | 28 | -0.1% |
| earnings_premium_long | small | 2 | 1 | -19.6% | 9 | +0.7% |
| first_new_high_long | main | 0 | 0 |  | 2 | -0.7% |
| first_new_high_long | small | 0 | 0 |  | 2 | +3.4% |
| follow_through_long | main | 2 | 11 | -7.4% | 3 | -5.3% |
| forward_split_long | main | 0 | 0 |  | 1 | +21.7% |
| gap_down_reclaim_long | main | 1 | 0 |  | 1 | -5.5% |
| gap_down_reclaim_long | small | 0 | 0 |  | 2 | +1.3% |
| gap_fail_short | small | 1 | 0 |  | 1 | -0.9% |
| gap_hold_long | small | 0 | 0 |  | 2 | -3.3% |
| high52_proximity_long | main | 0 | 0 |  | 13 | -1.0% |
| high52_proximity_long | small | 0 | 0 |  | 15 | -0.7% |
| industry_leadlag_long | main | 0 | 0 |  | 17 | -1.1% |
| industry_leadlag_long | small | 0 | 0 |  | 8 | +1.5% |
| industry_relative_dip_long | main | 3 | 0 |  | 22 | -0.2% |
| industry_relative_dip_long | small | 0 | 0 |  | 5 | -2.7% |
| intraday_reversal_long | main | 0 | 0 |  | 36 | +3.7% |
| intraday_reversal_long | small | 0 | 0 |  | 41 | +1.6% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | +0.1% |
| ipo_base_breakout_long | small | 0 | 0 |  | 5 | -6.5% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | +0.6% |
| late_results_short | main | 0 | 0 |  | 6 | +10.4% |
| leader_pullback_long | main | 0 | 0 |  | 13 | +1.4% |
| leader_pullback_long | small | 1 | 0 |  | 4 | -2.4% |
| leader_shock_long | main | 0 | 0 |  | 3 | +2.0% |
| lev_etf_panic_long | main | 0 | 4 | +10.1% | 1 | -3.2% |
| lockup_short | main | 0 | 0 |  | 3 | -3.3% |
| lockup_short | small | 0 | 1 | -20.7% | 0 |  |
| low_vol_long | main | 0 | 0 |  | 11 | +0.1% |
| low_vol_long | small | 0 | 0 |  | 5 | +0.0% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +1.6% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -0.2% |
| new_low_capitulation_long | main | 1 | 2 | +3.9% | 3 | +1.3% |
| new_low_capitulation_long | small | 0 | 0 |  | 16 | +4.9% |
| newsless_reversal_long | main | 0 | 0 |  | 55 | +1.8% |
| newsless_reversal_long | small | 0 | 0 |  | 55 | +0.6% |
| overnight_momentum_long | main | 0 | 0 |  | 7 | -0.4% |
| overnight_momentum_long | small | 0 | 0 |  | 5 | -2.6% |
| post_exdiv_rebound_long | main | 0 | 1 | +2.6% | 1 | +1.2% |
| post_exdiv_rebound_long | small | 0 | 0 |  | 1 | -1.7% |
| pre_holiday_long | main | 0 | 30 | +0.1% | 0 |  |
| pre_holiday_long | small | 0 | 10 | +0.2% | 0 |  |
| quiet_period_long | main | 0 | 0 |  | 1 | +6.3% |
| quiet_period_long | small | 0 | 0 |  | 3 | -1.2% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +0.7% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -5.6% |
| reverse_split_short | main | 0 | 0 |  | 1 | -21.1% |
| short_capitulation_long | main | 0 | 2 | -7.2% | 16 | +1.7% |
| short_capitulation_long | small | 2 | 0 |  | 10 | -1.6% |
| short_into_rally_short | small | 1 | 0 |  | 1 | +20.7% |
| short_ratio_low_long | main | 0 | 0 |  | 13 | +1.5% |
| short_ratio_low_long | small | 0 | 0 |  | 42 | +0.3% |
| si_breakout_long | main | 0 | 0 |  | 8 | +0.6% |
| si_breakout_long | small | 0 | 0 |  | 1 | -0.1% |
| sue_drift_long | main | 0 | 0 |  | 1 | +1.9% |
| theme_laggard_long | main | 0 | 10 | -3.9% | 86 | -0.6% |
| theme_laggard_long | small | 0 | 2 | -0.8% | 29 | -1.6% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 18 | -0.4% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 15 | -1.5% |
| up_streak_long | main | 0 | 0 |  | 2 | +1.3% |
| up_streak_long | small | 1 | 0 |  | 1 | -1.5% |
| volume_quiet_long | main | 1 | 0 |  | 170 | +0.9% |
| volume_quiet_long | small | 2 | 0 |  | 75 | +0.4% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +1.7% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.0% |
| washout_long | main | 9 | 0 |  | 121 | +0.9% |
| washout_long | small | 1 | 0 |  | 5 | -2.2% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| dividend_month_long (main) | ABCB | 1 | 68.980003 | no news |  | None |
| dividend_month_long (main) | ABM | 1 | 53.009998 | no news |  | None |
| dividend_month_long (main) | AHR | 1 | 65.040001 | filing/other news | AHR director Streiff Mathieu B. sold 42,185 shares at about $63.48 | None |
| dividend_month_long (main) | AKR | 1 | 19.91 | no news |  | None |
| dividend_month_long (main) | ARE | 1 | 39.400002 | no news |  | None |
| dividend_month_long (main) | AXS | 1 | 100.730003 | no news |  | None |
| dividend_month_long (main) | BANF | 1 | 97.57 | no news |  | None |
| dividend_month_long (main) | BNL | 1 | 18.32 | no news |  | None |
| dividend_month_long (main) | BXMT | 1 | 10.68 | no news |  | None |
| dividend_month_long (main) | BXP | 1 | 63.240002 | no news |  | None |
| dividend_month_long (main) | CDP | 1 | 31.469999 | no news |  | None |
| dividend_month_long (main) | COLD | 1 | 15.8 | no news |  | None |
| dividend_month_long (main) | CPB | 1 | 20.07 | no news |  | None |
| dividend_month_long (main) | CTRE | 1 | 39.630001 | no news |  | None |
| dividend_month_long (main) | DE | 1 | 638.080017 | no news |  | None |
| dividend_month_long (main) | DEI | 1 | 9.88 | no news |  | None |
| dividend_month_long (main) | DOX | 1 | 46.619999 | legal | Kaplan Fox & Kilsheimer LLP Announces an Investigation into Amdocs Limited (DOX) for Possible Securi | None |
| dividend_month_long (main) | DRH | 1 | 14.04 | no news |  | None |
| dividend_month_long (main) | EGP | 1 | 201.690002 | no news |  | None |
| dividend_month_long (main) | EPRT | 1 | 28.68 | no news |  | None |
| dividend_month_long (main) | ESS | 1 | 278.26001 | no news |  | None |
| dividend_month_long (main) | FITB | 1 | 46.880001 | no news |  | None |
| dividend_month_long (main) | FR | 1 | 57.16 | no news |  | None |
| dividend_month_long (main) | HST | 1 | 24.040001 | no news |  | None |
| dividend_month_long (main) | ITW | 1 | 278.790009 | no news |  | None |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 1 | -9.6% |
| analyst | 7 | +1.1% |
| buyback/dividend | 1 | -13.3% |
| contract/deal | 1 | -7.4% |
| earnings | 4 | -1.6% |
| filing/other news | 7 | -2.0% |
| insider/stake | 2 | +0.6% |
| m&a | 1 | -8.0% |
| no news | 55 | -1.7% |
| offering | 1 | +8.9% |
| reverse split | 1 | -8.3% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 8 | -4.5% | +37.5% | -0.6% | -3.9% |
| bear_rally_fade_short | small | 11 | -0.1% | +63.6% | -1.2% | +1.2% |
| close_spike_nonews_short | small | 1 | -9.8% | +0.0% | -0.1% | -9.6% |
| crash_drift_short | main | 5 | -3.9% | +60.0% | -1.4% | -2.6% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| earnings_premium_long | main | 4 | -1.7% | +25.0% | +0.4% | -2.1% |
| earnings_premium_long | small | 1 | -19.6% | +0.0% | +0.5% | -20.1% |
| extension_short | small | 1 | +32.5% | +100.0% | -0.3% | +32.8% |
| follow_through_long | main | 67 | -2.2% | +31.3% | -0.2% | -2.0% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 7 | -0.5% | +57.1% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 6 | +4.2% | +66.7% | +0.8% | +3.4% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 1 | -13.0% | +0.0% | +2.1% | -15.1% |
| lockup_short | small | 4 | -13.1% | +0.0% | -1.0% | -12.1% |
| new_low_capitulation_long | main | 5 | -6.2% | +20.0% | +0.6% | -6.8% |
| overnight_momentum_long | small | 8 | +12.7% | +75.0% | -0.4% | +13.1% |
| post_exdiv_rebound_long | main | 18 | +2.7% | +94.4% | -0.1% | +2.8% |
| post_exdiv_rebound_long | small | 2 | +1.6% | +100.0% | -0.4% | +2.1% |
| pre_holiday_long | main | 270 | -0.3% | +43.7% | -0.3% | -0.0% |
| pre_holiday_long | small | 90 | -0.3% | +33.3% | -0.3% | -0.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_capitulation_long | main | 4 | -5.0% | +25.0% | +1.3% | -6.3% |
| short_ratio_low_long | main | 8 | -1.2% | +25.0% | -0.1% | -1.0% |
| short_ratio_low_long | small | 23 | -6.2% | +13.0% | -0.2% | -6.0% |
| si_breakout_long | small | 3 | -5.5% | +33.3% | -0.6% | -4.9% |
| theme_laggard_long | main | 24 | -4.6% | +8.3% | -0.8% | -3.8% |
| theme_laggard_long | small | 5 | -2.9% | +20.0% | -1.0% | -1.9% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 9 | -2.4% | 44% |
| analyst | 29 | -1.4% | 41% |
| buyback/dividend | 3 | -4.2% | 33% |
| contract/deal | 12 | -1.6% | 33% |
| crypto/treasury | 2 | +1.2% | 50% |
| earnings | 17 | -2.8% | 47% |
| fda/clinical | 10 | -3.1% | 10% |
| filing/other news | 50 | -2.4% | 32% |
| guidance | 5 | +0.1% | 40% |
| insider/stake | 8 | -1.5% | 25% |
| legal | 4 | -14.8% | 0% |
| m&a | 19 | -1.7% | 47% |
| no news | 413 | -0.4% | 41% |
| offering | 9 | +0.3% | 67% |
| reverse split | 2 | +10.6% | 50% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 1 | -7.2% | 0% |
| kept | 70 | -1.9% | 33% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- No near-miss signals fired and none closed. A quiet up day (SPY +0.8%).
- WOLF (gap_hold_long) is down to -10.3%, which is at its 10% stop, as MBX was. The two gap-and-holds that came with share-sale filings (MBX's offering, WOLF's 8-K 3.02) have both stopped out, while JBL's earnings gap is +3.7%. That's two cases only, but they match the offering-fade pattern in the weekly studies.
- RETO (reverse_split_short) is +13.2% and VVVV (foreign_ipo_short) +8.4%. MEI is still -38.7%.
- Fix tonight: the first run marked every row "provisional" (an empty-field bug in last night's change). It's now limited to new signals that carry the research loop's flag, and the report was re-run.
