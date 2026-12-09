# Movers round 2026-12-09

41 new big movers (+15% on 2x volume), 15 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 198 rows.

## Today's drivers

driver
filing_same      22
other            11
filing_lag        4
sympathy          1
reverse_split     1
rebound           1
momentum_run      1

## Top unexplained (technical label only)

| sym   | tier   |   ret |    rvol | driver        |        shares |   peer_ret |
|:------|:-------|------:|--------:|:--------------|--------------:|-----------:|
| TANH  | micro  | 0.522 |  11.008 | other         |   6.21487e+06 |      0.003 |
| BNKK  | micro  | 0.367 |   8.519 | rebound       |   8.58308e+06 |      0.005 |
| ATTT  | micro  | 0.256 |  12.733 | other         |   5.87474e+06 |     -0.004 |
| AXG   | micro  | 0.254 |   7.735 | reverse_split |   1.88954e+08 |     -0.004 |
| TROO  | micro  | 0.244 |   2.764 | other         |   1.2216e+08  |      0.007 |
| BYND  | small  | 0.234 |   2.032 | other         |   1.87557e+07 |      0.011 |
| INKT  | micro  | 0.214 |   3.934 | other         |   5.13364e+06 |     -0.008 |
| SEED  | micro  | 0.212 |   5.36  | other         |   2.38487e+07 |      0.002 |
| XHLD  | micro  | 0.191 |   6.834 | other         |   1.20668e+07 |      0.01  |
| BLIN  | micro  | 0.187 |  11.34  | other         |   1.25999e+07 |     -0.003 |
| BDRX  | micro  | 0.182 |   2.193 | other         |   2.25818e+11 |      0.008 |
| GMM   | micro  | 0.177 |   3.639 | other         | nan           |      0     |
| JEM   | micro  | 0.167 | 125.953 | sympathy      | nan           |      0.058 |
| AIFF  | micro  | 0.158 |   3.139 | other         |   1.5749e+07  |      0.004 |
| REED  | micro  | 0.15  |   2.242 | momentum_run  |   2.92787e+07 |     -0.005 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                             |
|:------|---------:|:--------------------------------------------------------|
| RENX  | 0.306318 | Renalytix Interim CFO Purchases 300,000 Ordinary Shares |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           0 |            nan |            3 |          0.0122 |            0 |             nan |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |       15 |           9 |        -0.0008 |           0 |            nan |            9 |         -0.0051 |            0 |             nan |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        1 |           1 |        -0.0694 |           0 |            nan |            1 |          0.064  |            0 |             nan |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           0 |            nan |            1 |          0.0349 |            0 |             nan |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        1 |           1 |        -0.0097 |           0 |            nan |            1 |         -0.0246 |            0 |             nan |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       21 |          17 |         0.0043 |           0 |            nan |           17 |         -0.0453 |            0 |             nan |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |       56 |          40 |        -0.0417 |           0 |            nan |           40 |         -0.002  |            0 |             nan |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        2 |           1 |         0.0225 |           0 |            nan |            1 |         -0.0617 |            0 |             nan |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        1 |           1 |         0.0359 |           0 |            nan |            1 |         -0.0673 |            0 |             nan |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       46 |          36 |        -0.0191 |           0 |            nan |           36 |         -0.0255 |            0 |             nan |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       19 |          18 |         0.0977 |           0 |            nan |           18 |         -0.1443 |            0 |             nan |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       23 |          22 |        -0.0384 |           0 |            nan |           22 |          0.0021 |            0 |             nan |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        4 |           3 |         0.1938 |           0 |            nan |            3 |         -0.2267 |            0 |             nan |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | other         |        3 |           2 |        -0.0744 |           0 |            nan |            2 |          0.0638 |            0 |             nan |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           0 |            nan |            2 |         -0.0218 |            0 |             nan |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

none yet