"""Score every stat arb trade list: before fees, against random matched entries, after IBKR fees."""
import pickle

import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, Data, summarise

if __name__ == "__main__":
    D = Data()
    res = pickle.load(open(CACHE / "trades.pkl", "rb"))
    rows = []
    for name, tr in res.items():
        for period in (DESIGN, CHECK):
            for fill in ("close", "open"):
                rows += summarise(D, name, tr, period, fill)
    df = pd.DataFrame(rows)
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / "variants.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500, "display.max_columns", 30)
    print(df.to_string(index=False))
