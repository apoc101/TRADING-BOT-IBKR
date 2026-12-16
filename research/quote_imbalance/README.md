# Quote imbalance quick trades (16 Dec 2026)

Tests whether Level 1 quote imbalance can be traded on its own after the spread and IBKR Tiered fees.
Result: FAIL (2,451 counted trials). Write-up and ledger are in project files `quote-imbalance/`.

Data: recorder pool files from the `paper-log` branch, `server/orderflow_pool/live_l1/<date>.parquet`
and `live/<date>.parquet`, saved under `data/live_l1/` and `data/live/`.

Run in order from this folder: `sim.py` (builds `grid.pkl`), then `1_edge_vs_spread.py`,
`2_entry_modes.py`, `3_passive_controls.py`, `4_taker_filters.py`.

`trade.py` holds the trade simulator: market or resting-limit entry, market or resting-limit exit,
one position per stock at a time, Tiered fees on a fixed stake.
