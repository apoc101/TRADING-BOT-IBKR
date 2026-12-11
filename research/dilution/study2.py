"""Second pass: real-fee estimate for uncovered trades, pooled main-tier 'raise into strength' event book,
holdout random benchmark for the share-count idea, scenario bands, per-ticker tables, borrow availability now."""
import io, json, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "autolab")); sys.path.insert(0, str(HERE.parents[1] / "src"))
import data, controls, scenarios, deposit_sim                      # noqa: E402
from engine import Market, Rule                                    # noqa: E402
from controls import buckets, tstat, deflated_sharpe, random_benchmark  # noqa: E402
from families import tier_mask, SLIP                               # noqa: E402
OUT = Path(sys.argv[1])
mkt = Market(data.load_shared(30), data.funds())
col = {s: i for i, s in enumerate(mkt.cols)}
A = pd.read_csv(OUT / "trades_test_years.csv", parse_dates=["entry_date"])
H = pd.read_csv(OUT / "dilution_short_holdout_trades.csv", parse_dates=["entry_date", "signal_date"])
for d in (A, H):
    d["ti"] = mkt.dates.searchsorted(d.entry_date.values) - 1; d["ni"] = d.sym.map(col)
c = controls.counts(); n_ideas = c["historic_ideas"] + c["external_ideas"] + c["loop_ideas"] + 2
res = {}
# a) uncovered trades charged the family's covered mean real fee
fam_fee = A.groupby(["family", "tier"]).real_fee.mean()
A["fee_est"] = np.where(A.real_fee.notna(), A.real_fee, [fam_fee[(f, t)] for f, t in zip(A.family, A.tier)])
A["net_est"] = A.net + (A.flat - A.fee_est) * A.mult


def gates(tr, key, netcol="net", rand=True):
    t = tr.assign(net=tr[netcol]); hold = int(t.hold.max())
    r = {"n": int(len(t)), "tickers": int(t.sym.nunique()), "mean": float(t.net.mean()), "median": float(t.net.median()),
         "win": float((t.net > 0).mean()), "t": tstat(buckets(t, hold)), "dsr": deflated_sharpe(buckets(t, hold), n_ideas),
         "by_year": {int(y): [int(len(g)), float(g.net.mean())] for y, g in t.groupby(t.entry_date.dt.year)},
         "account": controls.account_sim(t)}
    dep = deposit_sim.deposit_sim(mkt, t, -1)
    r["deposit"] = {k: v for k, v in dep.items() if not isinstance(v, (list, dict))}
    if rand:
        rr = np.zeros(200); w = 0
        for (tier, hold_, flat), g in t.groupby(["tier", "hold", "flat"]):
            rule = Rule(side=-1, hold=int(hold_), slip=SLIP[tier], borrow=float(flat))
            rr += random_benchmark(mkt, g, rule, tier_mask(mkt, tier)) * len(g); w += len(g)
        rr /= w
        r["random_net"] = float(rr.mean()); r["random_p"] = float((rr >= tr["net"].mean()).mean())
    try:
        r["scenarios"] = scenarios.table(mkt, t)
    except Exception as e:
        r["scenarios"] = {"error": str(e)}
    res[key] = r
    print(key, {k: v for k, v in r.items() if k not in ("scenarios",)}, flush=True)


for (f, t), g in A.groupby(["family", "tier"]):
    gates(g, f"{f}|{t}|est_fee", "net_est", rand=False)
# b) pooled main-tier event book (one new idea, stated before running): registration spike + resale effective +
#    spike raise, main tier, each at its walk-forward pick; one open trade per stock
P = A[(A.tier == "main") & A.family.isin(["registration_spike_short", "resale_effective_short", "spike_raise_short"])]
P = P.sort_values("entry_date"); keep, free = [], {}
for r in P.itertuples():
    if free.get(r.sym, pd.Timestamp("1900-01-01")) <= r.entry_date:
        keep.append(r.Index); free[r.sym] = r.entry_date + pd.Timedelta(days=int(r.hold * 1.45) + 1)
P = P.loc[keep]
gates(P, "pooled_event_book|main|flat", "net")
gates(P, "pooled_event_book|main|est_fee", "net_est", rand=False)
gates(P[P.entry_date >= "2022-01-01"], "pooled_event_book|main|est_fee|2022on", "net_est", rand=False)
R = A[(A.family == "registration_spike_short") & (A.tier == "main")]
gates(R[R.entry_date >= "2022-01-01"], "registration_spike_short|main|est_fee|2022on", "net_est", rand=False)
# c) holdout random benchmark for the share-count idea (frozen scoreboard settings)
for t, g in H[H.complete].groupby("tier"):
    rule = Rule(side=-1, hold=20, slip=SLIP[t], borrow=float(g.flat.iloc[0]))
    rr = random_benchmark(mkt, g, rule, tier_mask(mkt, t))
    res[f"holdout_dilution|{t}"] = {"n": int(len(g)), "mean": float(g.net.mean()), "random_net": float(rr.mean()),
                                    "random_p": float((rr >= g.net.mean()).mean()),
                                    "t": tstat(buckets(g, 20))}
    print("holdout", t, res[f"holdout_dilution|{t}"], flush=True)
# e) per-ticker tables
bt = (A.groupby(["family", "tier", "sym"]).agg(trades=("net", "size"), first=("entry_date", "min"), last=("entry_date", "max"),
      avg_net=("net", "mean"), total_net=("net", "sum"), worst=("net", "min"), best=("net", "max"),
      real_fee_pct_yr=("real_fee", lambda x: 100 * x.mean()), avg_net_est_fee=("net_est", "mean")).reset_index())
bt.to_csv(OUT / "by_ticker_test_years.csv", index=False)
hb = (H.groupby(["tier", "sym"]).agg(trades=("net", "size"), first=("entry_date", "min"), last=("entry_date", "max"),
      avg_net=("net", "mean"), total_net=("net", "sum"), real_fee_pct_yr=("real_fee", lambda x: 100 * x.mean()),
      complete=("complete", "all")).reset_index())
hb.to_csv(OUT / "dilution_short_holdout_by_ticker.csv", index=False)
A.drop(columns=["ti", "ni"]).to_csv(OUT / "trades_test_years.csv", index=False)
# f) availability now
raw = subprocess.run(["git", "-C", str(HERE.parents[1]), "show", "origin/research-data:finra/ibkr_borrow_2026-12.csv.gz"],
                     capture_output=True, check=True).stdout
b = pd.read_csv(io.BytesIO(raw), compression="gzip")
b = b.sort_values("date").groupby("sym").tail(1).set_index("sym")
names = H[H.signal_date >= "2026-10-30"]
av = names[["tier", "sym", "signal_date", "net"]].assign(
    fee_now=names.sym.map(b.feerate), available_now=names.sym.map(b.available))
av.to_csv(OUT / "recent_names_borrow_now.csv", index=False)
res["availability_now"] = {"names": int(len(av)), "on_file": int(av.fee_now.notna().sum()),
                           "avail_ge_10k": int((pd.to_numeric(av.available_now, errors="coerce") >= 10000).sum()),
                           "fee_median": float(pd.to_numeric(av.fee_now, errors="coerce").median()),
                           "fee_over_20": int((pd.to_numeric(av.fee_now, errors="coerce") > 20).sum())}
print(res["availability_now"])
(OUT / "results2.json").write_text(json.dumps(res, indent=1, default=str))
