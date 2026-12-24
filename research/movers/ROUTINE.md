# The nightly movers round (instructions for the scheduled Claude session)

Run by a scheduled Claude session in the project thread "Explain moves with no news catalyst",
Monday to Friday after the US close (22:20 UK). James's brief: work out why stocks move when the crawler finds
no catalyst; where no catalyst can be found, explain the move with technicals; keep learning from every
day's movers and feed the results back into the loop. Research only: never trade, never edit live configs.

Each night:

1. Update the repo: fetch `main`; restart branch `claude/project-thread-dv0xiw` from it if the last PR merged.
   Restore `research/movers/ledger/movers.jsonl` from project files `movers-research/movers_ledger.jsonl` if
   the clone's copy is shorter. Copy SEC history from branch `research-data` (`sec/*.csv.gz`) into
   `~/.cache/movers/sec/` if missing. The daily panel comes from project files `autolab/cache/`. The research
   loop refreshes it incrementally after the close (~9:45 PM UK, audit of 5 Dec), so on a normal night it already
   covers the session and `nightly.py` downloads nothing for it. It only fetches missing days if that refresh
   failed, and it always adds the sub-$1m/day tickers the panel leaves out on purpose (micro-float work needs them).
2. Run `python -I research/movers/nightly.py`. It labels the session's big movers (+15% on 2x volume),
   attaches catalysts (crawler feed on branch `paper-log`, Alpaca news, SEC 8-Ks where the file reaches,
   two-session look-back), fills in forward results for older rows, and writes `reports/latest.{json,md}`
   plus the ledger, mirrored to project files `movers-research/`.
2b. Run `python -I research/movers/crash_short_forward.py` (added 5 Dec). It appends the day's top 5 crash-prone
   shorts by the frozen score AND by crash odds, with their odds, to `movers-research/crash_forward.jsonl`, and
   fills the 5/10-day short results once the bars exist. This is the clean forward test of "crash odds track
   profit" (rank-1 picks under 3% crash odds lost in 2022-25). Records only. Since 8 Dec each row also gets the real
   IBKR fee and shares available on the decision day (fee_ibkr, avail_ibkr) and net5/net10_realfee once due.
3. Judgement step, at most ~10 names a night, biggest first, from "Top unexplained" in `latest.md`:
   - Look for what the script can't see: EDGAR filings for that day and the day before (8-K, 8-K12B,
     S-1/424B resale, 13D/G, Form 4; WebFetch can read sec.gov, bash can't), the company's IR page and
     wires (GlobeNewswire, ACCESS Newswire), sector news, social hype (Reddit, X, StockTwits pages via web
     search), halts, offerings.
   - Record each answer in `ledger/manual_labels.jsonl`: date, sym, driver (one of: filing_missed, pr_missed,
     sympathy, sector_news, social_hype, despac_microfloat, reverse_split, short_squeeze, technical_breakout,
     rebound, unknown), source link, and whether the crawler should have had it.
   - If the crawler should have had it, add it to `reports/crawler_gaps.md` (date, sym, what, link, likely
     cause). James raises these in his crawler project. Don't edit the crawler repo from here.
4. Before testing any new rule, search the project-wide ideas index so nothing failed gets re-run under a new
   name: `python -I research/index/ideas_index.py --search <words>` (output in project files
   `research-index/ideas_index.md`).
5. Learning: the forward scoreboard in `latest.md` compares each driver's live results with the backtest
   (`backtest_drivers_test.csv`). When a driver/tier/trade reaches 30+ forward trades with mean net > +0.5%
   and the backtest agrees in sign, add an idea line to the research loop's backlog by messaging the thread
   "Run autonomous strategy research" (it owns `research/autolab/ledger/`, the trial ledger and the gates).
   Never promote anything yourself. Every new rule tested here counts toward the project-wide trial count:
   append one line per tested idea to project files `movers-research/trials.jsonl`
   (`{"date", "idea", "settings", "verdict", "source"}`). The research loop reads it live (its ledger/external.json).
   The 4 Dec study is logged there as "Movers lab" with 61 ideas and 436 settings.
6. Weekly (Fridays): re-run `events.py` → `news.py` → `study.py` on the refreshed panel, and send the
   thread "Build out the multi-bot pipeline" the path of the ledger (its news learning dataset can use the
   driver flags and features as columns: `movers-research/movers_ledger.jsonl`, schema in README.md).
7. Commit ledger + reports, push the branch, keep one PR per week open with the week's rounds.
8. Reply to James only with something he needs to know: a crawler-gap batch worth raising, a driver
   reaching the idea threshold, or the Friday summary. Otherwise update the checklist only.

Rules: TJX is never studied or traded. Penny and micro-float trading is on hold: micro-tier results are
research only. Assume IBKR Tiered fees everywhere. Shorts need an IBKR margin account and borrow, which
is often unavailable on micro-floats; always note it.

Rules added 11 Dec (audit "Audit the tape review and research system", James approved):
- Final-year lock by family: Dec 2025 on has been looked at for the crash-odds short (audit, real-fee re-run).
  Every new crash-odds version (fee caps, sizing, holds, filters) is judged on 2017-Nov 2025 plus the forward
  record only (crash_forward.jsonl, with real fees from 8 Dec). Report Dec 2025 on as "seen", never as a test.
- Survivorship: the shared panel misses most stocks delisted since late 2022 until the research loop's rebuild lands.
  Treat 2023-25 short results as provisional; re-run the deposit benchmark (crash_short_realfee.py) on the rebuilt panel.
  DONE 11 Dec: panel now holds 1,168 delisted names; crash_base.parquet rebuilt; benchmark re-run (project files
  movers-research/benchmark-2026-12-11-delisted-panel.txt): 5-day real fees £13,828 on £13,750 paid in (worst fall 44%),
  10-day £19,557 (29%). Fee input for crash_short_realfee.py is the RAW pull file (fee_close column):
  movers-research/borrow-pull/out/combined_ibkr_fee_history.csv.gz, not the research-data copy.
- Borrow: real IBKR fee history (research-data finra/ibkr_fee_history.csv.gz) and the nightly fee + shares-available
  files are the only borrow inputs for short tests. The fee model is a fallback for names without history.
- Squeeze-tail control, tested 12 Dec (crash_short_tail.py, 14 versions, all FAIL the pre-stated bar): buy-to-cover stops at
  +30/50/100% and sizing down by squeeze odds, 5- and 10-day holds, Dec 2021-Nov 2025 on real fees. Stops cut per-trade
  net from +2.0% to between -0.8% and +1.0% (most stopped names fall back within the hold). Sizing by squeeze odds
  trims the worst fall (18% to 13%, 5-day) but ends lower. Don't re-test these as new ideas. Output: project files
  movers-research/tail-control-2026-12-12.txt.
- Fee pull 2 (12 Dec): 331 names on borrow_symbols.txt lack IBKR fee history; 86 still trade (fee_pull_2_symbols.txt),
  the rest are delisted and IBKR no longer serves them, so those keep the fee model.

Data repo (23 Dec): the data branches (`paper-log`, `research-data`) may move out of the bot repo. The one setting is
`config/data_repo.txt` on main (a line `owner/name`; empty or missing = still the bot repo). `nightly.py` and
`tradebot.data.shortdata` follow it through `tradebot.data.datarepo`. When step 1 copies SEC history by hand, fetch
`research-data` from the same place (`python -c "from tradebot.data import datarepo; print(datarepo.fetch('research-data'))"`
gives the commit to read from). Keep results, picks and positions out of commit messages and PR text: both are public.
Results folders (`research/movers/ledger/`, `research/movers/reports/`, `borrow_symbols.txt`) keep the same paths on the
data repo's `main`. After the switch: check out the data repo's main, set `TRADEBOT_DATA_DIR` to that checkout before
running `nightly.py`, and commit and push the ledger and reports THERE, not to the bot repo.
