# Strategy switcher (forward test, records only)

Signals from 2026-12-15. Conditions: VIX 20-30, S&P trend down, movers normal (from an older research file).

Picks for the next open: none.


Record (started on 2026-12-04 with 27 positions already held): 12 closed at +3.60% a trade, 29 open; picks made live: 14, closed 2 at +13.43%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +11.21% | bot | - |
| squeeze_short_live_rule | small | short | ON | +7.24% | bot | - |
| crash_odds_short | main | short | ON | +6.62% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| reverse_split_short | small | short | ON | +4.30% | bot | - |
| gap_hold_long | small | long | ON | +3.41% | bot | - |
| deadcat_short | small | short | ON | +3.02% | bot | - |
| crash_odds_short | small | short | ON | +2.84% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| ext_volume_gap_fade_short | small | short | ON | +2.75% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| extension_short | main | short | ON | +1.99% | bot | - |
| buyback_shrink_long | small | long | ON | +0.96% | bot | - |
| first_new_high_long | main | long | off | +0.40% | bot | - |
| new_low_capitulation_long | main | long | off | +0.33% | bot | - |
| new_low_capitulation_long | small | long | off | -0.05% | bot | - |
| insider_buyback_book_long | main | long | off | -0.07% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | BLBD, LMND |
| ext_volume_gap_fade_short | main | short | off | -0.19% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| gap_hold_long | main | long | off | -0.29% | bot | - |
| buyback_shrink_long | main | long | off | -0.54% | bot | - |
| deadcat_short | main | short | off | -0.62% | bot | - |
| first_new_high_long | small | long | off | -0.85% | bot | - |
| extension_short | small | short | off | -1.31% | bot | BYND |
| lottery_short | small | short | off | -2.49% | bot | - |
| lottery_short | main | short | off | -2.77% | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
