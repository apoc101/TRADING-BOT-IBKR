# Short-after-squeeze paper test

Started 2 Dec 2026 at James's request: show the opportunities on the dashboard and paper trade the rule.
Research and numbers: `research/squeeze/README.md`.

**Paper only.** James's planned IBKR account is a Cash account, which can't short. A margin account needs about $2,000.

## What runs
`python -m tradebot.squeeze.run --state paper-log`, as a step after each 15-minute paper-trader pass
(`.github/workflows/paper-trader.yml`). It never touches the VWAP trader's positions and has its own log in
`paper-log/squeeze/` (`state.json`, `trades.csv`, `days/<date>/scan.csv`, `days/<date>/events.jsonl`).

1. **Morning scan** (first pass of the day): every active US stock on daily bars to the last close. A stock is
   listed when it closed at 3x its lowest close of the previous 10 days with $5m+ traded, and stays listed while
   it runs, stalls, signals, is held, or for 15 days after giving back half its gain. Alpaca's shortable and
   easy-to-borrow flags are recorded.
2. **Shorts** (first hour after the open): a signal is 3 trading days with no new high, still holding half the gain,
   last close $3+. Short 10% of the sleeve's balance at the bid (market order if the quote is stale or wide), GTC
   buy-stop at the peak + 2% but never more than 50% above entry, cover at the 15:45 pass on trading day 10.
   Max 4 open. Rulebook drawdown limits apply (5% bad week, 10% pause, 15% stop); the 2% daily open-risk halt
   does not, because one 50% stop on a 10% position is 5% of the account.
3. **Random benchmark**: for every short, a random easy-to-borrow stock ($3+, $5m+ traded, not a run-up) is
   shorted at the same time with the same size, stop distance and cover day.
4. **Costs**: IBKR Tiered fees (config/paper.yaml) and a modelled borrow fee of 100%/yr per calendar day
   (Alpaca paper charges none).

## What it can't show
Alpaca paper can only short easy-to-borrow stocks, so most squeeze names will be skipped with "hard to borrow".
That is logged on purpose: the "Borrow available" share on the dashboard is the first real measure of how
often the rule could be traded. IBKR's availability can differ.
