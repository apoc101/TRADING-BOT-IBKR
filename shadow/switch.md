# Strategy switcher (forward test, records only)

Signals from 2026-12-31. Conditions: VIX <20, S&P trend down, movers cold (from an older research file).

Picks for the next open:

1. DAN (buy) from buyback_shrink_long main, expected +3.92%
2. FLR (buy) from buyback_shrink_long main, expected +3.92%
3. PAYC (buy) from buyback_shrink_long main, expected +3.92%

Record (started on 2026-12-04 with 27 positions already held): 32 closed at -1.27% a trade, 27 open; picks made live: 32, closed 9 at -5.10%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +9.37% | bot | - |
| squeeze_short_live_rule | small | short | ON | +6.01% | bot | - |
| reverse_split_short | small | short | ON | +5.30% | bot | - |
| crash_odds_short | small | short | ON | +4.82% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| new_low_capitulation_long | small | long | ON | +4.54% | bot | - |
| buyback_shrink_long | main | long | ON | +3.92% | bot | DAN, FLR, PAYC, ZD |
| first_new_high_long | main | long | ON | +2.98% | bot | - |
| gap_hold_long | small | long | ON | +2.83% | bot | TGB |
| new_low_capitulation_long | main | long | ON | +2.80% | bot | - |
| deadcat_short | small | short | ON | +2.63% | bot | - |
| ext_volume_gap_fade_short | small | short | ON | +1.97% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| buyback_shrink_long | small | long | ON | +1.02% | bot | CARS, CLYM, CPK, DIN, MD, NOMD, NVRI, OBE, PRKS, SLGL, TRS, TRST, WRLD, YELP, ZUMZ, ZYME |
| ext_volume_gap_fade_short | main | short | ON | +0.72% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | small | long | off | +0.27% | bot | - |
| insider_buyback_book_long | main | long | off | +0.14% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | CRK |
| deadcat_short | main | short | off | -0.31% | bot | - |
| lottery_short | main | short | off | -2.10% | bot | ALKS, ARQQ, AVAV, CHWY, FEIM, MBX, MOD, NTSK, QNT, WOLF |
| lottery_short | small | short | off | -4.27% | bot | BLSM, BNAI, BYND, CARS, IAM, JEM, MEI, NUS, TRLN, XIFR |
| crash_odds_short | main | short | off | - | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| extension_short | main | short | off | - | bot | - |
| extension_short | small | short | off | - | bot | - |
| gap_hold_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | main | long | off | - | bot | - |
| tax_loss_rebound_long | small | long | off | - | bot | - |
