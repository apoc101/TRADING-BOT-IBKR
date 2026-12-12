"""One description of "what is going on" for a stock, shared by research, backtests and the live bots.

labels.py   the fixed label set (no file or network access, so every loop can import it)
record.py   the conditions record: one row per stock and moment, the same columns in backtest and live
run.py      the live step: builds today's records from the files the bots already save
"""
