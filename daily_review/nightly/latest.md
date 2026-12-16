# Nightly strategy review: 2026-12-16

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +1.1% | QQQ +2.0% | IWM +0.8% | VIXY -3.7%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| gap_hold_long * (main) | JBL | 1 | 287.420013 | earnings | Jabil Posts First Quarter Results | filing_same | None |  |  |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (3)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 3 | -3.8% | analyst |
| gap_hold_long * (main) | MBX | 2026-12-09 | 5 | +4.8% | offering |
| reverse_split_short * (small) | CYPH | 2026-12-11 | 3 | +7.8% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -4.4% |
| activist_13d_long | small | 0 | 0 |  | 1 | -10.8% |
| bear_market_leader_long | main | 4 | 0 |  | 21 | -1.8% |
| bear_market_leader_long | small | 1 | 0 |  | 20 | -1.2% |
| bear_rally_fade_short | main | 2 | 2 | +6.4% | 3 | +1.2% |
| bear_rally_fade_short | small | 0 | 0 |  | 11 | +3.2% |
| close_location_long | main | 0 | 0 |  | 6 | -1.5% |
| close_location_long | small | 0 | 0 |  | 7 | +2.2% |
| close_spike_nonews_short | main | 1 | 0 |  | 0 |  |
| coil_breakout_long | small | 0 | 0 |  | 1 | -1.0% |
| crash_drift_short | main | 0 | 0 |  | 9 | -0.5% |
| crash_drift_short | small | 0 | 0 |  | 1 | +20.1% |
| deadcat_short | main | 0 | 0 |  | 1 | -4.6% |
| dividend_month_long | main | 3 | 0 |  | 5 | -0.3% |
| dividend_month_long | small | 2 | 0 |  | 2 | +1.8% |
| dividend_stop_short | small | 0 | 0 |  | 1 | +4.9% |
| earnings_premium_long | main | 3 | 0 |  | 11 | -1.5% |
| earnings_premium_long | small | 2 | 0 |  | 3 | -1.5% |
| extension_short | small | 0 | 0 |  | 1 | +20.6% |
| first_new_high_long | small | 0 | 0 |  | 2 | +4.1% |
| foreign_ipo_short | small | 1 | 0 |  | 0 |  |
| forward_split_long | main | 0 | 0 |  | 1 | +16.9% |
| gap_down_reclaim_long | main | 1 | 0 |  | 0 |  |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | -0.3% |
| gap_fail_short | small | 0 | 0 |  | 1 | +9.8% |
| gap_hold_long | small | 1 | 0 |  | 1 | -6.4% |
| high52_proximity_long | main | 0 | 0 |  | 8 | -1.0% |
| high52_proximity_long | small | 0 | 0 |  | 8 | -1.7% |
| intraday_reversal_long | main | 0 | 0 |  | 12 | -0.6% |
| intraday_reversal_long | small | 0 | 0 |  | 20 | -2.9% |
| ipo_base_breakout_long | small | 0 | 0 |  | 1 | +4.1% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | -2.0% |
| late_results_short | main | 0 | 0 |  | 3 | +7.0% |
| leader_pullback_long | main | 3 | 0 |  | 3 | +3.7% |
| leader_pullback_long | small | 0 | 0 |  | 1 | -13.4% |
| leader_shock_long | main | 0 | 1 | +9.3% | 3 | -2.8% |
| lev_etf_panic_long | main | 4 | 0 |  | 0 |  |
| lev_etf_panic_long | small | 2 | 0 |  | 0 |  |
| lev_etf_trend_dip_long | small | 0 | 0 |  | 1 | +3.2% |
| lockup_short | main | 0 | 0 |  | 3 | -1.6% |
| lockup_short | small | 1 | 0 |  | 3 | -3.0% |
| low_vol_long | main | 0 | 0 |  | 3 | -0.7% |
| low_vol_long | small | 0 | 0 |  | 1 | -2.7% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +0.2% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +0.3% |
| new_low_capitulation_long | main | 0 | 0 |  | 8 | -6.3% |
| new_low_capitulation_long | small | 2 | 0 |  | 9 | +1.0% |
| newsless_reversal_long | main | 0 | 0 |  | 27 | -0.6% |
| newsless_reversal_long | small | 0 | 0 |  | 27 | -1.3% |
| overnight_momentum_long | main | 0 | 0 |  | 3 | +0.5% |
| overnight_momentum_long | small | 0 | 0 |  | 8 | +3.2% |
| post_exdiv_rebound_long | main | 1 | 0 |  | 17 | +0.2% |
| post_exdiv_rebound_long | small | 0 | 0 |  | 2 | -1.9% |
| pre_holiday_long | main | 0 | 30 | +0.8% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.7% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 3 | -3.1% |
| reverse_split_short | main | 0 | 0 |  | 1 | +8.4% |
| short_capitulation_long | main | 4 | 0 |  | 17 | -2.1% |
| short_capitulation_long | small | 6 | 0 |  | 3 | +0.0% |
| short_ratio_low_long | main | 0 | 0 |  | 14 | -1.4% |
| short_ratio_low_long | small | 0 | 0 |  | 44 | -4.6% |
| si_breakout_long | main | 2 | 0 |  | 3 | +4.3% |
| si_breakout_long | small | 0 | 0 |  | 3 | -4.3% |
| theme_laggard_long | main | 10 | 5 | -9.6% | 9 | -4.4% |
| theme_laggard_long | small | 2 | 0 |  | 3 | -2.9% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 18 | +0.9% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 17 | -1.4% |
| up_streak_long | main | 1 | 0 |  | 0 |  |
| volume_quiet_long | main | 6 | 0 |  | 41 | -2.0% |
| volume_quiet_long | small | 3 | 0 |  | 21 | -1.7% |
| washout_long | main | 4 | 0 |  | 32 | -0.8% |
| washout_long | small | 2 | 0 |  | 0 |  |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | ALKS | 1 | 67.910004 | fda/clinical | Alkermes Announces Positive Topline Results From Vibrance-3 Phase 2 Study of Alixorexton in Patients | filing_same |
| bear_market_leader_long (main) | HAE | 1 | 131.070007 | no news |  |  |
| bear_market_leader_long (main) | ORKA | 1 | 121.75 | offering | Oruka Therapeutics Announces Pricing of Upsized $800 Million Underwritten Public Offering | filing_same |
| bear_market_leader_long (main) | PVLA | 1 | 181.199997 | no news |  |  |
| bear_market_leader_long (small) | WOR | 1 | 64.949997 | earnings | Worthington Enterprises Reports Second Quarter Fiscal 2027 Results | filing_same |
| bear_rally_fade_short (main) | EXK | -1 | 7.79 | m&a | First Majestic Announces Acquisition of Endeavour Silver to Create the Leading Primary Silver Produc | filing_same |
| bear_rally_fade_short (main) | JBL | -1 | 287.420013 | earnings | Jabil Posts First Quarter Results | filing_same |
| close_spike_nonews_short (main) | ALKS | -1 | 67.910004 | fda/clinical | Alkermes Announces Positive Topline Results From Vibrance-3 Phase 2 Study of Alixorexton in Patients | filing_same |
| dividend_month_long (main) | CINF | 1 | 172.619995 | no news |  |  |
| dividend_month_long (main) | INVH | 1 | 27.1 | no news |  |  |
| dividend_month_long (main) | LAMR | 1 | 148.830002 | no news |  |  |
| dividend_month_long (small) | GTY | 1 | 27.77 | no news |  |  |
| dividend_month_long (small) | SHIP | 1 | 15.05 | no news |  |  |
| earnings_premium_long (main) | APLD | 1 | 11.0 | analyst | Wells Fargo Adjusts Applied Digital Price Target to $18 |  |
| earnings_premium_long (main) | LEVI | 1 | 21.469999 | filing/other news | LEVI filed 8-K/A |  |
| earnings_premium_long (main) | PEP | 1 | 136.100006 | contract/deal | FC Barcelona and Gatorade Announce New Global Partnership |  |
| earnings_premium_long (small) | ANGO | 1 | 11.91 | no news |  |  |
| earnings_premium_long (small) | HELE | 1 | 32.139999 | no news |  |  |
| foreign_ipo_short (small) | VVVV | -1 | 17.82 | filing/other news | vVARDIS Reaches Significant Milestone, Treating More Than 5 Million Teeth with Curodont® in the U.S. |  |
| gap_down_reclaim_long (main) | PRAX | 1 | 355.350006 | fda/clinical | Praxis Precision Medicines Provides Regulatory and Clinical Update |  |
| gap_hold_long (small) | WOR | 1 | 64.949997 | earnings | Worthington Enterprises Reports Second Quarter Fiscal 2027 Results | filing_same |
| leader_pullback_long (main) | AMRX | 1 | 21.0 | filing/other news | Amneal Pharmaceuticals Recalls Dexmethylphenidate Hydrochloride Extended-Release Capsules |  |
| leader_pullback_long (main) | CERT | 1 | 10.89 | analyst | Barclays Upgrades Certara to Overweight |  |
| leader_pullback_long (main) | CRL | 1 | 338.76001 | guidance | Deutsche Bank Raises Price Target for Charles River Laboratories |  |
| lev_etf_panic_long (main) | DPST | 1 | 69.209999 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 3 | -6.7% |
| earnings | 1 | +11.5% |
| filing/other news | 3 | -1.8% |
| insider/stake | 1 | -2.2% |
| m&a | 1 | +2.6% |
| no news | 37 | +0.4% |
| offering | 2 | -4.5% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 3 | -6.1% | +66.7% | -0.6% | -5.5% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 1 | +8.5% | +100.0% | -1.3% | +9.8% |
| leader_shock_long | main | 4 | -0.6% | +50.0% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| pre_holiday_long | main | 120 | -1.0% | +36.7% | -0.3% | -0.7% |
| pre_holiday_long | small | 40 | -0.9% | +22.5% | -0.3% | -0.6% |
| reverse_split_short | small | 2 | +15.1% | +100.0% | +8.3% | +6.8% |
| theme_laggard_long | main | 5 | -9.6% | +0.0% | -0.8% | -8.9% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 10 | -3.2% | 30% |
| contract/deal | 3 | -2.6% | 0% |
| earnings | 2 | +3.5% | 50% |
| fda/clinical | 2 | +0.3% | 50% |
| filing/other news | 13 | -2.4% | 23% |
| guidance | 1 | -2.2% | 0% |
| insider/stake | 1 | -2.2% | 0% |
| m&a | 8 | -5.0% | 38% |
| no news | 144 | -0.9% | 35% |
| offering | 2 | -4.5% | 50% |
| reverse split | 1 | +29.4% | 100% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Near-miss signal: gap_hold_long main on JBL (Jabil, $287). It gapped up on its first-quarter results and held the gain to the close. An earnings gap in a large, liquid stock is the cleanest kind of setup for this idea. It's a long, so no borrow is needed.
- Open: CYPH +7.8% (reverse_split_short), MBX +4.8% (gap_hold_long, day 5 of 20), MEI -3.8% (deadcat_short).
- A rebound day after three down days (SPY +1.1%, QQQ +2.0%, VIXY -3.7%).
