# Movers round 2026-12-04

40 new big movers (+15% on 2x volume), 17 with no catalyst found in the crawler, Alpaca news or SEC 8-Ks (two-session look-back). Ledger: 87 rows.

## Today's drivers

driver
filing_same      20
other             8
rebound           5
reverse_split     3
filing_lag        3
breakout_52w      1

## Top unexplained (technical label only)

| sym   | tier   |   ret |     rvol | driver        |        shares |   peer_ret |
|:------|:-------|------:|---------:|:--------------|--------------:|-----------:|
| EVRL  | micro  | 1.7   | 3260.64  | rebound       | nan           |      0.001 |
| EHGO  | micro  | 0.769 | 1565.65  | other         | nan           |     -0.016 |
| SPWR  | micro  | 0.552 |   23.458 | reverse_split |   2.08797e+08 |     -0.066 |
| GSIW  | micro  | 0.552 |  955.962 | other         | nan           |      0.006 |
| VAI   | micro  | 0.344 |    9.629 | breakout_52w  |   2.00417e+07 |     -0.033 |
| NCI   | micro  | 0.307 |   59.655 | reverse_split | nan           |     -0.014 |
| UZX   | micro  | 0.303 |    8.805 | other         | nan           |     -0.017 |
| OXBR  | micro  | 0.297 |  151.224 | other         |   8.17858e+06 |     -0.001 |
| BDRX  | micro  | 0.253 |   34.313 | reverse_split | nan           |     -0.011 |
| ATRC  | main   | 0.239 |    3.771 | other         |   5.09223e+07 |      0.015 |
| IZM   | micro  | 0.232 |  270.454 | rebound       | nan           |     -0.02  |
| BYND  | small  | 0.223 |    5.717 | other         |   1.87557e+07 |     -0.037 |
| SWRD  | micro  | 0.215 |    2.424 | rebound       |   2.19818e+08 |    nan     |
| JMIA  | micro  | 0.193 |    2.2   | rebound       | nan           |     -0.015 |
| SPWH  | micro  | 0.17  |    3.694 | other         |   3.91415e+07 |     -0.008 |

## Crawler gaps (catalyst elsewhere, crawler had none)

| sym   |      ret | news_titles                                                                                    |
|:------|---------:|:-----------------------------------------------------------------------------------------------|
| OPTH  | 0.230769 | Optimi Health Corp. Forms Special Committee and Engages Financial Advisor                      |
| PSNY  | 0.286364 | Polestar Ends Production of Polestar 2                                                         |
| TMS   | 0.18306  | Teamshares Announces Warrant Amendment and Mandatory Exchange                                  |
| VRCA  | 0.197222 | Verrica Pharmaceuticals Announces Completion of Enrollment in COVE-3 Phase 3 Trial             |
| HXHX  | 0.164319 | Haoxin Holdings Executes 1-for-18 Reverse Stock Split                                          |
| ANVS  | 0.183824 | Annovis Bio Announces Publication of Phase 3 Parkinson's Disease Study Results in npj Dementia |

## Forward scoreboard (net per trade, next-open entry)

| tier   | driver        |   events |   long_1d_n |   long_1d_mean |   long_5d_n |   long_5d_mean |   short_1d_n |   short_1d_mean |   short_5d_n |   short_5d_mean |   bt_long_1d |   bt_long_5d |   bt_short_1d |   bt_short_5d |
|:-------|:--------------|---------:|------------:|---------------:|------------:|---------------:|-------------:|----------------:|-------------:|----------------:|-------------:|-------------:|--------------:|--------------:|
| main   | filing_lag    |        3 |           3 |        -0.0178 |           0 |            nan |            3 |          0.0122 |            0 |             nan |       0.0006 |      -0.0203 |       -0.0066 |        0.0139 |
| main   | filing_same   |        7 |           5 |        -0.0123 |           0 |            nan |            5 |          0.0064 |            0 |             nan |      -0.0002 |      -0.0066 |       -0.0055 |        0.0005 |
| main   | other         |        1 |           0 |       nan      |           0 |            nan |            0 |        nan      |            0 |             nan |      -0.0053 |       0.0065 |       -0.0006 |       -0.0129 |
| main   | sympathy      |        1 |           1 |        -0.0404 |           0 |            nan |            1 |          0.0349 |            0 |             nan |      -0.0111 |      -0.0163 |        0.0052 |        0.01   |
| micro  | breakout_52w  |        1 |           0 |       nan      |           0 |            nan |            0 |        nan      |            0 |             nan |      -0.0217 |      -0.0293 |       -0.0123 |       -0.0142 |
| micro  | filing_lag    |        4 |           1 |        -0.0685 |           0 |            nan |            1 |          0.0348 |            0 |             nan |      -0.0146 |      -0.0103 |       -0.026  |       -0.0398 |
| micro  | filing_same   |       23 |           5 |         0.0021 |           0 |            nan |            5 |         -0.0457 |            0 |             nan |      -0.0123 |      -0.0168 |       -0.0261 |       -0.0312 |
| micro  | other         |       16 |          10 |        -0.0178 |           0 |            nan |           10 |         -0.0238 |            0 |             nan |      -0.0269 |      -0.0315 |       -0.0164 |       -0.0213 |
| micro  | rebound       |       13 |           8 |        -0.0581 |           0 |            nan |            8 |          0.014  |            0 |             nan |      -0.0276 |      -0.0253 |       -0.0183 |       -0.0301 |
| micro  | reverse_split |       12 |           9 |        -0.0627 |           0 |            nan |            9 |          0.0279 |            0 |             nan |      -0.0254 |      -0.0561 |       -0.0089 |        0.0123 |
| micro  | sympathy      |        3 |           3 |         0.1938 |           0 |            nan |            3 |         -0.2267 |            0 |             nan |      -0.0185 |      -0.0154 |       -0.0222 |       -0.0348 |
| small  | other         |        1 |           0 |       nan      |           0 |            nan |            0 |        nan      |            0 |             nan |      -0.0102 |      -0.0176 |       -0.0004 |        0.0054 |
| small  | sympathy      |        2 |           2 |         0.0121 |           0 |            nan |            2 |         -0.0218 |            0 |             nan |      -0.0093 |      -0.0252 |       -0.0013 |        0.013  |

## Ideas for the research loop (forward n>=30, mean > +0.5%)

none yet