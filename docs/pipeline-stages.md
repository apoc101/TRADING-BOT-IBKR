# Pipeline stages (phase 2 of the pipeline plan)

Plan: https://claude.ai/artifact/WQmkqjbwJirnxQHSBgKbgU. James's direction (4 Dec 2026): the decision bot
is a strategy allocator. It weighs every candidate from every proven strategy against live prices,
news and market conditions, so the stages are built for several strategies at once.

```
crawler -> SETUP (each strategy) -> DECISION (shared checks, later the allocator) -> EXECUTOR -> reviewer, overseer
```

## Setup stage: one shared setups file

Each pass, every strategy writes its new candidates to `<state>/days/<date>/setups.jsonl`
(`tradebot.pipeline.setups`), in one format: strategy, sleeve, symbol, side (buy/short), score,
eligible, stop %, hold, ladder step and tested net % per trade from the registry, and `evidence`
(the strategy's own fields: reclaim bar and VWAP; squeeze run % and peak). Writing a setup never
places an order. The VWAP reclaim trader and the squeeze shorts both write here.

## Decision stage: shared checks

`tradebot.pipeline.decide` holds the checks that protect the account once, not copied per bot:
the TJX block, the kill switch, symbols held by another bot, and the rulebook account limits.
Each strategy lists its checks in order (`first_failure`), and the first failure is the logged reason.
The allocator (phase 4) will sit after these checks and can only choose between candidates that passed.

## Strategy registry

`config/strategies.yaml` (`tradebot.pipeline.registry`): per strategy, the sleeve, side, hold, ladder
step (research, shadow, paper, small_live, live), the backtest it was admitted on, and a risk budget
for the allocator. Changing it is a rule change: a PR James approves.

## Shadow strategies (added 5 Dec 2026)

So the allocator has more than two strategies to weigh, research near misses sit in the registry at
ladder `shadow`. They are recorded and never traded (`registry.may_trade` is false for them). Each
entry has a `research:` block naming the research Family (`research/autolab` or
`research/newsevents`), its size tier and its settings (explicit, or `ledger` for the walk-forward
pick in the research ledger). It also has `needs:` for what is missing before it can produce live
setups (`live_sec_feed`) or trade for real (`margin`). The order was agreed with the audit thread and
approved by James on 5 Dec: long-only first, because the account is cash only.

`tradebot.pipeline.shadow` runs nightly in the analyst workflow, after the borrow snapshot:

1. It downloads a ~55-session daily panel of every active US stock from Alpaca, adjusted plus the
   raw close (about 210 requests, 1-2 minutes).
2. It runs each Family's own `signal` code on the panel. Every signal on today's bar becomes a setup
   in `days/<date>/setups.jsonl`, with entry at the next open as in the backtest, `ladder: shadow`,
   and evidence (tier, settings, close, dollar volume, `easy_to_borrow` for shorts). There is at most
   one open setup per strategy and stock. TJX is recorded as not eligible and never followed.
3. Once a setup's holding period has passed, it is scored with the research engine's own simulator
   (`engine.simulate`: gap-aware stops, IBKR Tiered fees, spread, borrow).
4. Output on `paper-log`: `shadow/setups.csv`, one row per setup with columns strategy, family,
   tier, side, symbol, signal_date, hold, stop, params, status (open, closed, not entered, no data),
   entry_date, days, gross_pct, net_pct and scored_on. There is also `shadow/latest.json` (per
   strategy: status, waiting_for, since, setups, open, closed, net_pct, wins, today) and
   `latest.md`.

The step does nothing while the market is open, and runs once a night: the workflow fires at 20:20
and 21:20 UTC to cover summer and winter time. Strategies whose data or research code is missing
show as "waiting" and start by themselves once it arrives. The two from the research loop's PR 40
arrive when that PR merges. The insider and 8-K ideas need a live SEC feed, which is the next build.
Promotion from shadow to paper is a rule change: a PR plus James's OK.

## Proof that nothing changed

`tests/test_stage_replay.py` replays one pass with a fake broker (buy and benchmark, TJX, low score,
not eligible, already traded, held short, already seen, stale quote, daily-halt rejections) and
compares every logged decision with a golden record taken from the code before the split.
`tests/test_stage_gate_squeeze.py` does the same for the squeeze gate's reasons and their order,
and it passes on both the old and the new code.

## Next steps

- Executor: one broker adapter (orders, stops, fill records) shared by both bots, so IBKR is one
  new adapter rather than a rewrite.
- Record each pass's inputs when there are setups, so any stored day can be replayed end to end.
- A live SEC filings feed (Form 4 insider trades, 8-K items, shares outstanding) so the news shadow
  strategies can run.
- Condition features (trend, volatility, breadth, news tone) logged each pass, then the allocator.
