# Nightly strategy review: 2026-12-08

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

Market: SPY +0.4% | QQQ +0.9% | IWM -0.3% | VIXY -4.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow |
|---|---|---|---|---|---|---|---|
| reverse_split_short * (small) | RC | -1 | 5.45 | reverse split | Ready Capital Corporation Announces Effectiveness of One-for-Ten Reverse Stock Split |  | hard_to_borrow |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (1)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| reverse_split_short * (small) | VIVS | 2026-12-07 | 1 | +3.5% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| bear_market_leader_long | main | 5 | 0 |  | 0 |  |
| bear_market_leader_long | small | 4 | 0 |  | 0 |  |
| bear_rally_fade_short | main | 0 | 0 |  | 1 | -6.1% |
| crash_drift_short | main | 1 | 0 |  | 3 | -11.7% |
| deadcat_short | main | 0 | 0 |  | 1 | -6.5% |
| first_new_high_long | small | 1 | 0 |  | 0 |  |
| follow_through_long | main | 6 | 0 |  | 3 | +1.5% |
| follow_through_long | small | 0 | 0 |  | 4 | -3.1% |
| forward_split_long | main | 0 | 0 |  | 1 | +0.6% |
| gap_fail_short | main | 0 | 0 |  | 1 | -6.1% |
| gap_fail_short | small | 0 | 0 |  | 1 | +18.6% |
| leader_pullback_long | main | 1 | 0 |  | 2 | +2.9% |
| leader_pullback_long | small | 2 | 0 |  | 0 |  |
| leader_shock_long | main | 1 | 0 |  | 2 | +2.0% |
| lev_etf_panic_long | main | 1 | 0 |  | 1 | -5.2% |
| lev_etf_panic_long | small | 1 | 0 |  | 0 |  |
| lev_etf_trend_dip_long | main | 1 | 0 |  | 0 |  |
| lockup_short | main | 0 | 0 |  | 1 | +2.8% |
| new_low_capitulation_long | main | 1 | 0 |  | 2 | -1.9% |
| short_capitulation_long | main | 3 | 0 |  | 0 |  |
| short_capitulation_long | small | 1 | 0 |  | 0 |  |
| short_ratio_low_long | main | 0 | 0 |  | 10 | -0.8% |
| short_ratio_low_long | small | 0 | 0 |  | 30 | -2.0% |
| volume_quiet_long | main | 7 | 0 |  | 1 | +1.5% |
| volume_quiet_long | small | 0 | 0 |  | 1 | +0.1% |
| washout_long | main | 11 | 0 |  | 13 | -2.0% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | BAH | 1 | 109.2 | contract/deal | DoD contract $323.1M to BOOZ ALLEN HAMILTON INC (Dept Of The Army) |  |
| bear_market_leader_long (main) | CACI | 1 | 735.69 | filing/other news | CACI-Developed Electronic Warfare System Earns Aviation Week Laureate Award |  |
| bear_market_leader_long (main) | NDAQ | 1 | 116.02 | contract/deal | Capital Markets Gateway Partners with Nasdaq Private Market |  |
| bear_market_leader_long (main) | NTSK | 1 | 37.21 | contract/deal | NTSK  Lightspeed Venture Partners IX, L.P. sold 4,525 shares at about $35.04 |  |
| bear_market_leader_long (main) | RPD | 1 | 19.35 | guidance | Mizuho Raises Rapid7 Price Target |  |
| bear_market_leader_long (small) | CRTO | 1 | 24.3 | no news |  |  |
| bear_market_leader_long (small) | MANU | 1 | 24.26 | m&a | Potential Takeover Interest from Saudi Consortium |  |
| bear_market_leader_long (small) | QNST | 1 | 22.1 | no news |  |  |
| bear_market_leader_long (small) | SENS | 1 | 12.08 | no news |  | other |
| crash_drift_short (main) | COGT | -1 | 26.2 | fda/clinical | Cogent Biosciences Announces FDA Update on Ongoing Review of Bezuclastinib NDA for NonAdvanced Syste |  |
| first_new_high_long (small) | CRTO | 1 | 24.3 | no news |  |  |
| follow_through_long (main) | APP | 1 | 433.38 | filing/other news | AppLovin Shorted by Culper Research Over Alleged Scam Storefront Activity |  |
| follow_through_long (main) | CHTR | 1 | 178.39 | contract/deal | Charter Communications CEO Comments on Integration Progress at UBS Conference |  |
| follow_through_long (main) | FRHC | 1 | 172.6 | guidance | Freedom Holding Corp. CEO Timur Turlov Reaffirms Commitment to Nasdaq Listing | filing_same |
| follow_through_long (main) | RPD | 1 | 19.35 | guidance | Mizuho Raises Rapid7 Price Target |  |
| follow_through_long (main) | SAIL | 1 | 26.19 | earnings | SailPoint Announces Fiscal Third Quarter 2027 Results |  |
| follow_through_long (main) | UNFI | 1 | 55.39 | earnings | United Natural Foods, Inc. Reports First Quarter Fiscal 2027 Results |  |
| leader_pullback_long (main) | RBRK | 1 | 119.79 | guidance | Jefferies Raises Rubrik Price Target to $145 |  |
| leader_pullback_long (small) | SMWB | 1 | 8.47 | filing/other news | Similarweb Reports X as Only Top 10 Global Website with Traffic Growth in November 2026 |  |
| leader_pullback_long (small) | SPT | 1 | 11.24 | no news |  |  |
| leader_shock_long (main) | SMMT | 1 | 25.54 | no news |  |  |
| lev_etf_panic_long (main) | BULZ | 1 | 17.64 | no news |  |  |
| lev_etf_panic_long (small) | HIBL | 1 | 56.35 | no news |  |  |
| lev_etf_trend_dip_long (main) | LABU | 1 | 238.6 | no news |  |  |
| new_low_capitulation_long (main) | COGT | 1 | 26.2 | fda/clinical | Cogent Biosciences Announces FDA Update on Ongoing Review of Bezuclastinib NDA for NonAdvanced Syste |  |

Not scored here (intraday ideas, scored by the loop's own forward log): activist_13d_long (FileNotFoundError), crash_odds_capped_short, crash_odds_more_short, crash_odds_short, crash_odds_short_v2, deregistration_short (FileNotFoundError), despac_close_short (FileNotFoundError), dtc_short (FileNotFoundError), ext_volume_gap_fade_short, ext_volume_gap_long, ext_volume_gapdown_rebound_long, insider_buyback_book_long, insider_crowded_long (FileNotFoundError), intraday_condition_entry_long, intraday_gap_entry_long, offering_withdrawn_long (FileNotFoundError), overnight_attention_long, passive_13g_long (FileNotFoundError), premarket_gap_fade_intraday_short, rare_events_long_book, registration_spike_short (FileNotFoundError), si_breakout_long (FileNotFoundError), si_cover_long (FileNotFoundError), smallcap_fade_short_book, squeeze_short_live_rule, stock_deal_acquirer_short (FileNotFoundError), stocks_in_play_orb, strategy_switch_book, strategy_switch_v10, strategy_switch_v11, strategy_switch_v12, strategy_switch_v13, strategy_switch_v2, strategy_switch_v3, strategy_switch_v4, strategy_switch_v5, strategy_switch_v6, strategy_switch_v7, strategy_switch_v8, strategy_switch_v9, tender_target_long (FileNotFoundError)

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes

- **Near miss signal: reverse_split_short (small) on RC.** Ready Capital's 1-for-10 reverse split took effect today. That is the idea's exact trigger, and the news explains the signal. Borrow: Alpaca says hard to borrow and not shortable, but IBKR's list tonight has RC borrowable at about 0.67% a year with 200,000 shares available. So at IBKR this one could actually be shorted.
- **Yesterday's VIVS signal is open:** shorted at today's open, +3.5% after one day. VIVS has now appeared on IBKR's borrow list at a fee of about 188% a year (100,000 shares). That's possible but very expensive, roughly 0.5% a day.
- **Fix tonight:** the first run missed trades opened the day before (a date-window error in the review). It was corrected and re-run, and VIVS and other open trades now show. The 7 Dec report was not affected.
- **News explains the biggest loser:** crash_drift_short shorted FRHC after the SEC fraud charge (4 Dec). The company said it would fight the charges (5 Dec), and the stock rebounded from $125 to $173, so the trade is -38%. A legal headline that the company disputes is a poor crash-drift short. That's one case, noted for the news tracker.
- **Market:** a bounce day (SPY +0.4%, QQQ +0.9%, VIXY -4.2%), small caps flat (IWM -0.3%).
- **Drift:** no live trade has closed yet for any idea.
- Runtime is now about 10 minutes (183 ideas in the research ledger). Several new ideas need data files this checkout doesn't have (13D, deregistration, de-SPAC, short interest), so the research loop's own forward log scores those.
