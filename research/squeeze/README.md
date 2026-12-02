# Short after a squeeze (research, 2 Dec 2026)

Report: https://claude.ai/artifact/XyAwN1XMSMGFezUZsqJzvL · trade lists and results: project files `short-squeeze/`.

Data: Alpaca free plan, SIP daily bars 2016-01-01 to 2026-12-01 (split/dividend adjusted, plus unadjusted closes),
13,737 tickers from Alpaca's active and inactive lists (NYSE, Nasdaq, NYSE American, Arca, Cboe) plus 321 delisted
names now on OTC while above $1. Scripts run in this order, from a scratch folder:

1. `dl2.py` (threaded; `dl.py` is the first serial version) and `dl_otc.py`: daily bars -> `bars.pkl`, `bars_otc.pkl`
2. `prep.py bars_all.pkl` -> `daily.pkl`; `bt.py 1.0` -> events (close 2x the 10-day low, $5m+ traded)
3. `rawdl.py`: unadjusted closes for event stocks (real share price, fees)
4. `sim.py` (trade simulator: costs, borrow, gap stops), `bench.py` (random matched shorts), `acct.py` (account sim)
5. `run2.py` grid (~250 variants), `an4.py` (+200% runs), `an5.py`, `final.py` (report numbers), `cmp.py` (2 vs 3 days), `ex.py` (examples)

Chosen rule (live in `src/tradebot/squeeze`, config `config/squeeze.yaml`): +200% run, $3+, 3 days without a
new high, short next open, stop peak+2% capped at +50%, cover day 10, 10% per trade, 4 open.

| Rule ($3+, 100%/yr borrow) | 2016-21 net/trade | 2022-26 net/trade | Account/yr 2016-21 / 2022-26 |
|---|---|---|---|
| 3 days no new high, 10-day hold | +6.3% | +4.4% | +13% / +16% |
| 2 days no new high, 10-day hold | +3.1% | +1.9% | +4% / +3% |
| 3 days, 5-day hold | +3.2% | +2.5% | +5% / +9% |
| 2 days, 5-day hold | +2.0% | +0.3% | +3% / -3% |
| Spike entry (next open), 30% stop, 5 days | +2.8% | -0.2% | +8% / -7% |
