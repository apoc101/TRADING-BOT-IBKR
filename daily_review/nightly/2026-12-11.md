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
| activist_13d_long | small | 0 | 0 |  | 1 | -2.1% |
| bear_market_leader_long | main | 0 | 0 |  | 11 | -2.4% |
| bear_market_leader_long | small | 0 | 0 |  | 8 | -0.8% |
| bear_rally_fade_short | main | 0 | 0 |  | 3 | -9.1% |
| bear_rally_fade_short | small | 0 | 0 |  | 5 | -2.0% |
| crash_drift_short | main | 0 | 0 |  | 6 | -2.1% |
| crash_drift_short | small | 0 | 0 |  | 1 | +12.4% |
| deadcat_short | main | 0 | 0 |  | 1 | -1.0% |
| earnings_premium_long | main | 0 | 0 |  | 5 | -0.0% |
| earnings_premium_long | small | 0 | 0 |  | 1 | +0.5% |
| first_new_high_long | small | 0 | 0 |  | 1 | +1.4% |
| forward_split_long | main | 0 | 0 |  | 1 | +11.2% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +6.5% |
| gap_fail_short | main | 0 | 0 |  | 1 | -31.1% |
| gap_fail_short | small | 0 | 1 | +8.5% | 1 | -2.2% |
| gap_hold_long | small | 0 | 0 |  | 1 | -1.3% |
| late_results_short | main | 0 | 0 |  | 1 | +5.4% |
| leader_pullback_long | main | 0 | 0 |  | 1 | -1.0% |
| leader_pullback_long | small | 0 | 0 |  | 1 | -11.3% |
| leader_shock_long | main | 0 | 0 |  | 6 | -0.8% |
| lev_etf_panic_long | main | 0 | 0 |  | 2 | -0.8% |
| lev_etf_panic_long | small | 0 | 1 | -16.4% | 0 |  |
| lev_etf_trend_dip_long | main | 0 | 0 |  | 1 | -5.1% |
| lockup_short | main | 0 | 0 |  | 1 | -3.3% |
| lockup_short | small | 0 | 0 |  | 1 | +0.6% |
| new_low_capitulation_long | main | 0 | 0 |  | 6 | -6.2% |
| new_low_capitulation_long | small | 0 | 0 |  | 5 | -2.3% |
| pre_holiday_long | main | 0 | 30 | -0.5% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.0% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 2 | +1.7% |
| short_capitulation_long | main | 0 | 0 |  | 6 | -5.4% |
| short_capitulation_long | small | 0 | 0 |  | 1 | -4.5% |
| short_ratio_low_long | main | 0 | 0 |  | 8 | -3.2% |
| short_ratio_low_long | small | 0 | 0 |  | 23 | -4.8% |
| si_breakout_long | small | 0 | 0 |  | 2 | -0.2% |
| theme_laggard_long | main | 0 | 0 |  | 5 | -11.7% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 25 | -0.2% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 16 | -0.1% |
| volume_quiet_long | main | 0 | 0 |  | 16 | -1.5% |
| volume_quiet_long | small | 0 | 0 |  | 4 | -5.1% |
| washout_long | main | 0 | 0 |  | 24 | -3.0% |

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

Not scored here (intraday ideas, scored by the loop's own forward log): crash_odds_short, ext_volume_gap_fade_short

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- First night on the research loop's shared signals file. The file has no signals dated the review day itself, so a first run missed today's new signals. The nightly now computes new signals for the near-miss ideas itself (fix in PR), and the research loop has been asked to add them to the file. New signals for the other watched ideas are missing tonight.
- Two near-miss short signals: deadcat_short small on MEI (Methode Electronics, a law-firm investigation headline after its drop; easy to borrow, IBKR ~0.4%/yr, 400k shares) and reverse_split_short small on CYPH (no news; Alpaca hard to borrow but IBKR has 650k shares at ~2.1%/yr, the same pattern as RC).
- Open near misses: RC +19.2%, VIVS -3.3%, MBX gave back its gain to -1.0%.
