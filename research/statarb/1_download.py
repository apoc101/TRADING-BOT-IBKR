"""Download daily Alpaca bars (split and dividend adjusted, SIP) for the stat arb tests.

Universe: every stock in the S&P 500 at any point since 2016 (point-in-time list, delisted
names included where Alpaca has them), plus sector SPDRs, index ETFs and inverse ETFs (the
long-only hedge). TJX is excluded. Saved to data/cache/statarb/daily.pkl as a dict of
wide DataFrames (o, h, l, c, v, vw), index = trading date.
"""
import pickle
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "alpaca"))
sys.path.insert(0, str(ROOT / "src"))
import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("dl", ROOT / "research" / "alpaca" / "1_download.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)
from tradebot.data import yahoo  # noqa: E402

START, END = "2016-01-01", "2026-11-30"
ETFS = ["SPY", "QQQ", "IWM", "DIA", "XLK", "XLF", "XLE", "XLV", "XLY", "XLP", "XLI", "XLB",
        "XLU", "XLRE", "XLC", "SH", "PSQ", "SDS", "SPXU", "SQQQ", "RWM", "DOG"]
OUT = ROOT / "data" / "cache" / "statarb"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    stocks = [dl.to_alpaca(s) for s in yahoo.universe_symbols(START) if s != "TJX"]
    syms = sorted(set(stocks) | set(ETFS))
    frames = []
    for i in range(0, len(syms), 50):
        df = dl.bars(syms[i:i + 50], "1Day", START, END)
        frames.append(df)
        print(f"{i + 50}/{len(syms)} rows={len(df)}", flush=True)
    df = pd.concat(frames)
    df["date"] = df["t"].dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)
    wide = {f: df.pivot_table(index="date", columns="symbol", values=f) for f in ["o", "h", "l", "c", "v", "vw"]}
    pickle.dump(wide, open(OUT / "daily.pkl", "wb"))
    print("saved", wide["c"].shape)
