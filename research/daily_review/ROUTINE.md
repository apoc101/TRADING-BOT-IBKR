# Daily strategy review and weekly pattern study: routine

Thread "Review strategies against live daily data" (started 5 Dec 2026, James). Two scheduled runs fire into
that thread. Records only: nothing here places a trade or changes a rule. Never trade or recommend TJX.
Costs everywhere: IBKR Tiered, $500 trades, slippage, borrow on shorts.

## Setup (both runs)
1. `cd` to the trading-bot-ibkr clone, `git fetch origin main paper-log`, check out branch
   `claude/project-thread-xq350n` (or main once merged).
2. Use the research loop's newest code from a separate checkout, so this branch stays clean: find the newest
   of `origin/main` and the open autolab PR branch (see the autolab memory note), then
   `git worktree add --detach /home/user/autolab-wt <ref>` (or `git -C /home/user/autolab-wt checkout --detach <ref>`
   after a fetch if it exists) and run the scripts with `AUTOLAB_DIR=/home/user/autolab-wt/research/autolab`.
   Never copy research/autolab changes into this branch.
3. `pip install -q pandas numpy requests` if missing. Alpaca keys come from the environment.
4. Alpaca etiquette: the key is shared. Stay off it 2:00-9:15 PM UK (bots trading). Both runs are outside
   that window. The daily panel is only topped up with missing days (`common._top_up`), never re-downloaded.

## Nightly (Mon-Fri, 11:50 PM UK)
1. `python -W ignore research/daily_review/nightly.py` (about 5 minutes). It reads the autolab ledger
   (project files autolab/ledger/ideas.jsonl + shadow.json), runs each idea's own signal code on the session
   just finished, joins the crawler feed (paper-log crawler/days/) + Alpaca news + movers ledger labels,
   checks Alpaca borrow status on new short signals, updates project files daily-review/ledger/signals.jsonl,
   writes daily-review/nightly/<date>.md + latest.json and pushes them to paper-log `daily_review/`.
   If the research loop has published its signals-of-the-day file (project files autolab/signals/<date>.jsonl),
   nightly.py reads it instead of re-running every idea (agreed after the 11 Dec audit) and only adds news,
   borrow and drift. The report says which source it used.
2. Read the report. Per-trade figures stay PROVISIONAL (the panel lacks most delisted stocks since late 2022
   and shorts were gated on borrow ~2.5x too cheap) until the research loop says both fixes are in; keep the
   banner and say so in any reply. A new signal marked "(provisional)" was built before FINRA short volume
   for the day was in (ideas that read short volume: short_into_rally_short, short_capitulation_long,
   short_ratio_low_long); caveat it in any reply, it is real only if it shows as open the next night. Add 2-4 lines of judgement at the end of `daily-review/nightly/<date>.md` under
   "## Notes": what news explains wins/losses, any near miss drifting from its backtest, borrow problems.
3. Reply to James ONLY when: a near miss fires a signal, a near miss closes a trade, a near miss's live
   results drift 2+ points from backtest after 10+ trades, or a short signal is hard to borrow. Otherwise
   tick the checklist silently. Never reply more than once a night.
4. Don't duplicate: autolab's forward log (forward.md) keeps idea-level totals; the movers round (10:20 PM)
   labels movers. This run adds per-signal news, borrow and drift only.

## Weekly (Saturday 5 PM UK)
1. `python -W ignore research/daily_review/weekly.py` (about 10 minutes, mostly 5-minute bars for move
   start times). Output: project files daily-review/weekly/<friday>/report.md, summary.json, movers.csv.
2. Read the inputs that give context, and cite which you used at the end of the report under "Sources":
   - crawler feed for the week (paper-log crawler/days/*, crawler/latest.json market + themes),
   - movers study (project files movers-research/latest.md, crawler_gaps.md, movers_ledger.jsonl),
   - research loop (autolab/reports/scoreboard.md, forward.md, shadow.md, extended_hours_study.md, FAILED_ALREADY.md),
   - the pipeline's news tracker (paper-log analysis/news_tracker.json and news_tracker.md): how each news
     type usually moves stocks, split by stock traits (cells[]); the script adds its per-type table,
   - this week's nightly reviews (daily-review/nightly/) and their ledger,
   - the Obsidian vault seed (project files obsidian-vault-seed/: 02 Backtests, 03 Decisions/Decision log.md,
     06 Research) so that nothing already tested or decided is proposed again. The vault repo
     apoc101/trading-bot-vault was not reachable on 5 Dec 2026; if add_repo works later, read it there.
3. Write "## What the week says" (5-8 bullets: patterns between price rises, catalysts, volume and
   extended-hours volume, set against history) and "## Market mood" (regime, breadth, which strategy types
   the week suited).
3b. ALWAYS look back (James, 5 Dec: analyse the previous weeks and reference them). Read every earlier
   report in daily-review/weekly/*/report.md and the "Compared with earlier weeks" tables the script adds.
   In "What the week says", state for each pattern whether it repeats, strengthens, weakens or reverses an
   earlier week (name the week), and keep a short "## Running patterns" list: patterns seen in 2+ weeks,
   with the weeks and pooled numbers. A pattern that holds across weeks goes to the inbox with that
   evidence; one that reversed gets its inbox line's note updated in the report, not re-proposed.
3c. Show the BAR TO BEAT at the top of the report (check project memory and the movers lab for a newer figure
   first). Current bar (movers lab, 11 Dec 2026, re-run on the shared panel that now includes the 1,168 stocks
   delisted 2022-26; real IBKR borrow fees where known, about 81% of picks, estimate for the rest): about
   £13,828 on historical data = £2,000 on 1 Jan 2023 plus £250 on the first trading day of each month (£13,750
   paid in) to 11 Dec 2026, from the crash-odds short (top-1 walk-forward crash odds 3%+, $5+, $3m+/day, next
   open, 5-day hold, 5% of equity per short, IBKR Tiered); worst fall 44%; needs margin. 10-day hold version:
   £19,557, worst fall 29%. Test years only (to Nov 2025): 5-day £13,470, 10-day £12,023. Per trade, Dec 2021 to
   Nov 2025: +3.0% (5-day), +4.3% (10-day); the account is hurt by squeeze tails (SDOT -900% in June 2026, a
   seen year). History: £36,800 (5 Dec, estimated borrow) -> £18,400 (8 Dec, real fees, no delisted stocks) ->
   £13,828 (11 Dec, delisted stocks added). Full output: project files
   movers-research/benchmark-2026-12-11-delisted-panel.txt. Lead under test in the movers lab (not the bar):
   skip days when the top pick costs over 300%/yr to borrow; its 8 Dec figures (worst fall 9%, about £21,400)
   predate the delisted-stocks panel, so quote them only once the movers lab re-runs them. Doc:
   https://claude.ai/artifact/8EeRvcJLFQkXJCm6mB5cZ7. Say for each new strategy design whether it could
   plausibly beat the bar and what would have to be true.
4. DESIGN STRATEGIES (James, 5 Dec: the weekly bot must look for and create strategies from what it sees).
   Turn each promising pattern into a testable rule: entry trigger known at the close (or pre-market),
   universe, side, hold, exit, data needed, why it should work, and which existing idea it might duplicate.
   Append each as one line to project files daily-review/autolab_inbox.jsonl with id W<friday>-<n> and
   status "queued". The research loop merges the inbox into its backlog and runs its gates; a weekly
   pattern is never evidence by itself. Don't test ideas here (the luck bar counts tests in autolab).
5. Feedback check: for every earlier inbox line, look up its status in autolab's idea_backlog.jsonl /
   ideas.jsonl and add a "## Where last week's ideas went" table (queued / tested FAIL / near miss / pass).
   This is how James verifies the findings feed the system. W ideas sit inside the research loop's locked
   final year, so its normal gates can't judge them (audit, 11 Dec 2026). The loop is writing a pass rule
   for forward-only ideas: research/autolab/ROUTINE.md, section "Added 11 Dec 2026: audit fixes" (30+ closed
   forward trades, +0.5%/trade net with real borrow and the recorded half-spread, t >= 2, beats matched random
   stocks, worst fall <= 25% at 5% stakes; PROPOSE needs the same on 60+). Add a "route" column (gated /
   forward-only) and show each W idea's forward-only progress (live trades so far, net/trade, how far from
   the rule; check the autolab ROUTINE for a newer version first).
6. Crawler gaps (movers with news elsewhere the crawler missed, crawler speed) go in
   daily-review/crawler-feedback.md for the crawler project.
7. Publish: `python research/daily_review/publish_weekly.py <friday>` pushes report + summary to
   paper-log `daily_review/weekly/` (the pipeline reviewer reads it). Copy the report into the vault seed:
   obsidian-vault-seed/06 Research/Weekly pattern studies/<friday>.md.
8. Reply to James with the 3-5 headline findings, the new strategy designs and a link to the report.
   Email: NOT yet (James wants it later, once the loop is shown to learn from it).
