# Strategy switcher (forward test, records only)

Signals from 2026-12-22. Conditions: VIX <20, S&P trend down, movers normal (from an older research file).

Picks for the next open:

1. CGEM (buy) from new_low_capitulation_long small, expected +2.30%

Record (started on 2026-12-04 with 27 positions already held): 22 closed at -0.20% a trade, 28 open; picks made live: 23, closed 5 at -9.65%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +9.92% | bot | - |
| buyback_shrink_long | small | long | ON | +8.61% | bot | - |
| crash_odds_short | main | short | ON | +6.45% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| crash_odds_short | small | short | ON | +6.17% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| buyback_shrink_long | main | long | ON | +5.80% | bot | - |
| insider_buyback_book_long | main | long | ON | +5.62% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | - |
| squeeze_short_live_rule | small | short | ON | +5.32% | bot | - |
| reverse_split_short | small | short | ON | +4.89% | bot | - |
| deadcat_short | small | short | ON | +2.92% | bot | - |
| new_low_capitulation_long | small | long | ON | +2.30% | bot | CGEM |
| gap_hold_long | main | long | ON | +1.88% | bot | - |
| gap_hold_long | small | long | ON | +1.54% | bot | - |
| first_new_high_long | main | long | ON | +1.25% | bot | - |
| first_new_high_long | small | long | off | +0.45% | bot | - |
| ext_volume_gap_fade_short | main | short | off | +0.33% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| deadcat_short | main | short | off | -0.35% | bot | - |
| new_low_capitulation_long | main | long | off | -0.82% | bot | - |
| lottery_short | small | short | off | -1.09% | bot | - |
| lottery_short | main | short | off | -2.03% | bot | - |
| ext_volume_gap_fade_short | small | short | off | - | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| extension_short | main | short | off | - | bot | - |
| extension_short | small | short | off | - | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
