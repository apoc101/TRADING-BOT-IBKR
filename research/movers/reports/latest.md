# Movers round 2026-12-29

48 new big movers (+15% on 2x volume), 34 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 806 rows.

## Today's drivers

driver
other            12
filing_same      12
rebound          10
reverse_split     8
momentum_run      4
filing_lag        2

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|-----------------:|-----------:|
| WTF   | micro  | 1.187 |  328.901 | rebound       |      4.82375e+07 |     -0.001 |
| ENRD  | micro  | 0.905 |   13.109 | rebound       |    nan           |      0.024 |
| AUC   | micro  | 0.667 |   39.052 | rebound       |      1.93134e+07 |     -0.002 |
| LNKS  | micro  | 0.645 |   24.213 | other         |      1.77135e+06 |     -0.003 |
| CSAI  | micro  | 0.578 |   43.85  | momentum_run  |      1.20973e+06 |     -0.011 |
| SNTI  | micro  | 0.559 | 1533.66  | reverse_split |      8.57063e+07 |     -0.016 |
| BXBL  | micro  | 0.466 |    5.821 | rebound       |      2.44959e+08 |     -0.005 |
| AHMA  | micro  | 0.389 |    9.285 | other         |      2.9725e+07  |     -0.013 |
| VAI   | micro  | 0.367 |   64.143 | other         |      2.00417e+07 |     -0.006 |
| NCT   | micro  | 0.355 |    5.144 | reverse_split | 264108           |     -0.003 |
| YAAS  | micro  | 0.336 |    3.79  | reverse_split |      2.32555e+06 |     -0.006 |
| FLD   | micro  | 0.332 |   18.318 | reverse_split |      5.50625e+07 |     -0.012 |
| UP    | micro  | 0.288 |    3.382 | other         |      3.63866e+07 |     -0.014 |
| POAS  | micro  | 0.273 |   82.754 | rebound       |      3.1572e+07  |     -0.004 |
| DWTX  | micro  | 0.257 |    2.129 | rebound       |      3.82279e+07 |      0.002 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                      |
|:------|---------:|:---------------------------------------------------------------------------------|
| RFL   | 0.350427 | Rafael Holdings Announces FDA Acceptance and Priority Review for Remibetadex NDA |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       32 |          32 |        -0.0032 |          30 |         0.0089 |           32 |         -0.0027 |           30 |         -0.0153 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           5 |        -0.203  |            5 |          0.0369 |            5 |          0.1609 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       93 |          91 |        -0.0153 |          69 |        -0.0535 |           91 |         -0.0274 |           69 |          0.0024 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      241 |         229 |        -0.0299 |         182 |        -0.0856 |          229 |         -0.0143 |          182 |          0.0326 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |          18 |         0.0839 |           18 |         -0.1038 |           18 |         -0.1386 |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       31 |          27 |         0.0425 |          11 |         0.1264 |           27 |         -0.0768 |           11 |         -0.1699 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      172 |         159 |        -0.025  |         116 |        -0.0084 |          159 |         -0.0192 |          116 |         -0.0443 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       82 |          72 |         0.0178 |          64 |         0.0401 |           72 |         -0.0666 |           64 |         -0.0984 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       61 |          54 |         0.0034 |          44 |        -0.0545 |           54 |         -0.0401 |           44 |          0.0078 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       27 |          26 |         0.0448 |          24 |        -0.0824 |           26 |         -0.088  |           24 |          0.0289 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           2 |         0.0661 |            2 |         -0.0595 |            2 |         -0.0779 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       14 |          14 |         0.0151 |          13 |         0.0585 |           14 |         -0.0255 |           13 |         -0.0705 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |          10 |        -0.0402 |          10 |        -0.0409 |           10 |          0.0295 |           10 |          0.0286 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | reverse_split |        2 |           1 |         0.1218 |           0 |       nan      |            1 |         -0.1323 |            0 |        nan      |      -0.0373 |       0.0085 |        0.0267 |       -0.0206 |
| small  | sympathy      |        7 |           7 |        -0.0357 |           7 |        -0.0424 |            7 |          0.0253 |            7 |          0.0304 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "main",
  "trade": "long_5d",
  "forward_n": 30,
  "forward_mean_net": 0.0089
 },
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 182,
  "forward_mean_net": 0.0326
 },
 {
  "driver": "rebound",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 64,
  "forward_mean_net": 0.0401
 },
 {
  "driver": "reverse_split",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 44,
  "forward_mean_net": 0.0078
 }
]