"""Live order-flow recorder (records only, never places orders).

Each US trading day it builds a watchlist (switcher picks, crawler pre-market gappers and news names, IBKR's own
pre-market scanner), streams Level 1 quotes for up to ~95 names from IB Gateway, tick-by-tick trades and quotes plus
Level 2 depth for the hottest few, and writes everything to daily parquet files with halts and crawler signal ids.
A nightly job compacts the day and backs it up to Cloudflare R2. See docs/orderflow.md.
"""
