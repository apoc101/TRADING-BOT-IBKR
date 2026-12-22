# Movers round 2026-12-22

37 new big movers (+15% on 2x volume), 14 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 642 rows.

## Today's drivers

driver
filing_same      16
filing_lag        7
other             6
reverse_split     4
momentum_run      2
rebound           2

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |          shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|----------------:|-----------:|
| CPHI  | micro  | 0.616 | 2176.88  | other         |     4.3022e+07  |     -0.003 |
| NCI   | micro  | 0.37  |   41.812 | reverse_split |     4.06402e+06 |      0     |
| NAMI  | micro  | 0.308 | 1642.01  | rebound       |     1.42329e+09 |     -0.004 |
| VCIG  | micro  | 0.262 |   12.69  | rebound       |     2.63104e+07 |     -0.016 |
| IGC   | micro  | 0.261 |    3.482 | reverse_split |     1.16687e+08 |     -0.026 |
| DPU   | micro  | 0.238 |    5.85  | reverse_split |     2.35723e+06 |      0.004 |
| SKIL  | micro  | 0.209 |   39.955 | momentum_run  |     9.10044e+06 |     -0.013 |
| LBGJ  | micro  | 0.189 |    4.767 | momentum_run  | 15272           |     -0.002 |
| BATL  | micro  | 0.174 |    9.423 | other         |     5.95065e+07 |      0.019 |
| NB    | micro  | 0.171 |    2.559 | other         |     1.46473e+08 |     -0.038 |
| CYPH  | small  | 0.158 |    3.549 | reverse_split |     1.49042e+08 |      0.017 |
| KOS   | micro  | 0.155 |    2.057 | other         |     5.95551e+08 |      0.017 |
| CTNT  | micro  | 0.154 |   17.322 | other         |   nan           |     -0.01  |
| ALOY  | micro  | 0.152 |    2.178 | other         |     6.96667e+07 |      0.001 |

## Crawler gaps (catalyst elsewhere, crawler had none)

none

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       31 |          30 |         0.002  |          17 |         0.0114 |           30 |         -0.0079 |           17 |         -0.0176 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           2 |        -0.0398 |            2 |          0.0385 |            2 |          0.034  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        5 |           5 |        -0.0695 |           3 |        -0.2919 |            5 |          0.0369 |            3 |          0.2489 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       76 |          69 |        -0.0408 |          41 |        -0.0399 |           69 |         -0.0008 |           41 |         -0.01   |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |      197 |         182 |        -0.0362 |         107 |        -0.1235 |          182 |         -0.0074 |          107 |          0.0714 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | market        |       18 |          18 |         0.0586 |           0 |       nan      |           18 |         -0.1038 |            0 |        nan      |      -0.0262 |      -0.0425 |       -0.0148 |       -0.008  |
| micro  | momentum_run  |       13 |          11 |         0.0703 |           5 |         0.0861 |           11 |         -0.1042 |            5 |         -0.1297 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           2 |        -0.0159 |           2 |        -0.0485 |            2 |         -0.0153 |            2 |          0.0078 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |      122 |         116 |        -0.0154 |          87 |         0.0079 |          116 |         -0.0278 |           87 |         -0.0621 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       66 |          64 |         0.0252 |          46 |        -0.0274 |           64 |         -0.074  |           46 |         -0.0303 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       47 |          44 |         0.0127 |          32 |        -0.0318 |           44 |         -0.0498 |           32 |         -0.0149 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |       25 |          24 |         0.0494 |           4 |        -0.2301 |           24 |         -0.0934 |            4 |          0.1783 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           1 |        -0.0572 |           1 |         0.0986 |            1 |          0.0474 |            1 |         -0.1099 |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        2 |           2 |         0.0493 |           1 |         0.1682 |            2 |         -0.0595 |            1 |         -0.1794 |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |       13 |          13 |         0.0169 |           6 |         0.1791 |           13 |         -0.0273 |            6 |         -0.1914 |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |       10 |          10 |        -0.0402 |           8 |        -0.0727 |           10 |          0.0295 |            8 |          0.0604 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | reverse_split |        1 |           0 |       nan      |           0 |       nan      |            0 |        nan      |            0 |        nan      |      -0.0373 |       0.0085 |        0.0267 |       -0.0206 |
| small  | sympathy      |        7 |           7 |        -0.0357 |           2 |        -0.1049 |            7 |          0.0253 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 107,
  "forward_mean_net": 0.0714
 },
 {
  "driver": "other",
  "tier": "micro",
  "trade": "long_5d",
  "forward_n": 87,
  "forward_mean_net": 0.0079
 }
]