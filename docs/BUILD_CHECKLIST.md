# Bot infrastructure build tracker

Mirror of the live tracker doc: https://claude.ai/artifact/TXAtd6EMEg1hahCmUdCB2o
Built from the agreed system plan: https://claude.ai/artifact/1VnGh37vpmEYs4gq4KhfBD

Target: forward test on Alpaca data over the next few months, then IBKR paper,
then live with £500 to £1k between late Feb and late May 2027.

**Where we are now:** Stage 2. The Alpaca paper trader (VWAP reclaim plus a random
benchmark, with the AXIOM safeguards) is merged and set up,
waiting for its first scheduled run. The after-close email task already reads its log.
The dashboard is live. GitHub's 15-minute schedule had not fired yet as of 6:27 PM UK.

## Waiting on James

- [x] Add the Alpaca keys as repo secrets and merge PR #4 to start the paper trader
- [x] Dashboard: merge PR #5, create a free Cloudflare account, add repo secrets CLOUDFLARE_API_TOKEN, CLOUDFLARE_ACCOUNT_ID and DASHBOARD_PASSWORD, then run the "Deploy dashboard" workflow
- [ ] Merge PR #1 in this repo
- [ ] Merge PR #3 (Alpaca history test code, built on PR #1)
- [ ] Create the private repo `trading-bot-vault` (Obsidian vault)
- [ ] Decide the next step now no strategy has passed (forward test anyway on paper, or look for a new strategy)
- [x] Pick the server: GitHub Actions for now, a paid server later (2 Dec)
- [x] Set the daily loss limit for the loss halt: 2% of the day's starting balance (2 Dec)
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

- [x] Download 15-minute history, 2016 to Nov 2026 (done 24 Nov)
- [x] Test VWAP dip against the pass marks: **failed** 24 Nov. 894 trades, +0.23%/trade before fees, -0.09% after at £250 trades. [Report](https://claude.ai/artifact/JWgRmLLMarAJtxthqW2e3r)
- [x] Test VWAP reclaim on the same data: **break-even** 24 Nov. 199 trades, +0.04%/trade after £250 fees. Suggested: paper-trading variant only
- [x] Test oversold bounce on the same data: **failed** 24 Nov (RSI(7)). -0.41%/trade after fees. Suggested: drop
- [ ] Write up results and decide which variants go into the forward test

## Stage 2: Suggester, simulated executor and forward test

- [x] Data feed: Alpaca free 15-minute-delayed data, treating 15 minutes ago as the present
- [ ] Universe filter: US, >$1bn, profitable, >$5, >$10m/day traded, never TJX
- [x] Suggester: VWAP dip rules, with reclaim and bounce logged alongside
- [x] Simulated executor: fills, £300–£500 sizing, USD balance, settled cash only, target/ratchet/stop, fee model
- [x] Daily trade log written to the repo
- [x] Tests for suggester and executor
- [x] No invented fills: a missing or stale quote records the order as "unresolved", never an assumed price
- [x] Quote-side fills: simulated buys at the ask, sells at the bid, on top of fees (delayed Alpaca quotes in the forward test, real quotes from IBKR paper)
- [x] Daily loss halt counting open risk: no new entries once realised losses plus planned risk on open positions reach the daily limit (limit: 2% of the day's starting balance, set by James 2 Dec; goes in config/rulebook.yaml when built)
- [x] Displayed-size cap: order size at most 10% of shares shown at the quote (from IBKR paper; Alpaca free has no live sizes)
- [ ] Time-of-day relative volume in the scanner: session volume so far vs the same point averaged over the last 20 full sessions
- [x] Rejection log: every skipped candidate records why
- [x] Matched random-entry benchmark beside the forward test (same minute, side, price and liquidity band)
- [ ] Server set up; bot running unattended in US market hours
  - Built in PR #4 (2 Dec): Alpaca paper trader every 15 min in US hours from GitHub Actions, logging to branch `paper-log`. Sleeves: VWAP reclaim 70+ and the matched random benchmark. Uses Alpaca free live IEX quotes; fills from Alpaca paper. Starts once James adds repo secrets and merges. Time-of-day relative volume and the full universe filter not built yet.
- [ ] Forward test started

## Stage 3: Analyst, research and the daily emails

- [ ] Evening analyst task (~9:15 PM UK): reads the log, writes a review, proposes changes for sign-off
- [x] After-close roundup email via Gmail
- [ ] Morning research task (~2:00 PM UK): earnings and news checks, vetoes and tags
- [ ] Pre-open opportunities email via Gmail
- [ ] Daily reviews written into the Obsidian vault
- [ ] Rejection log reasons shown in both daily emails

## Stage 4: Overseer and dashboard

- [ ] Overseer: health checks, loss limits, kill switch
- [ ] Enforce the rulebook's 10% drawdown pause and 15% stop in the paper trader, plus the 5% bad-week limit: built in PR #7 (2 Dec), waiting on merge
- [ ] Alert emails sent from the server
- [x] Phone-friendly dashboard of trades, positions and opportunities
  - **Live 2 Dec** as "Bot desk" at https://bot-dashboard.apocf1modding.workers.dev (password; PRs #5 and #6 merged). Tabs: Overview, Scanner, Performance, Safety.
  - Built in PR #5 (2 Dec): "Bot Control Room", PC-first web app that reflows for phone, installable on Windows and iPhone; free Cloudflare Worker behind a password; read-only (kill switch comes with the overseer). Setup in docs/dashboard.md. Preview: https://claude.ai/artifact/JDLwLF7JCgXNc7dzFegoNr
- [x] Scoring page on the dashboard explaining the scoring system in plain English, rebuilt from config on every pass (PR #14, live 2 Dec)
- [ ] "Target before real money" card on the Overview: weekly net return vs the go-live target and the random benchmark (built in PR #17, waiting on merge)
- [ ] Rejection log shown on the dashboard
- [ ] Dashboard pause and close-all controls (with the overseer)
- [ ] Dashboard CSV download
- [ ] Score breakdown per stock on the dashboard
- [ ] Push alerts to phone
- [ ] App Store wrapper for the dashboard

## Stage 5: IBKR paper trading

- [ ] IBKR account approved and paper account open
- [ ] Decide on IBKR real-time data (~$4.50/month)
- [ ] Executor connected to IBKR paper
- [ ] At least 30 forward or paper trades meeting the pass marks

## Stage 6: Go live (late Feb to late May 2027)

- [ ] Go/no-go review against the pass marks
- [ ] Deposit and switch on live trading with £500 to £1k

## Process rules

- Test any data-freshness rule against the live feed before relying on it.
- Backtest a rule before building infrastructure for it.

The Stage 2 safeguards and these rules came from the AXIOM code review
(https://claude.ai/artifact/VxXPDP7ossvE1EakdamSpi), approved by James on 2 Dec 2026.

## Change log

- 24 Nov 2026: tracker created from the agreed system plan.
- 24 Nov 2026: history downloaded; VWAP dip failed the 10-year test.
- 24 Nov 2026: VWAP reclaim break-even, RSI bounce failed. Stage 1 tests complete; no strategy passed.
- 2 Dec 2026: added seven safeguards from the AXIOM review (Stage 2, rejection log also in Stages 3 and 4) and two process rules.
- 2 Dec 2026: Alpaca paper trader built (PR #4) with six of the seven safeguards; GitHub Actions chosen as the server for now; after-close email task scheduled; IEX quote freshness tested on the live feed.
- 2 Dec 2026: dashboard (Bot Control Room) built in PR #5; drawdown pause and 15% stop flagged as not yet enforced.
- 2 Dec 2026: PR #7 adds the 5% bad-week, 10% pause and 15% stop limits to the paper trader.
- 2 Dec 2026: dashboard live on Cloudflare (PRs #5 and #6 merged); follow-up dashboard items listed in Stage 4.
- 2 Dec 2026: dashboard Scoring page live (PR #14).
- 2 Dec 2026: go-live target card built in PR #17.
