# AXIOM NASDAQ-momentum strategy retest (1 Dec 2026)

Rules from the friend's AXIOM review document of 1 Dec 2026 (sections 3, 5, 6), rebuilt from the text (code not seen).
News can't be rebuilt from price bars, so the checklist is scored out of 5 and AXIOM's 4/5/6-of-6 portfolios become 3/4/5 of 5.
Universe: the 701 stocks we hold (point-in-time S&P 500 + SPY/IWM), $5-$500, 20-day volume >= 1m shares; QQQ for market alignment.

1. `pass1.py` scanner signals per stock. 2. `controls.py` matched random controls (same day, bar, side, price and liquidity tercile).
3. `pass2.py` exits (fixed / adaptive / half-off + runner). 4. `analyse.py` per-trade results. 5. `portfolio.py` the five $10k portfolios.

Result: fail. Per trade +0.003% to +0.008% before costs, no better than random controls, about -0.23% after costs at £400.
Every $10k portfolio falls below $1k. Report: see the project thread.
