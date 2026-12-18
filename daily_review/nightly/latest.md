# Nightly strategy review: 2026-12-18

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +1.5% | QQQ +1.6% | IWM +0.7% | VIXY -5.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (1)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| reverse_split_short * (small) | CYPH | 2026-12-11 | 5 | -7.3% | no news |  |

## Open trades, marked at today's close (4)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 5 | -50.0% | analyst |
| gap_hold_long * (main) | MBX | 2026-12-09 | 7 | -1.0% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 2 | +7.2% | earnings |
| gap_hold_long * (main) | WOLF | 2026-12-17 | 1 | +4.7% | offering |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -5.4% |
| activist_13d_long | small | 0 | 0 |  | 1 | -5.9% |
| bear_market_leader_long | main | 2 | 0 |  | 27 | +0.1% |
| bear_market_leader_long | small | 11 | 0 |  | 23 | +0.7% |
| bear_rally_fade_short | main | 5 | 1 | -6.0% | 6 | -2.8% |
| bear_rally_fade_short | small | 2 | 2 | -3.5% | 7 | -2.6% |
| cash_runway_short | small | 0 | 0 |  | 2 | -16.6% |
| close_location_long | main | 0 | 0 |  | 6 | +0.8% |
| close_location_long | small | 0 | 0 |  | 7 | +4.8% |
| close_spike_nonews_short | main | 0 | 0 |  | 2 | -3.6% |
| close_spike_nonews_short | small | 0 | 0 |  | 1 | -4.7% |
| coil_breakout_long | main | 1 | 0 |  | 0 |  |
| coil_breakout_long | small | 2 | 0 |  | 1 | -0.8% |
| crash_drift_short | main | 0 | 1 | -57.1% | 8 | +0.2% |
| crash_drift_short | small | 0 | 0 |  | 1 | +8.5% |
| deadcat_short | main | 0 | 1 | -5.0% | 1 | -0.7% |
| dividend_month_long | main | 6 | 0 |  | 16 | +1.3% |
| dividend_month_long | small | 2 | 0 |  | 8 | +3.6% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -1.7% |
| earn_second_leg_long | main | 1 | 0 |  | 0 |  |
| earnings_acceleration_long | main | 1 | 0 |  | 0 |  |
| earnings_premium_long | main | 0 | 0 |  | 15 | +0.6% |
| earnings_premium_long | small | 0 | 0 |  | 7 | -2.8% |
| extension_short | small | 0 | 0 |  | 1 | +32.9% |
| first_new_high_long | main | 2 | 0 |  | 0 |  |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.2% |
| follow_through_long | main | 11 | 0 |  | 53 | +3.2% |
| foreign_ipo_short | small | 0 | 0 |  | 1 | +9.8% |
| forward_split_long | main | 0 | 0 |  | 1 | +31.9% |
| gap_down_reclaim_long | main | 0 | 0 |  | 1 | -12.2% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +4.5% |
| gap_hold_long | small | 0 | 0 |  | 2 | -2.0% |
| high52_proximity_long | main | 0 | 0 |  | 8 | -0.2% |
| high52_proximity_long | small | 0 | 0 |  | 8 | +0.4% |
| industry_leadlag_long | main | 0 | 0 |  | 17 | +2.9% |
| industry_leadlag_long | small | 0 | 0 |  | 8 | +4.2% |
| industry_relative_dip_long | main | 7 | 0 |  | 3 | +0.3% |
| industry_relative_dip_long | small | 1 | 0 |  | 1 | +3.9% |
| intraday_reversal_long | main | 0 | 0 |  | 12 | +12.8% |
| intraday_reversal_long | small | 0 | 0 |  | 21 | +3.2% |
| ipo_base_breakout_long | main | 2 | 0 |  | 1 | +0.5% |
| ipo_base_breakout_long | small | 2 | 0 |  | 2 | +3.9% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | +5.3% |
| late_results_short | main | 2 | 0 |  | 3 | +8.0% |
| leader_pullback_long | main | 3 | 0 |  | 8 | +2.4% |
| leader_pullback_long | small | 2 | 0 |  | 3 | -0.8% |
| leader_shock_long | main | 1 | 1 | +3.2% | 0 |  |
| lev_etf_panic_long | main | 0 | 0 |  | 5 | +5.1% |
| lev_etf_panic_long | small | 0 | 0 |  | 2 | +11.5% |
| lev_etf_trend_dip_long | small | 0 | 1 | +6.3% | 0 |  |
| lockup_short | main | 0 | 0 |  | 3 | -7.5% |
| lockup_short | small | 0 | 1 | -11.6% | 2 | -12.6% |
| low_vol_long | main | 0 | 0 |  | 6 | -0.6% |
| low_vol_long | small | 0 | 0 |  | 2 | -1.3% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +1.3% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +2.6% |
| new_low_capitulation_long | main | 0 | 0 |  | 8 | -2.7% |
| new_low_capitulation_long | small | 2 | 0 |  | 13 | +5.3% |
| newsless_reversal_long | main | 0 | 0 |  | 27 | +5.1% |
| newsless_reversal_long | small | 0 | 0 |  | 27 | +5.6% |
| overnight_momentum_long | main | 0 | 0 |  | 3 | +0.1% |
| overnight_momentum_long | small | 0 | 0 |  | 8 | +14.8% |
| post_exdiv_rebound_long | main | 0 | 0 |  | 19 | +2.1% |
| post_exdiv_rebound_long | small | 0 | 0 |  | 3 | -1.3% |
| pre_holiday_long | main | 0 | 30 | +0.9% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.2% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 3 | +2.1% |
| revenue_surprise_long | main | 1 | 0 |  | 2 | +2.1% |
| revenue_surprise_long | small | 0 | 0 |  | 1 | -4.3% |
| reverse_split_short | main | 0 | 0 |  | 1 | -6.4% |
| short_capitulation_long | main | 0 | 0 |  | 19 | +1.4% |
| short_capitulation_long | small | 1 | 0 |  | 9 | +1.9% |
| short_into_rally_short | main | 2 | 0 |  | 0 |  |
| short_into_rally_short | small | 0 | 0 |  | 1 | +1.5% |
| short_ratio_low_long | main | 0 | 0 |  | 14 | +1.8% |
| short_ratio_low_long | small | 0 | 0 |  | 44 | -2.1% |
| si_breakout_long | main | 3 | 0 |  | 5 | +1.5% |
| si_breakout_long | small | 0 | 0 |  | 1 | +1.4% |
| sue_drift_long | main | 0 | 0 |  | 1 | +1.4% |
| theme_laggard_long | main | 29 | 8 | -3.0% | 64 | +3.8% |
| theme_laggard_long | small | 11 | 2 | -5.6% | 20 | +2.8% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 12 | +1.3% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 18 | -0.0% |
| up_streak_long | main | 1 | 0 |  | 1 | -0.6% |
| volume_quiet_long | main | 117 | 0 |  | 49 | +0.7% |
| volume_quiet_long | small | 48 | 0 |  | 25 | +0.0% |
| washout_leaders_long | main | 0 | 0 |  | 7 | +2.3% |
| washout_leaders_long | small | 0 | 0 |  | 10 | +2.7% |
| washout_long | main | 17 | 0 |  | 45 | +3.4% |
| washout_long | small | 0 | 0 |  | 3 | -5.1% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | AZTA | 1 | 50.139999 | no news |  |  |
| bear_market_leader_long (main) | LIFE | 1 | 45.060001 | no news |  |  |
| bear_market_leader_long (small) | BMBL | 1 | 6.03 | no news |  |  |
| bear_market_leader_long (small) | CHT | 1 | 52.400002 | no news |  |  |
| bear_market_leader_long (small) | CLMB | 1 | 46.889999 | no news |  |  |
| bear_market_leader_long (small) | CRCT | 1 | 10.51 | no news |  |  |
| bear_market_leader_long (small) | IRWD | 1 | 6.28 | no news |  |  |
| bear_market_leader_long (small) | LILA | 1 | 10.49 | buyback/dividend | LIBERTY LATIN AMERICA ANNOUNCES NEW $100 MILLION SHARE BUYBACK PROGRAM AMID ACTIVE REPURCHASES |  |
| bear_market_leader_long (small) | LILAK | 1 | 10.45 | no news |  |  |
| bear_market_leader_long (small) | OSPN | 1 | 26.9 | no news |  |  |
| bear_market_leader_long (small) | PUBM | 1 | 24.209999 | analyst | B. Riley Adjusts PubMatic Price Target to $28 From $24, Maintains Buy Rating |  |
| bear_market_leader_long (small) | RCEL | 1 | 18.719999 | no news |  |  |
| bear_market_leader_long (small) | SBGI | 1 | 17.389999 | contract/deal | Sinclair and Gray Media Announce Television Station Exchange Agreement |  |
| bear_rally_fade_short (main) | DAN | -1 | 20.950001 | analyst | AlphaValue/Baader Europe Downgrades Danieli & C. Officine Meccaniche S.p.A. |  |
| bear_rally_fade_short (main) | LUMN | -1 | 5.3 | filing/other news | Lumen Technologies Directed by Task Force to Mitigate Illegal Robocalls |  |
| bear_rally_fade_short (main) | NNE | -1 | 8.04 | ai/tech theme | NANO Nuclear Energy Issues Chairman's Letter to Stockholders |  |
| bear_rally_fade_short (main) | OKLO | -1 | 21.889999 | no news |  |  |
| bear_rally_fade_short (main) | VOYG | -1 | 22.92 | analyst | Morgan Stanley Adjusts Voyager Technologies Price Target to $31 from $36 | filing_same |
| bear_rally_fade_short (small) | ALIT | -1 | 10.9 | no news |  |  |
| bear_rally_fade_short (small) | SPIR | -1 | 8.31 | no news |  | filing_lag |
| coil_breakout_long (main) | CCL | 1 | 31.25 | earnings | CARNIVAL CORPORATION OUTPERFORMS GUIDANCE, DELIVERING BEST EVER FULL YEAR REVENUES, NET YIELDS AND A |  |
| coil_breakout_long (small) | AVO | 1 | 11.65 | earnings | Mission Produce® Announces Fiscal 2026 Fourth Quarter and Full Year Financial Results |  |
| coil_breakout_long (small) | TBI | 1 | 12.48 | no news |  |  |
| dividend_month_long (main) | BTI | 1 | 56.66 | no news |  |  |
| dividend_month_long (main) | CM | 1 | 103.029999 | analyst | National Bank Upgrades CIBC to Outperform |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 2 | -5.0% |
| buyback/dividend | 1 | -2.6% |
| contract/deal | 1 | -3.6% |
| earnings | 3 | +1.4% |
| filing/other news | 7 | -1.3% |
| guidance | 2 | -0.4% |
| insider/stake | 1 | -1.0% |
| legal | 1 | -57.1% |
| m&a | 1 | +7.2% |
| no news | 38 | -0.5% |
| offering | 1 | +3.2% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 4 | -6.1% | +50.0% | -0.6% | -5.5% |
| bear_rally_fade_short | small | 7 | +4.0% | +85.7% | -1.2% | +5.3% |
| crash_drift_short | main | 1 | -57.1% | +0.0% | -1.4% | -55.8% |
| deadcat_short | main | 1 | -5.0% | +0.0% | -0.6% | -4.4% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 7 | -0.5% | +57.1% | -0.3% | -0.3% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lev_etf_trend_dip_long | small | 1 | +6.3% | +100.0% | +1.6% | +4.7% |
| lockup_short | small | 2 | -13.0% | +0.0% | -1.0% | -12.0% |
| pre_holiday_long | main | 180 | -0.3% | +43.3% | -0.3% | -0.0% |
| pre_holiday_long | small | 60 | -0.4% | +33.3% | -0.3% | -0.1% |
| reverse_split_short | small | 3 | +7.7% | +66.7% | +8.3% | -0.6% |
| si_breakout_long | small | 2 | -9.3% | +0.0% | -0.6% | -8.7% |
| theme_laggard_long | main | 13 | -5.5% | +7.7% | -0.8% | -4.8% |
| theme_laggard_long | small | 2 | -5.6% | +0.0% | -1.0% | -4.7% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 14 | -2.4% | 36% |
| buyback/dividend | 1 | -2.6% | 0% |
| contract/deal | 7 | -1.4% | 29% |
| earnings | 6 | +3.3% | 83% |
| fda/clinical | 2 | +0.3% | 50% |
| filing/other news | 26 | -1.2% | 31% |
| guidance | 3 | -1.0% | 33% |
| insider/stake | 3 | +0.7% | 33% |
| legal | 1 | -57.1% | 0% |
| m&a | 13 | -1.9% | 46% |
| no news | 217 | -0.7% | 41% |
| offering | 3 | -1.9% | 67% |
| reverse split | 1 | +29.4% | 100% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Third near-miss trade closed: reverse_split_short small on CYPH, -7.3% after 5 days with no news. It was +8.3% on day 2, then the market's two-day rally (SPY +3.3% then +1.5%) took it away. The reverse-split short is now 3 closed trades: RC +29.4%, VIVS +0.9% (likely a loss at its real borrow fee) and CYPH -7.3%. That averages +7.7%, which is far too few trades to judge.
- MEI (deadcat_short) is now -50% on day 5 of 10, after the Hetronic asset-sale news. It's the largest open loss of any near miss.
- The gap-and-hold longs are working in the rally: JBL +7.2%, WOLF +4.7%. MBX is -1.0% on day 7 of 20.
