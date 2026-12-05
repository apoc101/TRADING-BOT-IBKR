"""Crash-prone short without biotech / health names (James, 5 Dec 2026).

Same strict £2k account as crash_short_targets.py (1 short a day, 5% of equity, max 5 open, never two in one stock,
no target). Biotech/health names (company-name keywords, see crash_short_intraday.BIO) are removed BEFORE ranking,
so the day's most crash-prone non-biotech name is shorted instead. Spotted after the fact, so this is its own trial.
Decision years Jan 2023 to Nov 2025; Dec 2025 onward illustration only.
Usage: python -I research/movers/crash_short_biotech.py   (needs crash_picks.parquet from crash_short_intraday.py)
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from autolab import data as ad  # noqa: E402
from crash_short_account import GBP  # noqa: E402
from crash_short_intraday import BIO, OUT  # noqa: E402
import crash_short_targets as ct  # noqa: E402


def main():
    p = ad.load_shared(30)
    B = dict(p=p, C=p["close"].to_numpy("float64"), O=p["open"].to_numpy("float64"), RC=p["rclose"].to_numpy("float64"),
             dates=p["close"].index)
    pk = pd.read_parquet(OUT / "crash_picks.parquet")
    from direction_trades import alpaca_assets
    names = alpaca_assets().set_index("symbol")["name"]
    sec = pd.read_csv(OUT / "sec" / "tickers.csv.gz").drop_duplicates("ticker").set_index("ticker")["name"]
    pk["name"] = [names.get(s, sec.get(s, "")) for s in pk.symbol]
    pk["bio"] = pk.name.fillna("").str.contains(BIO)
    rows, weeks = [], {}
    for filt in ("all names", "no biotech"):
        q = pk if filt == "all names" else pk[~pk.bio].copy()
        q = q.sort_values(["t", "sc"]).copy()
        q["rank"] = q.groupby("t").sc.rank(method="first")
        for hold in (5, 10):
            tr, cv = ct.run(B, q, None, "1 a day", hold)
            pre, post = cv[cv.index < ct.SPLIT], cv[cv.index >= ct.SPLIT]
            ed = pd.to_datetime(tr.entry_date)
            tp = tr[ed < ct.SPLIT]
            yr = pre.resample("YE").last()
            rows.append(dict(names=filt, max_hold=hold, pnl_2023_nov2025=pre.iloc[-1] - GBP,
                             by_year=" ".join(f"{i.year}:{v - pv:+.0f}" for i, v, pv in zip(yr.index, yr.values, np.r_[GBP, yr.values[:-1]])),
                             worst_fall_2023_nov2025=(pre / pre.cummax() - 1).min(), trades=len(tp),
                             avg_trade=tp.pnl_pct.mean(), win=(tp.pnl_gbp > 0).mean(),
                             pnl_dec2025_dec2026=post.iloc[-1] - pre.iloc[-1], end_value=cv.iloc[-1],
                             worst_fall_all=(cv / cv.cummax() - 1).min()))
            if hold == 5:
                wk = tr[((ed >= ct.WEEK[0]) & (ed <= ct.WEEK[1])) |
                        (tr.exit_date.notna() & (pd.to_datetime(tr.exit_date) >= ct.WEEK[0]) & (pd.to_datetime(tr.exit_date) <= ct.WEEK[1]))]
                weeks[filt] = wk
    res = pd.DataFrame(rows)
    pd.set_option("display.width", 250, "display.max_colwidth", 80)
    print(res.round(3).to_string(index=False))
    res.to_csv(OUT / "biotech_filter_summary.csv", index=False)
    for filt, wk in weeks.items():
        print(f"\n== Last week, {filt}, 5-day hold: £{wk.pnl_gbp.sum():+.2f}")
        print(wk[["entry_date", "exit_date", "symbol", "shares", "entry_price", "exit_price", "pnl_gbp", "pnl_pct", "status"]].to_string(index=False))
    pd.concat([w.assign(names=f) for f, w in weeks.items()]).to_csv(OUT / "biotech_filter_last_week.csv", index=False)


if __name__ == "__main__":
    main()
