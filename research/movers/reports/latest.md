# Movers round 2026-12-17

83 new big movers (+15% on 2x volume), 38 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 490 rows.

## Today's drivers

driver
filing_same    36
sympathy       20
market         18
filing_lag      9

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver   |           shares |   peer_ret |
|:------|:-------|------:|---------:|:---------|-----------------:|-----------:|
| WIMI  | micro  | 4.739 | 1363.46  | sympathy |      1.83851e+07 |      0.038 |
| SNTI  | micro  | 0.492 |    3.263 | sympathy |      8.57063e+07 |      0.074 |
| ORKT  | micro  | 0.466 |    4.591 | market   |      5.83977e+06 |      0.062 |
| SKIL  | micro  | 0.447 |  147.818 | market   |      9.10044e+06 |      0.016 |
| EUDA  | micro  | 0.4   |   76.406 | market   |      1.89038e+06 |      0.008 |
| HOLO  | micro  | 0.391 |   47.554 | sympathy |    nan           |      0.079 |
| NHTC  | micro  | 0.334 |   20.733 | market   |      8.49256e+06 |      0.023 |
| KXIN  | micro  | 0.325 |   12.438 | market   |      2.34498e+07 |      0.006 |
| BBGI  | micro  | 0.323 |    4.615 | sympathy |      2.05275e+06 |      0.036 |
| PMN   | micro  | 0.309 |    2.705 | market   |      8.99686e+06 |      0.029 |
| NCT   | micro  | 0.309 |    3.044 | market   | 264108           |     -0.001 |
| BLSM  | small  | 0.301 |    2.724 | sympathy |      3.17849e+07 |      0.06  |
| BRUN  | micro  | 0.301 |    3.392 | sympathy |      1.22857e+08 |      0.078 |
| RNAZ  | micro  | 0.283 |    3.047 | market   |      1.73039e+07 |      0.024 |
| IPST  | micro  | 0.282 |    3.167 | market   | 995933           |      0.042 |

## Crawler gaps (catalyst elsewhere, crawler had none)

none

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       27 |          24 |         0.0006 |          15 |         0.0007 |           24 |         -0.0065 |           15 |         -0.007  |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        3 |           3 |        -0.1434 |           2 |        -0.4469 |            3 |          0.1099 |            2 |          0.403  |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       55 |          46 |        -0.0385 |          27 |         0.0048 |           46 |         -0.0019 |           27 |         -0.0565 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      144 |         115 |        -0.0282 |          67 |        -0.1572 |          115 |         -0.015  |           67 |          0.1043 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |           0 |       nan      |           0 |       nan      |            0 |        nan      |            0 |        nan      |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |        7 |           7 |         0.0243 |           2 |         0.2423 |            7 |         -0.0588 |            2 |         -0.2892 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           1 |         0.0998 |            2 |         -0.0153 |            1 |         -0.1408 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       95 |          95 |        -0.0123 |          54 |         0.0658 |           95 |         -0.0316 |           54 |         -0.1203 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       50 |          50 |         0.0299 |          27 |         0.0356 |           50 |         -0.0776 |           27 |         -0.0937 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       34 |          34 |         0.0077 |          24 |        -0.1226 |           34 |         -0.0455 |           24 |          0.0757 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       22 |           6 |         0.2182 |           4 |        -0.2301 |            6 |         -0.2596 |            4 |          0.1783 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           0 |       nan      |            1 |          0.0474 |            0 |        nan      |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        1 |           1 |         0.061  |           0 |       nan      |            1 |         -0.0706 |            0 |        nan      |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       11 |           7 |         0.0323 |           3 |         0.005  |            7 |         -0.0429 |            3 |         -0.0169 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |        8 |           8 |        -0.0428 |           5 |        -0.0643 |            8 |          0.0322 |            5 |          0.052  |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        6 |           2 |         0.0121 |           2 |        -0.1049 |            2 |         -0.0218 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 67,
  "forward_mean_net": 0.1043
 },
 {
  "driver": "other",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 54,
  "forward_mean_net": 0.0658
 }
]