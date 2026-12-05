# Live paper trading on Alpaca

Started 2 Dec 2026. The aim is to prove the plumbing before IBKR: orders, fills, safety limits,
logs and the daily emails. It is not a strategy search; that stays in backtests (a month of paper
trading is about 20 days of evidence).

## What runs

`python -m tradebot.paper.run --state paper-log`, once every 15 minutes in US market hours, from
GitHub Actions (`.github/workflows/paper-trader.yml`). Settings: `config/paper.yaml`.

Two sleeves, each with its own bot-tracked USD balance (~1,000 GBP), daily loss halt and limits,
sharing the one Alpaca paper account:

- **reclaim70**: VWAP reclaim with an evening score of 70+. A 15-minute close 2.5%+ below the
  session VWAP (10:15 New York or later), then the first close back at or above it (bar starting
  15:00 at the latest); buy at the next pass. Stop 4% down, resting at Alpaca between passes. At
  +1.5% the ratchet starts: the stop steps up 0.5 points with each 15-minute close, never down. A
  bar that touches +1.5% but closes below it sells. Everything is sold from 15:45. In the 10-year
  test this was about break-even after fees, on ~20 trades a year, so expect 1 or 2 a month.
- **random**: the matched benchmark. Each time reclaim70 buys, it buys a random eligible stock in
  the same price band and liquidity fifth, at the same pass, same size and same exits. Seeded by
  date and symbol, so a pick can be reproduced.

## Safeguards (AXIOM review, approved 2 Dec 2026)

- No invented fills: prices recorded are Alpaca's fills only. With no fresh quote (over 60s old),
  the order is logged `unresolved`; an unfilled limit order is cancelled after 30s and logged `unfilled`.
- Buys are limit orders at the ask (+0.1% so a one-cent move doesn't miss), sells at the bid. The free
  IEX quote is often wider than the market (a third of S&P 500 names showed spreads over 1% on 2 Dec);
  then the limit is the last IEX trade +0.2%, and with no fresh trade the order is unresolved.
- Daily loss halt: no new trade if realised losses today plus the planned risk (4% stop) on open trades
  and the new one would pass 2% of the day's starting balance. At ~1,270 USD and 500 USD trades that
  means one open trade at a time.
- Size cap: at most 10% of the shares shown on the IEX quote (IEX shows less than the whole market).
- Every skipped signal and refused order is logged with its reason.
- Settled cash only (T+1), and the rulebook's position and new-trade limits for the account size.
- IBKR Tiered fees (0.0035 USD a share, 0.35 USD minimum an order, plus small exchange, clearing and
  regulatory fees; about 0.75 USD a round trip on a 500 USD trade) are deducted from each trade's P&L,
  because Alpaca paper charges none.
- Rulebook account limits per sleeve: a 5% losing week stops new trades until Monday; a 10% fall from
  the peak pauses new trades for 5 trading days, then half size for 2 weeks; a 15% fall stops the sleeve.
- Never TJX.

## Data, and how it was checked against the live feed (2 Dec 2026)

- Scores: rulebook v1 engine on two years of Alpaca daily bars, worked out on the first pass each day.
- VWAP: consolidated (SIP) 15-minute bars; the free plan holds back the latest 15 minutes, so the
  newest bar comes from IEX and is compared with the SIP VWAP so far.
- IEX quote age across the S&P 500: median 4s, 95% under 40s, so the 60s stale limit drops ~2%.

## The log

Branch `paper-log` (written by the workflow):

- `days/<date>/events.jsonl`: every decision, order, fill and error, with reasons
- `days/<date>/summary.md`: balances, trades, open positions, signal and rejection counts
- `days/<date>/scores.csv`: the evening scores used that day
- `trades.csv`: every closed trade; `state.json`: open trades

## Setup

Repo secrets `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` (the Alpaca paper keys). Merge to `main`
for the schedule to start; "Run workflow" on the Actions tab runs one pass by hand.

Known limits: GitHub schedules can start several minutes late, so a pass may act one bar late
(allowed, and logged as `late`). A missed 15:45 pass is covered by an extra pass at :54; a position
still open at the next pass is sold and logged as an error. Use `--dry-run` to decide without orders.

## The 15-minute timer

GitHub's own schedule in `paper-trader.yml` did not fire for the first hour and a half after it was
added (2 Dec 2026), and GitHub schedules often run late anyway. So the dashboard's Cloudflare Worker
(`dashboard/worker`) has a cron at the same times that asks GitHub to run the workflow. It skips a
slot if a pass is already queued or running, or one started in the last 8 minutes, so the two
schedules don't double up. It needs repo secret `GH_ACTIONS_TOKEN`: a fine-grained GitHub token for
this repo only, with Actions read and write. The dashboard deploy copies it into the Worker.

## Pre-market passes (from 5 Dec 2026)

James asked for the scanner to start 30 minutes before the US open (2:00 PM UK in winter, 1:30 PM UK
in the weeks in March and late October when the US and UK clocks change on different dates). The
Worker's cron covers 13:01-20:46 UTC, and the Worker itself only dispatches between 09:00 and 16:00
New York time, so the window follows US daylight saving on its own and the empty slots either side
of the session are no longer run.

Passes between 09:00 and 09:29 New York **never trade**. They compute the evening scores, read the
crawler feed, and write `days/<date>/premarket.csv` on `paper-log`: every eligible stock with its
last close, latest pre-market price (consolidated 15-minute bars, which Alpaca's free feed holds back
15 minutes, or a newer IEX trade), the gap, pre-market dollar volume, news in the last 24 hours with
labels and warnings, and days to earnings, sorted by the size of the gap. A `premarket` event in
`events.jsonl` sums it up (gappers up and down by 3%+, how many have news). The dashboard shows the
top of the list on the Scanner page as "Pre-market gappers".

Live scores still start after the first 15-minute bar of the day (10:02 New York, 3:02 PM UK in
winter), because they need the day's volume. The settings are under `premarket:` in
`config/paper.yaml`. Nothing is uploaded as a GitHub artifact.

## The 15-minute scan

Every pass also re-scores every eligible stock as if the day closed at the latest price (today's
volume scaled up to a full day), and records where each stands on the reclaim pattern. It is written
to `days/<date>/scan.csv` on `paper-log`, overwritten each pass: evening score, live score and the
change, price, day change, distance from VWAP now and at its lowest, and a status (`watching`,
`dropped, waiting for reclaim`, `reclaimed`).

Since 2 Dec 2026 (James's call) the strategy trades on the **live** score: the score as it stands on
the latest completed 15-minute bars at each pass (`score_source: live` in `config/paper.yaml`). The
10-year test used evening scores, so the live version has no history test behind it yet; each signal
logs both scores so the two can be compared. If live scoring fails on a pass, that pass uses the
evening score and logs an error.

`scan.csv` also carries the current opportunities, sorted first (`opportunity` column, 1 = closest):
`1 reclaimed with a high score`, `2 dropped, buys if it climbs back to VWAP` (with `to_reclaim_pct`),
`3 dropped, score just short` (within 10 points), `4 high score, no drop yet`, `0 traded today`.
