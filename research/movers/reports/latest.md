# Movers round 2026-12-14

52 new big movers (+15% on 2x volume), 30 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 335 rows.

## Today's drivers

driver
filing_same      16
rebound          13
other            10
filing_lag        6
momentum_run      2
reverse_split     2
breakout_52w      2
new_listing       1

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver       |        shares |   peer_ret |
|:------|:-------|------:|---------:|:-------------|--------------:|-----------:|
| BIYA  | micro  | 0.575 |  126.983 | other        | nan           |     -0.012 |
| BYSI  | micro  | 0.559 | 2281.96  | rebound      |   4.14091e+07 |     -0.012 |
| EPSM  | micro  | 0.473 | 1209.66  | other        |   1.3438e+07  |     -0.02  |
| BVC   | micro  | 0.384 |    3.707 | rebound      |   8.48458e+06 |     -0.021 |
| AIOK  | micro  | 0.381 |   11.801 | new_listing  | nan           |    nan     |
| DAIC  | micro  | 0.379 |   17.73  | rebound      |   5.38682e+06 |     -0.01  |
| CHGA  | micro  | 0.371 |    8.256 | other        |   1.64738e+06 |     -0.001 |
| VOGX  | micro  | 0.326 |    5.457 | rebound      |   1.48551e+07 |      0.007 |
| LIVE  | micro  | 0.32  |    6.096 | rebound      |   3.07166e+06 |     -0.004 |
| NSTR  | micro  | 0.304 |    3.177 | rebound      |   4.13229e+07 |     -0.018 |
| PSQL  | small  | 0.297 |   10.189 | other        | nan           |      0     |
| TMCI  | micro  | 0.287 |    4.21  | breakout_52w |   6.55596e+07 |     -0.014 |
| TWG   | micro  | 0.261 |    2.944 | rebound      |   1.59457e+06 |     -0.008 |
| SSTK  | micro  | 0.256 |    3.456 | other        |   3.70863e+07 |     -0.025 |
| DLHC  | micro  | 0.246 |   13.071 | rebound      |   1.4493e+07  |     -0.01  |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                        |
|:------|---------:|:-----------------------------------------------------------------------------------|
| CNEY  | 0.224215 | CN Energy Group Announces Subsidiary's Signing of Activated Carbon Supply Contract |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           3 |        -0.0675 |            3 |          0.0122 |            3 |          0.0614 |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       16 |          15 |        -0.0042 |           8 |        -0.0007 |           15 |         -0.0017 |            8 |         -0.0056 |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        2 |           2 |        -0.0439 |           1 |        -0.1049 |            2 |          0.0385 |            1 |          0.099  |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           1 |        -0.1463 |            1 |          0.0349 |            1 |          0.1403 |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        3 |           2 |        -0.1687 |           1 |        -0.0909 |            2 |          0.1343 |            1 |          0.0471 |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       35 |          30 |        -0.0334 |          11 |         0.2129 |           30 |         -0.008  |           11 |         -0.2627 |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |       95 |          81 |        -0.0476 |          33 |        -0.1361 |           81 |          0.0044 |           33 |          0.0838 |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        5 |           3 |        -0.0089 |           1 |         0.1134 |            3 |         -0.0266 |            1 |         -0.1622 |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        2 |           1 |         0.0359 |           1 |         0.0998 |            1 |         -0.0673 |            1 |         -0.1408 |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       80 |          72 |        -0.0138 |          27 |        -0.0126 |           72 |         -0.0298 |           27 |         -0.0395 |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       42 |          29 |         0.0649 |          16 |         0.0605 |           29 |         -0.1124 |           16 |         -0.1165 |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       31 |          29 |         0.0006 |          14 |        -0.1253 |           29 |         -0.0385 |           14 |          0.0804 |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        4 |           4 |         0.2006 |           3 |        -0.2079 |            4 |         -0.2429 |            3 |          0.1655 |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | breakout_52w  |        1 |           0 |       nan      |           0 |       nan      |            0 |        nan      |            0 |        nan      |      -0.0014 |      -0.0273 |       -0.0089 |        0.0154 |
| small  | filing_lag    |        1 |           0 |       nan      |           0 |       nan      |            0 |        nan      |            0 |        nan      |      -0.0067 |      -0.0135 |       -0.0038 |        0.0014 |
| small  | filing_same   |        5 |           4 |         0.0025 |           0 |       nan      |            4 |         -0.0132 |            0 |        nan      |      -0.0046 |      -0.005  |       -0.0056 |       -0.0068 |
| small  | other         |        7 |           5 |        -0.0384 |           1 |        -0.0191 |            5 |          0.0277 |            1 |          0.0066 |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           2 |        -0.1049 |            2 |         -0.0218 |            2 |          0.0936 |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

[
 {
  "driver": "filing_same",
  "tier": "micro",
  "trade": "short_5d",
  "forward_n": 33,
  "forward_mean_net": 0.0838
 }
]