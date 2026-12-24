# Order-flow ideas, batch 1 (18 Dec 2026)

Long-only order-flow ideas on the recorder pool (paper-log `server/orderflow_pool/live_l1` + `live`), sessions 9-17 Dec 2026.
Write-up and result tables: project files `orderflow-ideas/` (`orderflow-ideas-batch1-2026-12-18.md`).

Verdict: no trade passes. Entry timing saves about 1-12 bps per buy depending on spread band.

Run (scratch dir `/tmp/of`):

    ./fetch.sh                 # recorder pool files -> /tmp/of/data
    python feat.py             # 1-min features (L1 + hot-name L2) -> /tmp/of/work/feat.pkl
    python ideas.py            # ideas A, B, D, E with controls (45 signal versions)
    python ideaC.py            # pre-market book lean vs the open
    python histB.py && python histB_an.py   # market-flush history check on project files intraday-risers/news_liquid_1min + SPY 5-min
    python exec_timing.py && python exec_an.py   # entry-timing policies vs random waits

Costs: entry at the ask one minute after the signal, exit at the bid, IBKR Tiered on $600 (`sim.fee`). Design days 9-14 Dec, check days 15-17 Dec.
