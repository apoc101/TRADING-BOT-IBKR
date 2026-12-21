# Limit-order retest (21 Dec 2026)

James asked (21 Dec): re-test the ideas that failed mainly on costs, and the ones that passed, assuming limit orders
instead of market orders. Only the execution changes; signals, settings grids, walk-forward and gates are autolab's.

- `research/autolab/limit_retest.py`: daily-bar retest through `controls.run_family`. Two execution modes fixed before
  any run (see the module docstring): `auction` (limit-on-open entry, market/limit-on-close time exits, resting
  limit targets, market stops) and `rest` (resting limit after the open at the bid or 1% below, filled only on a
  trade-through, missed otherwise). New idea names `<family>__auction` / `__rest`, rows in the separate ledger
  project files `limit-retest/ledger/` (the research loop lists it in its `external.json` so the luck bar counts
  it). The locked holdout is never opened here; passes go to the research loop.
  Run it from a checkout of the branch holding the newest `families.py` (21 Dec: `claude/autolab-ideas-1214`).
- `research/autolab/limit_retest_fills.py`: report step, no ledger writes. Fill rate and what the missed signals
  would have made at market (adverse selection), and for books the same settings run at market vs limit.
- `quotes.py`: the same question on the order-flow recorder's 1-min quotes (9-18 Dec): resting at the bid vs
  buying at the ask, and the batch-1 order-flow ideas with limit entry/exit.
- `table.py`: verdict table from project files `limit-retest/results.jsonl`.

Write-up and tables: project files `limit-retest/`.
