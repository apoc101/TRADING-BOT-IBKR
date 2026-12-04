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
- Condition features (trend, volatility, breadth, news tone) logged each pass, then the allocator.
