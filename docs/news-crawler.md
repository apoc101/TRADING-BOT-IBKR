# News crawler link

James's news crawler is a separate project (`apoc101/Stock-Crawler`). It collects press releases,
SEC filings, insider trades and big movers, and serves them to the bot as a read-only feed.

**The contract is `worker/BOT_API.md` on `main` in that repository.** Read it there, not from a
copy: it is updated as the crawler grows. Ask for feed changes in the crawler project; this
repository never edits the crawler.

## What the bot does with it today (stage 1: collect and show)

Nothing here changes a trade. Every rule the bot trades on was tested on history first, and there is
no news history to test against yet, so the first step is to collect.

1. **Collect.** Just before each 15-minute pass, `python -m tradebot.crawler.run` checks the
   crawler's health, reads the new signals and stores them in the log (branch `paper-log`, folder
   `crawler/`). The crawler's bookmark (`next_after`) is kept in `crawler/state.json`, so no
   signal is read twice, even after a restart.
2. **Tag decisions.** Every buy or skip in `events.jsonl` now carries a `news` note: how many
   crawler signals the stock had in the last 24 hours and 7 days, their kind, any dilution
   warning, and whether the feed was fresh at that moment. The 15-minute scan gets the same
   columns. This is what lets the evening review test, later, whether trades on news days do
   better or worse.
3. **Show.** The dashboard has a News page (feed health, small-cap mood, themes, the crawler's
   low-float watchlist, latest signals, how past signals did), and a small "news" tag beside any
   scanned stock with news in the last day.

   Weak signals are counted apart and never set the kind or the headline: Benzinga roundup stories
   (`data.roundup`) and stocks only named in another company's release (`data.matched_by: "name"`).
   A trading halt in the last 24 hours and "backed by an SEC filing" (`confirmed`) are noted too.
4. **Earnings dates.** Every three hours it reads the crawler's upcoming earnings dates for the
   bot's stocks. The next date is saved with every buy or skip (with whether the crawler's
   calendar was complete at the time), shown on the News page, and tagged on the Scanner when it
   is within a week.
5. **History.** Once, it fills in up to 30 days of signals from before its first read.

The feed counts as usable only when the crawler's `/api/bot/health` says `ok` and the stored
snapshot is under 40 minutes old. If the call fails, that counts as not ok.

TJX is removed from everything the crawler supplies, as everywhere else.

## Setup

Add the crawler's `BOT_TOKEN` value to this repository as the Actions secret `CRAWLER_BOT_TOKEN`
(Settings, Secrets and variables, Actions). It is read-only and is never written to the log.
Without it the bot runs exactly as before and the News page says the token is missing.

Then run the **Crawler smoke test** workflow once. It calls every endpoint and lists any field
`BOT_API.md` promises that the live feed does not send. The same check runs on every pass and shows
on the News page.

## Who scores what

Agreed with the crawler project on 4 December 2026 (see "Who scores what" in `BOT_API.md`): the
trading bots own the trading score, built on this side from the raw fields. The crawler's own
`score` and `weight` only rank James's daily research note, so the bot stores them but treats
them as one optional input at most. `POST /api/bot/weights` (the reviewer handing back what it
learned, with its own `WEIGHTS_TOKEN`) is optional and is not used yet.

## Not done yet, and why

- **Earnings filter.** Earlier research found dip rules do better away from earnings. The dates
  are now collected, but the crawler's calendar source is still failing (`earnings_dates_ok` is
  false), so a missing date proves nothing. Once it reads true, test the filter on the saved
  decisions, then switch it on.
- **News in the score, or a news veto.** Needs a few weeks of stored signals, then a test.
- **Trading the crawler's low-float catalysts.** These are outside the rulebook's universe
  ($1bn+, profitable, $10m a day traded) and would be a new strategy. The crawler's own
  `outcomes` table is the first evidence to watch; it started on 3 December 2026. Its
  `daily_by_label` rows for `large` companies are the ones that apply to the bot's universe.
- **Evening review.** Reading the `news` notes and the crawler's `outcomes` in the post-day analysis.
