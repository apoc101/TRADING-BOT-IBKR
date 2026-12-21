# Movers round 2026-12-21

51 new big movers (+15% on 2x volume), 23 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 605 rows.

## Today's drivers

driver
filing_same      23
other             9
rebound           6
reverse_split     5
filing_lag        5
momentum_run      2
sympathy          1

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|-----------------:|-----------:|
| DPU   | micro  | 0.527 |    7.09  | reverse_split |      2.35723e+06 |     -0.003 |
| LXEH  | micro  | 0.502 |   16.557 | other         |      1.91667e+09 |     -0.009 |
| EUDA  | micro  | 0.467 |   59.712 | rebound       |      1.89038e+06 |      0.003 |
| XRX   | micro  | 0.427 |    3.276 | other         |      1.33209e+08 |      0.013 |
| ATPC  | micro  | 0.421 | 1156.73  | other         |      1.00063e+06 |      0.011 |
| OXBR  | micro  | 0.373 |   45.995 | rebound       |      8.17858e+06 |      0.001 |
| GOVX  | micro  | 0.357 |    2.332 | reverse_split | 544453           |     -0.006 |
| WTF   | micro  | 0.351 |    6.957 | rebound       |      4.82375e+07 |      0.012 |
| CURX  | micro  | 0.348 |   39.105 | other         |      1.56822e+06 |     -0.008 |
| MEGL  | micro  | 0.331 |   10.209 | reverse_split |      5.06405e+06 |      0.009 |
| BUUU  | micro  | 0.324 |    5.241 | rebound       |      1.9878e+07  |      0.011 |
| IGC   | micro  | 0.279 |    4.743 | reverse_split |      1.16687e+08 |      0.03  |
| JAGU  | micro  | 0.268 |   18.74  | rebound       |      2.02638e+07 |     -0.005 |
| XHLD  | micro  | 0.216 |    9.491 | momentum_run  |      1.20668e+07 |      0.002 |
| CLNN  | micro  | 0.206 |    2.062 | other         |      1.44002e+07 |     -0.005 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                             |
|:------|---------:|:------------------------------------------------------------------------|
| POWB  | 0.302083 | PowerBank Corporation Begins Construction on SUNY Oneonta Solar Project |
| AGLT  | 0.198666 | Agility Robotics Executives to Participate in CES 2027 Safety Panel     |
| CHGG  | 0.231579 | Nikos Capital Management Issues Open Letter to Chegg, Inc. Board        |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       30 |          28 |         0.0041 |          16 |         0.0051 |           28 |         -0.01   |           16 |         -0.0114 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           3 |        -0.2919 |            5 |          0.0369 |            3 |          0.2489 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       69 |          64 |        -0.0413 |          35 |        -0.0276 |           64 |         -0.0001 |           35 |         -0.0224 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      182 |         162 |        -0.0334 |          95 |        -0.1248 |          162 |         -0.01   |           95 |          0.0725 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |           0 |       nan      |           18 |         -0.1038 |            0 |        nan      |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       11 |           9 |        -0.0082 |           5 |         0.0861 |            9 |         -0.0255 |            5 |         -0.1297 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      116 |         108 |        -0.0094 |          80 |         0.0062 |          108 |         -0.0341 |           80 |         -0.0594 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       64 |          58 |         0.0285 |          42 |        -0.033  |           58 |         -0.0767 |           42 |         -0.0246 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       44 |          39 |         0.0017 |          31 |        -0.0154 |           39 |         -0.0393 |           31 |         -0.0315 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       25 |          24 |         0.0494 |           4 |        -0.2301 |           24 |         -0.0934 |            4 |          0.1783 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           1 |         0.1682 |            2 |         -0.0595 |            1 |         -0.1794 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       13 |          12 |         0.0187 |           5 |         0.1406 |           12 |         -0.0292 |            5 |         -0.1528 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |           9 |        -0.0397 |           7 |        -0.0343 |            9 |          0.029  |            7 |          0.0221 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        7 |           6 |        -0.0326 |           2 |        -0.1049 |            6 |          0.0222 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 95,
  "forward_mean_net": 0.0725
 },
 {
  "driver": "other",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 80,
  "forward_mean_net": 0.0062
 }
]