# Case study: EVRL (Everli Global Holdings), 3 to 4 Dec 2026

**Written for:** James's news crawler project (apoc101/Stock-Crawler). It records what moved EVRL, why the crawler tagged it "no catalyst found", and which data and rules would have caught it.
**Source:** trading-bot project, thread "Explain moves with no news catalyst", 4 Dec 2026.
**Prices:** Alpaca SIP bars, including extended hours. Times are US Eastern (ET) unless marked UTC.

---

## 1. One-line summary

A micro-float stock that had just listed via a SPAC merger put out a mildly positive press release before the open on 3 Dec. The release barely moved it that day. At 6:10 PM ET the same evening, an after-hours retail frenzy started, and the stock closed 4 Dec around +270% on 124m shares, about 5x every share in existence. **There was a catalyst. The crawler missed it, and the release came about 10.5 hours before the move.**

Driver label: **micro-float post-SPAC squeeze on a stale PR (delayed reaction)**.

## 2. The company and its share structure

| Item | Value | Source |
|---|---|---|
| Business | Italian grocery-delivery marketplace (Everli S.p.A.) | company IR |
| How it listed | Business combination with Melar Acquisition Corp. I (SPAC), closed 20 Nov 2026 | 8-K12B filed 27 Nov 2026 |
| First trading day as EVRL | 23 Nov 2026 (Nasdaq) | GlobeNewswire, 23 Nov |
| SPAC redemptions | 3,852,564 shares redeemed. **Only 71,359 Class A shares were left with former public SPAC holders (about 99% redeemed)** | 8-K12B |
| Class A outstanding | 15,873,909 (10,180,928 to former Everli holders, 5,621,622 to the sponsor, 71,359 public; 1.5m held in escrow) | 8-K12B |
| Class B outstanding | 7,819,072 (majority owner Palella Holdings; super-voting) | 8-K12B |
| Total shares | ~23.7m. Market cap ~$10m at $0.44 and ~$40m at $1.70 | derived |
| Real free float | **Very small.** The genuinely public slice was ~71k shares. The rest is sponsor, legacy holders, escrow and the majority owner. Lock-up terms are not stated in the 8-K12B | 8-K12B |
| Warrants | 8,000,000 public (EVRLW, $11.50 strike) + 5,000,000 private. Far out of the money | 8-K12B |
| Convertible notes | $17.5m in total ($10m Yorkville "YA" notes + $7.5m secured note). Fixed $11.00 conversion price until the **Variable Price Date: the earliest of 13 Jan 2027, the resale registration going effective, or a default**. After that: the lower of $11 and 95% of the lowest daily VWAP over the prior 10 days. After a default: 80% of the lowest daily VWAP over 20 days | 8-K, 23 Nov 2026 |
| Equity line | Yorkville SEPA, up to $200m over 36 months at 95 to 97% of VWAP, with a $4m commitment fee. It needs a resale registration (S-1) to go effective | 8-K, 23 Nov 2026 |
| Borrow | Alpaca: hard to borrow, not shortable (checked 4 Dec) | Alpaca assets API |

Dilution overhang: once the S-1 resale registration is effective, or from 13 Jan 2027, the notes convert near market price and the equity line can sell new shares. That is a heavy, known source of supply.

## 3. Timeline

| When (ET) | Event | Price / volume |
|---|---|---|
| 20 Nov | SPAC merger closes. Spike to **$17.59** intraday on 436k shares | closes $13.30 |
| 23 Nov to 3 Dec | Slide from ~$10 to $0.44 (-96%) in 9 sessions while volume rises (1.1m, 3.8m, 5.4m shares a day). Daily PRs: Stripe (23 Nov), Klarna (24 Nov), Revolut (25 Nov), majority holder converts bonus into shares (30 Nov). Form 3s and a Schedule 13D and 13G were filed 30 Nov | |
| **3 Dec, 7:30 AM** | **GlobeNewswire: "Everli and Visa announce exclusive partnership to power every order, as Visa showcases Everli as its model for marketplace payments."** Every Everli shopper card becomes a Visa commercial card. No financial terms. Listed on StockTitan under EVRL at 12:30 UTC | premarket +4% to $0.46 |
| 3 Dec, 7:30 to 8:00 AM | Small premarket pop | high $0.50, 295k shares in 30 min |
| 3 Dec, regular session | **Faded.** Closed $0.459 (+4%) | 19.7m shares for the whole day incl. extended hours (9x the prior day) |
| 3 Dec, 4:00 to 6:10 PM | Quiet after-hours, ~$0.44 to $0.45 | a few thousand shares per 5 min |
| **3 Dec, 6:10 PM** | **Frenzy starts. No new release found at this time.** | 256k shares in the first 5 min; $0.45 to $0.59 |
| 3 Dec, 6:30 to 6:50 PM | Acceleration | $0.55 to **$1.05** on ~8.7m shares in 20 min |
| 3 Dec, 7:00 to 8:00 PM | First fade | back to ~$0.74 |
| 4 Dec, 4:00 to 5:30 AM premarket | Second wave. Peak **$2.23** at ~5:15 AM | 13m shares in the first 15 min of premarket |
| 4 Dec, 9:30 AM open | Opened $1.47. LULD volatility halts at 9:31:59 and 9:42:43 | |
| 4 Dec, intraday | $1.37 to $1.83 range. ~$1.71 (+272%) around 10:00 AM | **124m shares** (5.2x total shares outstanding) |

## 4. What the crawler recorded (paper-log/crawler/days/2026-12-04)

- `momentum-mover`, `mover 100%`: "EVRL up 246% at $1.59 (**no catalyst found**)", first seen 14:32 UTC 4 Dec. `catalysts: []`, `shares_outstanding: null`, `float_bucket: null`, `market_cap: null`, `large_cap: null`, `low_float: false`.
- Two `trading-halt` rows (LUDP volatility pauses at 09:31:59 and 09:42:43 ET).
- **Nothing for EVRL on 2 Dec or 3 Dec.** The Visa release was never stored, and nor were the Stripe, Klarna or Revolut releases. The mover row came about 20 hours after the release and about 15 hours after the after-hours move began.
- Alpaca's Benzinga news API also returns **zero** EVRL stories (checked for 15 Nov to 4 Dec). Benzinga can't be the only fallback for new listings.

## 5. Why the crawler missed it (likely causes, to check on the crawler side)

0. **Most likely root cause: the GlobeNewswire feed.** The Visa release went out on GlobeNewswire only. On 3 Dec, GlobeNewswire reached the crawler through a GitHub relay listed under `health.supporting`, and the stored data shows only 20 `news-globenewswire` signals that day. On 4 Dec, BOT_API.md records that `news-globenewswire` was switched off ("it refuses both Cloudflare and GitHub") and replaced by `news-stocktitan`. Every earlier Everli release (Stripe, Klarna, Revolut, the bonus conversion) was also GlobeNewswire-only and is also absent. **Check:** replay 3 Dec 12:30 UTC through the StockTitan collector and confirm EVRL would now be stored. Also consider a backfill of GlobeNewswire releases from 2 Dec, when stored history starts, through 4 Dec.
1. **New ticker not yet mapped.** EVRL had traded for 9 sessions. If the crawler maps wire stories to tickers through a cached symbol or CIK list, EVRL (new CIK 0002016221 under the old Melar shell, new name) may not have been in it.
2. **StockTitan "latest 100" window.** If the crawler only polls the latest 100 stories, a 7:30 AM release can scroll out before a poll at busy times.
3. **SPAC shell CIK.** The filer is the old Melar Acquisition Corp. I CIK, so a name-based match on "Everli" against SEC filings would fail.
4. **No shares or float data for new listings.** `shares_outstanding` and `float_bucket` were null, so `low_float` was false. The most important fact about this stock, its micro float, was invisible to the scorer.

## 6. Data and rules that would have caught it

### Fields to add or fill (crawler side)
- **Shares outstanding and float for new listings**, taken from the 8-K12B / 8-K Item 2.01 "Form 10 information" (Class A and B counts, public shares left after redemptions). The XBRL `dei:EntityCommonStockSharesOutstanding` value lags by a quarter for de-SPACs.
- **`recent_despac` flag:** an 8-K12B or "Business Combination" closing in the last 90 days, with `redemption_pct` and `public_shares_remaining` when available.
- **`dilution_overhang` flag:** an active equity line (SEPA or ELOC), convertible notes with a variable-price reset, a pending or effective S-1 or 424B3 resale registration, plus the reset date (EVRL: 13 Jan 2027).
- **`borrow_status`** (easy / hard / none), so shorting setups can be judged.
- **Extended-hours volume:** after-hours and premarket volume, and **volume as a multiple of float**. EVRL traded ~10m shares in the first 50 minutes after 6:10 PM, which is more than 100x its public float.
- **Ticker mapping refresh** each run from the exchange's daily new-listings and symbol-change files, plus a CIK lookup that follows SPAC shell renames.

### Rules (scoring-layer suggestions)
- **Stale-catalyst link:** when a mover row has no same-day catalyst, look back 2 trading days (including the previous pre-market) for any release or filing on that ticker. Attach it as `catalyst_lagged` with `lag_hours` instead of "no catalyst found".
- **Delayed-reaction alert:** release seen + muted reaction (under +25% that session) + float under ~5m shares → put it on a watchlist for the next after-hours and premarket session. Alert when extended-hours volume passes ~1x float within 60 minutes.
- **Overhang warning on spikes:** `recent_despac` + `dilution_overhang` + spike → tag "likely fade". This matches the trading bot's JEM micro-float study, where buying spikes lost on average and shorting the fade made money.

## 7. What it means for trading (bot-side view, research only)

- EVRL is outside the bot's live universe (price under $5, cap far under $1bn), and penny/micro-float trading is on hold.
- The long side: entering on the 6:10 PM after-hours volume surge and selling into the premarket frenzy would have made money on EVRL. **One winner proves nothing.** The bot-side study now tests every micro-float delayed-reaction candidate since 2017, losers included, with IBKR Tiered fees and realistic micro-cap spreads.
- The short side: the fade a few days later is the pattern the earlier work supports. It needs an IBKR margin account, and micro-floats are often impossible or expensive to borrow (EVRL: not shortable at Alpaca today). Borrow availability is a required field for any short test.

## 8. Sources

- Visa release: [StockTitan](https://www.stocktitan.net/news/EVRL/everli-and-visa-announce-exclusive-partnership-to-power-every-order-thu1fr9ko5f0.html), [FinancialContent / GlobeNewswire](https://www.financialcontent.com/article/gnwcq-2026-12-3-everli-and-visa-announce-exclusive-partnership-to-power-every-order-as-visa-showcases-everli-as-its-model-for-marketplace-payments), [GuruFocus](https://www.gurufocus.com/news/9237760/everli-global-evrl-partners-with-visa-on-commercial-card-program)
- Share structure: [8-K12B, 27 Nov 2026](https://www.sec.gov/Archives/edgar/data/0002016221/000121390026124598/ea0313511-8k12b_everli.htm)
- SEPA and notes: [8-K, 23 Nov 2026](https://www.sec.gov/Archives/edgar/data/0002016221/000121390026122973/ea0313217-8k_everli.htm)
- Filing list and other releases: [Everli IR](https://ir.everli.com/), [public.com news](https://public.com/stocks/evrl/news)
- Premarket coverage: [aktiencheck.de](https://aktiencheck.de/artikel/everli-aktie-explodiert-vorboerslich-um-146-prozent-visa-pakt-elektrisiert-den), [Longbridge top gainers](https://longbridge.com/en/news/307770055)
- Prices: Alpaca SIP daily, 30-min, 15-min and 5-min bars including extended hours.
