# Movers lab: why do stocks move when the crawler finds no catalyst?

Thread "Explain moves with no news catalyst" (4 Dec 2026). Research only. Nothing here trades.

| File | What it does |
|---|---|
| `events.py` | Every +15% close-to-close day on 2x+ relative volume since 2017 (all US stocks incl. delisted, funds excluded, TJX excluded), with technical features known at that day's close |
| `news.py` | Catalysts in a two-session look-back: Alpaca news (only from 29 Apr 2026, the feed changed provider) and SEC 8-Ks (branch `research-data`, `sec/sec_8k.csv.gz`) |
| `study.py` | Labels the driver and backtests long and short follow-through (next-open entry, 1/3/5/10 days, IBKR Tiered fees, spread by tier, borrow on shorts). Design 2017-21, test 2022 to Nov 2025, holdout locked |
| `frenzy_fetch.py`, `frenzy_eval.py` | EVRL template test: low-share-count stocks whose after-hours or premarket volume passes k x shares outstanding. Long on the trigger, and short the fade days later |
| `nightly.py` | The nightly round: label the session's movers, attach crawler, news and 8-K catalysts, score older rows, write reports. See `ROUTINE.md` |

Data: the daily panel is shared with the research loop (project files `autolab/cache/`). Extended-hours bars
are Alpaca SIP 15-min. Shares outstanding come from SEC `dei:EntityCommonStockSharesOutstanding` (lags a
quarter, missing for new SPAC listings such as EVRL).

## Ledger schema (`ledger/movers.jsonl`, mirrored to project files `movers-research/movers_ledger.jsonl`)

One row per big mover (date, sym). Features are known at the event day's close:

- move: `ret`, `gap`, `intraday`, `clv` (close location in the day's range), `fade_from_high`
- volume and liquidity: `rvol` (vs 20-day median), `dollar_vol` (20-day median), `raw_close`, `shares`, `mcap`, `tier` (main = $5+ and $20m+/day; small = $3m-20m/day; micro = the rest)
- trend: `ret5`, `ret20`, `ret60`, `brk252`, `brk60` (closes above the prior 252/60-day high), `dist252`, `base20` (prior 20-day range / price), `above50`, `above200`
- structure: `days_listed`, `rs_recent` (reverse split in the last 30 sessions)
- context: `spy_ret`, `peer_ret` (median move of the 10 most-correlated liquid stocks), `peer_corr`, `movers_today`
- catalysts: `crawler_same`, `crawler_lag`, `crawler_said_none`, `crawler_titles`, `news_same`, `news_lag` (includes crawler), `recap`, `news_titles`, `k8_same`, `k8_lag`, `k8_known`
- labels: `catalyst` (same / lagged / none), `driver` (first match of filing_same, filing_lag, sympathy, market, reverse_split, new_listing, breakout_52w, rebound, momentum_run, other)
- forward results (filled once the window ends): `long_1d` ... `long_10d`, `short_1d` ... `short_10d`, net of fees
