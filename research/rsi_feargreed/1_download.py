"""Daily Alpaca bars (SIP, split+dividend adjusted) for the RSI x Fear & Greed test.

Universe: every S&P 500 member at any point since 2016 (point-in-time membership from
data/reference/sp500_membership.csv; delisted names included where Alpaca has them), plus ETFs
used for benchmarks and the Fear & Greed proxy. TJX excluded. Saved to
data/cache/rsifg/daily.pkl as a dict of wide DataFrames (o, h, l, c, v).
"""
import importlib.util
import pickle
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
spec = importlib.util.spec_from_file_location("dl", ROOT / "research" / "alpaca" / "1_download.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)
from tradebot.data import yahoo  # noqa: E402

START, END = "2016-01-01", "2026-12-01"
ETFS = ["SPY", "QQQ", "IWM", "TLT", "IEF", "HYG", "JNK", "LQD", "GLD", "SHY", "UPRO", "TQQQ", "SSO", "QLD"]
OUT = ROOT / "data" / "cache" / "rsifg"

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    stocks = [dl.to_alpaca(s) for s in yahoo.universe_symbols(START) if s != "TJX"]
    syms = sorted(set(stocks) | set(ETFS))
    frames = []
    for i in range(0, len(syms), 50):
        frames.append(dl.bars(syms[i:i + 50], "1Day", START, END))
        print(f"{min(i + 50, len(syms))}/{len(syms)}", flush=True)
    df = pd.concat(frames)
    df["date"] = df["t"].dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)
    wide = {f: df.pivot_table(index="date", columns="symbol", values=f) for f in ["o", "h", "l", "c", "v"]}
    pickle.dump(wide, open(OUT / "daily.pkl", "wb"))
    print("saved", wide["c"].shape)
