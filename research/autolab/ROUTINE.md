# The nightly round (instructions for the scheduled Claude session)

The loop is run by a scheduled Claude session in the project thread "Run autonomous strategy research".
Each night:

1. Update the repo: fetch `main`; restart branch `claude/project-thread-7pm02p` from it if the last PR merged.
   `python research/autolab/run.py` restores the ledger from project files if the clone is behind.
2. Read `FAILED_ALREADY.md`, `ledger/ideas.jsonl` and `reports/scoreboard.md`. Think of 2 to 3 NEW ideas
   (at most 3 a night, at most ~24 settings each). Prefer ideas with a reason behind them and a large move
   per trade: dated events, forced buyers or sellers, supply shocks. Web search for published anomalies is
   welcome. Never a renamed copy of a failed idea, never a tweak of a near miss to push it over the line.
3. Add each as a `Family` in `families.py` (signal uses data up to that day's close only) with a test for
   anything tricky. Run `python -m pytest tests/test_autolab.py -q`, then `python research/autolab/run.py`.
4. Do not edit `controls.py` gates, `PASS`, `HOLDOUT_START` or ledger lines to change a verdict. Harness
   bugs are fixed in their own commit, with affected ledger lines moved to `ledger/void/` and explained.
5. Commit ledger + reports + code, push the branch, open or update one PR per round.
6. Report in the thread only when there is something James needs: a PROPOSE or WATCH verdict, a shadow-log
   idea reaching 30 closed trades, or the weekly summary (Fridays). Otherwise update the checklist only.
   Send PROPOSE/WATCH results and the path `autolab/reports/latest.json` to the thread
   "Build out the multi-bot pipeline" (it owns the nightly reviewer and the news lab; do not edit
   `src/tradebot/newslab` or `src/tradebot/analyst` from here).
7. Never place orders, never change live configs under `config/`, never use GitHub Actions for compute.
   Promotion to paper or live is James's decision.
