# Nightly strategy review: 2026-12-21

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +0.6% | QQQ +0.2% | IWM +0.3% | VIXY -1.5%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (2)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| reverse_split_short * (small) | RETO | -1 | 6.66 | filing/other news | ReTo Eco-Solutions, Inc. Announces Share Consolidation |  | hard_to_borrow |  |  |
| short_into_rally_short * (main) | TXG | -1 | 73.089996 | filing/other news | TXG  Kosaraju Sridhar sold 3,333 shares at about $65.24 |  | easy_to_borrow | 0.25 | 1700000.0 |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (7)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 6 | -39.5% | analyst |
| foreign_ipo_short * (small) | VVVV | 2026-12-16 | 3 | +1.1% | filing/other news |
| gap_hold_long * (main) | MBX | 2026-12-09 | 8 | -10.3% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 3 | +6.7% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 2 | -0.0% | offering |
| short_into_rally_short * (main) | FLEX | 2026-12-18 | 1 | +2.3% | filing/other news |
| short_into_rally_short * (main) | UTI | 2026-12-18 | 1 | +3.8% | filing/other news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -6.6% |
| activist_13d_long | small | 0 | 0 |  | 1 | -1.8% |
| bear_market_leader_long | main | 3 | 0 |  | 29 | -0.9% |
| bear_market_leader_long | small | 2 | 0 |  | 34 | +1.5% |
| bear_rally_fade_short | main | 2 | 1 | +5.9% | 10 | -1.4% |
| bear_rally_fade_short | small | 1 | 1 | -5.2% | 8 | -1.8% |
| cash_runway_short | small | 0 | 0 |  | 2 | -14.8% |
| close_location_long | main | 5 | 0 |  | 6 | +0.9% |
| close_location_long | small | 16 | 0 |  | 7 | +6.4% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | +0.9% |
| close_spike_nonews_short | small | 1 | 0 |  | 1 | -4.8% |
| coil_breakout_long | main | 0 | 0 |  | 1 | -0.7% |
| coil_breakout_long | small | 0 | 0 |  | 3 | -3.5% |
| crash_drift_short | main | 1 | 2 | +18.5% | 6 | -4.7% |
| deadcat_short | main | 0 | 0 |  | 1 | -3.8% |
| dividend_capture_long | main | 0 | 0 |  | 6 | -0.0% |
| dividend_month_long | main | 5 | 0 |  | 22 | +1.0% |
| dividend_month_long | small | 3 | 0 |  | 10 | +3.4% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -5.5% |
| earn_second_leg_long | main | 0 | 0 |  | 1 | -0.2% |
| earnings_acceleration_long | main | 0 | 0 |  | 1 | +0.3% |
| earnings_premium_long | main | 9 | 0 |  | 15 | -0.9% |
| earnings_premium_long | small | 2 | 0 |  | 7 | -1.5% |
| extension_short | small | 0 | 0 |  | 1 | +26.4% |
| first_new_high_long | main | 0 | 0 |  | 2 | -0.0% |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.3% |
| follow_through_long | main | 3 | 0 |  | 64 | +2.4% |
| forward_split_long | main | 0 | 0 |  | 1 | +29.8% |
| gap_down_reclaim_long | main | 0 | 0 |  | 1 | -5.1% |
| gap_down_reclaim_long | small | 1 | 0 |  | 1 | +2.4% |
| gap_fail_short | small | 1 | 0 |  | 0 |  |
| gap_hold_long | small | 0 | 0 |  | 2 | -2.5% |
| high52_proximity_long | main | 8 | 0 |  | 8 | -0.3% |
| high52_proximity_long | small | 7 | 0 |  | 9 | -1.7% |
| industry_leadlag_long | main | 0 | 0 |  | 17 | +3.1% |
| industry_leadlag_long | small | 0 | 0 |  | 8 | +4.4% |
| industry_relative_dip_long | main | 9 | 0 |  | 10 | -0.2% |
| industry_relative_dip_long | small | 1 | 0 |  | 2 | +1.1% |
| intraday_reversal_long | main | 24 | 0 |  | 12 | +12.1% |
| intraday_reversal_long | small | 20 | 0 |  | 21 | +3.9% |
| ipo_base_breakout_long | main | 0 | 0 |  | 3 | -0.5% |
| ipo_base_breakout_long | small | 1 | 0 |  | 4 | -0.4% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | +0.9% |
| late_results_short | main | 1 | 0 |  | 5 | +5.7% |
| leader_pullback_long | main | 1 | 0 |  | 11 | +1.1% |
| leader_pullback_long | small | 0 | 0 |  | 5 | +0.6% |
| leader_shock_long | main | 2 | 0 |  | 1 | +7.1% |
| lev_etf_panic_long | main | 0 | 0 |  | 5 | +5.2% |
| lev_etf_panic_long | small | 0 | 2 | +15.3% | 0 |  |
| lockup_short | main | 1 | 1 | -13.0% | 2 | -3.8% |
| lockup_short | small | 0 | 0 |  | 2 | -13.8% |
| low_vol_long | main | 5 | 0 |  | 6 | -0.4% |
| low_vol_long | small | 3 | 0 |  | 2 | -1.2% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -1.4% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -0.3% |
| new_low_capitulation_long | main | 0 | 2 | -19.2% | 6 | +3.0% |
| new_low_capitulation_long | small | 0 | 0 |  | 15 | +4.3% |
| newsless_reversal_long | main | 28 | 0 |  | 27 | +4.9% |
| newsless_reversal_long | small | 28 | 0 |  | 27 | +5.3% |
| overnight_momentum_long | main | 4 | 0 |  | 3 | -0.6% |
| overnight_momentum_long | small | 5 | 8 | +12.7% | 0 |  |
| post_exdiv_rebound_long | main | 0 | 3 | +3.3% | 16 | +2.1% |
| post_exdiv_rebound_long | small | 0 | 0 |  | 3 | +0.6% |
| pre_holiday_long | main | 0 | 30 | -0.3% | 0 |  |
| pre_holiday_long | small | 0 | 10 | +0.2% | 0 |  |
| quiet_period_long | main | 1 | 0 |  | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 3 | +3.5% |
| revenue_surprise_long | main | 0 | 0 |  | 3 | +0.3% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -6.4% |
| reverse_split_short | main | 0 | 0 |  | 1 | +6.5% |
| short_capitulation_long | main | 0 | 0 |  | 20 | +1.3% |
| short_capitulation_long | small | 0 | 0 |  | 10 | +1.0% |
| short_into_rally_short | small | 0 | 0 |  | 1 | +7.3% |
| short_ratio_low_long | main | 8 | 8 | -1.1% | 6 | +7.4% |
| short_ratio_low_long | small | 20 | 23 | -6.2% | 21 | +1.3% |
| si_breakout_long | main | 0 | 0 |  | 8 | +0.3% |
| si_breakout_long | small | 1 | 1 | +2.2% | 0 |  |
| sue_drift_long | main | 0 | 0 |  | 1 | +0.3% |
| theme_laggard_long | main | 4 | 0 |  | 93 | +1.9% |
| theme_laggard_long | small | 1 | 0 |  | 31 | +1.8% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 18 | -1.4% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 16 | -0.1% |
| up_streak_long | main | 0 | 0 |  | 2 | +1.4% |
| up_streak_long | small | 1 | 0 |  | 0 |  |
| volume_quiet_long | main | 4 | 0 |  | 166 | +0.4% |
| volume_quiet_long | small | 1 | 0 |  | 73 | -0.1% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +2.6% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +3.9% |
| washout_long | main | 55 | 0 |  | 59 | +2.2% |
| washout_long | small | 0 | 0 |  | 3 | -6.7% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | JOYY | 1 | 86.32 | no news |  |  |
| bear_market_leader_long (main) | RAL | 1 | 79.769997 | no news |  |  |
| bear_market_leader_long (main) | SONO | 1 | 20.879999 | no news |  |  |
| bear_market_leader_long (small) | CHPT | 1 | 12.88 | no news |  |  |
| bear_market_leader_long (small) | PAYS | 1 | 16.549999 | no news |  |  |
| bear_rally_fade_short (main) | ASTS | -1 | 32.830002 | contract/deal | AT&T, T-Mobile, and Verizon Joint Venture Selects AST SpaceMobile as First Strategic Direct-to-Devic | filing_same |
| bear_rally_fade_short (main) | MLYS | -1 | 13.68 | fda/clinical | FDA Approves Mineralys Therapeutics' Lohypto™ (lorundrostat) for Adults with Hypertension Not Adequa |  |
| bear_rally_fade_short (small) | AMSF | -1 | 19.379999 | no news |  |  |
| close_location_long (main) | ARQT | 1 | 34.009998 | fda/clinical | Arcutis Submits Supplemental New Drug Application to the FDA for ZORYVE® (roflumilast) Foam 0.3% to  |  |
| close_location_long (main) | CPNG | 1 | 18.459999 | no news |  |  |
| close_location_long (main) | ESLT | 1 | 856.679993 | contract/deal | DoD contract $350K to ELBIT SYSTEMS OF AMERICA - NIGHT VISION LLC (Defense Logistics Agency) |  |
| close_location_long (main) | NHP | 1 | 17.190001 | no news |  |  |
| close_location_long (main) | RLAY | 1 | 25.370001 | no news |  |  |
| close_location_long (small) | ABX | 1 | 6.59 | filing/other news | Barrick Declares Force Majeure at Reko Diq Project in Pakistan |  |
| close_location_long (small) | ANGI | 1 | 5.59 | no news |  |  |
| close_location_long (small) | AVO | 1 | 11.21 | no news |  |  |
| close_location_long (small) | BGSI | 1 | 76.25 | no news |  |  |
| close_location_long (small) | BH | 1 | 428.649994 | no news |  |  |
| close_location_long (small) | BRVE | 1 | 37.18 | no news |  |  |
| close_location_long (small) | DSP | 1 | 10.35 | no news |  |  |
| close_location_long (small) | IMMR | 1 | 9.43 | no news |  |  |
| close_location_long (small) | LBTYK | 1 | 12.145 | no news |  |  |
| close_location_long (small) | LYNX | 1 | 17.49 | no news |  | sympathy |
| close_location_long (small) | MOBI | 1 | 18.629999 | no news |  |  |
| close_location_long (small) | MRAM | 1 | 13.98 | contract/deal | MRAM 8-K Item 1.01: Entry into a Material Definitive Agreement |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| ai/tech theme | 1 | -8.8% |
| analyst | 1 | +5.9% |
| contract/deal | 2 | +8.4% |
| earnings | 2 | +1.5% |
| fda/clinical | 2 | -12.8% |
| filing/other news | 8 | -3.3% |
| insider/stake | 1 | -1.9% |
| legal | 3 | -0.7% |
| m&a | 3 | -0.9% |
| no news | 66 | +0.1% |
| offering | 3 | +2.1% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 5 | -3.7% | +60.0% | -0.6% | -3.1% |
| bear_rally_fade_short | small | 8 | +2.9% | +75.0% | -1.2% | +4.1% |
| crash_drift_short | main | 3 | -6.7% | +66.7% | -1.4% | -5.3% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 7 | -0.5% | +57.1% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 3 | +4.8% | +66.7% | +0.2% | +4.6% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | main | 1 | -13.0% | +0.0% | +2.1% | -15.1% |
| lockup_short | small | 2 | -13.0% | +0.0% | -1.0% | -12.0% |
| new_low_capitulation_long | main | 2 | -19.2% | +0.0% | +0.6% | -19.8% |
| overnight_momentum_long | small | 8 | +12.7% | +75.0% | -0.4% | +13.1% |
| post_exdiv_rebound_long | main | 3 | +3.3% | +100.0% | -0.1% | +3.4% |
| pre_holiday_long | main | 210 | -0.3% | +43.8% | -0.3% | -0.0% |
| pre_holiday_long | small | 70 | -0.3% | +35.7% | -0.3% | -0.0% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| short_ratio_low_long | main | 8 | -1.1% | +25.0% | -0.1% | -1.0% |
| short_ratio_low_long | small | 23 | -6.2% | +13.0% | -0.2% | -6.0% |
| si_breakout_long | small | 3 | -5.5% | +33.3% | -0.6% | -4.9% |
| theme_laggard_long | main | 13 | -5.5% | +7.7% | -0.8% | -4.8% |
| theme_laggard_long | small | 2 | -5.6% | +0.0% | -1.0% | -4.7% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| ai/tech theme | 1 | -8.8% | 0% |
| analyst | 15 | -1.8% | 40% |
| buyback/dividend | 1 | +1.3% | 100% |
| contract/deal | 9 | +0.7% | 44% |
| earnings | 8 | +3.7% | 88% |
| fda/clinical | 4 | -6.2% | 25% |
| filing/other news | 34 | -1.7% | 29% |
| guidance | 3 | -1.0% | 33% |
| insider/stake | 4 | +0.0% | 25% |
| legal | 4 | -14.8% | 0% |
| m&a | 16 | -1.7% | 44% |
| no news | 283 | -0.5% | 41% |
| offering | 6 | +0.1% | 67% |
| reverse split | 1 | +29.4% | 100% |

## Contract/deal veto check (W2026-12-18-2, forward-only, research B155)
Closed live trades of the mover longs (follow_through_long, gap_hold_long, catalyst_8k_long), split by the signal day's news tag.

| index | trades | net/trade | win rate |
|---|---|---|---|
| vetoed (contract/deal) | 0 |  |  |
| kept | 7 | +4.4% | 57% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Two near-miss short signals. reverse_split_short small on RETO (ReTo Eco-Solutions announced a share consolidation): Alpaca hard to borrow, and RETO is NOT on tonight's IBKR borrow list, so it most likely can't be shorted, like VIVS on 7 Dec. short_into_rally_short main on TXG (10x Genomics, a director sale after a rally): easy to borrow, IBKR ~0.25%/yr, 1.7m shares. short_into_rally_short and foreign_ipo_short are new near misses on the research loop's watch list (FLEX, UTI and VVVV opened last week).
- MBX (gap_hold_long) fell to -10.3% on day 8, so the gap-and-hold's 10% stop is likely triggered. MEI (deadcat_short) recovered a little to -39.5%.
- Run note: the research loop's shared signals file landed mid-run tonight (its forward log was restarted after running out of memory on 21 Dec), and a null entry in the IBKR borrow list crashed the first run. Both are handled now (fix pushed to the PR 126 branch).
