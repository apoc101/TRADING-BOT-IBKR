# Strategy switcher (forward test, records only)

Signals from 2026-12-10. Conditions: VIX 20-30, S&P trend down, movers normal.

Picks for the next open:

1. MATW (buy) from gap_hold_long small, expected +3.74%
2. ASIX (buy) from new_low_capitulation_long small, expected +3.39%
3. DAKT (buy) from new_low_capitulation_long small, expected +3.39%

Record (started on 2026-12-04 with 27 positions already held): 9 closed at +2.17% a trade, 26 open; picks made live: 8, closed 0 at -.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +8.92% | bot | - |
| squeeze_short_live_rule | small | short | ON | +7.13% | bot | - |
| crash_odds_short | main | short | ON | +6.57% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| buyback_shrink_long | small | long | ON | +3.94% | bot | - |
| gap_hold_long | small | long | ON | +3.74% | bot | MATW |
| new_low_capitulation_long | small | long | ON | +3.39% | bot | ASIX, DAKT, FG, MEC |
| reverse_split_short | small | short | ON | +3.03% | bot | - |
| deadcat_short | small | short | ON | +2.28% | bot | - |
| extension_short | main | short | ON | +2.02% | bot | - |
| crash_odds_short | small | short | ON | +1.81% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| ext_volume_gap_fade_short | small | short | ON | +1.62% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | main | long | ON | +1.43% | bot | - |
| insider_buyback_book_long | main | long | ON | +0.87% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | CLF, MTDR |
| gap_hold_long | main | long | off | +0.06% | bot | - |
| ext_volume_gap_fade_short | main | short | off | -0.07% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| new_low_capitulation_long | main | long | off | -0.44% | bot | BIRK |
| buyback_shrink_long | main | long | off | -0.47% | bot | - |
| first_new_high_long | small | long | off | -0.57% | bot | - |
| deadcat_short | main | short | off | -0.72% | bot | - |
| lottery_short | small | short | off | -1.77% | bot | - |
| extension_short | small | short | off | -1.87% | bot | - |
| lottery_short | main | short | off | -5.40% | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
