# Dilution short study (11 Dec 2026)

Records-only study for the thread "Research the dilution short". Re-runs every dilution-type short the research
loop has tested (share-count growth, 8-K share sales, registrations into a spike, resale registrations, early
follow-ons) on the rebuilt panel with IBKR's real borrow fees, and writes per-ticker tables.

- `study.py <out>`: walk-forward re-run, real fees, random test, luck score, scenario bands, deposit benchmark, and the
  one holdout look at the scoreboard setting of `dilution_short`.
- `study2.py <out>`: real-fee estimate for uncovered trades, pooled main-tier event book, per-ticker tables.
- `study3.py <out>`: `dilution_clean_short` (splits, typos and 200%+ share jumps removed) and the artefact count.

Needs the research loop's families that test SEC forms (`registration_spike_short` etc.), which live on the loop's
branch until its weekly PR merges, the shared panel (project files `autolab/cache/`), and the SEC form history
(`apoc101/news-relay` branch `sec-history`) copied to `~/.cache/autolab/sec_forms/`.
Results and report: project files `dilution-short/` (see its README).
