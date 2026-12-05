# Post-day analysis

Added 2 Dec 2026. After each US session a job measures the bot, records what it could learn from, and
re-tests the rules. Code: `src/tradebot/analyst`. Settings: `config/analyst.yaml`. Fees are IBKR Tiered
everywhere, plus a 0.10% spread.

## Why it is built this way

The strategy buys one or two stocks a month. Any system that "learns" from that many trades learns luck.
Flexible models (boosted trees and similar) were tried on 2 Dec 2026 and shrank badly on unseen years.
So the analyst does three things differently:

1. **More examples.** Each day several S&P 500 stocks make the reclaim pattern at some score. All of them
   are replayed with the bot's exits, traded or not, with a random stock bought at the same time beside
   each. That is around 40 labelled examples a month instead of two, each with what the bot knew at the
   time: evening and live score, depth and length of the drop, relative volume, the gap at the open, the
   stock's and the market's move, time of day, liquidity, and what the live bot did and why.
2. **Out-of-sample checks only.** A setting is judged on data it was not chosen from: year by year
   (walk-forward), and on the latest 24 months, which are kept out of the search.
3. **Proposals, not changes.** The analyst never edits `config/paper.yaml`. A change is proposed only if
   every guard rail passes, and James approves it before a pull request applies it.

## What runs each night

`python -m tradebot.analyst.run --state paper-log` (workflow `post-day-analysis.yml`, about 20 minutes
after the close, started by the dashboard Worker's timer; Alpaca's free plan holds the last 15 minutes back).

- **Go-live gate** (James, 2 Dec 2026): before real money, the strategy sleeve must average 2-5% a week on
  paper after fees. A week's return is its net profit over the balance when the week began; weeks with no
  trades count as 0%. It leads the report and the email, and is judged after 8 weeks (`go_live` in
  `config/analyst.yaml`). For scale, the current rule made about 0.02% a week in the 10-year test.
- **Scorecard:** each sleeve's balance and results, the strategy against its matched random trades pair
  by pair (30 pairs before a verdict), passes that did not run, skip and rejection reasons, fill quality.
- **Signal ledger:** `analysis/signals.csv` on `paper-log`, one row per signal (rule `reclaim`, plus the
  older `dip` rule for data), with features, every exit's result, the cost and the random stock's result.
  A day missed is filled in on the next run.
- **Learning loop** on the 4,672 reclaims of the 10-year test (`data/reference/reclaim_history.csv`) plus
  the ledger:
  - walk-forward: each year from 2019, the best of 192 settings (score cut-off, exit style, time window)
    picked from earlier years only, against simply keeping the current rule;
  - challenger: the best setting found without the latest 24 months, then checked on them;
  - drift: is the live rule's result in line with its history (needs 20 signals);
  - features: which logged features line up with results, with a 90% range (needs 100 signals);
  - a small ridge model on those features, trained on earlier months and tested on the next (needs 300
    signals), report-only.

## Guard rails (all must pass before a proposal)

150+ trades in the search period, 60+ in the 24 unseen months, profitable there after costs, better than
the current rule by 0.10 points a trade, a 90% bootstrap chance that it really is better, better in 2 of
the last 3 years, and re-tuning must have beaten the current rule in the walk-forward. On 2 Dec 2026 the
last one fails: re-tuning each year made -0.04% a trade against +0.13% for leaving the rule alone.

## Output (branch `paper-log`)

- `analysis/report.md` and `days/<date>/analysis.md`: the night's report (also on the workflow run page)
- `analysis/latest.json`: the same as data; the dashboard file carries it under `analysis`
- `analysis/proposals.json`: proposals and their status (`awaiting James`)
- `analysis/signals.csv`: the ledger

## Adding a strategy later

Add its signal to `RULES` in `shadow.py` and it is recorded from that day. To have the learning loop judge
it, give it a history file with the same columns and its own `current` and `grid` block.

## Limits

- The history carries only score and time of day; the richer features exist from 2 Dec 2026 onward.
- The 10-year test scored stocks the evening before; the live bot trades on live scores. The ledger logs
  both so they can be compared once there are enough signals.
- Shadow results assume a fill at the next bar's open, less costs. Real fills are compared with that
  (`fill_vs_model_pct`) whenever the bot trades.

## The whole pipeline (added 3 Dec 2026)

The report now reviews every bot, not only the reclaim strategy (`tradebot.analyst.pipeline`):

- **Crawler**: whether the news feed was read and is healthy.
- **Setup and decision**: today's setups, buy decisions and fills, and where the rest dropped out.
- **Squeeze shorts**: signals, new and open shorts, results so far, why signals were not traded.
- **Executor**: fill quality from `fills.csv` (docs/execution-quality.md).
- **Overseer**: how many checks were clear, any alerts, and whether trading is switched off.

Anything that needs attention is listed first in plain words and repeated in the headlines as `PIPELINE: ...`.
These are suggestions only. The thresholds are under `pipeline:` in `config/analyst.yaml`. The overseer's
end-of-day check now runs just before the analysis so the report includes it. The data is in
`analysis/latest.json` under `pipeline`.

## The research loop (added 4 Dec 2026)

James asked that the research loop feed back into the main loop. The nightly autolab round
(`research/autolab`, 1:32 AM UK) publishes `autolab/latest.json` and `autolab/forward.json` to the
paper log; `tradebot.analyst.research` reads them into the report ("Research loop" section), the
headlines (`RESEARCH:` lines, so they reach the evening email), `analysis/latest.json` under
`research`, and the dashboard JSON under `research`. Any proposal is shown as "awaiting James":
nothing in autolab/ changes the trading rules, which still move only through a PR he approves.
A loop that has not published for more than 3 days is flagged.

## Shadow strategies and weekly patterns (added 5 Dec 2026)

`tradebot.analyst.feeds` adds two more inputs, both suggestions only:
- Shadow strategies (`shadow/latest.json`, see docs/pipeline-stages.md). There is a report section,
  `SHADOW:` headlines for new setups and a failed run, and a "promotion review is due (James
  decides)" line once a strategy has 30 forward trades. `analysis/latest.json` and the dashboard JSON
  carry it under `shadow_strategies`.
- The live daily review loop (`daily_review/`, from the thread "Review strategies against live daily
  data"; James, 5 Dec: its weekly report belongs in the pipeline, email later). There is a "Weekly
  patterns" section, `WEEKLY PATTERNS:` and `DAILY REVIEW:` headlines, stale flags (weekly older than
  9 days, nightly older than 4), and the key `daily_review`.
