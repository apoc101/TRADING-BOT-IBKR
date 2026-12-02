"""Daily Alpaca bars for small and mid caps (data/reference/small_mid_screen.csv: today's list of US
stocks roughly $1bn to $35bn, so delisted names are missing and results flatter the strategy).
Rulebook screen applied here: profitable (trailing EPS above zero), cap above $1bn. Saved beside the
S&P panel as data/cache/statarb/daily_smid.pkl, with the ETFs copied across.
"""
import importlib.util
import pickle

import pandas as pd

from common import CACHE, ETFS, ROOT

spec = importlib.util.spec_from_file_location("dl", ROOT / "research" / "alpaca" / "1_download.py")
dl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dl)

if __name__ == "__main__":
    big = pickle.load(open(CACHE / "daily.pkl", "rb"))
    scr = pd.read_csv(ROOT / "data" / "reference" / "small_mid_screen.csv")
    scr = scr[(scr.quoteType == "EQUITY") & (scr.marketCap > 1e9) & (scr.epsTrailingTwelveMonths > 0)]
    syms = sorted({dl.to_alpaca(s) for s in scr.symbol if isinstance(s, str)} - set(big["c"].columns) - {"TJX"})
    frames = []
    for i in range(0, len(syms), 50):
        frames.append(dl.bars(syms[i:i + 50], "1Day", "2016-01-01", "2026-11-30"))
        print(f"{min(i + 50, len(syms))}/{len(syms)}", flush=True)
    df = pd.concat(frames)
    df["date"] = df["t"].dt.tz_convert("America/New_York").dt.normalize().dt.tz_localize(None)
    wide = {}
    for f in ["o", "h", "l", "c", "v", "vw"]:
        w = df.pivot_table(index="date", columns="symbol", values=f).reindex(big[f].index)
        wide[f] = pd.concat([w, big[f][[e for e in ETFS if e in big[f].columns]]], axis=1)
    pickle.dump(wide, open(CACHE / "daily_smid.pkl", "wb"))
    print("saved", wide["c"].shape)
