# The dashboard ("Bot desk")

One page that shows everything the bot is doing: whether it is running, the strategy against the
random benchmark, open positions, closed trades, safety limits, why signals were skipped, today's
scores and the run history. Built PC first, with four views (Overview, Scanner, Performance, Safety)
in a left rail; on a phone the same views sit behind a bottom tab bar. The look follows the concept
James approved on 2 Dec 2026 (dark navy, blue = bot, dashed orange = random benchmark).

## How it works

```
bot pass (GitHub Actions, every 15 min)
  -> python -m tradebot.dashboard.build     reads the paper-log folder, writes one JSON file
  -> Cloudflare KV (free)                   the workflow stores that JSON
  -> Cloudflare Worker (free)               serves the page, and the JSON only after a password login
  -> your browser / installed app
```

- The page itself (`dashboard/app/`) holds no data and no keys.
- The Alpaca keys stay in GitHub's secrets. The browser never talks to Alpaca or GitHub; it only reads
  the prepared JSON. The JSON has balances, trades and log lines, nothing that can place an order.
- The repo stays private. Nothing reads it from outside.
- A copy of the JSON is also saved on the `paper-log` branch as `dashboard/data.json`.
- Cost: nothing. The Cloudflare free plan allows 100,000 page loads and 1,000 data writes a day; the
  bot makes about 32 writes a day. No card is needed.

## Setting it up (once, about 10 minutes)

1. Create a free Cloudflare account at dash.cloudflare.com. Open **Workers & Pages** once so Cloudflare
   gives the account its `workers.dev` address.
2. Copy the **Account ID** (Workers & Pages overview, right-hand side).
3. Create an API token: My Profile > API Tokens > Create Token > template **Edit Cloudflare Workers**.
4. In the GitHub repo: Settings > Secrets and variables > Actions, add three secrets:
   - `CLOUDFLARE_API_TOKEN`: the token from step 3
   - `CLOUDFLARE_ACCOUNT_ID`: the id from step 2
   - `DASHBOARD_PASSWORD`: the password you want for the dashboard, 12 characters or more
5. Actions tab > **Deploy dashboard** > Run workflow. The run's summary shows the address
   (`https://bot-dashboard.<your-name>.workers.dev`).

After that the dashboard updates itself after every bot pass, and redeploys when `dashboard/` changes
on `main`. To change the password, change the secret and run **Deploy dashboard** again; everyone is
signed out. A login lasts 60 days per device.

## Using it as an app

- **PC (Chrome or Edge):** open the address, then the install icon in the address bar ("Install Bot Desk"). It gets its own window and taskbar icon.
- **iPhone / iPad:** open it in Safari, Share > **Add to Home Screen**.

Both are the same web app, so one change updates everywhere. A real App Store / TestFlight app later
is a thin wrapper around this same page (Capacitor), plus push notifications; the page and the JSON
feed do not need to change. That step needs an Apple Developer account (99 USD a year) and a Mac or
a cloud build service.

## Look and themes (redesign, 8 Dec 2026)

Two themes, picked by James from five mockups (https://claude.ai/artifact/Cr51pUoCaoJ42cKTa7eioc):
**Graphite** (default: near-black, blue accent, grouped side menu) and **Terminal** (amber monospace,
F1 to F9 function-key bar across the top). The button in the top bar switches between them; the
choice is remembered per device. `?theme=terminal` in the address also works.

- Every colour, font and size is a CSS variable at the top of `dashboard/app/index.html`;
  `html[data-theme]` picks the theme and `html[data-nav]` the menu layout (`rail` or `top`).
  A new theme is one variables block plus an entry in `window.THEMES`.
- Menu groups: Desk (Overview, IBKR paper, Strategy switcher), Markets (Scanner, Squeeze shorts,
  News), Research (Performance, Scoring), Control (Safety). Phones get a bottom tab bar.
- Top bar: US session with next open or close, New York and UK clocks, data time, bot status and
  IBKR link status. Under it, a scrolling tape of the switcher book (each position since entry).
- Overview leads with the switcher account and the IBKR paper account side by side, then the VWAP
  reclaim sleeve. The IBKR card is read from `/api/ibkr` once a minute (every 10 s on its own page).

## Working on it

```
python -m tradebot.dashboard.sample /tmp/sample-log          # a made-up log
python -m tradebot.dashboard.build --state /tmp/sample-log --offline
cd dashboard/worker && npx wrangler dev                       # needs .dev.vars with DASHBOARD_PASSWORD
```

`tests/test_dashboard.py` checks the numbers against the paper trader's own rules.

## Live scan and current opportunities

Each pass the trader rewrites `days/<date>/scan.csv` on `paper-log` (every stock: live score, evening
score, price, distance from VWAP, status, and its own `opportunity` label). The desk reads it when it
exists and falls back to the evening `scores.csv` when it does not.

- **Current opportunities** (top of Overview and Scanner): the stocks closest to a buy, in the bot's own
  order. Buy signal, Armed (dropped, waiting to close back above VWAP), Just short (dropped, score
  within 10 of the bar), Nearing (within 1 point of the drop).
- **Scanner, strategy switcher tab** (opens first; James, 6 Dec 2026: the switcher leads, VWAP sits behind it):
  the switcher's picks for the next open, its other signals beyond the three-a-day limit, and the research
  loop's watch list (`near` in `autolab/switch_today.json`: stocks that would have signalled with one threshold
  25% looser; a list of 25 names means the looser test matched nearly everything and is left out). Prices show the
  move since the signal close. A second table says in plain words what each switched-on strategy looks for.
  Records only. The **VWAP reclaim** tab holds the earlier scanner unchanged.
  A "News feeding the strategies" card lists the crawler's last 7 days of reverse-split announcements and insider
  buys of $10,000+ against the strategy each one feeds (`tradebot.pipeline.switch_news`, read from the stored feed
  in `crawler/`; share-sale news only for stocks the switcher has lined up or holds). Display only, never a signal.
- **Scoring** (two tabs, like the Scanner). "Strategy switcher" opens first and explains how a pick gets its
  score: conditions, each strategy's expected result in those conditions, the +0.5% bar to switch on, ranking, the
  holding period, and how the paper account sizes and charges trades; it lists every strategy's score today and
  marks one that is on with fewer than 30 past trades in these conditions as "thin". "VWAP reclaim" holds the
  earlier page (the score out of 100) unchanged.
- **Scanner, VWAP reclaim tab**: every scanned stock with filter chips, live score and its change since last night.
- Which score gates a buy comes from `strategy.score_source` in `config/paper.yaml` (`live` or `evening`).

## The Scoring page

Describes the score in plain English: the seven checks with their points, the bar to buy, which score
is in use (live or evening), which stocks get scored, and today's spread of scores. It is built on
every bot pass by `tradebot.scoring.describe` from `config/rulebook.yaml` and `config/paper.yaml`, so
a changed weight, band or threshold appears by itself, with the time it changed. The wording of each
check lives in `describe.py`; a test fails if its list of checks stops matching `engine.py`.

## Switcher account positions and live P&L (9 Dec 2026)

James asked for the Overview's switcher account card to show the positions the account actually took, with live gain or loss, and to keep a record.

- The card lists **Positions taken**: stake, entry price, latest price, % in the trade's direction and £ result. The account value at the top is marked live. The signal list is still shown below it.
- On the day a position opens, the official open isn't known until the step after the close. Until then the entry is Alpaca's IEX opening trade, marked with *.
- **Every 15-minute pass** (`dashboard.build.live_pnl`) marks each account's positions and adds `account_live` and `account10_live` to `switcher`. In market hours it also appends one row per position to `paper-log/shadow/switch_live.csv`: time, entry, price, %, £ for each account, and both account values. That file is the stored intraday P&L record.
- **Between passes** the page asks the Worker's `/api/quotes?symbols=` for latest IEX trade prices every 30 seconds. This happens only in US hours, only for signed-in viewers, for at most 25 symbols, and is cached for 20 seconds. The page then recomputes the marks. This needs the repo's `APCA_API_KEY_ID` and `APCA_API_SECRET_KEY` secrets, which "Deploy dashboard" now puts into the Worker. Without them the card shows the 15-minute marks.
- All figures are before fees and borrow. The step after the close charges those and records official prices.

## Known gaps

- Read-only. There is no pause or kill button yet; that belongs with the overseer.
- The bad-week, 10% pause and 15% stop limits are enforced by the paper trader (since PR #7). The desk
  calls the trader's own `account_limits`, so the state shown always matches the bot.
- Open-position prices come from the free IEX feed at the time of the last pass, so they can be up to
  15 minutes old.
- If the bot stops running entirely, the page shows "No pass for N min" in market hours; it does not
  send an alert.

## The go-live target

The Overview page leads with "Target before real money": the average week after fees against the
target band (2% to 5% a week, set by James on 2 Dec 2026). The numbers come from the post-day analyst
(`analysis.go_live` in the data file, see `docs/post-day-analysis.md`), so the card updates once a day
after the close and is hidden until the analyst has written it.
