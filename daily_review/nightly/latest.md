# Nightly strategy review: 2026-12-07

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

Market: SPY -1.0% | QQQ -1.6% | IWM -1.6% | VIXY +5.3%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open) (1)

| idea | sym | side | price | news_tag | headline | movers_driver | borrow |
|---|---|---|---|---|---|---|---|
| reverse_split_short * (small) | VIVS | -1 | 3.8 | no news |  |  | hard_to_borrow |

## Trades that closed today (0)

None.

## Open trades, marked at today's close (0)

None.

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 1 | 0 |  | 0 |  |
| crash_drift_short | main | 2 | 0 |  | 0 |  |
| follow_through_long | main | 3 | 0 |  | 0 |  |
| follow_through_long | small | 4 | 0 |  | 0 |  |
| forward_split_long | main | 1 | 0 |  | 0 |  |
| gap_fail_short | main | 1 | 0 |  | 0 |  |
| leader_pullback_long | main | 2 | 0 |  | 0 |  |
| leader_shock_long | main | 2 | 0 |  | 0 |  |
| lev_etf_panic_long | main | 1 | 0 |  | 0 |  |
| lockup_short | main | 1 | 0 |  | 0 |  |
| new_low_capitulation_long | main | 2 | 0 |  | 0 |  |
| short_ratio_low_long | main | 10 | 0 |  | 0 |  |
| short_ratio_low_long | small | 30 | 0 |  | 0 |  |
| volume_quiet_long | main | 1 | 0 |  | 0 |  |
| volume_quiet_long | small | 1 | 0 |  | 0 |  |
| washout_long | main | 9 | 0 |  | 0 |  |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_rally_fade_short (main) | MOD | -1 | 189.06 | m&a | Samsung Electronics in Advanced Talks to Acquire Modexus Solutions for $15 Billion | filing_same |
| crash_drift_short (main) | BHF | -1 | 35.76 | m&a | Brighthouse Financial Announces Decision to Terminate Merger Agreement with Aquarian |  |
| crash_drift_short (main) | BKV | -1 | 11.44 | offering | BKV Corporation Announces Launch of Public Offering of Common Stock |  |
| follow_through_long (main) | BLSH | 1 | 19.98 | no news |  |  |
| follow_through_long (main) | MMSI | 1 | 91.09 | m&a | Merit Medical announces definitive agreement to acquire portfolio of peripheral embolization coils f |  |
| follow_through_long (main) | MOD | 1 | 189.06 | m&a | Samsung Electronics in Advanced Talks to Acquire Modexus Solutions for $15 Billion | filing_same |
| follow_through_long (small) | BNAI | 1 | 14.13 | no news |  |  |
| follow_through_long (small) | CRTO | 1 | 22.36 | no news |  |  |
| follow_through_long (small) | FUBO | 1 | 6.37 | analyst | Needham Maintains Buy Rating on FuboTV, Adjusts Price Target |  |
| follow_through_long (small) | SILC | 1 | 45.36 | no news |  |  |
| forward_split_long (main) | SITM | 1 | 130.09 | reverse split | SITM 8-K Item 5.03: Amendments to Articles of Incorporation or Bylaws |  |
| gap_fail_short (main) | MOD | -1 | 189.06 | m&a | Samsung Electronics in Advanced Talks to Acquire Modexus Solutions for $15 Billion | filing_same |
| leader_pullback_long (main) | ECO | 1 | 84.42 | no news |  |  |
| leader_pullback_long (main) | PD | 1 | 16.88 | filing/other news | PagerDuty to Present at the 2026 Raymond James Technology, Media, Telecom and Consumer Conference |  |
| leader_shock_long (main) | ETON | 1 | 61.54 | filing/other news | ETON Chief Operating Officer Radosavljevic Danka sold 100,000 shares at about $66.56 |  |
| leader_shock_long (main) | SAIL | 1 | 23.57 | contract/deal | SailPoint Announces Availability of AgentCore Integrations and Secret Protection |  |
| lev_etf_panic_long (main) | SOXL | 1 | 33.36 | no news |  |  |
| lockup_short (main) | DPC | -1 | 33.02 | no news |  |  |
| new_low_capitulation_long (main) | BHF | 1 | 35.76 | m&a | Brighthouse Financial Announces Decision to Terminate Merger Agreement with Aquarian |  |
| new_low_capitulation_long (main) | BKV | 1 | 11.44 | offering | BKV Corporation Announces Launch of Public Offering of Common Stock |  |
| short_ratio_low_long (main) | ASH | 1 | 71.73 | legal | $HAREHOLDER ALERT: The M&A Class Action Firm Announces An Investigation of Ashland Inc. (NYSE: ASH) |  |
| short_ratio_low_long (main) | EZPW | 1 | 24.3 | no news |  |  |
| short_ratio_low_long (main) | GL | 1 | 155.11 | filing/other news | AM Best Affirms Credit Ratings of Globe Life Inc. and Its Subsidiaries |  |
| short_ratio_low_long (main) | KNTK | 1 | 58.81 | no news |  |  |
| short_ratio_low_long (main) | LIND | 1 | 40.43 | legal | $HAREHOLDER ALERT: The M&A Class Action Firm Announces An Investigation of Lindblad Expeditions Hold |  |

Not scored here (intraday ideas, scored by the loop's own forward log): crash_odds_capped_short, crash_odds_more_short, crash_odds_short, crash_odds_short_v2, dtc_short (FileNotFoundError), ext_volume_gap_fade_short, ext_volume_gap_long, ext_volume_gapdown_rebound_long, insider_buyback_book_long, insider_crowded_long (FileNotFoundError), intraday_condition_entry_long, intraday_gap_entry_long, overnight_attention_long, premarket_gap_fade_intraday_short, si_breakout_long (FileNotFoundError), si_cover_long (FileNotFoundError), smallcap_fade_short_book, squeeze_short_live_rule, stocks_in_play_orb, strategy_switch_book, strategy_switch_v10, strategy_switch_v11, strategy_switch_v2, strategy_switch_v3, strategy_switch_v4, strategy_switch_v5, strategy_switch_v6, strategy_switch_v7, strategy_switch_v8, strategy_switch_v9

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes

- **Near miss signal: reverse_split_short (small) on VIVS.** VivoSim Labs announced a 1-for-20 reverse split on 3 Dec (Alpaca news). The split is the catalyst and there was no other headline today, which is the setup the idea wants. The pipeline's shadow step recorded the same signal, so the two agree.
- **Borrow: not available.** Alpaca marks VIVS not shortable and hard to borrow, and VIVS is not in tonight's IBKR borrowable list (5,698 names). The trade is recorded as a paper result only. This is the first live data point on the open question for this idea: its best backtest names are tiny, and tiny names after a reverse split are often unborrowable.
- **Market backdrop:** second down day running (SPY -1.0%, QQQ -1.6%, IWM -1.6%, VIXY +5.3%), after Friday's reversal in small-cap movers. Long dip ideas fired widely (washout_long 9, new_low_capitulation_long 2), which is what they do in a falling market and is why they failed the random-stock test.
- **News on the other signals:** the same takeover headline (Samsung in talks to acquire MOD) set off three ideas on MOD at once, two shorts and one long. A takeover bid pins the price near the offer, so none of those rules suits it. BHF (merger terminated) and BKV (share offering) each triggered both a short and a long dip idea. These are worth excluding by catalyst type once the news tracker has enough history.
- **Drift:** no closed live trades yet for any idea, so nothing to compare with backtests.
- Not scored tonight: the ideas that need their own simulators (crash-odds shorts, extended-hours fades, the short book), which the research loop's forward log covers, and dtc_short (its short-interest data file is not in this checkout).
