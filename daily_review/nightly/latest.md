# Nightly strategy review: 2026-12-04

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

Market: SPY -1.5% | QQQ -2.6% | IWM -0.3% | VIXY +7.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open) (0)

None.

## Trades that closed today (0)

None.

## Open trades, marked at today's close (0)

None.

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| crash_drift_short | main | 1 | 0 |  | 0 |  |
| deadcat_short | main | 1 | 0 |  | 0 |  |
| gap_fail_short | small | 1 | 0 |  | 0 |  |
| washout_long | main | 4 | 0 |  | 0 |  |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| crash_drift_short (main) | FRHC | -1 | 131.01 | filing/other news | SEC Charges Freedom Holding Corp. and CEO Timur Turlov with Fraud | None |
| deadcat_short (main) | VSXY | -1 | 75.92 | analyst | UBS Upgrades Victoria's Secret to Buy | None |
| gap_fail_short (small) | CHPT | -1 | 9.4 | earnings | ChargePoint Reports Third Quarter Fiscal Year 2027 Financial Results | None |
| washout_long (main) | ALHC | 1 | 6.6 | no news |  | None |
| washout_long (main) | AZTA | 1 | 49.48 | no news |  | None |
| washout_long (main) | OSCR | 1 | 25.69 | no news |  | None |
| washout_long (main) | UI | 1 | 757.96 | filing/other news | Ubiquiti Launches Professional Monitoring for UniFi Protect | None |

Not scored here (intraday ideas, scored by the loop's own forward log): ext_volume_gap_fade_short, ext_volume_gap_long, ext_volume_gapdown_rebound_long, overnight_attention_long, stocks_in_play_orb

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.

