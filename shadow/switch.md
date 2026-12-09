# Strategy switcher (forward test, records only)

Signals from 2026-12-09. Conditions: VIX 20-30, S&P trend down, movers normal (from an older research file).

Picks for the next open:

1. MAMA (buy) from new_low_capitulation_long small, expected +3.40%
2. FRHC (buy) from insider_buyback_book_long main, expected +0.87%
3. NE (buy) from insider_buyback_book_long main, expected +0.87%

Record (started on 2026-12-04 with 27 positions already held): 8 closed at +13.18% a trade, 25 open; picks made live: 6, closed 0 at -.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +8.92% | bot | - |
| squeeze_short_live_rule | small | short | ON | +7.13% | bot | - |
| crash_odds_short | main | short | ON | +6.38% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| buyback_shrink_long | small | long | ON | +3.94% | bot | - |
| gap_hold_long | small | long | ON | +3.74% | bot | - |
| new_low_capitulation_long | small | long | ON | +3.40% | bot | MAMA |
| reverse_split_short | small | short | ON | +3.03% | bot | - |
| deadcat_short | small | short | ON | +2.34% | bot | - |
| extension_short | main | short | ON | +2.02% | bot | - |
| crash_odds_short | small | short | ON | +1.75% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| ext_volume_gap_fade_short | small | short | ON | +1.61% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | main | long | ON | +1.44% | bot | - |
| insider_buyback_book_long | main | long | ON | +0.87% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | FRHC, NE, TEX, TSM |
| gap_hold_long | main | long | off | +0.04% | bot | MBX |
| ext_volume_gap_fade_short | main | short | off | -0.07% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| new_low_capitulation_long | main | long | off | -0.44% | bot | ORA, PLAB |
| buyback_shrink_long | main | long | off | -0.46% | bot | - |
| first_new_high_long | small | long | off | -0.57% | bot | - |
| deadcat_short | main | short | off | -0.71% | bot | - |
| lottery_short | small | short | off | -1.77% | bot | - |
| extension_short | small | short | off | -1.87% | bot | - |
| lottery_short | main | short | off | -5.42% | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
