# Nightly strategy review: 2026-12-15

The research loop's ideas applied to today's real prices and news. Records only, no orders. Net = after IBKR Tiered fees, slippage and (shorts) borrow, $500 trades, next-open entry. * = near miss being watched.

_Per-trade figures are PROVISIONAL: the shared price panel still lacks most stocks delisted since late 2022, and short results were gated on borrow about 2.5x too cheap. The research loop is fixing both (audit, 11 Dec 2026)._

Signals: research loop's shared signals-of-the-day file.

Market: SPY -1.3% | QQQ -0.8% | IWM -1.3% | VIXY +2.2%

# Near misses (the ideas closest to passing)

## New signals (would enter at the next open; borrow = Alpaca, ibkr_fee_pct = IBKR fee % a year) (0)

None.

## Trades that closed today (1)

| idea | sym | signal_date | days | net | news_tag | headline |
|---|---|---|---|---|---|---|
| reverse_split_short * (small) | RC | 2026-12-08 | 5 | +29.4% | reverse split | Ready Capital Corporation Announces Effectiveness of One-for-Ten Reverse Stock Split |

## Open trades, marked at today's close (3)

| idea | sym | signal_date | days | net | news_tag |
|---|---|---|---|---|---|
| deadcat_short * (small) | MEI | 2026-12-11 | 2 | -3.9% | analyst |
| gap_hold_long * (main) | MBX | 2026-12-09 | 4 | +3.9% | offering |
| reverse_split_short * (small) | CYPH | 2026-12-11 | 2 | +8.3% | no news |

# Other ideas (failed the gates; watched in case they start working)

| family | tier | new signals | closed today | closed today net | open | open mark |
|---|---|---|---|---|---|---|
| accumulation_breakout_long | small | 0 | 0 |  | 1 | -2.0% |
| activist_13d_long | small | 0 | 0 |  | 1 | -9.2% |
| bear_market_leader_long | main | 3 | 0 |  | 18 | -2.4% |
| bear_market_leader_long | small | 3 | 0 |  | 17 | -1.8% |
| bear_rally_fade_short | main | 1 | 0 |  | 4 | +3.2% |
| bear_rally_fade_short | small | 3 | 0 |  | 8 | +2.6% |
| close_location_long | main | 0 | 0 |  | 6 | -1.1% |
| close_location_long | small | 0 | 0 |  | 7 | +1.4% |
| coil_breakout_long | small | 0 | 0 |  | 1 | -0.5% |
| crash_drift_short | main | 1 | 0 |  | 8 | -0.3% |
| crash_drift_short | small | 0 | 0 |  | 1 | +24.6% |
| deadcat_short | main | 0 | 0 |  | 1 | -2.5% |
| dividend_month_long | main | 2 | 0 |  | 3 | -2.1% |
| dividend_month_long | small | 2 | 0 |  | 0 |  |
| dividend_stop_short | small | 0 | 0 |  | 1 | +3.3% |
| earnings_premium_long | main | 3 | 0 |  | 8 | -3.2% |
| earnings_premium_long | small | 1 | 0 |  | 2 | -3.1% |
| extension_short | small | 1 | 0 |  | 0 |  |
| first_new_high_long | small | 0 | 0 |  | 2 | +0.8% |
| forward_split_long | main | 0 | 0 |  | 1 | +4.8% |
| gap_down_reclaim_long | small | 0 | 0 |  | 1 | +2.5% |
| gap_fail_short | small | 0 | 0 |  | 1 | +7.4% |
| gap_hold_long | small | 0 | 0 |  | 1 | -5.3% |
| high52_proximity_long | main | 0 | 0 |  | 9 | -0.6% |
| high52_proximity_long | small | 0 | 0 |  | 8 | -0.2% |
| intraday_reversal_long | main | 0 | 0 |  | 12 | -1.5% |
| intraday_reversal_long | small | 0 | 0 |  | 20 | -2.2% |
| ipo_base_breakout_long | small | 0 | 0 |  | 1 | -5.7% |
| ipo_breakdown_short | small | 0 | 0 |  | 1 | -6.4% |
| late_results_short | main | 0 | 0 |  | 3 | +5.7% |
| leader_pullback_long | main | 0 | 0 |  | 3 | +2.9% |
| leader_pullback_long | small | 0 | 0 |  | 1 | -13.8% |
| leader_shock_long | main | 0 | 1 | -11.0% | 4 | -1.1% |
| lev_etf_panic_long | main | 0 | 1 | -4.6% | 0 |  |
| lev_etf_trend_dip_long | main | 0 | 1 | -7.3% | 0 |  |
| lev_etf_trend_dip_long | small | 1 | 0 |  | 0 |  |
| lockup_short | main | 0 | 0 |  | 3 | -0.6% |
| lockup_short | small | 1 | 0 |  | 2 | -2.4% |
| low_vol_long | main | 0 | 0 |  | 3 | -0.5% |
| low_vol_long | small | 0 | 0 |  | 1 | -1.8% |
| month_end_losers_long | main | 0 | 0 |  | 30 | -1.9% |
| month_end_losers_long | small | 0 | 0 |  | 10 | -2.6% |
| new_low_capitulation_long | main | 0 | 0 |  | 8 | -6.4% |
| new_low_capitulation_long | small | 0 | 0 |  | 9 | -0.4% |
| newsless_reversal_long | main | 0 | 0 |  | 27 | -2.2% |
| newsless_reversal_long | small | 0 | 0 |  | 27 | -1.7% |
| overnight_momentum_long | main | 0 | 0 |  | 3 | +1.5% |
| overnight_momentum_long | small | 0 | 0 |  | 8 | +2.3% |
| post_exdiv_rebound_long | main | 13 | 0 |  | 3 | -0.1% |
| post_exdiv_rebound_long | small | 2 | 0 |  | 0 |  |
| pre_holiday_long | main | 0 | 30 | -1.7% | 0 |  |
| pre_holiday_long | small | 0 | 10 | -0.8% | 0 |  |
| quiet_period_long | small | 0 | 0 |  | 3 | -4.7% |
| reverse_split_short | main | 0 | 0 |  | 1 | +8.8% |
| short_capitulation_long | main | 5 | 0 |  | 11 | -5.1% |
| short_capitulation_long | small | 4 | 0 |  | 2 | -0.9% |
| short_into_rally_short | main | 1 | 0 |  | 0 |  |
| short_into_rally_short | small | 1 | 0 |  | 0 |  |
| short_ratio_low_long | main | 0 | 0 |  | 14 | -2.3% |
| short_ratio_low_long | small | 0 | 0 |  | 44 | -5.0% |
| si_breakout_long | main | 2 | 0 |  | 1 | -0.1% |
| si_breakout_long | small | 0 | 0 |  | 3 | -2.1% |
| theme_laggard_long | main | 1 | 0 |  | 13 | -7.4% |
| theme_laggard_long | small | 1 | 0 |  | 2 | -5.8% |
| turn_of_month_momentum_long | main | 0 | 0 |  | 17 | -0.5% |
| turn_of_month_momentum_long | small | 0 | 0 |  | 15 | -1.8% |
| volume_quiet_long | main | 2 | 0 |  | 39 | -3.1% |
| volume_quiet_long | small | 1 | 0 |  | 20 | -1.5% |
| washout_long | main | 2 | 0 |  | 30 | -0.7% |

Their new signals today:

| idea | sym | side | price | news_tag | headline | movers_driver |
|---|---|---|---|---|---|---|
| bear_market_leader_long (main) | KOD | 1 | 123.089996 | fda/clinical | Kodiak Sciences to Present Topline Results on December 15, 2026 from PEAK Pivotal Phase 3 Study of K |  |
| bear_market_leader_long (main) | RLAY | 1 | 22.809999 | fda/clinical | Relay Therapeutics Announces Updated Interim Clinical Data for Zovegalisib in Patients with PIK3CA-D | filing_same |
| bear_market_leader_long (main) | XERS | 1 | 20.24 | no news |  |  |
| bear_market_leader_long (small) | EGG | 1 | 13.27 | no news |  |  |
| bear_market_leader_long (small) | IRD | 1 | 6.21 | filing/other news | Opus Genetics Reports Inducement Grants under NASDAQ Listing Rule 5635(c)(4) |  |
| bear_market_leader_long (small) | PRTH | 1 | 7.94 | filing/other news | PRTH Chief Accounting Officer Kumar Rajiv sold 10,000 shares at about $8.00 |  |
| bear_rally_fade_short (main) | ORCL | -1 | 108.32 | earnings | Oracle announces Strong Q2 Results, beating revenue guidance by nearly $1 billion |  |
| bear_rally_fade_short (small) | BYND | -1 | 10.69 | no news |  | other |
| bear_rally_fade_short (small) | HSAI | -1 | 14.76 | no news |  |  |
| bear_rally_fade_short (small) | PLAY | -1 | 6.05 | earnings | Dave & Buster’s Reports Third Quarter 2026 Financial Results | filing_same |
| crash_drift_short (main) | ABSI | -1 | 6.855 | fda/clinical | Absci to Announce Interim Data from the Phase 1/2a HEADLINE™ Trial of ABS-201 for Pattern Hair Loss  |  |
| dividend_month_long (main) | CRM | 1 | 161.100006 | analyst | Canaccord Genuity Cuts Salesforce Price Target to $225 |  |
| dividend_month_long (main) | CVBF | 1 | 19.209999 | no news |  |  |
| dividend_month_long (small) | BFC | 1 | 119.860001 | analyst | Piper Sandler Adjusts Price Target on Bank First to $143 From $161 |  |
| dividend_month_long (small) | JILL | 1 | 9.72 | no news |  |  |
| earnings_premium_long (main) | NEOG | 1 | 10.21 | no news |  |  |
| earnings_premium_long (main) | PENG | 1 | 35.32 | no news |  |  |
| earnings_premium_long (main) | STZ | 1 | 140.75 | insider/stake | Constellation Brands Launches Corona Non-Alcoholic 'Dry-ish Dispatch' Sweepstakes |  |
| earnings_premium_long (small) | WS | 1 | 31.969999 | no news |  |  |
| extension_short (small) | BYND | -1 | 10.69 | no news |  | other |
| lev_etf_trend_dip_long (small) | CURE | 1 | 140.070007 | no news |  |  |
| lockup_short (small) | LIME | -1 | 15.4 | no news |  |  |
| post_exdiv_rebound_long (main) | ARCC | 1 | 17.6 | no news |  |  |
| post_exdiv_rebound_long (main) | ARR | 1 | 11.68 | no news |  |  |
| post_exdiv_rebound_long (main) | BBY | 1 | 90.980003 | no news |  |  |

Other ideas' trades closed today, by catalyst on the signal day:

| news_tag | trades | net/trade |
|---|---|---|
| analyst | 3 | -3.6% |
| contract/deal | 1 | -2.0% |
| filing/other news | 4 | -1.2% |
| m&a | 2 | -3.1% |
| no news | 33 | -1.8% |

## Live vs backtest drift (all closed review trades so far)

| family | tier | live trades | live net/trade | live win rate | backtest net/trade | gap vs backtest |
|---|---|---|---|---|---|---|
| bear_rally_fade_short | main | 1 | -31.1% | +0.0% | -0.6% | -30.5% |
| follow_through_long | main | 3 | +8.1% | +66.7% | -0.2% | +8.3% |
| follow_through_long | small | 4 | +1.6% | +50.0% | -1.2% | +2.8% |
| gap_fail_short | main | 1 | -31.1% | +0.0% | -0.8% | -30.3% |
| gap_fail_short | small | 1 | +8.5% | +100.0% | -1.3% | +9.8% |
| leader_shock_long | main | 3 | -3.8% | +33.3% | -0.3% | -3.6% |
| lev_etf_panic_long | main | 2 | -7.7% | +0.0% | +0.8% | -8.5% |
| lev_etf_panic_long | small | 1 | -16.4% | +0.0% | +0.2% | -16.5% |
| lev_etf_trend_dip_long | main | 1 | -7.3% | +0.0% | +4.3% | -11.6% |
| pre_holiday_long | main | 90 | -1.5% | +25.6% | -0.3% | -1.3% |
| pre_holiday_long | small | 30 | -1.0% | +23.3% | -0.3% | -0.7% |
| reverse_split_short | small | 2 | +15.1% | +100.0% | +8.3% | +6.8% |

## Does the news explain it? Closed trades by catalyst on the signal day

| news_tag | trades | net/trade | win rate |
|---|---|---|---|
| analyst | 7 | -1.7% | 29% |
| contract/deal | 3 | -2.6% | 0% |
| earnings | 1 | -4.5% | 0% |
| fda/clinical | 2 | +0.3% | 50% |
| filing/other news | 10 | -2.6% | 20% |
| guidance | 1 | -2.2% | 0% |
| m&a | 7 | -6.1% | 29% |
| no news | 107 | -1.4% | 28% |
| reverse split | 1 | +29.4% | 100% |

Sources: research loop ledger (project files autolab/ledger), crawler feed (paper-log crawler/days), Alpaca news, movers ledger (movers-research), Alpaca daily SIP bars, Alpaca borrow flags.


## Notes
- Second near-miss trade closed: reverse_split_short small on RC, +29.4% net after 5 days. IBKR borrow was cheap (~0.67%/yr, 200k shares), so the real result would be about the same. Together with VIVS (+0.9% on the loop's estimate, likely a loss at its ~188%/yr fee), the reverse-split short is 2 for 2 on paper, and the borrow fee is what separates a real winner from a paper one.
- Open: CYPH +8.3% (reverse_split_short, IBKR ~2.1%/yr), MBX +3.9% (gap_hold_long), MEI -3.9% (deadcat_short).
- Third down day in a row (SPY -1.3%, IWM -1.3%). No new near-miss signals.
