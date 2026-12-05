# Research loop ("autolab")

A self-running loop that tests new strategy ideas on 10 years of Alpaca daily bars for every US stock
(delisted names included) and only PROPOSES the ones that survive a strict referee. Nothing here places
a trade or changes a rule. Promotion to paper or live is James's decision.

## What happens in one round
1. `data.py` downloads adjusted + raw daily bars (about 40 minutes, cached for a day).
2. `run.py` takes every idea in `families.py` that is not yet in the ledger and puts it through the
   gates in `controls.py`, in order: walk-forward (choose settings on past years, judge on the next year,
   with a purge + embargo gap) -> 300+ test trades -> +0.5%/trade net -> positive in 4 of 5 test years ->
   beats 95% of random-stock portfolios on the same days -> deflated Sharpe 0.95+ (deflated by every idea
   tried project-wide) -> a ~£1k, 3-slot account makes money -> the locked final year (Dec 2025 on),
   opened once per idea.
3. `publish.py` pushes the results to branch `paper-log`, folder `autolab/`, where the nightly reviewer,
   dashboard and emails read (only that folder is written).
4. `report.py` writes `reports/round-<date>.md`, `reports/scoreboard.md`, `reports/proposals.md` and
   `reports/latest.json` (also copied to project files `autolab/reports/`).

Costs in every test: IBKR Tiered ($0.0035/share, $0.35 minimum, plus exchange/clearing), $500 trades,
0.05% slippage a side in liquid names (0.15% in the small tier), borrow on shorts.

## What it reads before choosing ideas (`context.py`)
Each run writes `reports/context.md`: the market regime, which event signals the market is producing now
compared with normal, the paper bots' results and nightly reviewer headlines (branch `paper-log`, which the
bots refresh every 15 minutes), crawler news labels, and the list of vault notes and earlier backtests to
read. This steers what gets tested. It never changes how an idea is judged.

## Forward log (continuous learning, `shadow.py`)
Every idea in the ledger keeps being scored on NEW data only, from the day it was tested, in
`reports/forward.md`. It records signals and what they would have made. It sends no orders. Near misses in
`ledger/shadow.json` are flagged. This is how an idea earns more evidence without re-testing history.

## Idea backlog (`ledger/idea_backlog.jsonl`)
Where ideas come from and what happened to each: web research, forums, James, the vault, the market.

## The ledger (`ledger/`)
- `historic.json`: ideas and settings tested before the loop existed.
- `external.json`: other threads' ledgers that use the same gates (the news and filing study); their ideas
  count toward the luck bar too.
- `trials.jsonl`: one line per setting ever tested by the loop.
- `ideas.jsonl`: one line per idea with every gate result and the verdict.
- `holdout_opens.jsonl`: every time the locked final year was opened (once per idea).
An idea in the ledger is never re-run. A changed idea gets a new name and counts as a new idea.
The ledger is mirrored to project files `autolab/ledger/` so a fresh clone can restore it.

## Limits to know
- Alpaca has no market-cap or profit history. "main" tier = $5+ and $20m+/day traded (a stand-in for
  >$1bn); "small" = $3m-$20m/day, backtest only. A proposal must be checked against real caps.
- Daily bars only: entries at the next open, stops checked on daily highs and lows.
- Short ideas assume the stock can be borrowed at the stated rate; real borrow must be checked on paper.
- New-listing dates come from a stock's first bar, so a renamed ticker can look like a new listing.
- TJX is excluded everywhere.

## Adding an idea
Read `FAILED_ALREADY.md`, add a `Family` to `families.py` (a reason, a signal that uses only data up to
that day's close, a grid of at most ~24 settings), add a test if the signal is tricky, run `run.py`.

## Contract with the nightly reviewer
`src/tradebot/analyst/research.py` (pipeline thread) reads `paper-log/autolab/latest.json` (`updated`, `headline`,
`proposals[]` with `family`, `tier`, `oos_trades`, `oos_net`) and `forward.json` (`near_miss`, `backtest_net`,
`closed_trades`, `net`, `signals_on_latest_day`). Do not rename these without telling that thread.

## Scenario reporting (what works when)

`scenarios.py` fixes the bands in advance (stock's own volatility vs its normal; 20%+ movers count and follow-through;
VIX <20 / 20-30 / 30+; S&P trend; S&P volatility vs normal). Every test stores its out-of-sample result by band in
the ledger line (`scenarios`), the round report prints it, and `scenario_report.py` writes `reports/scenarios.json`
and `scenarios.md` for every idea ever tested, plus the scenario the next session opens in (`now`). These are also
published to `paper-log/autolab/` for the allocator. Reporting only: an "only trade when X" rule must be stated
before testing, counts as its own idea in the luck bar and has to pass the walk-forward.
