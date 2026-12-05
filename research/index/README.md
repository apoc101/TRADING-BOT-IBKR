# Ideas index (all research threads)

`ideas_index.py` reads every strategy ledger in the project (research loop `autolab`, the news and filing
event study, the movers lab, the older studies in `autolab/ledger/historic.json`) and writes one summary to
project files `research-index/ideas_index.{md,json}`:

- near misses from every thread in one table (cleared +0.5%/trade, failed only on evidence), with side
  (long = usable on the cash account, short = needs margin),
- tests grouped by theme, so the same effect tried under different names is visible,
- which near misses the forward log is (and is not) tracking,
- the queued backlog and every gated test.

Before adding an idea anywhere, run `python -I research/index/ideas_index.py --search <words>`.
Read-only: it never edits a ledger, a verdict or a rule. Where a ledger has a project-files mirror and a repo
copy, the longer one is used (mirrors can lag a round).
