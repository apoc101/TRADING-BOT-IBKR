# Nightly strategy review: 2026-12-14

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -1.1% | QQQ -1.4% | IWM -0.9% | VIXY +2.3%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (1)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| reverse_split_short * (small) | VIVS | 2026-12-07 | 5 | +0.9% | no news |  |

## Open trades, marked at today's close (4)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 1 | -1.7% | analyst |
| gap_hold_long * (main) | MBX | 2026-12-09 | 3 | +0.8% | offering |
| reverse_split_short * (small) | RC | 2026-12-08 | 4 | +25.7% | reverse split |
| reverse_split_short * (small) | CYPH | 2026-12-11 | 1 | +6.3% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -0.6% |
| activist_13d_long | small | 0 | 0 |  | 1 | -6.5% |
| bear_market_leader_long | main | 3 | 0 |  | 15 | -2.7% |
| bear_market_leader_long | small | 3 | 0 |  | 14 | -2.0% |
| bear_rally_fade_short | main | 1 | 1 | -31.1% | 3 | +2.5% |
| bear_rally_fade_short | small | 1 | 0 |  | 7 | +3.0% |
| close_location_long | main | 6 | 0 |  | 0 |  |
| close_location_long | small | 7 | 0 |  | 0 |  |
| coil_breakout_long | small | 1 | 0 |  | 0 |  |
| crash_drift_short | main | 0 | 0 |  | 8 | -0.6% |
| crash_drift_short | small | 0 | 0 |  | 1 | +20.4% |
| deadcat_short | main | 0 | 0 |  | 1 | -4.6% |
| dividend_month_long | main | 3 | 0 |  | 0 |  |
| dividend_stop_short | small | 1 | 0 |  | 0 |  |
| earnings_premium_long | main | 2 | 0 |  | 6 | -1.4% |
| earnings_premium_long | small | 1 | 0 |  | 1 | +0.1% |
| first_new_high_long | small | 1 | 0 |  | 1 | +5.3% |
| forward_split_long | main | 0 | 0 |  | 1 | +6.2% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +4.8% |
| gap_fail_short | main | 0 | 1 | -31.1% | 0 |  |
| gap_fail_short | small | 0 | 0 |  | 1 | +8.6% |
| gap_hold_long | small | 0 | 0 |  | 1 | -4.6% |
| high52_proximity_long | main | 9 | 0 |  | 0 |  |
| high52_proximity_long | small | 8 | 0 |  | 0 |  |
| intraday_reversal_long | main | 12 | 0 |  | 0 |  |
| intraday_reversal_long | small | 20 | 0 |  | 0 |  |
| ipo_base_breakout_long | small | 1 | 0 |  | 0 |  |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | -3.1% |
| late_results_short | main | 1 | 0 |  | 2 | +8.8% |
| leader_pullback_long | main | 1 | 0 |  | 2 | +0.2% |
| leader_pullback_long | small | 0 | 0 |  | 1 | -12.6% |
| leader_shock_long | main | 0 | 2 | -0.2% | 5 | -2.4% |
| lev_etf_panic_long | main | 0 | 1 | -10.8% | 1 | -4.5% |
| lev_etf_trend_dip_long | main | 0 | 0 |  | 1 | -5.4% |
| lockup_short | main | 0 | 0 |  | 3 | -1.4% |
| lockup_short | small | 0 | 0 |  | 2 | -4.9% |
| low_vol_long | main | 3 | 0 |  | 0 |  |
| low_vol_long | small | 1 | 0 |  | 0 |  |
| month_end_losers_long | main | 0 | 0 |  | 28 | -2.2% |
| month_end_losers_long | small | 0 | 0 |  | 10 | +0.4% |
| new_low_capitulation_long | main | 0 | 0 |  | 8 | -5.1% |
| new_low_capitulation_long | small | 4 | 0 |  | 5 | -0.4% |
| newsless_reversal_long | main | 27 | 0 |  | 0 |  |
| newsless_reversal_long | small | 27 | 0 |  | 0 |  |
| overnight_momentum_long | main | 3 | 0 |  | 0 |  |
| overnight_momentum_long | small | 8 | 0 |  | 0 |  |
| post_exdiv_rebound_long | main | 3 | 0 |  | 0 |  |
| pre_holiday_long | main | 0 | 30 | -2.4% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -2.0% | 0 |  |
| quiet_period_long | small | 1 | 0 |  | 2 | +0.2% |
| reverse_split_short | main | 0 | 0 |  | 1 | +6.6% |
| short_capitulation_long | main | 6 | 0 |  | 6 | -7.1% |
| short_capitulation_long | small | 3 | 0 |  | 1 | +2.1% |
| short_into_rally_short | small | 1 | 0 |  | 0 |  |
| short_ratio_low_long | main | 6 | 0 |  | 8 | -2.8% |
| short_ratio_low_long | small | 21 | 0 |  | 23 | -6.0% |
| si_breakout_long | main | 1 | 0 |  | 0 |  |
| si_breakout_long | small | 1 | 0 |  | 2 | -7.2% |
| theme_laggard_long | main | 0 | 0 |  | 13 | -7.7% |
| theme_laggard_long | small | 0 | 0 |  | 2 | -3.1% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 21 | -1.7% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 17 | -2.1% |
| volume_quiet_long | main | 2 | 0 |  | 38 | -1.7% |
| volume_quiet_long | small | 1 | 0 |  | 19 | -0.9% |
| washout_long | main | 2 | 0 |  | 28 | -1.2% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | RYTM | 1 | 127.75 | no news |  |  |
| bear_market_leader_long (main) | VSTS | 1 | 16.719999 | insider/stake | VSTS  Goetz William bought 1,574 shares at about $15.86 |  |
| bear_market_leader_long (main) | YUM | 1 | 170.5 | analyst | Wells Fargo Adjusts Price Target on Yum! Brands to $185 From $175 |  |
| bear_market_leader_long (small) | MICC | 1 | 20.57 | no news |  |  |
| bear_market_leader_long (small) | PERI | 1 | 11.68 | m&a | Perion Announces Expiration of “Go-Shop” Period Under Merger Agreement with Affle |  |
| bear_market_leader_long (small) | XRN | 1 | 37.310001 | no news |  |  |
| bear_rally_fade_short (main) | BHF | -1 | 29.49 | analyst | Brighthouse Financial Announces CFO Transition and Reinitiation of Sale Process |  |
| bear_rally_fade_short (small) | PSQL | -1 | 6.24 | no news |  | other |
| close_location_long (main) | AXGN | 1 | 62.82 | no news |  |  |
| close_location_long (main) | BATRK | 1 | 57.68 | no news |  |  |
| close_location_long (main) | BH | 1 | 415.540009 | no news |  |  |
| close_location_long (main) | FRHC | 1 | 185.479996 | legal | Freedom Holding (FRHC) Investors: Kahn Swick & Foti Investigates Following SEC Fraud Charges Against |  |
| close_location_long (main) | SXT | 1 | 130.149994 | no news |  |  |
| close_location_long (main) | ZIM | 1 | 31.950001 | contract/deal | JP Morgan Maintains Underweight Rating on ZIM Integrated Shipping and Lowers Price Target |  |
| close_location_long (small) | ESRT | 1 | 5.39 | no news |  |  |
| close_location_long (small) | FWRG | 1 | 13.96 | filing/other news | FWRG Chief Development Officer Hartman Eric Richard sold 14,362 shares at about $13.27 |  |
| close_location_long (small) | IRD | 1 | 5.74 | filing/other news | Opus Genetics Reports Inducement Grants under NASDAQ Listing Rule 5635(c)(4) |  |
| close_location_long (small) | MSEX | 1 | 59.27 | filing/other news | Tidewater Utilities Donates $43,000 to Food Bank of Delaware |  |
| close_location_long (small) | OOMA | 1 | 22.799999 | no news |  |  |
| close_location_long (small) | OSS | 1 | 5.21 | m&a | One Stop Systems Acquires Novi Space, Expanding Its Leadership in Mission-Critical Edge Computing in |  |
| close_location_long (small) | PAYS | 1 | 13.07 | filing/other news | PAYS PRES. PATIENT AFFORDABILITY Turner Matthew Baker sold 5,929 shares at about $13.80 |  |
| coil_breakout_long (small) | PERI | 1 | 11.68 | m&a | Perion Announces Expiration of “Go-Shop” Period Under Merger Agreement with Affle |  |
| dividend_month_long (main) | APH | 1 | 72.75 | no news |  |  |
| dividend_month_long (main) | HLNE | 1 | 74.739998 | no news |  |  |
| dividend_month_long (main) | SGHC | 1 | 10.6 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 1 | +4.3% |
| contract/deal | 2 | -2.9% |
| fda/clinical | 1 | -2.1% |
| filing/other news | 1 | +3.9% |
| m&a | 3 | -20.2% |
| no news | 37 | -2.8% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 1 | -31.1% | +0.0% | -0.6% | -30.5% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 1 | +8.5% | +100.0% | -1.3% | +9.8% |
| leader_shock_long | main | 2 | -0.2% | +50.0% | -0.3% | +0.0% |
| lev_etf_panic_long | main | 1 | -10.8% | +0.0% | +0.8% | -11.6% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| pre_holiday_long | main | 60 | -1.4% | +30.0% | -0.3% | -1.2% |
| pre_holiday_long | small | 20 | -1.0% | +30.0% | -0.3% | -0.7% |
| reverse_split_short | small | 1 | +0.9% | +100.0% | +8.3% | -7.4% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 4 | -0.2% | 50% |
| contract/deal | 2 | -2.9% | 0% |
| earnings | 2 | +2.0% | 50% |
| fda/clinical | 2 | +0.3% | 50% |
| filing/other news | 6 | -3.5% | 33% |
| guidance | 1 | -2.2% | 0% |
| m&a | 5 | -7.3% | 40% |
| no news | 73 | -1.3% | 32% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- First near-miss trade closed: reverse_split_short small on VIVS, +0.9% net after 5 days. It swung from +3.5% to -9.3% and back with no news. The net uses the research loop's borrow estimate. At IBKR's actual fee (~188%/yr, about 0.5% a calendar day) the 7 days held would have cost about 3.6%, so in real life it was most likely a loss of 2-3%. That's the case for the borrow-cap lead the movers lab is testing.
- The other reverse-split shorts are working: RC +25.7% after 4 days (cheap borrow at IBKR), CYPH +6.3% after 1 day. MEI (deadcat_short) is -1.7% and MBX (gap_hold_long) +0.8%.
- Another down day (SPY -1.1%, QQQ -1.4%). No new near-miss signals.
