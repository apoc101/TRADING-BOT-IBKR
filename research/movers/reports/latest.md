# Movers round 2026-12-23

30 new big movers (+15% on 2x volume), 13 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 672 rows.

## Today's drivers

driver
filing_same      12
other            11
filing_lag        5
rebound           1
reverse_split     1

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|-----------------:|-----------:|
| EHGO  | micro  | 0.951 | 1507.74  | other         |      2.02261e+06 |      0.008 |
| VRAX  | micro  | 0.532 |  797.488 | other         | 579218           |      0.004 |
| VS    | micro  | 0.354 |   41.526 | other         |      6.21265e+06 |      0.007 |
| GRSD  | micro  | 0.312 |   26.914 | other         |      3.50972e+07 |     -0.016 |
| ATYR  | micro  | 0.266 |    6.096 | other         |      2.54923e+06 |     -0.001 |
| NCT   | micro  | 0.241 |    4.072 | reverse_split | 264108           |     -0.001 |
| RACC  | micro  | 0.199 |    3.04  | other         |    nan           |      0     |
| ALOY  | micro  | 0.185 |    4.093 | other         |      6.96667e+07 |     -0.01  |
| UP    | micro  | 0.183 |    6.848 | rebound       |      3.63866e+07 |      0.006 |
| UPC   | micro  | 0.182 |  206.111 | other         | 563338           |      0.003 |
| ANTA  | micro  | 0.167 |    7.319 | other         |      2.39803e+07 |     -0.003 |
| WLDS  | micro  | 0.157 |    3.249 | other         |      2.8828e+06  |     -0.001 |
| VOGX  | micro  | 0.154 |    2.346 | other         |      1.48551e+07 |      0     |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                               |
|:------|---------:|:------------------------------------------------------------------------------------------|
| BLNK  | 0.229779 | Blink Energy CEO Shares Reflections on 2026 and Vision for 2027 in Letter to Shareholders |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       31 |          31 |        -0.0002 |          24 |         0.0095 |           31 |         -0.0057 |           24 |         -0.0158 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           3 |        -0.2919 |            5 |          0.0369 |            3 |          0.2489 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       81 |          76 |        -0.0458 |          46 |        -0.0587 |           76 |          0.0047 |           46 |          0.0088 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      209 |         197 |        -0.0325 |         115 |        -0.1095 |          197 |         -0.0111 |          115 |          0.0568 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |           0 |       nan      |           18 |         -0.1038 |            0 |        nan      |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       13 |          13 |         0.0503 |           7 |         0.1633 |           13 |         -0.0841 |            7 |         -0.2074 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      133 |         122 |        -0.0173 |          95 |        -0.0049 |          122 |         -0.0262 |           95 |         -0.0485 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       67 |          66 |         0.025  |          50 |         0.0267 |           66 |         -0.0738 |           50 |         -0.0839 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       48 |          47 |         0.007  |          34 |        -0.0347 |           47 |         -0.0439 |           34 |         -0.0126 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       25 |          24 |         0.0494 |           6 |        -0.2264 |           24 |         -0.0934 |            6 |          0.1755 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           1 |         0.1682 |            2 |         -0.0595 |            1 |         -0.1794 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       13 |          13 |         0.0169 |           7 |         0.1575 |           13 |         -0.0273 |            7 |         -0.1696 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |          10 |        -0.0402 |           8 |        -0.0727 |           10 |          0.0295 |            8 |          0.0604 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | reverse_split |        1 |           1 |         0.1218 |           0 |       nan      |            1 |         -0.1323 |            0 |        nan      |      -0.0373 |       0.0085 |        0.0267 |       -0.0206 |
| small  | sympathy      |        7 |           7 |        -0.0357 |           2 |        -0.1049 |            7 |          0.0253 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_lag",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 46,
  "forward_mean_net": 0.0088
 },
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 115,
  "forward_mean_net": 0.0568
 },
 {
  "driver": "rebound",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 50,
  "forward_mean_net": 0.0267
 }
]