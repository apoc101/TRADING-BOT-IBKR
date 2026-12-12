# Nightly strategy review: 2026-12-11

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY +0.3% | QQQ +1.3% | IWM -0.3% | VIXY -3.1%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (2)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | -1 | 5.46 | analyst | Levi & Korsinsky Initiates Investigation into Methode Electronics | filing_same | easy_to_borrow | 0.4091 | 400000.0 |
| reverse_split_short * (small) | CYPH | -1 | 10.03 | no news |  |  | hard_to_borrow | 2.1374 | 650000.0 |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (3)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| gap_hold_long * (main) | MBX | 2026-12-09 | 2 | -1.0% | offering |
| reverse_split_short * (small) | VIVS | 2026-12-07 | 4 | -3.3% | no news |
| reverse_split_short * (small) | RC | 2026-12-08 | 3 | +19.2% | reverse split |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 1 | 0 |  | 0 |  |
| activist_13d_long | small | 0 | 0 |  | 1 | -2.1% |
| bear_market_leader_long | main | 4 | 0 |  | 11 | -2.4% |
| bear_market_leader_long | small | 6 | 0 |  | 8 | -0.8% |
| bear_rally_fade_short | main | 1 | 0 |  | 3 | -9.1% |
| bear_rally_fade_short | small | 2 | 0 |  | 5 | -2.0% |
| crash_drift_short | main | 2 | 0 |  | 6 | -2.1% |
| crash_drift_short | small | 0 | 0 |  | 1 | +12.4% |
| deadcat_short | main | 0 | 0 |  | 1 | -1.0% |
| earnings_premium_long | main | 1 | 0 |  | 5 | -0.0% |
| earnings_premium_long | small | 0 | 0 |  | 1 | +0.5% |
| first_new_high_long | small | 0 | 0 |  | 1 | +1.4% |
| forward_split_long | main | 0 | 0 |  | 1 | +11.2% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +6.5% |
| gap_fail_short | main | 0 | 0 |  | 1 | -31.1% |
| gap_fail_short | small | 0 | 1 | +8.5% | 1 | -2.2% |
| gap_hold_long | small | 0 | 0 |  | 1 | -1.3% |
| ipo_breakdown_short | small | 1 | 0 |  | 0 |  |
| late_results_short | main | 1 | 0 |  | 1 | +5.4% |
| leader_pullback_long | main | 1 | 0 |  | 1 | -1.0% |
| leader_pullback_long | small | 0 | 0 |  | 1 | -11.3% |
| leader_shock_long | main | 1 | 0 |  | 6 | -0.8% |
| lev_etf_panic_long | main | 0 | 0 |  | 2 | -0.8% |
| lev_etf_panic_long | small | 0 | 1 | -16.4% | 0 |  |
| lev_etf_trend_dip_long | main | 0 | 0 |  | 1 | -5.1% |
| lockup_short | main | 2 | 0 |  | 1 | -3.3% |
| lockup_short | small | 1 | 0 |  | 1 | +0.6% |
| new_low_capitulation_long | main | 2 | 0 |  | 6 | -6.2% |
| new_low_capitulation_long | small | 0 | 0 |  | 5 | -2.3% |
| pre_holiday_long | main | 0 | 30 | -0.5% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.0% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 2 | +1.7% |
| reverse_split_short | main | 1 | 0 |  | 0 |  |
| short_capitulation_long | main | 0 | 0 |  | 6 | -5.4% |
| short_capitulation_long | small | 0 | 0 |  | 1 | -4.5% |
| short_ratio_low_long | main | 0 | 0 |  | 8 | -3.2% |
| short_ratio_low_long | small | 0 | 0 |  | 23 | -4.8% |
| si_breakout_long | small | 0 | 0 |  | 2 | -0.2% |
| theme_laggard_long | main | 8 | 0 |  | 5 | -11.7% |
| theme_laggard_long | small | 2 | 0 |  | 0 |  |
| turn_of_month_momentum_long | main | 0 | 0 |  | 25 | -0.2% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 16 | -0.1% |
| volume_quiet_long | main | 22 | 0 |  | 16 | -1.5% |
| volume_quiet_long | small | 15 | 0 |  | 4 | -5.1% |
| washout_long | main | 4 | 0 |  | 24 | -3.0% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| accumulation_breakout_long (small) | AWR | 1 | 92.199997 | no news |  |  |
| bear_market_leader_long (main) | CPA | 1 | 158.179993 | guidance | Copa Holdings Releases Preliminary Passenger Traffic Statistics for November 2026 |  |
| bear_market_leader_long (main) | LLYVK | 1 | 114.330002 | no news |  |  |
| bear_market_leader_long (main) | LYV | 1 | 195.929993 | filing/other news | Live Nation Reports 13% Increase in Ticket Sales Through October 2026 |  |
| bear_market_leader_long (main) | ULCC | 1 | 9.17 | no news |  |  |
| bear_market_leader_long (small) | CARS | 1 | 13.59 | no news |  |  |
| bear_market_leader_long (small) | DDI | 1 | 16.15 | filing/other news | DDI filed SC TO-T/A (DoubleU Games Co., Ltd) |  |
| bear_market_leader_long (small) | FENC | 1 | 15.14 | no news |  |  |
| bear_market_leader_long (small) | IBEX | 1 | 62.110001 | filing/other news | IBEX Limited CEO Robert Thomas Dechant Sells Shares |  |
| bear_market_leader_long (small) | MLAB | 1 | 150.820007 | no news |  |  |
| bear_market_leader_long (small) | TLS | 1 | 10.02 | contract/deal | Telos Corporation Secures Over $58 Million in New Contract Awards |  |
| bear_rally_fade_short (main) | VSEC | -1 | 182.5 | filing/other news | VSE Corporation Holds Investor Day |  |
| bear_rally_fade_short (small) | CAL | -1 | 9.4 | earnings | Caleres Declares Regular Quarterly Dividend |  |
| bear_rally_fade_short (small) | QFIN | -1 | 6.04 | no news |  |  |
| crash_drift_short (main) | GME | -1 | 20.799999 | offering | GME filed 424B5 |  |
| crash_drift_short (main) | RH | -1 | 64.459999 | earnings | RH Reports Third Quarter Fiscal 2026 Results |  |
| earnings_premium_long (main) | WSBC | 1 | 32.549999 | no news |  |  |
| ipo_breakdown_short (small) | OBX | -1 | 16.540001 | no news |  |  |
| late_results_short (main) | TOL | -1 | 137.759995 | filing/other news | Toll Brothers Announces New Luxury Home Community in Cypress, Texas |  |
| leader_pullback_long (main) | LIFE | 1 | 38.32 | filing/other news | Ethos Reaches One Million Families Protected |  |
| leader_shock_long (main) | GME | 1 | 20.799999 | offering | GME filed 424B5 |  |
| lockup_short (main) | BSP | -1 | 40.869999 | no news |  |  |
| lockup_short (main) | MBGL | -1 | 24.27 | filing/other news | Mobility Global CIO Joedy Lenz Receives 2026 St. Louis Global ORBIE Award |  |
| lockup_short (small) | MFP | -1 | 45.220001 | no news |  |  |
| new_low_capitulation_long (main) | HBAN | 1 | 12.64 | legal | Huntington Bancshares Investigating Cybersecurity Breach |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 3 | -1.7% |
| earnings | 2 | +2.0% |
| fda/clinical | 1 | +2.8% |
| filing/other news | 4 | -0.4% |
| guidance | 1 | -2.2% |
| no news | 31 | -0.7% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | small | 1 | +8.5% | +100.0% | -1.3% | +9.8% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| pre_holiday_long | main | 30 | -0.5% | +43.3% | -0.3% | -0.2% |
| pre_holiday_long | small | 10 | -0.0% | +40.0% | -0.3% | +0.2% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 3 | -1.7% | 33% |
| earnings | 2 | +2.0% | 50% |
| fda/clinical | 1 | +2.8% | 100% |
| filing/other news | 5 | -5.0% | 20% |
| guidance | 1 | -2.2% | 0% |
| m&a | 2 | +12.0% | 50% |
| no news | 35 | +0.3% | 49% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Re-run at 01:45 UK on the research loop's regenerated signals file, which now carries the day's new signals for every idea (80 rows). The same two near-miss signals appear as on the first run, and the other watched ideas' new signals are now listed.
- Two near-miss short signals: deadcat_short small on MEI (Methode Electronics, a law-firm investigation headline after its drop; easy to borrow, IBKR ~0.4%/yr, 400k shares) and reverse_split_short small on CYPH (no news; Alpaca hard to borrow but IBKR has 650k shares at ~2.1%/yr, the same pattern as RC).
- Open near misses: RC +19.2%, VIVS -3.3%, MBX gave back its gain to -1.0%.
