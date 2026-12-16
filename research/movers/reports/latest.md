# Movers round 2026-12-16

39 new big movers (+15% on 2x volume), 18 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 407 rows.

## Today's drivers

driver
filing_same      16
other             8
filing_lag        5
rebound           4
reverse_split     2
sympathy          2
momentum_run      2

## Top unexplained (technical label only)

| sym   | tier   |   ret |    rvol | driver        |      shares |   peer_ret |
|:------|:-------|------:|--------:|:--------------|------------:|-----------:|
| SKIL  | micro  | 1.051 | 890.923 | rebound       | 9.10044e+06 |      0.014 |
| GVAI  | micro  | 0.515 | 175.407 | rebound       | 8.4275e+06  |     -0.002 |
| FBYD  | micro  | 0.431 |   2.666 | other         | 1.21396e+08 |      0.006 |
| CANG  | micro  | 0.362 |  13.626 | other         | 3.55334e+08 |     -0.017 |
| FRSX  | micro  | 0.334 |  22.821 | sympathy      | 1.40634e+08 |      0.039 |
| SNTI  | micro  | 0.294 |   3.528 | sympathy      | 8.57063e+07 |      0.06  |
| ETRA  | micro  | 0.267 |   2.573 | other         | 6.28668e+07 |     -0.024 |
| REED  | micro  | 0.266 |   7.515 | momentum_run  | 2.92787e+07 |     -0.001 |
| SFWL  | micro  | 0.261 |   2.106 | other         | 8.24975e+07 |     -0.01  |
| ALAR  | micro  | 0.245 |  18.166 | other         | 7.17584e+07 |      0.002 |
| FGL   | micro  | 0.244 |  16.268 | reverse_split | 3.30337e+07 |      0.003 |
| ATER  | micro  | 0.243 |   4.128 | momentum_run  | 2.61882e+08 |      0.008 |
| GGR   | micro  | 0.23  | 343.945 | rebound       | 1.47735e+07 |     -0.003 |
| ZJYL  | micro  | 0.22  |   2.405 | other         | 1.56547e+08 |      0.003 |
| CD    | micro  | 0.214 |   2.279 | other         | 1.10004e+08 |      0.005 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                               |
|:------|---------:|:------------------------------------------------------------------------------------------|
| XAIR  | 0.222965 | Beyond Air Notifies FDA of Facility Inspection Readiness for Second-Generation LungFit PH |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       24 |          17 |        -0.0048 |          15 |         0.0007 |           17 |         -0.001  |           15 |         -0.007  |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           1 |        -0.1049 |            2 |          0.0385 |            1 |          0.099  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        3 |           3 |        -0.1434 |           1 |        -0.0909 |            3 |          0.1099 |            1 |          0.0471 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       46 |          41 |        -0.0322 |          21 |         0.0206 |           41 |         -0.0082 |           21 |         -0.0722 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      115 |         107 |        -0.0349 |          56 |        -0.1436 |          107 |         -0.0078 |           56 |          0.0906 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        7 |           5 |        -0.0308 |           2 |         0.2423 |            5 |         -0.0033 |            2 |         -0.2892 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           1 |         0.0998 |            2 |         -0.0153 |            1 |         -0.1408 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       95 |          87 |        -0.0122 |          46 |         0.0617 |           87 |         -0.0324 |           46 |         -0.1164 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       50 |          46 |         0.0229 |          19 |         0.0896 |           46 |         -0.0712 |           19 |         -0.1464 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       34 |          32 |         0.0084 |          23 |        -0.1399 |           32 |         -0.0457 |           23 |          0.0926 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        6 |           4 |         0.2006 |           4 |        -0.2301 |            4 |         -0.2429 |            4 |          0.1783 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           0 |       nan      |            1 |          0.0474 |            0 |        nan      |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        1 |           1 |         0.061  |           0 |       nan      |            1 |         -0.0706 |            0 |        nan      |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |        7 |           6 |         0.0357 |           0 |       nan      |            6 |         -0.0465 |            0 |        nan      |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |        8 |           8 |        -0.0428 |           3 |        -0.0628 |            8 |          0.0322 |            3 |          0.0506 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           2 |        -0.1049 |            2 |         -0.0218 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 56,
  "forward_mean_net": 0.0906
 },
 {
  "driver": "other",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 46,
  "forward_mean_net": 0.0617
 }
]