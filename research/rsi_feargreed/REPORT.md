# RSI + Fear & Greed strategy test (2 Dec 2026)

**Verdict: FAIL.** No version passes +0.5% a trade after fees AND beats random picks AND makes money in both test periods. Fear & Greed works as a market-timing switch (buy anything when people are scared), not as a way to pick better stocks, and it flips sign between periods: buying fear lost money in 2016–21 (March 2020 crash) and made money in 2022–26.

## Data used

| What | Source | Range | Detail |
|---|---|---|---|
| Stock and ETF prices | Alpaca daily bars, SIP feed, split + dividend adjusted (fresh download today) | 4 Jan 2016 – 28 Nov 2026 (2,744 trading days) | 756 symbols: every S&P 500 member at any time since 2016 (delisted names where Alpaca has them, 736 matched) + SPY, QQQ, IWM, TLT, IEF, HYG, JNK, LQD, GLD, SHY, UPRO, TQQQ, SSO, QLD. TJX excluded. |
| Who was in the S&P 500 | `data/reference/sp500_membership.csv` (point-in-time start/end dates) | 2016–2026 | A stock only trades on days it was a member. |
| Fear & Greed | Community archive github.com/whit3rabbit/fear-greed-data (CNN index, daily close) | 3 Jan 2011 – 2 Dec 2026, 3,981 days | 2011 – Jun 2020 is whole numbers (older archived source); Jul 2020 on is CNN's own API values (decimals). One gap: 5 Jun – 9 Jul 2020 (no trades taken then). CNN's endpoint itself is blocked from the cloud, so it was not cross-checked live. Saved to `reference-data/fear_greed_daily.csv`. |
| Fear & Greed proxy (cross-check) | Built from Alpaca data: SPY vs 125-day average, 52-week highs minus lows, up-volume breadth, SPY realised vol, SPY vs TLT, HYG vs IEF | 2016–2026 | No put/call ratio or VIX in the free feed. Correlation with CNN: 0.78 (0.73 pre-2021, 0.84 after). |
| Earnings dates | `reference-data/earnings_dates_2015_2025.csv` (SEC) | to Jul 2025 only | Skip trades with earnings 2 days before to 5 days after entry. Not applied after Jul 2025. |

Bar size: **daily**. Signal at day t's close, buy at day t+1's open, sell at the open after the exit rule fires.

## Rules tested (80 stock versions + index ETFs)

- **Entry:** RSI(2) < 5 or < 10, RSI(7) < 20, RSI(14) < 30
- **Fear & Greed:** any, < 45 (fear), < 25 (extreme fear), > 55 (greed), > 75 (extreme greed)
- **Trend:** none, or price above 200-day average
- **Exit:** RSI(2) > 70 or close above 5-day average (max 10 days), or fixed 5 days
- Universe: S&P members that day, price > $5, 20-day average traded > $10m, no earnings nearby.
- Fees: IBKR Tiered ($0.0035/share, $0.35 min) + $0.003/share exchange/clearing + 0.05% slippage each side, £1 = $1.27.
- Design period 2016–2021, untouched check period 2022 – Nov 2026.

## Results

**Per trade (all signals averaged), £1,000 trades, after fees** — best versions picked on the design period:

| Rule | Design net/trade | Check net/trade | Check edge vs random stock same day |
|---|---|---|---|
| RSI(7)<20 + F&G<25 + above 200d, RSI exit | +1.13% | +0.34% | −0.15% |
| RSI(14)<30 + F&G<25 + above 200d, RSI exit | +1.12% | +0.53% | +0.22% |
| RSI(14)<30 + F&G<45 + above 200d, RSI exit | +0.87% | +0.41% | +0.03% |
| RSI(2)<10 + F&G<45, 5 days | +0.35% | +0.43% | +0.14% |
| RSI(2)<10, no F&G (baseline), 5 days | +0.26% | +0.22% | +0.02% |

The big-looking numbers (e.g. RSI(2)<10 + extreme fear: +1.30% a trade in 2022–26) are mostly the market: a random stock bought on the same days made +1.41%. In 2016–21 the same rule made +0.04% and the "no trend filter" fear versions lost up to −1.5% a trade.

**Fear & Greed bucket, RSI(2)<10 dips, 5-day hold, net at £1k:** design: F&G 0–15 −0.93%, 15–25 +1.73%, 25–45 ~+0.6%, 75+ −0.13%. Check: 0–15 +2.61%, 15–25 +0.80%, 25–35 −0.38%, 75+ +1.14%. No stable pattern. The proxy gives a different, also unstable pattern.

**£1,000 account, 3 slots (~£333, £300 floor), compounding, after fees:**

| Rule | 2016–21 /yr | max fall | 2022–26 /yr | max fall | trades/yr |
|---|---|---|---|---|---|
| RSI(14)<30 + F&G<25 + above 200d | −2.1% | −32% | **+5.2%** | −11% | 14–19 |
| RSI(7)<20 + F&G<25 + above 200d | −3.7% | −35% | +4.2% | −12% | 13–20 |
| RSI(14)<30 + F&G<45 + above 200d | −3.3% | −37% | +2.3% | −20% | 34–47 |
| RSI(2)<10 + F&G<25 | +5.2% | −52% | −11.0% | −53% | 21 |
| RSI(2)<10 + F&G<45 | −4.2% | −66% | −18.4% | −66% | 37–49 |
| RSI(2)<5 + F&G>75 + above 200d | −2.2% | −17% | +0.9% | −6% | 10–14 |
| SPY buy and hold | **+18.2%** | −34% | **+10.6%** | −25% | – |

Picking the lowest-RSI stocks first makes RSI(2) versions much worse (it picks falling knives); picking at random among signals gives about −3%/yr in both periods instead. Random-stock controls on the same days land between −7% and +7%/yr.

**Index ETFs (one position, F&G adds nothing):** RSI(14)<30 on QQQ/TQQQ fires on the same days whether or not F&G is used (it's always fearful then). TQQQ RSI(14)<30 averaged +7.3% / +6.9% a trade (design / check) but only 11 and 10 trades in 11 years (~2 a year). Interesting but too rare for what you want, and the sample is tiny.

## Why it fails
1. Fear & Greed is a mix of VIX, momentum and breadth, so "extreme fear" picks the same stress days as the VIX>=30 rule already tested. It's a timing signal, not a stock picker.
2. Buying fear only works when the crash recovers quickly (2022, Apr 2025). March 2020 kept falling and wiped out the design period.
3. Fees at £300–£1k eat 0.15–0.3% a round trip, which is about the size of the real edge.

## Files
Code: `research/rsi_feargreed/` on branch `claude/project-thread-wyaik3`. Tables: this folder (`variants.csv`, `account.csv`, `fg_buckets.csv`, `proxy_buckets.csv`, `index.csv`, `by_year.txt`, `fear_greed_proxy_daily.csv`).
