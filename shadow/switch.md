# Strategy switcher (forward test, records only)

Signals from 2026-12-28. Conditions: VIX <20, S&P trend up, movers cold (from an older research file).

Picks for the next open:

1. SMX (short) from reverse_split_short small, expected +3.25%

Record (started on 2026-12-04 with 27 positions already held): 25 closed at -3.66% a trade, 29 open; picks made live: 27, closed 8 at -16.93%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +8.75% | bot | - |
| crash_odds_short | small | short | ON | +5.83% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| crash_odds_short | main | short | ON | +5.51% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| squeeze_short_live_rule | small | short | ON | +3.97% | bot | - |
| extension_short | main | short | ON | +3.88% | bot | - |
| reverse_split_short | small | short | ON | +3.25% | bot | SMX |
| first_new_high_long | main | long | ON | +2.11% | bot | - |
| deadcat_short | small | short | ON | +1.68% | bot | - |
| ext_volume_gap_fade_short | main | short | ON | +1.42% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | small | long | ON | +1.35% | bot | - |
| insider_buyback_book_long | main | long | off | +0.29% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | - |
| buyback_shrink_long | main | long | off | +0.22% | bot | - |
| gap_hold_long | small | long | off | +0.02% | bot | - |
| deadcat_short | main | short | off | +0.01% | bot | - |
| ext_volume_gap_fade_short | small | short | off | +0.00% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| tax_loss_rebound_long | small | long | off | -0.07% | bot | - |
| lottery_short | small | short | off | -0.18% | bot | - |
| gap_hold_long | main | long | off | -0.22% | bot | - |
| new_low_capitulation_long | main | long | off | -0.30% | bot | - |
| buyback_shrink_long | small | long | off | -0.42% | bot | - |
| lottery_short | main | short | off | -0.74% | bot | - |
| new_low_capitulation_long | small | long | off | -1.23% | bot | - |
| extension_short | small | short | off | -1.52% | bot | - |
| tax_loss_rebound_long | main | long | off | -2.82% | bot | - |
