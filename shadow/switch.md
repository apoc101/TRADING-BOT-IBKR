# Strategy switcher (forward test, records only)

Signals from 2026-12-10. Conditions: VIX 20-30, S&P trend down, movers hot (from an older research file).

Picks for the next open:

1. ASIX (buy) from new_low_capitulation_long small, expected +1.24%
2. DAKT (buy) from new_low_capitulation_long small, expected +1.24%
3. FG (buy) from new_low_capitulation_long small, expected +1.24%

Record (started on 2026-12-04 with 27 positions already held): 9 closed at +2.17% a trade, 26 open; picks made live: 8, closed 0 at -.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| squeeze_short_live_rule | small | short | ON | +9.40% | bot | - |
| reverse_split_short | main | short | ON | +8.25% | bot | - |
| first_new_high_long | main | long | ON | +5.80% | bot | - |
| crash_odds_short | main | short | ON | +5.26% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| ext_volume_gap_fade_short | small | short | ON | +3.59% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| crash_odds_short | small | short | ON | +3.48% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| extension_short | main | short | ON | +2.77% | bot | - |
| deadcat_short | small | short | ON | +2.15% | bot | - |
| gap_hold_long | main | long | ON | +1.92% | bot | - |
| new_low_capitulation_long | small | long | ON | +1.24% | bot | ASIX, DAKT, FG, MEC |
| ext_volume_gap_fade_short | main | short | off | +0.17% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| reverse_split_short | small | short | off | -0.08% | bot | - |
| first_new_high_long | small | long | off | -0.35% | bot | - |
| new_low_capitulation_long | main | long | off | -0.40% | bot | BIRK |
| gap_hold_long | small | long | off | -0.73% | bot | MATW |
| deadcat_short | main | short | off | -0.76% | bot | - |
| extension_short | small | short | off | -0.80% | bot | - |
| insider_buyback_book_long | main | long | off | -2.87% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | CLF, MTDR |
| lottery_short | main | short | off | - | bot | - |
| lottery_short | small | short | off | - | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
| buyback_shrink_long | main | long | off | - | bot | - |
| buyback_shrink_long | small | long | off | - | bot | - |
