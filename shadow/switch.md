# Strategy switcher (forward test, records only)

Signals from 2026-12-04. Conditions: VIX 20-30, S&P trend down, movers hot.

Picks for the next open:

1. SLGL (short) from squeeze_short_live_rule small, expected +9.39%
2. BNAI (short) from crash_odds_short small, expected +3.42%

Record (started on 2026-12-04 with 27 positions already held): 0 closed at - a trade, 27 open; picks made live: 0, closed 0 at -.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| squeeze_short_live_rule | small | short | ON | +9.39% | bot | SLGL |
| reverse_split_short | main | short | ON | +8.25% | bot | - |
| first_new_high_long | main | long | ON | +5.79% | bot | - |
| crash_odds_short | main | short | ON | +5.48% | research | - |
| ext_volume_gap_fade_short | small | short | ON | +3.59% | not wired (decided at 09:00 New York from pre-market volume; not in the pre-market scan yet) | - |
| crash_odds_short | small | short | ON | +3.42% | research | BNAI |
| extension_short | main | short | ON | +2.77% | bot | - |
| deadcat_short | small | short | ON | +2.15% | bot | - |
| gap_hold_long | main | long | ON | +1.92% | bot | - |
| new_low_capitulation_long | small | long | ON | +1.24% | bot | - |
| ext_volume_gap_fade_short | main | short | off | +0.18% | not wired (decided at 09:00 New York from pre-market volume; not in the pre-market scan yet) | - |
| reverse_split_short | small | short | off | -0.08% | bot | - |
| first_new_high_long | small | long | off | -0.31% | bot | - |
| new_low_capitulation_long | main | long | off | -0.41% | bot | - |
| gap_hold_long | small | long | off | -0.72% | bot | - |
| deadcat_short | main | short | off | -0.80% | bot | VSXY |
| extension_short | small | short | off | -0.80% | bot | - |
| insider_buyback_book_long | main | long | off | -2.87% | not wired (needs a live SEC insider filings feed) | - |
| lottery_short | main | short | off | - | bot | - |
| lottery_short | small | short | off | - | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
| buyback_shrink_long | main | long | off | - | bot | - |
| buyback_shrink_long | small | long | off | - | bot | - |
