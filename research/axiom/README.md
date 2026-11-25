# AXIOM strategy retest

Independent rebuild of the ten QQQ intraday strategies in the friend's AXIOM report
(ruleset `QQQ-RTH-MULTISTRATEGY-5M-2026-11-25-v2`), run on Alpaca free-plan SIP 5-minute bars.

- `engine.py`: indicators, the ten detectors and the shared fill/slippage model (report sections 3-5).
- `dl.py`, `prep.py`: QQQ 5-minute download and full-session filter. `repro.py`: AXIOM's two-year window (matches run #16 to the cent). `full.py`: 2016-2026.
- `dl2.py recent|old`: 5-minute bars for every stock (resumable). `stocks_run.py recent|full`: trades per stock.
- `sim.py`: runs each strategy as a bot (one £1,000 account, £400 trades, max 2 open, IBKR tiered fees, long-only and long+short). `alltrades.py`: per-trade averages before and after costs.

Data is not committed; raw bars are kept in the project's backtesting-data folder.

## Result (25 Nov 2026)

All ten strategies fail. AXIOM's two-year QQQ numbers reproduce to the cent, but on QQQ from 2016 to Nov 2024
every strategy loses, and across 701 stocks (2016-2026) the best averages +0.003% per trade before costs and
about -0.20% after IBKR fees at £400 a trade. Run as a bot on £1,000, every version falls below £100 within months.
Report: https://claude.ai/artifact/HfN5vtnUTbG3PXhPWPiWRN
