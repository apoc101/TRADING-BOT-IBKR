# Already tested: do not repeat

The loop must not spend trials on ideas that have already failed in this project.
Before adding a Family, check this list and `ledger/ideas.jsonl`.

| Idea family | Result | Where |
|---|---|---|
| Rulebook v1 daily swing scoring | FAIL | backtest/ |
| Intraday VWAP dip, VWAP reclaim, RSI bounce, yesterday's-low bounce | FAIL (reclaim ~break-even) | research/intraday_vwap, research/alpaca |
| AXIOM 10 intraday strategies; AXIOM momentum scanner | FAIL | backtesting-data/2026-11-25, 2026-12-01 |
| Time-series momentum (vol-adjusted), monthly momentum rotation | FAIL | backtesting-data/2026-12-02 tsmom |
| Volatility: short-vol ETF timing, own-vol spikes, straddles, 8% dips, fear-day dips, earnings winners (gap up 3%+ on earnings) | FAIL | backtesting-data/2026-12-02 vol arb |
| Stat arb: pairs, sector-residual reversion, peer-relative losers, quiet vs loud drops, loud-jump drift (3 sd, 2x volume), S&P earnings drift, crowded-day bounce | FAIL / parked | backtesting-data/2026-12-02 stat arb |
| RSI + Fear & Greed | FAIL | backtesting-data/2026-12-02 rsi fear greed |
| 3x ETF dip-buy (RSI2), vol-targeted 3x Nasdaq, overnight/intraday split, index ORB, index gap fade/go, last-30-min momentum, noise bands, FOMC/CPI/OPEX, turn of month, day of week, weekly 3x rotation, stocks-in-play ORB, index call options | FAIL vs 2%/wk | backtesting-data/2026-12-02 weekly target |
| JEM-style micro-float spikes, buying momentum spikes | FAIL | jem-momentum/ |
| EMA retests (5m to daily, EMA 9-200) | FAIL | research/ema_retest |
| Smart-money / ICT (fair value gaps, sweeps, order blocks, checklist) | FAIL | backtesting-data/2026-12-04 smart money patterns |
| Buying the extended-hours volume surge on low-share-count stocks (EVRL-style frenzy) | FAIL (-5 to -7%/trade, 3,673 triggers) | research/movers (movers lab) |
| Stocks in Play 5-min opening range breakout on top relative-volume gappers (Zarattini et al.), both sides | FAIL (-0.67%/trade net; gross at best +0.26%) | research/autolab (stocks_in_play_orb) |
| Short after a squeeze (3x run, 3 days no new high, 10-day hold) | PASS, on paper | research/squeeze, src/tradebot/squeeze |

Lessons carried into the loop:
- Fees dominate at $500 a trade: an idea needs a big move per trade, not a high hit rate.
- Pooled per-trade averages mislead when signals bunch on a few days: always look at the account simulation.
- Random stocks on the same days often do nearly as well: always compare with random.
- Any flag built from a day's close can only be traded the next day.
- Flexible models overfit; simple rules with a reason behind them.

Owned elsewhere (do not duplicate): news/crawler signals, the news backfill and event study, and the nightly
reviewer belong to the thread "Build out the multi-bot pipeline" (`src/tradebot/newslab`, `src/tradebot/analyst`).
