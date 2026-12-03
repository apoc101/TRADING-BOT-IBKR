import json, numpy as np, pandas as pd
def yahoo(path):
    """Yahoo chart JSON -> DataFrame of split/dividend-adjusted open and close."""
    r = json.load(open(path))["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    idx = pd.to_datetime(r["timestamp"], unit="s").normalize()
    df = pd.DataFrame({"o": q["open"], "c": q["close"], "adj": r["indicators"]["adjclose"][0]["adjclose"]}, index=idx)
    df = df.dropna()
    f = df["adj"] / df["c"]
    return pd.DataFrame({"o": df["o"] * f, "c": df["adj"]})
def stats(r, name=""):
    """r: daily return series."""
    r = r.dropna(); eq = (1 + r).cumprod(); yrs = len(r) / 252
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    dd = (eq / eq.cummax() - 1).min()
    sh = r.mean() / r.std() * 252 ** .5 if r.std() > 0 else 0
    return dict(name=name, cagr=round(cagr * 100, 1), maxdd=round(dd * 100, 1), sharpe=round(sh, 2))
