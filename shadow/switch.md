# Strategy switcher (forward test, records only)

Signals from 2026-12-24. Conditions: VIX <20, S&P trend up, movers normal (from an older research file).

Picks for the next open: none.


Record (started on 2026-12-04 with 27 positions already held): 24 closed at -1.91% a trade, 30 open; picks made live: 27, closed 7 at -12.82%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +10.82% | bot | - |
| squeeze_short_live_rule | small | short | ON | +10.11% | bot | - |
| crash_odds_short | small | short | ON | +9.22% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| crash_odds_short | main | short | ON | +8.28% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| reverse_split_short | small | short | ON | +7.68% | bot | - |
| lottery_short | small | short | ON | +5.10% | bot | - |
| extension_short | main | short | ON | +2.32% | bot | - |
| deadcat_short | small | short | ON | +1.98% | bot | - |
| first_new_high_long | main | long | ON | +1.77% | bot | - |
| ext_volume_gap_fade_short | small | short | ON | +1.45% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| tax_loss_rebound_long | main | long | ON | +1.28% | bot | - |
| gap_hold_long | main | long | ON | +1.22% | bot | - |
| lottery_short | main | short | ON | +1.19% | bot | - |
| buyback_shrink_long | main | long | ON | +0.61% | bot | - |
| ext_volume_gap_fade_short | main | short | off | +0.38% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | small | long | off | +0.37% | bot | - |
| gap_hold_long | small | long | off | -0.00% | bot | - |
| deadcat_short | main | short | off | -0.42% | bot | - |
| new_low_capitulation_long | main | long | off | -0.46% | bot | - |
| insider_buyback_book_long | main | long | off | -0.62% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | - |
| new_low_capitulation_long | small | long | off | -1.79% | bot | - |
| buyback_shrink_long | small | long | off | -1.90% | bot | - |
| tax_loss_rebound_long | small | long | off | -3.53% | bot | - |
| extension_short | small | short | off | -4.14% | bot | - |
