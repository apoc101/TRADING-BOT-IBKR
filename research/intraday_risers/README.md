# Sharp intraday risers: cause and effect (17 Dec 2026)

Question (James): look at stocks that rise sharply intraday and use the granular data to find cause and effect around breakouts.

Result: FAIL as a buy signal. Write-up: project files `intraday-risers/intraday-risers-cause-effect-2026-12-17.md`.

Data (project files, stored once):
- `intraday-risers/bars_1min/<date>.parquet`: 1-minute SIP bars (raw, regular hours) for every stock-day from 2 Jan 2025 to 16 Dec 2026 where high >= 1.10 x open, previous close >= $1 and $500k+ traded (73,915 stock-days).
- `intraday-risers/news_liquid_1min/<date>.parquet`: the same for liquid stocks ($50m+/day, $5+) with Alpaca news during regular hours, 29 Apr to 15 Dec 2026 (28,906 stock-days).
- `intraday-risers/fallers_1min/<date>.parquet`: stock-days where low <= 0.90 x open that are not already in `bars_1min/`.

Run order (scratch files go to `$RISERS_WORK`, default `/tmp/risers/`):
1. `1_select_days.py` picks the stock-days from the shared daily panel.
2. `2_download_1min.py` downloads the bars (only outside US market hours: the paper bots share the Alpaca key).
3. `3_daily_features.py`, `4_news_times.py`, `5_build_arrays.py` add prior-day features, news and 8-K times, and stack the bars.
4. `6_events.py` builds the events: the first minute a stock closes 10/20/30% above its open, what was known then and what followed. Entry is the next bar's open.
5. `7_cause_splits.py`, `8_entry_patterns.py`, `9_entry_summary.py`, `10_short_side.py` are the tests.
6. `11_liquid_news_events.py`, `12_liquid_news_summary.py` test news-driven moves in liquid stocks against no-news controls.

Costs: spread model fitted to 2,000 real quotes (news-breakout study) plus IBKR Tiered both ways on a $600 stake.
Averages treat each day as one observation (9 Apr 2025 alone has 2,924 risers).

Mirror test (sharp fallers, low <= 0.90 x open): run `1_select_days.py`, `3_daily_features.py` and `4_news_times.py` with the faller list (see the sed lines in the write-up's method), then `13a_faller_arrays.py`, `13_faller_events.py`, `14_faller_splits.py`. Result: a small bounce (0.2-0.5%) under costs; the fall continues for days (short-side effect).
