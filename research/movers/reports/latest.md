# Movers round 2026-12-30

28 new big movers (+15% on 2x volume), 23 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 834 rows.

## Today's drivers

driver
other            11
rebound           5
reverse_split     4
filing_same       4
momentum_run      3
filing_lag        1

## Top unexplained (technical label only)

| sym   | tier   |   ret |    rvol | driver        |      shares |   peer_ret |
|:------|:-------|------:|--------:|:--------------|------------:|-----------:|
| JLHL  | micro  | 0.77  | 101.55  | momentum_run  | 2.14486e+07 |     -0.021 |
| NWGL  | micro  | 0.593 | 632.895 | other         | 1.32425e+08 |     -0.012 |
| PLUT  | micro  | 0.513 |  34.684 | other         | 1.535e+07   |     -0.013 |
| WTF   | micro  | 0.39  |  52.909 | other         | 4.82375e+07 |     -0.027 |
| SMX   | micro  | 0.388 |  13.113 | reverse_split | 1.79594e+06 |     -0.019 |
| TVRD  | micro  | 0.366 |  11.804 | other         | 1.33634e+07 |     -0.009 |
| HSCS  | micro  | 0.326 |  25.896 | other         | 4.80017e+06 |     -0.014 |
| MWG   | micro  | 0.315 |  17.553 | momentum_run  | 5.133e+07   |     -0.011 |
| DWTX  | micro  | 0.313 |   7.844 | rebound       | 3.82279e+07 |     -0.017 |
| SVRN  | micro  | 0.292 |   3.416 | other         | 7.50498e+06 |     -0.005 |
| RDZN  | micro  | 0.254 |   3.305 | rebound       | 8.61186e+07 |     -0.011 |
| CYPH  | main   | 0.243 |   2.797 | reverse_split | 1.49042e+08 |     -0.015 |
| GIBO  | micro  | 0.239 |   5.864 | rebound       | 3.7554e+06  |     -0.012 |
| FGC   | micro  | 0.237 |   2.409 | rebound       | 4.5753e+06  |     -0.019 |
| MSAI  | micro  | 0.234 |   7.424 | other         | 2.21828e+06 |     -0.032 |

## Crawler gaps (catalyst elsewhere, crawler had none)

none

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       32 |          32 |        -0.0032 |          31 |         0.0064 |           32 |         -0.0027 |           31 |         -0.0128 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | reverse_split |        1 |           0 |       nan      |           0 |       nan      |            0 |        nan      |            0 |        nan      |      -0.08   |      -0.2645 |        0.0737 |        0.2577 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           5 |        -0.203  |            5 |          0.0369 |            5 |          0.1609 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       94 |          93 |        -0.0169 |          76 |        -0.0502 |           93 |         -0.0257 |           76 |         -0.0005 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      245 |         241 |        -0.0315 |         197 |        -0.0751 |          241 |         -0.0128 |          197 |          0.0219 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |          18 |         0.0839 |           18 |         -0.1038 |           18 |         -0.1386 |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       34 |          31 |         0.0355 |          13 |         0.1425 |           31 |         -0.0699 |           13 |         -0.1858 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      183 |         170 |        -0.024  |         122 |        -0.0126 |          170 |         -0.0203 |          122 |         -0.0404 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       87 |          82 |         0.0172 |          66 |         0.028  |           82 |         -0.0666 |           66 |         -0.0862 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       64 |          61 |        -0.0055 |          47 |        -0.0752 |           61 |         -0.0307 |           47 |          0.0287 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       27 |          26 |         0.0448 |          24 |        -0.0824 |           26 |         -0.088  |           24 |          0.0289 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           2 |         0.0661 |            2 |         -0.0595 |            2 |         -0.0779 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       14 |          14 |         0.0151 |          13 |         0.0585 |           14 |         -0.0255 |           13 |         -0.0705 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |          10 |        -0.0402 |          10 |        -0.0409 |           10 |          0.0295 |           10 |          0.0286 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | reverse_split |        2 |           2 |         0.1346 |           1 |         0.856  |            2 |         -0.1449 |            1 |         -0.868  |      -0.0373 |       0.0085 |        0.0267 |       -0.0206 |
| small  | sympathy      |        7 |           7 |        -0.0357 |           7 |        -0.0424 |            7 |          0.0253 |            7 |          0.0304 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "main",
  "trade": "long_5d",
  "forward_n": 31,
  "forward_mean_net": 0.0064
 },
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 197,
  "forward_mean_net": 0.0219
 },
 {
  "driver": "rebound",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 66,
  "forward_mean_net": 0.028
 },
 {
  "driver": "reverse_split",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 47,
  "forward_mean_net": 0.0287
 }
]