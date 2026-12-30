# Strategy switcher (forward test, records only)

Signals from 2026-12-30. Conditions: VIX <20, S&P trend up, movers cold (from an older research file).

Picks for the next open: none.


Record (started on 2026-12-04 with 27 positions already held): 30 closed at -0.90% a trade, 28 open; picks made live: 31, closed 9 at -5.10%.

| Strategy | Tier | Side | On | Expected | Source | Candidates |
|---|---|---|---|---|---|---|
| reverse_split_short | main | short | ON | +8.30% | bot | - |
| crash_odds_short | small | short | ON | +5.96% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| crash_odds_short | main | short | ON | +5.24% | not wired (needs the crash-odds model; taken from the research loop's own signals when they are for the same day) | - |
| squeeze_short_live_rule | small | short | ON | +3.92% | bot | - |
| extension_short | main | short | ON | +3.88% | bot | - |
| reverse_split_short | small | short | ON | +3.22% | bot | - |
| first_new_high_long | main | long | ON | +2.11% | bot | - |
| deadcat_short | small | short | ON | +1.68% | bot | - |
| ext_volume_gap_fade_short | main | short | ON | +1.41% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| first_new_high_long | small | long | ON | +1.35% | bot | - |
| insider_buyback_book_long | main | long | off | +0.29% | bot (buyback part (share count down 3%+ a year) waits for live share counts; the two insider-buy parts run) | EFC, STRL |
| buyback_shrink_long | main | long | off | +0.22% | bot | - |
| deadcat_short | main | short | off | +0.02% | bot | - |
| gap_hold_long | small | long | off | +0.02% | bot | - |
| ext_volume_gap_fade_short | small | short | off | +0.00% | not wired (decided at 09:00 New York from pre-market volume; the bot's own list is under cross-check (records only)) | - |
| tax_loss_rebound_long | small | long | off | -0.10% | bot | ALIT, ALKT, AMSF, AORT, ARVN, AVBP, AVRX, AVTX, BBAR, BCAX, BETR, BGSI, CCB, CDNL, CIM, CLB, CLPT, COLL, CPS, CRMD, CTGO, DBVT, DFH, DQ, DRUG, EBS, ERII, FUBO, FVRR, GOOS, GRRR, GSHD, HNRG, HOV, IDR, IE, IMTX, IRLA, JKS, KRUS, KYTX, LOVE, LYEL, MEC, METC, MNRO, MNSO, MNTN, MUX, NAVI, NN, NNE, NPCE, NRDS, NUS, NXRT, OCUL, ODD, OFIX, OLMA, OPFI, OXLC, PAR, PHAT, PWP, REAX, RGNX, RMIX, ROCK, ROOT, SECZ, SES, SRAD, SUPV, SVC, TLK, TRLN, TTAM, TTI, VITL, VNDA, WINA, WYFI, YELP, ZUMZ |
| lottery_short | small | short | off | -0.17% | bot | - |
| gap_hold_long | main | long | off | -0.22% | bot | - |
| new_low_capitulation_long | main | long | off | -0.30% | bot | - |
| buyback_shrink_long | small | long | off | -0.42% | bot | - |
| lottery_short | main | short | off | -0.74% | bot | - |
| new_low_capitulation_long | small | long | off | -1.22% | bot | SES |
| extension_short | small | short | off | -1.53% | bot | - |
| tax_loss_rebound_long | main | long | off | -2.82% | bot | - |
