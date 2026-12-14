"""Switcher v1 trades re-priced with IBKR's REAL daily borrow fees (movers lab pull, 8 Dec 2026: IBKR historical
FEE_RATE bars from Dec 2021 for ~1,260 short candidates; fee is a yearly fraction). Descriptive, not a gate.

For each v1 short trade (switcher_trades csv) with fee history covering its entry: real cost = mean daily fee from
entry to exit x held sessions x 1.45 / 365 (same calendar scaling as engine.py); the tests charged the part's flat
rate the same way. Net with real borrow = net + flat cost - real cost. Shorts without fee history are reported apart.
Writes reports/switch_realborrow.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from families import BY_NAME  # noqa: E402

FEES = "/mnt/project-files/movers-research/borrow-pull/out/combined_ibkr_fee_history.csv.gz"
TRADES = "/mnt/project-files/autolab/switcher/switcher_trades_2021_to_2026-12-04.csv"
HOLDOUT = "2025-12-01"


def main():
    f = pd.read_csv(FEES, usecols=["symbol", "date", "fee_close"])
    f["date"] = pd.to_datetime(f.date)
    first = f.groupby("symbol").date.min()
    t = pd.read_csv(TRADES, parse_dates=["entry_date", "exit_date"])
    t["name"] = t.strategy.str.extract(r"^(\S+)")[0]
    t["tier"] = t.strategy.str.extract(r"\((\w+)\)")[0]
    sh = t[t.dir == "short"].copy()
    sh["flat"] = [BY_NAME[n].borrow.get(k, 0.0) if n in BY_NAME else np.nan for n, k in zip(sh.name, sh.tier)]
    g = {s: d.set_index("date").fee_close for s, d in f.groupby("symbol")}
    real, cov = [], []
    for r in sh.itertuples():
        s = g.get(r.sym)
        ok = s is not None and first[r.sym] <= r.entry_date
        cov.append(bool(ok))
        if not ok:
            real.append(np.nan); continue
        w = s.loc[r.entry_date - pd.Timedelta(days=5): r.exit_date]
        real.append(float(w.mean()) if len(w) else np.nan)
    sh["real_fee"] = real
    sh["covered"] = np.array(cov) & sh.real_fee.notna().to_numpy()
    sh["mult"] = np.maximum(sh.days, 1) * 1.45 / 365.0
    sh["net_real"] = sh.net_pct + 100 * (sh.flat - sh.real_fee) * sh.mult
    c = sh[sh.covered & (sh.entry_date >= "2021-12-13")]
    out = {"trades_short_total": int(len(sh)), "short_from_dec2021": int((sh.entry_date >= "2021-12-13").sum()),
           "covered": int(len(c)),
           "longs_net_pct_mean": round(float(t[t.dir == "long"].net_pct.mean()), 3)}

    def summ(d):
        return {"n": int(len(d)), "net_flat": round(float(d.net_pct.mean()), 3),
                "net_real": round(float(d.net_real.mean()), 3),
                "real_fee_median_pct_yr": round(float(100 * d.real_fee.median()), 1),
                "real_fee_mean_pct_yr": round(float(100 * d.real_fee.mean()), 1),
                "share_fee_over_100pct": round(float((d.real_fee > 1).mean()), 3)}
    out["covered_all"] = summ(c)
    out["covered_test_years"] = summ(c[c.entry_date < HOLDOUT])
    out["covered_holdout"] = summ(c[c.entry_date >= HOLDOUT])
    out["by_part"] = {p: summ(d) for p, d in c.groupby("strategy") if len(d) >= 10}
    out["by_year"] = {str(y): summ(d) for y, d in c.groupby(c.entry_date.dt.year)}
    u = sh[(~sh.covered) & (sh.entry_date >= "2021-12-13")]
    out["uncovered_from_dec2021"] = {"n": int(len(u)), "net_flat": round(float(u.net_pct.mean()), 3) if len(u) else None}
    # whole book from Dec 2021: longs unchanged, covered shorts real, uncovered shorts flat
    b = t[t.entry_date >= "2021-12-13"].copy()
    b["net_r"] = b.net_pct
    b.loc[c.index, "net_r"] = c.net_real
    out["book_from_dec2021"] = {"n": int(len(b)), "net_flat": round(float(b.net_pct.mean()), 3),
                                "net_real_where_known": round(float(b.net_r.mean()), 3)}
    Path(__file__).with_name("reports").joinpath("switch_realborrow.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()


def live_rule():
    """Same trades with the live account's rule: skip a short when the fee known the day before entry, over the
    hold, is at least the expected gain (config account.skip_if_borrow_costs_more_than_edge)."""
    f = pd.read_csv(FEES, usecols=["symbol", "date", "fee_close"]); f["date"] = pd.to_datetime(f.date)
    g = {s: d.set_index("date").fee_close for s, d in f.groupby("symbol")}
    t = pd.read_csv(TRADES, parse_dates=["entry_date", "exit_date"])
    t["name"] = t.strategy.str.extract(r"^(\S+)")[0]; t["tier"] = t.strategy.str.extract(r"\((\w+)\)")[0]
    sh = t[(t.dir == "short") & (t.entry_date >= "2021-12-13")].copy()
    rows = []
    for r in sh.itertuples():
        s = g.get(r.sym)
        if s is None or s.index.min() > r.entry_date:
            continue
        known = s.loc[:r.entry_date - pd.Timedelta(days=1)]
        if not len(known):
            continue
        fee0 = float(known.iloc[-1]); w = s.loc[r.entry_date - pd.Timedelta(days=5): r.exit_date]
        flat = BY_NAME[r.name].borrow.get(r.tier, 0.0); m = max(r.days, 1) * 1.45 / 365
        rows.append((r.entry_date, r.strategy, r.net_pct, r.net_pct + 100 * (flat - float(w.mean())) * m,
                     fee0 * m >= r.expect))
    d = pd.DataFrame(rows, columns=["entry", "part", "net_flat", "net_real", "skip"])
    k = d[~d.skip]
    res = {"covered": len(d), "skipped": int(d.skip.sum()), "kept_net_real": round(float(k.net_real.mean()), 3),
           "kept_net_flat": round(float(k.net_flat.mean()), 3), "skipped_net_real": round(float(d[d.skip].net_real.mean()), 3),
           "kept_test_years_net_real": round(float(k[k.entry < HOLDOUT].net_real.mean()), 3),
           "kept_holdout_net_real": round(float(k[k.entry >= HOLDOUT].net_real.mean()), 3),
           "kept_by_part": {p: [int(len(x)), round(float(x.net_real.mean()), 2)] for p, x in k.groupby("part") if len(x) >= 10}}
    print(json.dumps(res, indent=1))
    return res
