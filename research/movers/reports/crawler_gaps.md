# Crawler gaps found by the movers lab

Big movers (+15% on 2x volume) where Alpaca news, an SEC 8-K or a manual check found a catalyst that is not in the bot's stored copy of the crawler feed (paper-log/crawler/days, two-session look-back). For James to raise in the crawler project. Caveat: the bot's stored copy only starts on 2 Dec 2026 evening UTC.

| Session | Ticker | Move | Catalyst found elsewhere | Where |
|---|---|---|---|---|
| 2026-12-03 | NTSK | +31% | Netskope Appoints Greg Kitchener as Chief Financial Officer | Alpaca news |
| 2026-12-03 | QNT | +28% | Quantinuum Demonstrates First Fault-Tolerant Quantum Computation Enabled by Real-Time GPU Decoding | Alpaca news |
| 2026-12-03 | EXYN | +24% | Exyn Technologies Integrates Ouster's Rev8 Native Color Lidar into Nexys Platform | Alpaca news |
| 2026-12-03 | ANVS | +20% | Annovis Bio Announces Publication of Phase 3 Parkinson's Disease Study Results in npj Dementia | Alpaca news |
| 2026-12-03 | TCRT | +19% | Stifel Initiates Coverage on Alaunos Therapeutics with Buy Rating | Alpaca news |
| 2026-12-03 | BIIB | +19% | Biogen Announces Topline Phase 3 Results from the Litifilimab Program | Alpaca news |
| 2026-12-03 | FFIV | +18% | F5 Receives 'Agentic AI Security Innovation of the Year' Award from HKCNSA | Alpaca news |
| 2026-12-03 | RSI | +18% | J.P. Morgan Upgrades Rush Street Interactive to Overweight | Alpaca news |
| 2026-12-03 | NORD | +17% | Nordicus Partners Corporation Receives Nasdaq Notification Regarding Late 10-Q Filing | Alpaca news |
| 2026-12-03 | HMR | +17% | Homerun Resources Inc. Completes Bulk Sample Testing Supporting Planned 3N Silica Sand Purification Plant | Alpaca news |
| 2026-12-03 | RBRK | +16% | Rubrik Launches Blast Radius Investigation for AWS | Alpaca news |
| 2026-12-03 | RGTI | +16% | Tradr ETFs Launches 'Triple Threat' Leveraged ETF Including Rigetti Computing | Alpaca news |
| 2026-12-03 | MB | +15% | Antitrust Authority Authorizes Intesa Sanpaolo's Acquisition of MPS with Conditions | Alpaca news |
| 2026-12-04 | PSNY | +29% | Polestar Ends Production of Polestar 2 | Alpaca news |
| 2026-12-04 | OPTH | +23% | Optimi Health Corp. Forms Special Committee and Engages Financial Advisor | Alpaca news |
| 2026-12-04 | VRCA | +20% | Verrica Pharmaceuticals Announces Completion of Enrollment in COVE-3 Phase 3 Trial | Alpaca news |
| 2026-12-04 | ANVS | +18% | Annovis Bio Announces Publication of Phase 3 Parkinson's Disease Study Results in npj Dementia | Alpaca news |
| 2026-12-04 | TMS | +18% | Teamshares Announces Warrant Amendment and Mandatory Exchange | Alpaca news |
| 2026-12-04 | HXHX | +16% | Haoxin Holdings Executes 1-for-18 Reverse Stock Split | Alpaca news |
| 2026-12-04 | EVRL | +170% | Visa exclusive card partnership (GlobeNewswire, 7:30 AM ET 3 Dec) | manual; see evrl-case-study-2026-12-04.md |
| 2026-12-04 | ATRC | +24% | Competitor news: Edwards Lifesciences reported to halt its ECLIPTIS rollout (needs cross-company linking) | manual, StreetInsider (date of the source not confirmed) |

## Patterns so far

- GlobeNewswire-only releases (EVRL and its earlier Stripe, Klarna and Revolut releases). The source was switched off on 4 Dec; check that StockTitan now catches them.
- Large-cap trial results and earnings: Biogen phase 3 topline (12:32 UTC 3 Dec) and Netskope Q3 results (23:01 UTC 2 Dec) were both released after the stored feed had started, so they are real misses. Check which wire each used.
- Analyst actions (JPM upgrade of RSI, Stifel initiation of TCRT): the crawler doesn't collect rating changes.
- Competitor or partner news that moves another ticker (ATRC on Edwards news, RGTI on a leveraged-ETF launch): needs a link from one company's news to its peers.
- Corporate actions (reverse splits, warrant exchanges, special committees): HXHX, TMS, OPTH.
| 2026-12-07 | NTRB | +26% | Nutriband Highlights Strategic Relevance of AVERSA Buprenorphine Amid Proposed U.S. Legislation | Alpaca news |
| 2026-12-07 | SWRD | +28% | Stewards, Inc. Files Notice of Exempt Offering to Raise $22 Million | Alpaca news |
| 2026-12-07 | WVVI | +17% | President and Director James W. Bernau Purchases Common Stock (insider buy) | Alpaca news |
| 2026-12-07 | XTND | +33% | XTEND AI Robotics Launches XOS Command Tactical AI Device | Alpaca news |
| 2026-12-08 | SWRD | +17% | Stewards cancels proposed PIXL acquisition / $22m exempt offering notice | Alpaca news |
| 2026-12-08 | OPTH | +17% | Optimi Health completes initial ibogaine production, launches OPTI-301 | Alpaca news |
| 2026-12-08 | ENLV | +32% | Enlivex postpones extraordinary general meeting | Alpaca news |
| 2026-12-08 | LUNG | +24% | Pulmonx insider sale (not the driver; likely other news) | Alpaca news |
| 2026-12-09 | RENX | +31% | Renalytix interim CFO buys 300,000 shares (insider buy) | Alpaca news |

| 2026-12-11 | VEEA | NovaGen Longevity share exchange agreement (GlobeNewswire) | [link](https://www.morningstar.com/news/globe-newswire/9891407/veea-and-novagen-longevity-sign-definitive-share-exchange-agreement) | wire item not matched |
| 2026-12-11 | XTLB | EGM notice: Psyga rebrand, CEO change, $1m placement | [link](https://www.panabee.com/news/xtl-sets-dec-28-vote-on-psyga-rebrand-ceo-shift-and-1-million-placement) | 6-K / foreign issuer filing not covered |
| 2026-12-14 | BYSI | plinabulin Phase 3 survival news (date to confirm) | [link](https://www.quiverquant.com/news/BeyondSpring+Inc.+Confirms+Phase+3+Overall+Survival+Benefit+for+Plinabulin+in+NSCLC+and+Plans+DUBLIN-4+Study) | wire item not matched |
| 2026-12-14 | BIYA | crypto 'Ark Plan' update (date to confirm) | [link](https://www.quiverquant.com/news/Baiya+International+Group+%28BIYA%29+rockets+on+crypto+%E2%80%9CArk+Plan%E2%80%9D+update+and+BNB+selection) | foreign issuer PR not covered |
| 2026-12-15 | PPCB | $5m share buyback after reverse split (date to confirm) | [link](https://stocktwits.com/news-articles/markets/equity/why-is-ppcb-stock-surging-share-buyback/cZKTwMdR72n) | wire item not matched |
| 2026-12-16 | SKIL | fiscal Q3 2027 results, raised EBITDA outlook (date to confirm) | [link](https://finviz.com/news/431950/skillsoft-reports-financial-results-for-the-third-quarter-of-fiscal-2027) | earnings release not matched |
| 2026-12-18 | CABO | court ruling / default fears eased (date to confirm) | [link](https://www.quiverquant.com/news/Cable+One+stock+rockets+as+court+setback+lifts+and+default+fears+ease) | legal news not covered |
| 2026-12-18 | ZDGE | fiscal Q1 2027 results | [link](https://finviz.com/news/432995/zedge-reports-first-quarter-fiscal-2027-results) | earnings release not matched |
| 2026-12-23 | VRAX | annual CEO shareholder letter (date to confirm) | [link](https://finviz.com/news/432176/virax-biolabs-ceo-highlights-2026-progress-and-outlines-2027-commercial-priorities-in-annual-shareholder-letter) | wire item not matched |
| 2026-12-28 | RFL | FDA acceptance and priority review for Remibetadex NDA | Alpaca news | wire item not matched |
