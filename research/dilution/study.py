"""Dilution short study (thread "Research the dilution short", 11 Dec 2026). Records only.

Re-runs every dilution-type short the research loop has tested on the rebuilt panel (delisted stocks included),
walk-forward exactly as controls.run_family does, WITHOUT writing to the loop's ledger, and adds: per-ticker
tables, real IBKR borrow fees, random-stock luck test, deflated Sharpe, scenario bands, the deposit benchmark.
Usage: python research/dilution/study.py <out_dir>
"""
import io, json, math, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "autolab")); sys.path.insert(0, str(HERE.parents[1] / "src"))
import data, controls, scenarios, deposit_sim                      # noqa: E402
from engine import HOLDOUT_START, Market, events, simulate        # noqa: E402
from controls import TEST_YEARS, buckets, tstat, deflated_sharpe, random_benchmark  # noqa: E402
from families import BY_NAME, tier_mask, Family, filings_8k        # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
REPO = HERE.parents[1]


def s_8k_302(mkt, tier):
    """Any 8-K item 3.02 (unregistered sale of equity), no run-up filter: rebuild of news_8k_dilution_short."""
    return filings_8k(mkt, r"3\.02") & tier_mask(mkt, tier)


EXTRA = Family("plain_8k_302_short", "8-K item 3.02 with no run-up filter (rebuild of news_8k_dilution_short).", -1,
               {"hold": [5, 10, 20], "stop": [None]}, s_8k_302, (), borrow={"main": 0.05, "small": 0.15})
FAMS = ["dilution_short", "registration_spike_short", "spike_raise_short", "resale_effective_short",
        "ipo_followon_short"]


def real_fees():
    raw = subprocess.run(["git", "-C", str(REPO), "show", "origin/research-data:finra/ibkr_fee_history.csv.gz"],
                         capture_output=True, check=True).stdout
    f = pd.read_csv(io.BytesIO(raw), compression="gzip", parse_dates=["date"])
    return {s: d.set_index("date").fee.sort_index() for s, d in f.groupby("symbol")}   # fee = % a year


def walk_forward(mkt, fam, tier):
    sims = []
    for p in fam.variants():
        rule = fam.rule(tier, p)
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold)
        tr = simulate(mkt, ti, ni, rule)
        tr["hold"] = rule.hold; tr["flat"] = rule.borrow
        sims.append((p, rule, tr))
    oos, picks = [], {}
    for y in TEST_YEARS:
        t0, t1 = pd.Timestamp(f"{y}-01-01"), min(pd.Timestamp(f"{y + 1}-01-01"), HOLDOUT_START)
        best, best_t = None, -1e9
        for i, (p, rule, tr) in enumerate(sims):
            train = tr[tr["entry_date"] < t0 - pd.Timedelta(days=int(rule.hold * 1.45) + 7)]
            if len(train) < 40:
                continue
            t = tstat(buckets(train, rule.hold))
            if t > best_t:
                best, best_t = i, t
        if best is None:
            continue
        p, rule, tr = sims[best]
        oos.append(tr[(tr["entry_date"] >= t0) & (tr["entry_date"] < t1)].assign(year=y, variant=best)); picks[y] = p
    oos = pd.concat(oos, ignore_index=True) if oos else pd.DataFrame()
    return sims, oos, picks


def add_real(tr, fees, mkt):
    """net_real: flat borrow swapped for IBKR's real fee (mean over the hold) where history covers the trade;
    net_x25: flat borrow x2.5 everywhere (the 8 Dec audit ratio) for names with no history."""
    real = np.full(len(tr), np.nan)
    for k, r in enumerate(tr.itertuples()):
        s = fees.get(r.sym)
        if s is None or s.index[0] > r.entry_date:
            continue
        xd = mkt.dates[min(r.ti + max(r.days, 1), mkt.T - 1)]
        w = s.loc[r.entry_date - pd.Timedelta(days=5): xd]
        if len(w):
            real[k] = float(w.mean()) / 100.0
    mult = np.maximum(tr["days"], 1) * 1.45 / 365.0
    tr = tr.assign(real_fee=real, mult=mult)
    tr["net_real"] = np.where(np.isfinite(real), tr["net"] + (tr["flat"] - real) * mult, np.nan)
    tr["net_mixed"] = np.where(np.isfinite(real), tr["net_real"], tr["net"] - 1.5 * tr["flat"] * mult)
    return tr


def summ(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return {"n": int(len(x)), "mean": float(x.mean()) if len(x) else None,
            "median": float(np.median(x)) if len(x) else None, "win": float((x > 0).mean()) if len(x) else None,
            "worst": float(x.min()) if len(x) else None, "best": float(x.max()) if len(x) else None}


def main():
    panel = data.load_shared(30)
    mkt = Market(panel, data.funds())
    print("panel", mkt.T, mkt.N, mkt.dates[-1].date(), flush=True)
    fees = real_fees()
    c = controls.counts()
    n_ideas = c["historic_ideas"] + c["external_ideas"] + c["loop_ideas"] + 2
    res, alltr = {}, []
    for name in FAMS + ["plain_8k_302_short"]:
        fam = EXTRA if name == "plain_8k_302_short" else BY_NAME[name]
        for tier in ("main", "small"):
            try:
                sims, oos, picks = walk_forward(mkt, fam, tier)
            except Exception as e:
                print(name, tier, "ERR", repr(e)[:200], flush=True); continue
            grid = [{"params": p, "n": len(tr), "net": float(tr.net.mean()) if len(tr) else None,
                     "t": tstat(buckets(tr, rule.hold)) if len(tr) else None} for p, rule, tr in sims]
            r = {"picks": picks, "grid": grid, "oos": summ(oos.net) if len(oos) else {"n": 0}}
            if len(oos):
                oos = add_real(oos, fees, mkt)
                hold_max = int(oos.hold.max())
                r["by_year"] = {int(y): [int(len(g)), float(g.net.mean())] for y, g in oos.groupby("year")}
                r["t"] = tstat(buckets(oos, hold_max))
                r["gross"] = float(oos.gross.mean())
                r["real_cov"] = summ(oos.net_real); r["flat_same"] = summ(oos.net[oos.net_real.notna()])
                r["real_fee_median"] = float(np.nanmedian(oos.real_fee)) if oos.real_fee.notna().any() else None
                r["real_fee_mean"] = float(np.nanmean(oos.real_fee)) if oos.real_fee.notna().any() else None
                r["mixed"] = summ(oos.net_mixed)
                rand = np.zeros(200); w = 0
                mask = tier_mask(mkt, tier)
                for v, grp in oos.groupby("variant"):
                    rand += random_benchmark(mkt, grp, sims[v][1], mask) * len(grp); w += len(grp)
                rand /= w
                r["random_net"] = float(rand.mean()); r["random_p"] = float((rand >= oos.net.mean()).mean())
                r["dsr"] = deflated_sharpe(buckets(oos, hold_max), n_ideas)
                r["dsr_mixed"] = deflated_sharpe(buckets(oos.assign(net=oos.net_mixed), hold_max), n_ideas)
                r["account"] = controls.account_sim(oos)
                try:
                    r["scenarios"] = scenarios.table(mkt, oos)
                except Exception as e:
                    r["scenarios"] = {"error": str(e)}
                dep = deposit_sim.deposit_sim(mkt, oos.assign(net=oos.net_mixed), -1)
                r["deposit"] = {k: v for k, v in dep.items() if not isinstance(v, (list, dict))}
                r["by_ticker_top"] = int(oos.sym.nunique())
                alltr.append(oos.assign(family=name, tier=tier))
            res[f"{name}|{tier}"] = r
            print(name, tier, r["oos"], r.get("t"), r.get("random_p"), r.get("dsr"), flush=True)
    res["_meta"] = {"panel_end": str(mkt.dates[-1].date()), "stocks": int(mkt.N), "ideas_counted": n_ideas,
                    "period": "walk-forward test years 2021..Nov 2025", "fee_symbols": len(fees)}
    A = pd.concat(alltr, ignore_index=True)
    A.drop(columns=["ti", "ni"]).to_csv(OUT / "trades_test_years.csv", index=False)
    # frozen-setting holdout look (Dec 2025 on) for the share-count idea only: the setting its walk-forward chose
    ho = []
    for tier, p in (("main", {"grow": 0.2, "k": 10, "hold": 20, "stop": None}),
                    ("small", {"grow": 0.5, "k": 30, "hold": 20, "stop": None})):
        fam = BY_NAME["dilution_short"]; rule = fam.rule(tier, p)
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, lo=HOLDOUT_START, hi=mkt.dates[-1] + pd.Timedelta(days=1))
        tr = simulate(mkt, ti, ni, rule); tr["hold"] = 20; tr["flat"] = rule.borrow
        tr = add_real(tr, fees, mkt).assign(tier=tier, signal_date=mkt.dates[tr.ti.to_numpy()])
        ho.append(tr)
    H = pd.concat(ho, ignore_index=True)
    H["complete"] = (H.ti + 1 + 20) <= mkt.T - 1
    H.drop(columns=["ti", "ni"]).to_csv(OUT / "dilution_short_holdout_trades.csv", index=False)
    res["_holdout_dilution_short"] = {
        t: {str(d.date()): [int(len(g)), float(g.net.mean()), bool(g.complete.all())]
            for d, g in H[H.tier == t].groupby("signal_date")} for t in ("main", "small")}
    (OUT / "results.json").write_text(json.dumps(res, indent=1, default=str))
    print("done", len(A), len(H))


if __name__ == "__main__":
    main()
