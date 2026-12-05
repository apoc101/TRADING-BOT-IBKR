"""Hold or cover a crash-prone short into a results (earnings) release? (James, 5 Dec 2026)

Test years 2022 to 28 Nov 2025, bottom-3 liquid in-play shorts with no repeat shorts (crash_short_trades.csv).
A results release = an 8-K with item 2.02 whose first tradable open falls on day 2-5 of the hold (results dates
are normally announced in advance; the crawler's next_earnings field gives them live).
Compare: cover at the close just before the results vs hold to the close of day 5, by how far the short is up
or down at that close and by the stock's 20-day run-up when the short was opened.
Usage: python -I research/movers/crash_short_earnings.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import data as ad  # noqa: E402
from crash_short_news import OUT, STATE_BINS, STATE_LABELS, open_index  # noqa: E402


def main():
    p = ad.load_shared(30)
    dates, cols = p["close"].index, list(p["close"].columns)
    O, C = p["open"].to_numpy("float64"), p["close"].to_numpy("float64")
    tr = pd.read_csv(OUT / "crash_short_trades.csv", parse_dates=["date"])
    tr = tr[~tr.repeat].copy()
    tr["t"] = dates.get_indexer(tr.date)
    tr["n"] = tr.symbol.map({s: j for j, s in enumerate(cols)})
    tr = tr[(tr.t >= 0) & tr.n.notna()].reset_index(drop=True)
    tr["n"] = tr.n.astype(int)
    k8 = pd.read_csv(OUT / "sec" / "sec_8k.csv.gz", usecols=["ticker", "accepted", "items"])
    k8 = k8[k8.ticker.isin(set(tr.symbol)) & k8["items"].fillna("").str.contains(r"2\.02")].copy()
    k8["ny"] = pd.to_datetime(k8.accepted).dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None)
    k8["oi"] = open_index(dates, k8.ny)
    m = tr.reset_index().merge(k8[["ticker", "ny", "oi"]], left_on="symbol", right_on="ticker")
    m["k"] = m.oi - m.t
    m = m[(m.k >= 2) & (m.k <= 5)].sort_values(["index", "k"]).drop_duplicates("index")
    t0, n0, k = m.t.values, m.n.values, m.k.values
    ep = O[t0 + 1, n0]
    m["cover_before"] = 1 - C[t0 + k - 1, n0] / ep
    m["hold5"] = 1 - C[t0 + 5, n0] / ep
    m["gap_on_results"] = O[t0 + k, n0] / C[t0 + k - 1, n0] - 1
    m["value_of_covering"] = m.cover_before - m.hold5
    m["state"] = pd.cut(m.cover_before, STATE_BINS, labels=STATE_LABELS)
    m["runup"] = pd.cut(m.ret20, [-np.inf, 0, 0.5, np.inf], labels=["down over 20 days", "up 0-50%", "up 50%+"])
    print(f"{len(tr)} shorts, {len(m)} had results due on day 2-5 ({len(m) / len(tr):.0%})")
    print(f"holding through results: mean {m.hold5.mean():+.2%}, covering before: {m.cover_before.mean():+.2%}; "
          f"gap on the results open: mean {m.gap_on_results.mean():+.1%}, up 20%+ in {(m.gap_on_results >= 0.2).mean():.0%}, "
          f"down 20%+ in {(m.gap_on_results <= -0.2).mean():.0%}")
    for by in ("state", "runup"):
        g = m.groupby(by, observed=True).agg(n=("hold5", "size"), hold_through=("hold5", "mean"),
                                             cover_before=("cover_before", "mean"), value_of_covering=("value_of_covering", "mean"),
                                             cover_better=("value_of_covering", lambda v: (v > 0).mean()),
                                             worst_hold=("hold5", "min"))
        print(f"\nby {by}:\n", g.round(4).to_string())
    print("\nby state x run-up (value of covering, n):")
    print(m.pivot_table(index="state", columns="runup", values="value_of_covering", aggfunc=lambda v: f"{v.mean():+.1%} ({len(v)})",
                        observed=True).to_string())
    m.drop(columns=["index"]).to_csv(OUT / "crash_short_earnings.csv", index=False)


if __name__ == "__main__":
    main()
