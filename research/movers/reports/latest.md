# Movers round 2026-12-08

34 new big movers (+15% on 2x volume), 20 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 157 rows.

## Today's drivers

driver
other            10
filing_same       8
reverse_split     8
filing_lag        6
rebound           2

## Top unexplained (technical label only)

| sym   | tier   |   ret |      rvol | driver        |           shares |   peer_ret |
|:------|:-------|------:|----------:|:--------------|-----------------:|-----------:|
| MYND  | micro  | 1.18  | 12175.4   | reverse_split |      4.62192e+08 |      0.005 |
| RAYA  | micro  | 0.76  |    29.429 | rebound       | 895004           |      0.009 |
| JZ    | micro  | 0.67  |   286.369 | other         |    nan           |     -0.005 |
| RPGL  | micro  | 0.521 |    54.38  | other         |      1.61e+07    |      0.012 |
| SPWR  | micro  | 0.475 |    12.716 | reverse_split |      2.08797e+08 |      0.018 |
| ALPS  | micro  | 0.384 |     4.139 | reverse_split |      1.664e+08   |     -0.014 |
| CIGL  | micro  | 0.356 |    23.774 | reverse_split |      2.69855e+07 |     -0.014 |
| LANV  | micro  | 0.32  |   991.559 | other         |      1.25596e+08 |      0.007 |
| WBUY  | micro  | 0.287 |    27.117 | other         |      5.4811e+06  |      0.003 |
| TWG   | micro  | 0.287 |   363.051 | reverse_split |      1.59457e+06 |     -0.002 |
| CUPR  | micro  | 0.281 |    17.467 | other         |      7.365e+06   |     -0.006 |
| IZM   | micro  | 0.28  |    49.922 | other         |    nan           |      0.011 |
| TROO  | micro  | 0.28  |     3.605 | rebound       |      1.2216e+08  |     -0.003 |
| SENS  | small  | 0.272 |     2.684 | other         |      5.47805e+07 |      0.002 |
| ZONE  | micro  | 0.258 |     2.157 | reverse_split |      8.49828e+06 |      0.004 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                                                                             |
|:------|---------:|:----------------------------------------------------------------------------------------------------------------------------------------|
| SWRD  | 0.170213 | Stewards, Inc. Cancels Proposed Acquisition of PIXL at Plantation | Stewards, Inc. Files Notice of Exempt Offering to Raise $22 Million |
| OPTH  | 0.166038 | Optimi Health Completes Initial Ibogaine Production and Launches OPTI-301 Program                                                       |
| ENLV  | 0.324093 | Enlivex Postpones Extraordinary General Meeting of Shareholders                                                                         |
| LUNG  | 0.243636 | Pulmonx Insider Sold Shares Worth $431,250                                                                                              |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           0 |            nan |            3 |          0.0122 |            0 |             nan |      -0.0014 |      -0.0193 |       -0.0045 |        0.0129 |
| main   | filing_same   |        9 |           8 |        -0.0031 |           0 |            nan |            8 |         -0.0027 |            0 |             nan |       0.001  |      -0.0025 |       -0.0067 |       -0.0037 |
| main   | other         |        1 |           1 |        -0.0694 |           0 |            nan |            1 |          0.064  |            0 |             nan |      -0.0015 |       0.0101 |       -0.0043 |       -0.0164 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           0 |            nan |            1 |          0.0349 |            0 |             nan |      -0.0092 |      -0.0105 |        0.0034 |        0.0042 |
| micro  | breakout_52w  |        1 |           1 |        -0.0097 |           0 |            nan |            1 |         -0.0246 |            0 |             nan |      -0.0221 |      -0.0341 |       -0.0117 |       -0.0092 |
| micro  | filing_lag    |       17 |          11 |         0.0649 |           0 |            nan |           11 |         -0.1052 |            0 |             nan |      -0.0148 |      -0.0095 |       -0.0259 |       -0.0406 |
| micro  | filing_same   |       40 |          33 |        -0.0368 |           0 |            nan |           33 |         -0.0061 |            0 |             nan |      -0.0121 |      -0.0148 |       -0.0261 |       -0.0328 |
| micro  | momentum_run  |        1 |           1 |         0.0225 |           0 |            nan |            1 |         -0.0617 |            0 |             nan |      -0.0239 |      -0.0375 |       -0.0162 |       -0.0121 |
| micro  | new_listing   |        1 |           1 |         0.0359 |           0 |            nan |            1 |         -0.0673 |            0 |             nan |      -0.0231 |      -0.0475 |       -0.0132 |        0.0016 |
| micro  | other         |       36 |          27 |        -0.0231 |           0 |            nan |           27 |         -0.0196 |            0 |             nan |      -0.0257 |      -0.0324 |       -0.0173 |       -0.0202 |
| micro  | rebound       |       18 |          16 |         0.0845 |           0 |            nan |           16 |         -0.1309 |            0 |             nan |      -0.0262 |      -0.0316 |       -0.0196 |       -0.0238 |
| micro  | reverse_split |       22 |          14 |        -0.0381 |           0 |            nan |           14 |          0.0027 |            0 |             nan |      -0.0299 |      -0.0673 |       -0.0044 |        0.0235 |
| micro  | sympathy      |        3 |           3 |         0.1938 |           0 |            nan |            3 |         -0.2267 |            0 |             nan |      -0.0171 |      -0.0125 |       -0.0234 |       -0.0376 |
| small  | other         |        2 |           1 |        -0.0743 |           0 |            nan |            1 |          0.0634 |            0 |             nan |      -0.0088 |      -0.0138 |       -0.0018 |        0.0016 |
| small  | sympathy      |        2 |           2 |         0.0121 |           0 |            nan |            2 |         -0.0218 |            0 |             nan |      -0.0083 |      -0.0182 |       -0.0023 |        0.006  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

none yet