# Smart-money (ICT) intraday patterns (4 Dec 2026): failed

Question: do break of structure, change of character, displacement, fair value gaps, order blocks and
liquidity sweeps make money on US stocks after IBKR Tiered costs at about £400 a trade?

Report: https://claude.ai/artifact/NxjgJDYvtV3tTeNSrA11Xg. Tables: project files `backtesting-data/2026-12-04 smart money patterns/`.

## Method (borrowed from a "data farm" video James shared)
1. **Outcome book.** Label every event on 5-minute bars and record the move 15 min, 30 min, 1 hour later and
   at the close: sweeps of the prior day's high/low, the opening 30-minute range, a swing point and VWAP;
   accepted break of the prior day's high; BOS; CHoCH/MSS; failed shift; displacement candle (body >= 1.5x
   average bar range, close in the top quarter); FVG formed, retested, inverted; order block retest; opening
   range break; random bar as a control.
2. **Chains.** Sweep and reclaim; sweep then shift (close through the last swing high within 12 bars);
   entry at the next open, on a resting order at the FVG (top or midpoint) or at the order block; stop under
   the sweep, or tight under the gap/block; displacement BOS with FVG or order block retest. Targets 1.5R,
   2R, 3R or hold to the close; always flat by the close; no entries after 15:30.
3. **Filters.** NY open (9:30-11:00) or afternoon, with the daily trend (prior close vs 20-day EMA), entry
   in the discount/premium half of the day's range, displacement >= 1.5, stop >= 0.4%. All together is the
   "6 of 6 checklist".

Swing points are 2-bar fractals, structure resets each morning. Shorts are the mirror image (prices negated).

## Realism
- Tiered commission max($0.35, $0.0035/share) + $0.003/share on $500 trades; half-spread 0.05% (0.10% under
  $100m/day, 0.01% index ETFs) on market orders, stops and close-outs; resting orders fill only when price
  trades through; a stop beats a target in the same bar; stops under 0.10% are skipped.
- Universe each day: price > $5, 20-day median traded value > $10m, full 78-bar session, archived S&P 500
  members (683), never TJX; SPY, QQQ, IWM, DIA as a futures proxy. Raw prices are fine because nothing is
  held overnight; days opening on a split-sized gap are skipped.
- Picked on 2022-24, checked on 2025 to Nov 2026 and 2018-21. Every trade has a matched random twin
  (same stock, side, time of day, stop % and targets, random day).

## Result
- 12.1m simulated trades, 21,312 versions. 0 reach +0.5% a trade; none is positive after fees in two
  periods. Average -0.23% a trade after fees (random twins -0.27%; the gap is the entry spread a resting
  order skips), +0.002% before fees.
- Outcome book: no event moves price more than 0.04% in its direction; resting orders at a gap or block are
  adversely selected (-0.01% to -0.02%).
- 2R targets are hit 13-34% of the time (chance is about a third). The video's 44% at 1:2 never appears.
- Tiny real edges before fees, same in all three periods: displacement BOS + FVG retest and tight-stop
  order block after a sweep, both about +0.017% a trade (a twelfth of the cost).
- Index ETFs: displacement BOS + FVG retest about +0.07R before costs in every period; a futures-sized cost
  (0.015% a round trip) takes all of it. Sweep chains are flat or negative.

## Files
`1_download.py` (QQQ, DIA bars), `engine.py` (events, chains, simulator), `2_run.py` (all symbols),
`3_analyse.py` (outcome book, variant tables), `4_summary.py` (headline numbers).
