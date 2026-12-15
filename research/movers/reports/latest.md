# Movers round 2026-12-15

33 new big movers (+15% on 2x volume), 13 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 368 rows.

## Today's drivers

driver
filing_same      14
other             8
filing_lag        6
rebound           4
reverse_split     1

## Top unexplained (technical label only)

| sym   | tier   |   ret |      rvol | driver        |        shares |   peer_ret |
|:------|:-------|------:|----------:|:--------------|--------------:|-----------:|
| NWGL  | micro  | 1.421 |   490.402 | reverse_split |   1.32425e+08 |     -0.014 |
| PPCB  | micro  | 0.958 | 12349.8   | other         |   1.04825e+06 |     -0.011 |
| BYND  | small  | 0.362 |     2.643 | other         |   1.87557e+07 |     -0.011 |
| REED  | micro  | 0.291 |     5.428 | other         |   2.92787e+07 |     -0.018 |
| TMDE  | micro  | 0.27  |    33.251 | other         |   2.3565e+07  |     -0.017 |
| RENT  | micro  | 0.267 |     9.627 | rebound       |   3.37741e+07 |     -0.016 |
| ALAR  | micro  | 0.242 |     3.708 | rebound       |   7.17584e+07 |      0.008 |
| MNY   | micro  | 0.212 |     9.111 | other         |   4.38271e+07 |     -0.004 |
| RNTZ  | micro  | 0.193 |    36.973 | rebound       |   1.875e+07   |     -0.018 |
| FATE  | micro  | 0.185 |     2.293 | other         |   1.21569e+08 |      0.007 |
| HCWB  | micro  | 0.182 |     7.839 | other         |   3.13994e+06 |      0.001 |
| DUO   | micro  | 0.176 |    21.031 | other         | nan           |     -0.021 |
| UP    | micro  | 0.152 |     3.071 | rebound       |   3.63866e+07 |     -0.02  |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                    |
|:------|---------:|:---------------------------------------------------------------|
| DFSC  | 0.299728 | DEFSEC Technologies Inc. Reports Fiscal 2026 Financial Results |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       17 |          16 |        -0.0067 |           9 |         0.0075 |           16 |          0.0009 |            9 |         -0.0138 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           1 |        -0.1049 |            2 |          0.0385 |            1 |          0.099  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        3 |           3 |        -0.1434 |           1 |        -0.0909 |            3 |          0.1099 |            1 |          0.0471 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       41 |          35 |        -0.0365 |          17 |         0.0762 |           35 |         -0.004  |           17 |         -0.1267 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      107 |          95 |        -0.0384 |          40 |        -0.1298 |           95 |         -0.0044 |           40 |          0.0766 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        5 |           5 |        -0.0308 |           1 |         0.1134 |            5 |         -0.0033 |            1 |         -0.1622 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           1 |         0.0998 |            2 |         -0.0153 |            1 |         -0.1408 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       87 |          80 |        -0.0121 |          36 |         0.059  |           80 |         -0.0316 |           36 |         -0.1131 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       46 |          42 |         0.0276 |          18 |         0.0998 |           42 |         -0.0759 |           18 |         -0.156  |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       32 |          31 |         0.0139 |          22 |        -0.1509 |           31 |         -0.0513 |           22 |          0.1051 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        4 |           4 |         0.2006 |           3 |        -0.2079 |            4 |         -0.2429 |            3 |          0.1655 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           0 |       nan      |            1 |          0.0474 |            0 |        nan      |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        1 |           1 |         0.061  |           0 |       nan      |            1 |         -0.0706 |            0 |        nan      |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |        6 |           5 |         0.0202 |           0 |       nan      |            5 |         -0.0309 |            0 |        nan      |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |        8 |           7 |        -0.0179 |           2 |        -0.0644 |            7 |          0.0072 |            2 |          0.0522 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           2 |        -0.1049 |            2 |         -0.0218 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 40,
  "forward_mean_net": 0.0766
 },
 {
  "driver": "other",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 36,
  "forward_mean_net": 0.059
 }
]