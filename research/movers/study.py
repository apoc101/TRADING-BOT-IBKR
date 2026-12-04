"""Which drivers of a big up-day lead to tradable follow-through? (daily bars)

Reads events_news.parquet (events.py + news.py), adds shares outstanding from
SEC (research-data branch, sec/shares.csv.gz, latest value filed before the
event), labels the likely driver, and simulates long and short trades entered at
the OPEN of the next session with the autolab engine (IBKR Tiered fees on the raw
price + spread per side by liquidity tier; shorts pay borrow).

Periods: design 2017-2021, test 2022-01-01 .. 2025-11-30. The holdout from
2025-12-01 is locked (autolab rule) and is not opened here.
Usage: python -I research/movers/study.py  -> ~/.cache/movers/study_*.csv + report
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from autolab import data as ad  # noqa: E402
from autolab import engine as en  # noqa: E402

OUT = Path(os.environ.get("MOVERS_CACHE", Path.home() / ".cache" / "movers"))
TEST_START, HOLDOUT = pd.Timestamp("2022-01-01"), en.HOLDOUT_START
SLIP = {"main": 0.0005, "small": 0.0015, "micro": 0.006}       # per side
BORROW = {"main": 0.03, "small": 0.10, "micro": 0.60}           # yearly, shorts
HOLDS = (1, 3, 5, 10)

# Driver labels, first match wins (order = how directly it explains the move).
ORDER = ["filing_same", "filing_lag", "sympathy", "market", "reverse_split", "new_listing",
         "breakout_52w", "rebound", "momentum_run", "other"]


def add_shares(ev: pd.DataFrame) -> pd.DataFrame:
    sh = pd.read_csv(OUT / "sec" / "shares.csv.gz", usecols=["ticker", "filed", "shares"])
    sh["filed"] = pd.to_datetime(sh.filed, errors="coerce").astype("datetime64[ns]")
    sh = sh.dropna().sort_values("filed")
    ev = ev.assign(date=ev.date.astype("datetime64[ns]")).sort_values("date")
    m = pd.merge_asof(ev, sh.rename(columns={"ticker": "sym", "filed": "date_sh"}),
                      left_on="date", right_on="date_sh", by="sym", direction="backward",
                      tolerance=pd.Timedelta(days=200))
    m["mcap"] = m.shares * m.raw_close
    m["turnover"] = np.nan  # filled in main() from the panel volume
    return m


def label(e: pd.DataFrame) -> pd.DataFrame:
    f = pd.DataFrame(index=e.index)
    f["filing_same"] = (e.k8_same > 0) | (e.news_same > 0)
    f["filing_lag"] = ((e.k8_lag > 0) | (e.news_lag > 0)) & ~f.filing_same
    f["sympathy"] = (e.peer_ret >= 0.03) & (e.peer_corr >= 0.3)
    f["market"] = e.spy_ret >= 0.02
    f["reverse_split"] = e.rs_recent
    f["new_listing"] = e.days_listed < 60
    f["breakout_52w"] = e.brk252.fillna(False).astype(bool)
    f["rebound"] = e.ret20 <= -0.30
    f["momentum_run"] = e.ret20 >= 0.50
    f["other"] = True
    e = e.join(f.add_prefix("f_"))
    e["driver"] = np.select([f[k] for k in ORDER], ORDER, "other")
    e["catalyst"] = np.where(f.filing_same, "same", np.where(f.filing_lag, "lagged", "none"))
    return e


def tier(e):
    main = (e.raw_close >= 5) & (e.dollar_vol >= 20e6)
    small = (e.raw_close >= 5) & (e.dollar_vol >= 3e6) & ~main
    return np.where(main, "main", np.where(small, "small", "micro"))


def summarise(t: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    def agg(g):
        y = g.groupby(g.entry_date.dt.year).net.mean()
        return pd.Series({"n": len(g), "net_mean": g.net.mean(), "net_median": g.net.median(),
                          "gross_mean": g.gross.mean(), "win": (g.net > 0).mean(),
                          "years_pos": f"{(y > 0).sum()}/{len(y)}"})
    return t.groupby(by).apply(agg).reset_index()


def main():
    ev = pd.read_parquet(OUT / "events_news.parquet")
    ev = add_shares(ev)
    p = ad.load_shared(30)
    V = p["volume"].to_numpy()
    ev["turnover"] = V[ev.ti.values, ev.ni.values] / ev.shares   # adjusted volume vs shares: approx
    ev = label(ev)
    ev["tier"] = tier(ev)
    ev["share_bucket"] = pd.cut(ev.shares, [0, 5e6, 20e6, 100e6, np.inf],
                                labels=["<5m", "5-20m", "20-100m", "100m+"]).astype(str)
    ev = ev[ev.date < HOLDOUT - pd.Timedelta(days=15)].copy()
    mkt = en.Market(p, ad.funds())
    trades = []
    for side in (1, -1):
        for hold in HOLDS:
            for tr, g in ev.groupby("tier"):
                rule = en.Rule(side=side, hold=hold, slip=SLIP[tr], borrow=BORROW[tr])
                t = en.simulate(mkt, g.ti.values, g.ni.values, rule)
                t = t.merge(g.drop(columns=["sym"]), on=["ti", "ni"], how="left")
                t["side"], t["hold"] = ("long" if side > 0 else "short"), hold
                trades.append(t)
    t = pd.concat(trades, ignore_index=True)
    t["period"] = np.where(t.entry_date >= TEST_START, "test", "design")
    t.to_parquet(OUT / "study_trades.parquet")
    ev.to_parquet(OUT / "events_labelled.parquet")

    out = []
    for by in (["tier", "side", "hold", "period"],
               ["tier", "driver", "side", "hold", "period"],
               ["tier", "catalyst", "side", "hold", "period"],
               ["share_bucket", "catalyst", "side", "hold", "period"]):
        s = summarise(t, by)
        s["by"] = "+".join(by[:-3]) if len(by) > 3 else by[0]
        out.append(s)
    res = pd.concat(out, ignore_index=True)
    res.to_csv(OUT / "study_summary.csv", index=False)
    # reference for the nightly forward scoreboard: test-period means by tier and driver
    ref = t[(t.period == "test") & t.hold.isin([1, 5])].groupby(["tier", "driver", "side", "hold"]).net.mean().unstack([2, 3])
    ref.columns = [f"bt_{a}_{b}d" for a, b in ref.columns]
    ref.reset_index().round(4).to_csv(OUT / "backtest_drivers_test.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 500)
    print(ev.groupby(["tier", "driver"]).size().unstack(0).to_string())
    print(ev.groupby(["tier", "catalyst"]).size().unstack(0).to_string())
    for b in res.by.unique():
        r = res[(res.by == b) & (res.n >= 40)]
        print("\n==", b)
        print(r.drop(columns="by").round(4).to_string(index=False))


if __name__ == "__main__":
    main()
