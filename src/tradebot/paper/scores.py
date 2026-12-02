"""Evening scores for the paper trader: the rulebook v1 score at the last close, from Alpaca daily bars.

Same engine as the backtests (tradebot.scoring.engine). Universe: today's S&P 500 list in
data/reference (stands in for the >$1bn and profitable rules, as in the backtests), price over $5,
over $10m a day traded, never TJX.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from tradebot.data import yahoo
from tradebot.scoring.engine import build_panel

ROOT = Path(__file__).resolve().parents[3]


def universe() -> list[str]:
    syms = pd.read_csv(ROOT / "data" / "reference" / "sp500_constituents.csv")["Symbol"].tolist()
    return sorted(s.replace("-", ".") for s in syms)


def compute(alp, rules: dict, today: pd.Timestamp) -> pd.DataFrame:
    syms = universe()
    start = (today - pd.Timedelta(days=800)).tz_localize("UTC")
    end = today.tz_localize("UTC") - pd.Timedelta(seconds=1)
    b = alp.bars(syms + [yahoo.MARKET], "1Day", start, end, feed="sip", adjustment="all")
    b["date"] = b["t"].dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
    b["symbol"] = b["symbol"].str.replace(".", "-", regex=False)      # the engine uses Yahoo-style tickers
    data = {f: b.pivot_table(index="date", columns="symbol", values=k)
            for f, k in zip(yahoo.FIELDS, "ohlcv")}
    p = build_panel(data, rules)
    last = p.close.index[-1]
    dollar_vol = (p.close * p.volume).rolling(20, min_periods=20).median().loc[last]
    out = pd.DataFrame({"score": p.score.loc[last], "eligible": p.eligible.loc[last],
                        "close": p.close.loc[last], "dollar_vol": dollar_vol})
    out.index = out.index.str.replace("-", ".", regex=False)
    out.index.name = "symbol"
    out["score_date"] = last.date().isoformat()
    excluded = set(rules["universe"]["excluded_symbols"])
    out.loc[out.index.isin(excluded), "eligible"] = False
    out["liq_q"] = np.nan
    el = out["eligible"].astype(bool)
    out.loc[el, "liq_q"] = pd.qcut(out.loc[el, "dollar_vol"].rank(method="first"), 5, labels=False)
    return out.sort_values("score", ascending=False)


def load_or_compute(alp, rules: dict, today: pd.Timestamp, path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path, index_col="symbol")
    df = compute(alp, rules, today)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path)
    return df
