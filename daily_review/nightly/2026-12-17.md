# Nightly strategy review: 2026-12-17

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +3.3% | QQQ +4.5% | IWM +2.5% | VIXY -9.4%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| gap_hold_long * (main) | WOLF | 1 | 29.58 | offering | WOLF 8-K Item 3.02: Unregistered Sales of Equity Securities | filing_same | None |  |  |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (4)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 4 | -42.7% | analyst |
| gap_hold_long * (main) | MBX | 2026-12-09 | 6 | +1.4% | offering |
| gap_hold_long * (main) | JBL | 2026-12-16 | 1 | +5.5% | earnings |
| reverse_split_short * (small) | CYPH | 2026-12-11 | 4 | -4.2% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -4.3% |
| activist_13d_long | small | 0 | 0 |  | 1 | -4.7% |
| bear_market_leader_long | main | 1 | 0 |  | 25 | -1.1% |
| bear_market_leader_long | small | 2 | 0 |  | 21 | +0.3% |
| bear_rally_fade_short | main | 2 | 0 |  | 5 | -3.4% |
| bear_rally_fade_short | small | 3 | 5 | +7.1% | 6 | -4.5% |
| close_location_long | main | 0 | 0 |  | 6 | +0.1% |
| close_location_long | small | 0 | 0 |  | 7 | +4.9% |
| close_spike_nonews_short | main | 1 | 0 |  | 1 | -1.1% |
| close_spike_nonews_short | small | 1 | 0 |  | 0 |  |
| coil_breakout_long | small | 0 | 0 |  | 1 | -1.0% |
| crash_drift_short | main | 0 | 0 |  | 9 | -5.6% |
| crash_drift_short | small | 0 | 0 |  | 1 | +7.4% |
| deadcat_short | main | 1 | 0 |  | 1 | -4.0% |
| dividend_month_long | main | 8 | 0 |  | 8 | +1.4% |
| dividend_month_long | small | 4 | 0 |  | 4 | +6.1% |
| dividend_stop_short | small | 0 | 0 |  | 1 | -0.4% |
| earnings_premium_long | main | 1 | 0 |  | 14 | +0.3% |
| earnings_premium_long | small | 2 | 0 |  | 5 | +2.2% |
| extension_short | small | 0 | 0 |  | 1 | +22.4% |
| first_new_high_long | small | 0 | 0 |  | 2 | +2.4% |
| follow_through_long | main | 53 | 0 |  | 0 |  |
| foreign_ipo_short | small | 0 | 0 |  | 1 | +7.4% |
| forward_split_long | main | 0 | 0 |  | 1 | +33.2% |
| gap_down_reclaim_long | main | 0 | 0 |  | 1 | +1.1% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +3.8% |
| gap_fail_short | small | 0 | 1 | +10.8% | 0 |  |
| gap_hold_long | small | 0 | 0 |  | 2 | -2.7% |
| high52_proximity_long | main | 0 | 0 |  | 9 | +0.0% |
| high52_proximity_long | small | 0 | 0 |  | 8 | -1.2% |
| industry_leadlag_long | main | 17 | 0 |  | 0 |  |
| industry_leadlag_long | small | 8 | 0 |  | 0 |  |
| industry_relative_dip_long | main | 3 | 0 |  | 0 |  |
| industry_relative_dip_long | small | 1 | 0 |  | 0 |  |
| intraday_reversal_long | main | 0 | 0 |  | 12 | +6.8% |
| intraday_reversal_long | small | 0 | 0 |  | 20 | +2.1% |
| ipo_base_breakout_long | main | 1 | 0 |  | 0 |  |
| ipo_base_breakout_long | small | 1 | 0 |  | 1 | +18.0% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | -11.8% |
| late_results_short | main | 0 | 0 |  | 3 | +3.9% |
| leader_pullback_long | main | 2 | 0 |  | 6 | +1.9% |
| leader_pullback_long | small | 2 | 0 |  | 1 | -12.8% |
| leader_shock_long | main | 0 | 2 | -2.3% | 1 | +2.2% |
| lev_etf_panic_long | main | 1 | 0 |  | 4 | +4.1% |
| lev_etf_panic_long | small | 0 | 0 |  | 2 | +6.2% |
| lev_etf_trend_dip_long | small | 0 | 0 |  | 1 | +5.8% |
| lockup_short | main | 0 | 0 |  | 3 | -4.2% |
| lockup_short | small | 0 | 1 | -14.4% | 3 | -5.7% |
| low_vol_long | main | 0 | 0 |  | 3 | -0.4% |
| low_vol_long | small | 0 | 0 |  | 1 | -2.7% |
| month_end_losers_long | main | 0 | 0 |  | 30 | +3.0% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +8.6% |
| new_low_capitulation_long | main | 0 | 0 |  | 8 | -3.1% |
| new_low_capitulation_long | small | 2 | 0 |  | 11 | +6.9% |
| newsless_reversal_long | main | 0 | 0 |  | 27 | +3.4% |
| newsless_reversal_long | small | 0 | 0 |  | 27 | +4.3% |
| overnight_momentum_long | main | 0 | 0 |  | 3 | -0.3% |
| overnight_momentum_long | small | 0 | 0 |  | 8 | +10.3% |
| post_exdiv_rebound_long | main | 1 | 0 |  | 18 | +1.3% |
| post_exdiv_rebound_long | small | 1 | 0 |  | 2 | -2.7% |
| pre_holiday_long | main | 0 | 30 | +1.0% | 0 |  |
| pre_holiday_long | small | 0 | 10 | +1.3% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 3 | -0.7% |
| reverse_split_short | main | 0 | 0 |  | 1 | -3.5% |
| short_capitulation_long | main | 1 | 0 |  | 18 | +1.5% |
| short_capitulation_long | small | 1 | 0 |  | 8 | +2.6% |
| short_into_rally_short | small | 2 | 0 |  | 0 |  |
| short_ratio_low_long | main | 0 | 0 |  | 14 | +0.4% |
| short_ratio_low_long | small | 0 | 0 |  | 44 | -2.0% |
| si_breakout_long | main | 0 | 0 |  | 5 | +2.6% |
| si_breakout_long | small | 0 | 2 | -9.3% | 1 | +6.2% |
| theme_laggard_long | main | 53 | 0 |  | 19 | +0.1% |
| theme_laggard_long | small | 17 | 0 |  | 5 | +0.4% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 14 | -0.1% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 18 | +1.7% |
| up_streak_long | main | 0 | 0 |  | 1 | +0.2% |
| volume_quiet_long | main | 1 | 0 |  | 46 | +0.1% |
| volume_quiet_long | small | 1 | 0 |  | 24 | +0.2% |
| washout_leaders_long | main | 7 | 0 |  | 0 |  |
| washout_leaders_long | small | 10 | 0 |  | 0 |  |
| washout_long | main | 9 | 0 |  | 36 | +2.0% |
| washout_long | small | 1 | 0 |  | 2 | -1.5% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | CDNA | 1 | 89.519997 | no news |  |  |
| bear_market_leader_long (small) | IMMR | 1 | 8.59 | insider/stake | IMMR filed SCHEDULE 13D/A (Irrevocable Larson Family Investment Trust) |  |
| bear_market_leader_long (small) | ZIP | 1 | 7.07 | filing/other news | ZipRecruiter Releases Data on Port Crane Operator Compensation |  |
| bear_rally_fade_short (main) | BXMT | -1 | 10.95 | filing/other news | BXMT Chief Financial Officer URBASZEK MARCIN sold 854 shares at about $10.37 |  |
| bear_rally_fade_short (main) | ONTO | -1 | 194.259995 | filing/other news | ONTO filed 8-K |  |
| bear_rally_fade_short (small) | DFH | -1 | 7.19 | no news |  |  |
| bear_rally_fade_short (small) | KYTX | -1 | 6.28 | no news |  | sympathy |
| bear_rally_fade_short (small) | TTI | -1 | 5.64 | no news |  |  |
| close_spike_nonews_short (main) | WOLF | -1 | 29.58 | offering | WOLF 8-K Item 3.02: Unregistered Sales of Equity Securities | filing_same |
| close_spike_nonews_short (small) | IA | -1 | 26.01 | earnings | Innovative Aerosystems Reports Fourth Quarter and Full-Year Fiscal 2026 Results | filing_same |
| deadcat_short (main) | BIRK | -1 | 26.07 | legal | Birkenstock Holding plc (BIRK) Securities Investigation Notice - Levi & Korsinsky |  |
| dividend_month_long (main) | CP | 1 | 87.980003 | no news |  |  |
| dividend_month_long (main) | ELS | 1 | 61.310001 | no news |  |  |
| dividend_month_long (main) | FLS | 1 | 81.519997 | m&a | FLSmidth to Acquire Transcale Technologies |  |
| dividend_month_long (main) | JCI | 1 | 140.509995 | analyst | BNP Paribas Adjusts Price Target on Johnson Controls International |  |
| dividend_month_long (main) | MDT | 1 | 93.389999 | filing/other news | Medtronic expands coronary and peripheral calcium management portfolio with investment in Spectrumed |  |
| dividend_month_long (main) | RL | 1 | 375.98999 | no news |  |  |
| dividend_month_long (main) | VMI | 1 | 404.269989 | no news |  |  |
| dividend_month_long (main) | WKC | 1 | 35.48 | no news |  |  |
| dividend_month_long (small) | ALRS | 1 | 29.059999 | no news |  |  |
| dividend_month_long (small) | NRC | 1 | 25.655001 | no news |  |  |
| dividend_month_long (small) | SYBT | 1 | 65.379997 | no news |  |  |
| dividend_month_long (small) | TOWN | 1 | 31.200001 | no news |  |  |
| earnings_premium_long (main) | DAL | 1 | 80.110001 | filing/other news | Delta Air Lines Named Industry Leader in 2026 ACSI Rankings |  |
| earnings_premium_long (small) | ODC | 1 | 71.5 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 2 | +4.3% |
| contract/deal | 3 | +0.5% |
| earnings | 1 | +8.3% |
| filing/other news | 6 | +1.6% |
| insider/stake | 1 | +5.2% |
| m&a | 4 | +2.0% |
| no news | 34 | +0.3% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 3 | -6.1% | +66.7% | -0.6% | -5.5% |
| bear_rally_fade_short | small | 5 | +7.1% | +100.0% | -1.2% | +8.3% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 2 | +9.6% | +100.0% | -1.3% | +11.0% |
| leader_shock_long | main | 6 | -1.1% | +50.0% | -0.3% | -0.9% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| lockup_short | small | 1 | -14.4% | +0.0% | -1.0% | -13.4% |
| pre_holiday_long | main | 150 | -0.6% | +40.7% | -0.3% | -0.3% |
| pre_holiday_long | small | 50 | -0.5% | +32.0% | -0.3% | -0.2% |
| reverse_split_short | small | 2 | +15.1% | +100.0% | +8.3% | +6.8% |
| si_breakout_long | small | 2 | -9.3% | +0.0% | -0.6% | -8.7% |
| theme_laggard_long | main | 5 | -9.6% | +0.0% | -0.8% | -8.9% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 12 | -1.9% | 42% |
| contract/deal | 6 | -1.1% | 33% |
| earnings | 3 | +5.1% | 67% |
| fda/clinical | 2 | +0.3% | 50% |
| filing/other news | 19 | -1.2% | 37% |
| guidance | 1 | -2.2% | 0% |
| insider/stake | 2 | +1.5% | 50% |
| m&a | 12 | -2.7% | 42% |
| no news | 178 | -0.7% | 39% |
| offering | 2 | -4.5% | 50% |
| reverse split | 1 | +29.4% | 100% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- **Squeeze hit a near-miss short:** deadcat_short small on MEI (Methode Electronics) is -42.7% after 4 days. The news explains it: Methode agreed to sell its Hetronic business to Allgon for about $100m and declared a dividend. A company-specific asset sale landed on a stock the rule treated as a dead-cat bounce. This idea has no stop (the backtest's worst fall was 38%), so it rides the full 10-day hold. It's a live example of the short-side tail risk the bar-to-beat re-run flagged, and a case for the "skip on M&A or asset-sale news" filter proposed on 12 Dec.
- Near-miss signal: gap_hold_long main on WOLF (Wolfspeed, $29.58). It gapped and held on a $600m strategic collaboration with Micron. The same day's 8-K 3.02 (unregistered share sale) is likely Micron's investment, which is why the tagger chose "offering". The real catalyst is the deal.
- JBL (gap_hold_long, yesterday's signal) +5.5% on day 1. CYPH reverse_split_short turned to -4.2%. A big up day for the market (SPY +3.3%, QQQ +4.5%, VIXY -9.4%) hurt all the shorts.
