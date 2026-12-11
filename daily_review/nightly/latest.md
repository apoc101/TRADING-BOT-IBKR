# Nightly strategy review: 2026-12-10

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

Market: SPY -2.9% | QQQ -3.2% | IWM -3.1% | VIXY +14.3%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (0)

None.

## Open trades, marked at today's close (3)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| gap_hold_long * (main) | MBX | 2026-12-09 | 1 | +4.1% | offering |
| reverse_split_short * (small) | VIVS | 2026-12-07 | 3 | -9.3% | no news |
| reverse_split_short * (small) | RC | 2026-12-08 | 2 | +26.2% | reverse split |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| bear_market_leader_long | main | 3 | 0 |  | 10 | -2.0% |
| bear_market_leader_long | small | 0 | 0 |  | 8 | -3.5% |
| bear_rally_fade_short | main | 0 | 0 |  | 3 | -11.5% |
| bear_rally_fade_short | small | 5 | 0 |  | 0 |  |
| borrow_squeeze_long | small | 0 | 0 |  | 1 | -2.2% |
| crash_drift_short | main | 1 | 0 |  | 5 | -5.3% |
| crash_drift_short | small | 0 | 0 |  | 1 | +7.5% |
| deadcat_short | main | 0 | 0 |  | 1 | -5.1% |
| earnings_premium_long | main | 1 | 0 |  | 4 | -2.0% |
| earnings_premium_long | small | 0 | 0 |  | 1 | -0.3% |
| first_new_high_long | small | 0 | 0 |  | 1 | -6.0% |
| follow_through_long | main | 0 | 3 | +8.1% | 6 | -1.0% |
| follow_through_long | small | 0 | 4 | +1.6% | 0 |  |
| forward_split_long | main | 0 | 0 |  | 1 | +2.3% |
| gap_down_reclaim_long | small | 1 | 0 |  | 0 |  |
| gap_fail_short | main | 0 | 0 |  | 1 | -31.1% |
| gap_fail_short | small | 1 | 0 |  | 1 | +12.3% |
| gap_hold_long | small | 1 | 0 |  | 0 |  |
| late_results_short | main | 0 | 0 |  | 1 | -4.6% |
| leader_pullback_long | main | 0 | 0 |  | 4 | -1.0% |
| leader_pullback_long | small | 0 | 0 |  | 2 | -8.0% |
| leader_shock_long | main | 2 | 0 |  | 4 | -2.1% |
| lev_etf_panic_long | main | 0 | 0 |  | 2 | -8.4% |
| lev_etf_panic_long | small | 0 | 0 |  | 1 | -19.1% |
| lev_etf_trend_dip_long | main | 0 | 0 |  | 1 | -4.3% |
| lockup_short | main | 0 | 0 |  | 1 | +2.3% |
| lockup_short | small | 1 | 0 |  | 0 |  |
| new_low_capitulation_long | main | 1 | 0 |  | 5 | -5.5% |
| new_low_capitulation_long | small | 4 | 0 |  | 1 | -7.9% |
| quiet_period_long | small | 2 | 0 |  | 0 |  |
| short_capitulation_long | main | 2 | 0 |  | 4 | -2.6% |
| short_capitulation_long | small | 1 | 0 |  | 1 | +6.4% |
| short_ratio_low_long | main | 0 | 0 |  | 10 | -2.7% |
| short_ratio_low_long | small | 0 | 0 |  | 30 | -4.7% |
| theme_laggard_long | main | 0 | 0 |  | 5 | -5.2% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 30 | -2.7% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 30 | -1.7% |
| volume_quiet_long | main | 6 | 0 |  | 10 | -2.1% |
| volume_quiet_long | small | 0 | 0 |  | 4 | -2.3% |
| washout_long | main | 5 | 0 |  | 33 | -3.2% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | FRHC | 1 | 189.17 | legal | Kaplan Fox Encourages Investors of Freedom Holding Corp. (FRHC) Who Suffered Losses to Contact the F |  |
| bear_market_leader_long (main) | UNFI | 1 | 56.28 | no news |  |  |
| bear_market_leader_long (main) | VAC | 1 | 125.32 | guidance | Deutsche Bank Raises Price Target on Marriott Vacations Worldwide |  |
| bear_rally_fade_short (small) | BIOA | -1 | 6.77 | no news |  | other |
| bear_rally_fade_short (small) | GLUE | -1 | 11.11 | no news |  | other |
| bear_rally_fade_short (small) | JACK | -1 | 13.57 | earnings | Jack in the Box Inc. Reports Fourth Quarter and Full-Year 2026 Earnings |  |
| bear_rally_fade_short (small) | MATW | -1 | 20.68 | contract/deal | MATW 8-K Item 1.01: Entry into a Material Definitive Agreement | filing_same |
| bear_rally_fade_short (small) | VNDA | -1 | 5.61 | m&a | Bausch Health Announces Proposal to Acquire Vanda Pharmaceuticals for $7.00 Per Share in an All-Cash | filing_same |
| crash_drift_short (main) | BIRK | -1 | 25.01 | earnings | BIRKENSTOCK REPORTS FISCAL 2026 RESULTS; REVENUE GROWTH OF 15% IN CONSTANT CURRENCY (12% REPORTED) A |  |
| earnings_premium_long (main) | NKE | 1 | 34.09 | contract/deal | Nike Partners with Virgil Abloh Foundation for 'Virgil Abloh: the codes' Exhibition |  |
| gap_down_reclaim_long (small) | OXM | 1 | 22.99 | earnings | Oxford: Owner of Tommy Bahama, Lilly Pulitzer and Johnny Was Reports Third Quarter Results |  |
| gap_fail_short (small) | VNDA | -1 | 5.61 | m&a | Bausch Health Announces Proposal to Acquire Vanda Pharmaceuticals for $7.00 Per Share in an All-Cash | filing_same |
| gap_hold_long (small) | MATW | 1 | 20.68 | contract/deal | MATW 8-K Item 1.01: Entry into a Material Definitive Agreement | filing_same |
| leader_shock_long (main) | NWL | 1 | 5.59 | no news |  |  |
| leader_shock_long (main) | URI | 1 | 1048.82 | analyst | Morgan Stanley Maintains Buy Rating on United Rentals |  |
| lockup_short (small) | SIND | -1 | 8.98 | no news |  |  |
| new_low_capitulation_long (main) | BIRK | 1 | 25.01 | earnings | BIRKENSTOCK REPORTS FISCAL 2026 RESULTS; REVENUE GROWTH OF 15% IN CONSTANT CURRENCY (12% REPORTED) A |  |
| new_low_capitulation_long (small) | ASIX | 1 | 12.72 | no news |  |  |
| new_low_capitulation_long (small) | DAKT | 1 | 14.6 | earnings | Daktronics, Inc. Announces Fiscal 2027 Second Quarter Results |  |
| new_low_capitulation_long (small) | FG | 1 | 18.46 | no news |  |  |
| new_low_capitulation_long (small) | MEC | 1 | 10.27 | no news |  |  |
| quiet_period_long (small) | VVVV | 1 | 16.79 | insider/stake | VVVV filed SCHEDULE 13D (Abivardi Bronner Haleh) |  |
| quiet_period_long (small) | WWB | 1 | 26.5 | no news |  |  |
| short_capitulation_long (main) | BIRK | 1 | 25.01 | earnings | BIRKENSTOCK REPORTS FISCAL 2026 RESULTS; REVENUE GROWTH OF 15% IN CONSTANT CURRENCY (12% REPORTED) A |  |
| short_capitulation_long (main) | QTWO | 1 | 59.07 | filing/other news | QTWO Chief Operating Officer Mukkamala Himagiri K sold 9,754 shares at about $65.43 |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 1 | -23.6% |
| m&a | 2 | +12.0% |
| no news | 4 | +7.6% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 1 | -23.6% | 0% |
| m&a | 2 | +12.0% | 50% |
| no news | 4 | +7.6% | 75% |

Not scored here (intraday ideas, scored by the loop's own forward log): activist_13d_long (FileNotFoundError), crash_odds_capped_short, crash_odds_more_short, crash_odds_realfee_cap_short, crash_odds_short, crash_odds_short_v2, deregistration_short (FileNotFoundError), despac_close_short (FileNotFoundError), dtc_short (FileNotFoundError), ext_volume_gap_fade_short, ext_volume_gap_long, ext_volume_gapdown_rebound_long, foreign_ipo_short (FileNotFoundError), insider_after_offering_long (FileNotFoundError), insider_buyback_book_long, insider_crowded_long (FileNotFoundError), intraday_condition_entry_long, intraday_gap_entry_long, ipo_first_results_long (FileNotFoundError), ipo_followon_short (FileNotFoundError), issuer_tender_long (FileNotFoundError), offering_withdrawn_long (FileNotFoundError), overnight_attention_long, passive_13g_long (FileNotFoundError), premarket_gap_fade_intraday_short, rare_events_long_book, registration_spike_short (FileNotFoundError), resale_effective_short (FileNotFoundError), shelf_takedown_absorbed_long (FileNotFoundError), si_breakout_long (FileNotFoundError), si_cover_long (FileNotFoundError), smallcap_fade_short_book, squeeze_short_live_rule, stock_deal_acquirer_short (FileNotFoundError), stocks_in_play_orb, strategy_switch_book, strategy_switch_v10, strategy_switch_v11, strategy_switch_v12, strategy_switch_v13, strategy_switch_v14, strategy_switch_v2, strategy_switch_v3, strategy_switch_v4, strategy_switch_v5, strategy_switch_v6, strategy_switch_v7, strategy_switch_v8, strategy_switch_v9, tender_target_long (FileNotFoundError), upsized_ipo_long (FileNotFoundError)

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Sharp risk-off day (SPY -2.9%, IWM -3.1%, VIXY +14%). No near-miss signals fired and none closed.
- MBX (gap_hold_long main) is +4.1% after one day despite the $400m offering, on a day the market fell about 3%. That counts against my note last night: here the offering did not sink the gap-hold. One case only.
- VIVS (reverse_split_short small) has swung to -9.3% with no news, while RC is +26.2%. The reverse-split fade is volatile on single names, as the backtest's 39% worst fall suggests.
