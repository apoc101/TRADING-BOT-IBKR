# News breakout buy rule backtest (16 Dec 2026)

Rule: buy a stock with fresh news when it breaks its day's high. Result: FAIL on 160 sessions
(29 Apr to 15 Dec 2026), 6,014 versions. Write-up and data: project files `news-breakout/`.

Order: `namedays.py` (stored Alpaca news -> stock-days with news; needs `elig.pkl`, `adv.pkl`, `pc.pkl`
built from the shared daily panel), `bars_dl.py` (1-minute bars), `triggers.py` (day-high breaks),
`quotes_dl.py` (real bid/ask sample), `grid.py` (cost model and the version grid).
