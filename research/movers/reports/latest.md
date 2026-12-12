# Movers round 2026-12-11

44 new big movers (+15% on 2x volume), 26 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 283 rows.

## Today's drivers

driver
other            18
filing_same      15
reverse_split     5
filing_lag        3
rebound           2
momentum_run      1

## Top unexplained (technical label only)

| sym   | tier   |   ret |      rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|----------:|:--------------|-----------------:|-----------:|
| ZSQR  | micro  | 0.796 |     5.118 | rebound       |      5.32314e+07 |      0.012 |
| XTLB  | micro  | 0.549 | 11695.7   | other         |      9.46243e+08 |     -0.003 |
| FISN  | micro  | 0.518 |     8.671 | momentum_run  |      5.89096e+07 |      0.007 |
| AUC   | micro  | 0.374 |    30.806 | other         |      1.93134e+07 |     -0.009 |
| VEEA  | micro  | 0.342 |    13.839 | rebound       |      4.07152e+06 |     -0.008 |
| ELPW  | micro  | 0.333 |   157.069 | other         |  39119           |      0.011 |
| LZMH  | micro  | 0.306 |    18.68  | other         |      1.5802e+08  |     -0.007 |
| PED   | micro  | 0.3   |    10.535 | other         |      1.32829e+07 |     -0.036 |
| BRNX  | micro  | 0.293 |   355.76  | reverse_split | 715852           |      0.007 |
| DFSC  | micro  | 0.274 |     4.566 | reverse_split |      1.39632e+06 |     -0.003 |
| SMID  | micro  | 0.225 |    29.281 | other         |      5.30696e+06 |      0.02  |
| ARL   | micro  | 0.221 |     5.174 | other         |      1.6152e+07  |      0.012 |
| RGCO  | micro  | 0.202 |    11.521 | other         |      1.04447e+07 |     -0.009 |
| LANV  | micro  | 0.201 |     7.777 | other         |    nan           |      0.002 |
| WHG   | micro  | 0.201 |     8.652 | other         |      9.51745e+06 |     -0.017 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                            |
|:------|---------:|:-----------------------------------------------------------------------|
| RZAI  | 0.192154 | Roze AI Korea Receives Commissioner of the National Fire Agency Award  |
| AXG   | 0.238897 | Solowin Holdings' Inclusive Carbon Reduction Project Reaches Milestone |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       15 |          15 |        -0.0042 |           7 |        -0.0444 |           15 |         -0.0017 |            7 |          0.0381 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           1 |        -0.1049 |            2 |          0.0385 |            1 |          0.099  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        2 |           2 |        -0.1687 |           1 |        -0.0909 |            2 |          0.1343 |            1 |          0.0471 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       30 |          27 |        -0.0234 |           4 |        -0.0037 |           27 |         -0.0188 |            4 |         -0.0433 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |       81 |          67 |        -0.061  |          23 |        -0.0959 |           67 |          0.0176 |           23 |          0.044  |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        3 |           2 |        -0.0323 |           0 |       nan      |            2 |         -0.0051 |            0 |        nan      |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        1 |           1 |         0.0359 |           0 |       nan      |            1 |         -0.0673 |            0 |        nan      |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       72 |          54 |        -0.0129 |          16 |        -0.0666 |           54 |         -0.0321 |           16 |          0.0143 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       29 |          27 |         0.0616 |          13 |         0.0016 |           27 |         -0.1101 |           13 |         -0.0566 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       29 |          24 |        -0.017  |          12 |        -0.0855 |           24 |         -0.0204 |           12 |          0.0413 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        4 |           4 |         0.2006 |           3 |        -0.2079 |            4 |         -0.2429 |            3 |          0.1655 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | filing_same   |        4 |           3 |         0.0016 |           0 |       nan      |            3 |         -0.0119 |            0 |        nan      |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |        5 |           5 |        -0.0384 |           1 |        -0.0191 |            5 |          0.0277 |            1 |          0.0066 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           2 |        -0.1049 |            2 |         -0.0218 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

none yet