# Nightly strategy review: 2026-12-09

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

Market: SPY +0.1% | QQQ +0.6% | IWM +0.7% | VIXY -2.6%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow | ibkr_fee_pct | ibkr_shares |
|---|---|---|---|---|---|---|---|---|---|
| gap_hold_long * (main) | MBX | 1 | 80.38 | offering | MBX Biosciences Commences $400 Million Underwritten Public Offering of Common Stock | filing_same | None |  |  |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (2)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| reverse_split_short * (small) | VIVS | 2026-12-07 | 2 | +3.0% | no news |
| reverse_split_short * (small) | RC | 2026-12-08 | 1 | +17.9% | reverse split |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| bear_market_leader_long | main | 5 | 0 |  | 5 | -3.3% |
| bear_market_leader_long | small | 4 | 0 |  | 4 | -0.4% |
| bear_rally_fade_short | main | 2 | 0 |  | 1 | -30.1% |
| borrow_squeeze_long | small | 1 | 0 |  | 0 |  |
| crash_drift_short | main | 1 | 0 |  | 4 | -8.8% |
| crash_drift_short | small | 1 | 0 |  | 0 |  |
| deadcat_short | main | 0 | 0 |  | 1 | -3.4% |
| earnings_premium_long | main | 4 | 0 |  | 0 |  |
| earnings_premium_long | small | 1 | 0 |  | 0 |  |
| first_new_high_long | small | 0 | 0 |  | 1 | +3.2% |
| follow_through_long | main | 0 | 0 |  | 9 | +2.6% |
| follow_through_long | small | 0 | 0 |  | 4 | +4.2% |
| forward_split_long | main | 0 | 0 |  | 1 | +6.7% |
| gap_fail_short | main | 0 | 0 |  | 1 | -30.1% |
| gap_fail_short | small | 0 | 0 |  | 1 | +13.4% |
| late_results_short | main | 1 | 0 |  | 0 |  |
| leader_pullback_long | main | 1 | 0 |  | 3 | -0.8% |
| leader_pullback_long | small | 0 | 0 |  | 2 | -3.0% |
| leader_shock_long | main | 1 | 0 |  | 3 | -0.5% |
| lev_etf_panic_long | main | 0 | 0 |  | 2 | +5.3% |
| lev_etf_panic_long | small | 0 | 0 |  | 1 | +7.1% |
| lev_etf_trend_dip_long | main | 0 | 0 |  | 1 | +3.3% |
| lockup_short | main | 0 | 0 |  | 1 | -1.1% |
| new_low_capitulation_long | main | 2 | 0 |  | 3 | -3.2% |
| new_low_capitulation_long | small | 1 | 0 |  | 0 |  |
| short_capitulation_long | main | 1 | 0 |  | 2 | +2.8% |
| short_capitulation_long | small | 0 | 0 |  | 1 | +5.2% |
| short_ratio_low_long | main | 0 | 0 |  | 10 | -0.1% |
| short_ratio_low_long | small | 0 | 0 |  | 30 | -2.0% |
| theme_laggard_long | main | 5 | 0 |  | 0 |  |
| turn_of_month_momentum_long | main | 0 | 0 |  | 30 | -2.3% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 30 | -1.1% |
| volume_quiet_long | main | 2 | 0 |  | 8 | +1.2% |
| volume_quiet_long | small | 3 | 0 |  | 1 | +0.2% |
| washout_long | main | 9 | 0 |  | 24 | -2.0% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | FWONA | 1 | 109.7 | no news |  |  |
| bear_market_leader_long (main) | LH | 1 | 386.38 | earnings | Labcorp Integrates with ChatGPT to Help Consumers Access Lab Results and Laboratory Testing Services |  |
| bear_market_leader_long (main) | MBX | 1 | 80.38 | offering | MBX Biosciences Commences $400 Million Underwritten Public Offering of Common Stock | filing_same |
| bear_market_leader_long (main) | NAVN | 1 | 33.84 | earnings | Navan Announces Strong Third Quarter Fiscal Year 2027 Results and Provides Fiscal Year 2028 Outlook | filing_same |
| bear_market_leader_long (main) | PRCH | 1 | 23.87 | no news |  |  |
| bear_market_leader_long (small) | AWR | 1 | 90.59 | no news |  |  |
| bear_market_leader_long (small) | MTW | 1 | 24.58 | no news |  |  |
| bear_market_leader_long (small) | SAFT | 1 | 104.13 | no news |  |  |
| bear_market_leader_long (small) | SWIM | 1 | 8.96 | filing/other news | SWIM filed 8-K |  |
| bear_rally_fade_short (main) | AVAV | -1 | 140.05 | earnings | AeroVironment Announces Fiscal 2027 Second Quarter Results | filing_same |
| bear_rally_fade_short (main) | PL | -1 | 11.82 | no news |  |  |
| borrow_squeeze_long (small) | WYFI | 1 | 8.8 | no news |  |  |
| crash_drift_short (main) | PLAB | -1 | 19.5 | earnings | Photronics Reports Full Year and Fourth Quarter Fiscal 2026 Results |  |
| crash_drift_short (small) | JILL | -1 | 13.46 | earnings | J.Jill, Inc. Announces Third Quarter 2026 Results |  |
| earnings_premium_long (main) | ACN | 1 | 243.7 | contract/deal | Accenture Joins as Launch Partner for ServiceNow's Craft Sharing Protocol |  |
| earnings_premium_long (main) | AYI | 1 | 328.26 | no news |  |  |
| earnings_premium_long (main) | MKC | 1 | 48.17 | no news |  |  |
| earnings_premium_long (main) | MU | 1 | 739.08 | analyst | RBC Cuts Price Target on Micron Technology to $1,000 From $1,500 |  |
| earnings_premium_long (small) | PRGS | 1 | 37.88 | no news |  |  |
| late_results_short (main) | BNAI | -1 | 16.96 | no news |  |  |
| leader_pullback_long (main) | MBX | 1 | 80.38 | offering | MBX Biosciences Commences $400 Million Underwritten Public Offering of Common Stock | filing_same |
| leader_shock_long (main) | RPD | 1 | 16.85 | no news |  |  |
| new_low_capitulation_long (main) | ORA | 1 | 81.85 | offering | Ormat Announces Launch of Public Offering of Common Stock |  |
| new_low_capitulation_long (main) | PLAB | 1 | 19.5 | earnings | Photronics Reports Full Year and Fourth Quarter Fiscal 2026 Results |  |
| new_low_capitulation_long (small) | MAMA | 1 | 9.05 | earnings | Mama’s Creations Reports Third Quarter Fiscal 2027 Financial Results |  |

Not scored here (intraday ideas, scored by the loop's own forward log): activist_13d_long (FileNotFoundError), crash_odds_capped_short, crash_odds_more_short, crash_odds_realfee_cap_short, crash_odds_short, crash_odds_short_v2, deregistration_short (FileNotFoundError), despac_close_short (FileNotFoundError), dtc_short (FileNotFoundError), ext_volume_gap_fade_short, ext_volume_gap_long, ext_volume_gapdown_rebound_long, foreign_ipo_short (FileNotFoundError), insider_buyback_book_long, insider_crowded_long (FileNotFoundError), intraday_condition_entry_long, intraday_gap_entry_long, ipo_first_results_long (FileNotFoundError), issuer_tender_long (FileNotFoundError), offering_withdrawn_long (FileNotFoundError), overnight_attention_long, passive_13g_long (FileNotFoundError), premarket_gap_fade_intraday_short, rare_events_long_book, registration_spike_short (FileNotFoundError), resale_effective_short (FileNotFoundError), si_breakout_long (FileNotFoundError), si_cover_long (FileNotFoundError), smallcap_fade_short_book, squeeze_short_live_rule, stock_deal_acquirer_short (FileNotFoundError), stocks_in_play_orb, strategy_switch_book, strategy_switch_v10, strategy_switch_v11, strategy_switch_v12, strategy_switch_v13, strategy_switch_v14, strategy_switch_v2, strategy_switch_v3, strategy_switch_v4, strategy_switch_v5, strategy_switch_v6, strategy_switch_v7, strategy_switch_v8, strategy_switch_v9, tender_target_long (FileNotFoundError), upsized_ipo_long (FileNotFoundError)

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- MBX (gap_hold_long main, near miss) gapped and held on positive Phase 1 topline data for MBX 4291, then announced a $400m public offering. That offering most likely came after the close, so tomorrow's open will be priced off the deal, not the data. Offerings ran about -5.7% in the first weekly study. A useful test of whether gap_hold should skip days that bring a same-day offering.
- RC (reverse_split_short small) is +17.9% after one day, which is the reverse-split fade working as designed. VIVS is +3.0% after two days. Both IBKR borrow fees were checked on 8 Dec (RC ~0.67%/yr, VIVS ~188%/yr).
- Other ideas: bear_rally_fade_short main and gap_fail_short main are each -30% open on one name. These are watched ideas that failed the gates; no action.
