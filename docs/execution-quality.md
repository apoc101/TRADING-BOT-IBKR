# Fill quality and the rule-version stamp

Two early pieces of the executor bot and the audit trail (pipeline plan, phases 2 and 3). They only
record; no trading rule changes.

## Fill quality: `fills.csv`

On a small account, fees and slippage decide whether a rule wins. Every order that fills, from either
bot, adds a row to `fills.csv` on the `paper-log` branch:

| Column | Meaning |
| --- | --- |
| `strategy`, `sleeve`, `symbol`, `side`, `why` | Which bot, which pot of money, buy / sell / short / cover, and the reason (entry, 15:45 exit, stop...) |
| `order_type` | limit, market or stop |
| `bid`, `ask`, `mid`, `spread_pct` | The quote as it stood when the bot decided |
| `fill_price` | What Alpaca actually filled |
| `cost_vs_ref_pct` | Cost against the mid price (or against the stop price for a stop fill). Positive is always money lost |
| `cost_vs_touch_pct` | Cost beyond the ask (buys) or bid (sells): what was lost on top of the spread |
| `cost_usd` | The same cost in dollars for this fill |
| `rules_version` | Which code and settings were running |

`python -m tradebot.execution --state paper-log` prints the averages by side and strategy. The same
summary is in the dashboard data under `execution` (no page yet) for the daily reviewer to use.

Caveat: Alpaca's free quotes come from one exchange (IEX), which is often wider than the true market, and
paper fills are simulated. Treat these numbers as a plumbing check and a method; the real measure starts
with IBKR.

## Rule-version stamp

Every pass, signal, entry and exit event in `events.jsonl`, and every row in `fills.csv`, carries
`rules_version`, for example `a693b29/1f3c9e2a`: the code commit, then a hash of the files in `config/`.
When a setting or the code changes, the stamp changes, so any result can be tied to the exact rules that
produced it.
