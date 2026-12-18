# Strategy switcher (forward test, records only)

Signals from 2026-12-18. Conditions: VIX 20-30, S&P trend down, movers hot (from an older research file).

Picks for the next open:

1. BEP (buy) from first_new_high_long main, expected +5.41%
2. CSCO (buy) from first_new_high_long main, expected +5.41%
3. MLYS (buy) from new_low_capitulation_long small, expected +1.76%

Record (started on 2026-12-04 with 27 positions already held): 19 closed at +1.82% a trade, 26 open; picks made live: 18, closed 4 at -9.50%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +9.13% | bot | - |
| squeeze_short_live_rule | small | short | ON | +8.72% | bot | - |
| first_new_high_long | main | long | ON | +5.41% | bot | BEP, CSCO |
| crash_odds_short | main | short | ON | +5.03% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| ext_volume_gap_fade_short | small | short | ON | +3.60% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| extension_short | main | short | ON | +3.04% | bot | - |
| gap_hold_long | small | long | ON | +2.59% | bot | - |
| deadcat_short | small | short | ON | +2.44% | bot | - |
| gap_hold_long | main | long | ON | +2.38% | bot | - |
| crash_odds_short | small | short | ON | +2.31% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| new_low_capitulation_long | small | long | ON | +1.76% | bot | MLYS, WGO |
| reverse_split_short | small | short | off | +0.26% | bot | - |
| ext_volume_gap_fade_short | main | short | off | +0.17% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| extension_short | small | short | off | +0.12% | bot | - |
| new_low_capitulation_long | main | long | off | +0.10% | bot | - |
| first_new_high_long | small | long | off | -0.81% | bot | - |
| deadcat_short | main | short | off | -1.84% | bot | - |
| insider_buyback_book_long | main | long | off | -2.44% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | - |
| lottery_short | main | short | off | - | bot | - |
| lottery_short | small | short | off | - | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
| buyback_shrink_long | main | long | off | - | bot | - |
| buyback_shrink_long | small | long | off | - | bot | - |
