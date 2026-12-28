# Movers round 2026-12-28

44 new big movers (+15% on 2x volume), 28 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 758 rows.

## Today's drivers

driver
other            14
filing_same      12
momentum_run      7
reverse_split     4
filing_lag        4
rebound           2
sympathy          1

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|-----------------:|-----------:|
| BDAI  | micro  | 0.826 | 5331.04  | other         |      2.92994e+07 |      0.001 |
| UCAR  | micro  | 0.709 |  106.318 | other         | 497149           |     -0.003 |
| MWG   | micro  | 0.427 |   80.608 | momentum_run  |      5.133e+07   |     -0.003 |
| SNWV  | micro  | 0.423 |    4.11  | rebound       |      8.60231e+06 |     -0.004 |
| GVAI  | micro  | 0.377 |   31.207 | rebound       |      4.97333e+07 |     -0.002 |
| TMDE  | micro  | 0.354 | 1406.81  | other         |      2.3565e+07  |      0.001 |
| RPGL  | micro  | 0.313 |    2.084 | momentum_run  |      1.61e+07    |     -0.012 |
| TII   | micro  | 0.269 |    5.71  | other         |      9.16164e+07 |     -0.009 |
| GPRO  | micro  | 0.259 |   35.65  | other         |      2.1634e+08  |     -0.006 |
| VEEE  | micro  | 0.246 |   86.482 | other         | 583974           |     -0.002 |
| AOMC  | micro  | 0.241 |    4.948 | other         |      2.34757e+06 |      0.023 |
| HCWB  | micro  | 0.239 |    8.678 | momentum_run  |      3.13994e+06 |     -0.005 |
| EHGO  | micro  | 0.23  |  384.759 | momentum_run  |      2.02261e+06 |     -0.003 |
| MYND  | micro  | 0.23  |   10.638 | reverse_split |      4.62192e+08 |     -0.006 |
| CSAI  | micro  | 0.217 |   16.243 | momentum_run  |      1.20973e+06 |      0.006 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                      |
|:------|---------:|:---------------------------------------------------------------------------------|
| RFL   | 0.324728 | Rafael Holdings Announces FDA Acceptance and Priority Review for Remibetadex NDA |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       32 |          32 |        -0.0032 |          28 |         0.0181 |           32 |         -0.0027 |           28 |         -0.0244 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           5 |        -0.203  |            5 |          0.0369 |            5 |          0.1609 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       91 |          87 |        -0.0302 |          64 |        -0.0517 |           87 |         -0.0124 |           64 |          0.0008 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      229 |         217 |        -0.0321 |         162 |        -0.0921 |          217 |         -0.012  |          162 |          0.0393 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |          18 |         0.0839 |           18 |         -0.1038 |           18 |         -0.1386 |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       27 |          20 |         0.0391 |           9 |         0.0993 |           20 |         -0.0731 |            9 |         -0.1426 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      160 |         145 |        -0.0224 |         108 |        -0.0067 |          145 |         -0.0215 |          108 |         -0.0463 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       72 |          70 |         0.0183 |          58 |         0.0109 |           70 |         -0.0674 |           58 |         -0.0685 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       54 |          50 |         0.006  |          39 |        -0.0525 |           50 |         -0.0428 |           39 |          0.0053 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       27 |          25 |         0.0533 |          24 |        -0.0824 |           25 |         -0.0967 |           24 |          0.0289 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           2 |         0.0661 |            2 |         -0.0595 |            2 |         -0.0779 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       14 |          14 |         0.0151 |          12 |         0.0631 |           14 |         -0.0255 |           12 |         -0.0751 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |          10 |        -0.0402 |           9 |        -0.0345 |           10 |          0.0295 |            9 |          0.0222 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | reverse_split |        1 |           1 |         0.1218 |           0 |       nan      |            1 |         -0.1323 |            0 |        nan      |      -0.0373 |       0.0085 |        0.0267 |       -0.0206 |
| small  | sympathy      |        7 |           7 |        -0.0357 |           6 |        -0.0399 |            7 |          0.0253 |            6 |          0.0279 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 162,
  "forward_mean_net": 0.0393
 },
 {
  "driver": "rebound",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 58,
  "forward_mean_net": 0.0109
 },
 {
  "driver": "reverse_split",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 39,
  "forward_mean_net": 0.0053
 }
]