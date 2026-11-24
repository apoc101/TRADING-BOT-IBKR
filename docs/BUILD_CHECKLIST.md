# Bot infrastructure build tracker

Mirror of the live tracker doc: https://claude.ai/artifact/TXAtd6EMEg1hahCmUdCB2o
Built from the agreed system plan: https://claude.ai/artifact/1VnGh37vpmEYs4gq4KhfBD

Target: forward test on Alpaca data over the next few months, then IBKR paper,
then live with £500 to £1k between late Feb and late May 2027.

**Where we are now:** Stage 1 (Alpaca history test) is running. Nothing on the
server side is built yet.

## Waiting on James

- [ ] Merge PR #1 in this repo
- [ ] Create the private repo `trading-bot-vault` (Obsidian vault)
- [ ] Pick the oversold bounce levels
- [ ] Pick the server the bot will run on
- [ ] Once IBKR approves the account: add the Complex/Leveraged ETPs permission

## Stage 0: Groundwork (done)

- [x] Rulebook v1 agreed (23 Nov)
- [x] Daily swing backtest run: failed, swing rules parked (23 Nov)
- [x] 60-day intraday check found the VWAP dip lead candidate (23 Nov)
- [x] IBKR Cash account application submitted (23 Nov)
- [x] Alpaca free data keys saved in the cloud environment (24 Nov)
- [x] System plan agreed: VWAP dip plus reclaim and oversold bounce variants, five jobs, no fees beyond the server (24 Nov)
- [x] Pass marks agreed: +0.5%/trade before fees, target +0.5% after fees, trades £300 to £500 (24 Nov)
- [x] Gmail connected and test email received (24 Nov)

## Stage 1: Test the strategies on Alpaca history

- [ ] Download 15-minute history, 2016 to Nov 2026 (running)
- [ ] Test VWAP dip against the pass marks
- [ ] Test VWAP reclaim on the same data
- [ ] Test oversold bounce on the same data (needs James's levels)
- [ ] Write up results and decide which variants go into the forward test

## Stage 2: Suggester, simulated executor and forward test

- [ ] Data feed: Alpaca free 15-minute-delayed data, treating 15 minutes ago as the present
- [ ] Universe filter: US, >$1bn, profitable, >$5, >$10m/day traded, never TJX
- [ ] Suggester: VWAP dip rules, with reclaim and bounce logged alongside
- [ ] Simulated executor: fills, £300–£500 sizing, USD balance, settled cash only, target/ratchet/stop, fee model
- [ ] Daily trade log written to the repo
- [ ] Tests for suggester and executor
- [ ] Server set up; bot running unattended in US market hours
- [ ] Forward test started

## Stage 3: Analyst, research and the daily emails

- [ ] Evening analyst task (~9:15 PM UK): reads the log, writes a review, proposes changes for sign-off
- [ ] After-close roundup email via Gmail
- [ ] Morning research task (~2:00 PM UK): earnings and news checks, vetoes and tags
- [ ] Pre-open opportunities email via Gmail
- [ ] Daily reviews written into the Obsidian vault

## Stage 4: Overseer and dashboard

- [ ] Overseer: health checks, loss limits, kill switch
- [ ] Alert emails sent from the server
- [ ] Phone-friendly dashboard of trades, positions and opportunities

## Stage 5: IBKR paper trading

- [ ] IBKR account approved and paper account open
- [ ] Decide on IBKR real-time data (~$4.50/month)
- [ ] Executor connected to IBKR paper
- [ ] At least 30 forward or paper trades meeting the pass marks

## Stage 6: Go live (late Feb to late May 2027)

- [ ] Go/no-go review against the pass marks
- [ ] Deposit and switch on live trading with £500 to £1k

## Change log

- 24 Nov 2026: tracker created from the agreed system plan.
