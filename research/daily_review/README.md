# Daily strategy review and weekly pattern study

Records only. Nothing here places a trade or changes a rule.

- `nightly.py` (Mon-Fri 11:50 PM UK): the research loop's ideas (research/autolab ledger, near misses first)
  applied to the session just finished, using the loop's own signal and trade code. Adds what the loop's
  forward log does not have: the crawler + Alpaca news on each signal with a catalyst tag, Alpaca borrow
  status on near-miss short signals, the movers-study driver label, and live-vs-backtest drift per idea.
- `weekly.py` (Saturday 5 PM UK): every 10%+ mover of the week against catalyst type, when the news landed
  vs when the price moved, gap/intraday shape, relative volume, after-hours + pre-market volume and size,
  with the same buckets in 2020-26 history for comparison.
- `ROUTINE.md`: what the two scheduled runs do, including designing strategies from the week's patterns and
  handing them to the research loop's gates through project files `daily-review/autolab_inbox.jsonl`.
- `common.py`: price panel (shared autolab panel + missing days appended), news index (catalyst tags come from the shared tagger src/tradebot/newslab/tags.py),
  borrow lookup. `review_publish.py` / `publish_weekly.py`: push results to branch `paper-log`, folder `daily_review/`.

Outputs: project files `daily-review/` (nightly/, weekly/<friday>/, ledger/signals.jsonl, autolab_inbox.jsonl,
crawler-feedback.md) and `paper-log/daily_review/` for the pipeline reviewer.

Needs `research/autolab` from the newest research-loop branch (see ROUTINE.md setup) and Alpaca keys.
No GitHub Actions are used.
