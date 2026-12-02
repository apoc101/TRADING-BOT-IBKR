# Trading bot (IBKR)

A fully automated, rules-based trading bot for an Interactive Brokers general investment account (UK). It scores US stocks out of 100 every evening (swing trades held up to 10 days) and on 15-minute prices during the session (intraday trades), then trades the setups that clear the bar, inside fixed risk limits.

The rules live in [`config/rulebook.yaml`](config/rulebook.yaml), taken from the agreed rulebook (v1, 23 November 2026). Every number in it is a starting point to be tested.

## Plan

1. Rulebook (done)
2. Scoring engine and backtest: ~10 years of daily data, plus 15-minute data from IBKR for the intraday module, judged against the pass marks
3. IBKR paper trading, with a phone-friendly dashboard and a daily scanner
4. Live with £500 to £1,000

## Layout

```
config/rulebook.yaml   all tunable settings
src/tradebot/
  data/       price, fundamentals and earnings-date loaders
  scoring/    the seven checks and the score out of 100
  backtest/   history test, unseen-data test, random-entry comparison
  risk/       position sizing and the pause/stop limits
  broker/     IBKR connection (paper first)
  scanner/    daily top 10 opportunities
  dashboard/  builds the data for the dashboard (page and Worker in /dashboard, see docs/dashboard.md)
tests/
```

## Running the daily history test

```
pip install -e ".[dev,data]"
python -m tradebot.backtest.run            # 10 years of daily prices, last 12 months kept hidden
python -m tradebot.backtest.run --holdout  # the one-off unseen-data test, only once the rules are final
```

Prices come free from Yahoo Finance and are cached in `data/cache/`. Results are written to `results/`. The stock list is the S&P 500 as it stood on each day (`data/reference/sp500_membership.csv`), as a stand-in for the rulebook's size and profitability filters. Limits of the free data: companies that have since been delisted are mostly missing, earnings dates are not available so the earnings rule is not tested, and the London tracker prices are patchy.

## Running the tests

```
pip install -e ".[dev]"
pytest
```
