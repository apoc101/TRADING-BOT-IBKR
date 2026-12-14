# Strategy switcher (forward test, records only)

Signals from 2026-12-14. Conditions: VIX 20-30, S&P trend down, movers normal (from an older research file).

Picks for the next open:

1. SKYD (buy) from insider_buyback_book_long main, expected +0.80%

Record (started on 2026-12-04 with 27 positions already held): 11 closed at +1.25% a trade, 30 open; picks made live: 14, closed 1 at -2.55%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +10.72% | bot | - |
| squeeze_short_live_rule | small | short | ON | +7.30% | bot | - |
| crash_odds_short | main | short | ON | +7.09% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| reverse_split_short | small | short | ON | +4.29% | bot | - |
| buyback_shrink_long | small | long | ON | +3.45% | bot | - |
| gap_hold_long | small | long | ON | +3.42% | bot | - |
| crash_odds_short | small | short | ON | +3.35% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| deadcat_short | small | short | ON | +2.99% | bot | - |
| ext_volume_gap_fade_short | small | short | ON | +2.75% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| extension_short | main | short | ON | +2.00% | bot | - |
| insider_buyback_book_long | main | long | ON | +0.80% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | SKYD |
| first_new_high_long | main | long | off | +0.40% | bot | - |
| new_low_capitulation_long | main | long | off | +0.33% | bot | - |
| new_low_capitulation_long | small | long | off | -0.05% | bot | IMNM, KURA, PLAY, XPRO |
| ext_volume_gap_fade_short | main | short | off | -0.19% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| gap_hold_long | main | long | off | -0.29% | bot | - |
| buyback_shrink_long | main | long | off | -0.37% | bot | - |
| deadcat_short | main | short | off | -0.63% | bot | - |
| first_new_high_long | small | long | off | -0.85% | bot | MICC |
| extension_short | small | short | off | -1.30% | bot | - |
| lottery_short | small | short | off | -2.50% | bot | - |
| lottery_short | main | short | off | -2.78% | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
