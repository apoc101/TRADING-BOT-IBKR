"""Re-run the PROPOSE rows and the near misses under the void rule (audit 11 Dec 2026, James approved).

What changes against the original verdicts:
  - the panel now holds stocks delisted 2022-26 (delisted.py), so 2023-26 is no longer survivors-only;
  - shorts are charged the REAL IBKR borrow fee over each hold wherever fee history exists (research-data
    finra/ibkr_fee_history.csv.gz, Dec 2021 on, % a year); elsewhere the family's flat estimate stays and the
    share of re-priced trades is reported;
  - the two new gates (matched random benchmark, worst fall at 5% stakes) apply.
Nothing in ideas.jsonl / trials.jsonl is touched: each result is appended to ledger/amendments.jsonl with the
original verdict next to it. The locked holdout is NOT re-opened (an idea's single opening stands); its stored
result is copied for reference.

Usage (after `delisted.py add`):  python research/autolab/rerun_amend.py [family:tier ...]
"""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))

import controls  # noqa: E402
import engine  # noqa: E402
import families  # noqa: E402
from data import build_panel, funds  # noqa: E402
from engine import Market  # noqa: E402

FEE_FILE = Path.home() / ".cache" / "autolab" / "finra" / "ibkr_fee_history.csv.gz"
_orig_simulate = engine.simulate
STATS = {"short_trades": 0, "repriced": 0}
_F = {}


def fee_panel(mkt):
    if "F" not in _F:
        if not FEE_FILE.exists():
            FEE_FILE.parent.mkdir(parents=True, exist_ok=True)
            import datasrc
            raw = datasrc.api_raw("research-data", "finra/ibkr_fee_history.csv.gz", timeout=600)
            if raw is None:
                raise FileNotFoundError("research-data:finra/ibkr_fee_history.csv.gz could not be read")
            FEE_FILE.write_bytes(raw)
        x = pd.read_csv(FEE_FILE, usecols=["date", "symbol", "fee"], parse_dates=["date"])
        col = {c: i for i, c in enumerate(mkt.cols)}
        x = x[x.symbol.isin(col)]
        dd = mkt.dates.values.astype("datetime64[D]")
        xd = x.date.values.astype("datetime64[D]")
        ti = np.searchsorted(dd, xd)
        ok = ti < mkt.T
        ok[ok] = dd[ti[ok]] == xd[ok]
        F = np.full((mkt.T, mkt.N), np.nan, dtype="float32")
        F[ti[ok], x.symbol[ok].map(col).to_numpy()] = (x.fee[ok].to_numpy("float32") / 100.0)   # % a year -> fraction
        _F["F"] = F
    return _F["F"]


def simulate_real_borrow(mkt, ti, ni, rule, *a, **k):
    out = _orig_simulate(mkt, ti, ni, rule, *a, **k)
    if rule.side >= 0 or not len(out):
        return out
    F = fee_panel(mkt)
    adj = np.zeros(len(out))
    t_arr, n_arr, d_arr = out["ti"].to_numpy(), out["ni"].to_numpy(), np.maximum(out["days"].to_numpy(), 1)
    for i, (t, n, d) in enumerate(zip(t_arr, n_arr, d_arr)):
        w = F[t: min(t + 1 + int(d), mkt.T), n]           # signal day (known at entry) through the hold
        w = w[np.isfinite(w)]
        if len(w):
            adj[i] = (rule.borrow - float(w.mean())) * d * 1.45 / 365.0
            STATS["repriced"] += 1
    STATS["short_trades"] += len(out)
    out = out.copy()
    out["net"] = out["net"].to_numpy() + adj
    return out


def targets():
    rows = controls._rows("ideas.jsonl")
    t = [(r["family"], r["tier"], r["verdict"]) for r in rows if r.get("verdict") == "PROPOSE"]
    for s in json.loads((controls.LEDGER / "shadow.json").read_text()):
        orig = [r["verdict"] for r in rows if r["family"] == s["family"] and r["tier"] == s["tier"]]
        t.append((s["family"], s["tier"], orig[-1] if orig else "near miss"))
    seen, out = set(), []
    for f, tier, v in t:
        if (f, tier) not in seen:
            seen.add((f, tier)); out.append((f, tier, v))
    return out


def main():
    want = [tuple(x.split(":")) for x in sys.argv[1:]]
    todo = [x for x in targets() if not want or (x[0], x[1]) in want]
    done = set()
    am = controls.LEDGER / "amendments.jsonl"
    if am.exists() and not want:          # resume after an interruption (one amendment per idea and day)
        today_s = dt.date.today().isoformat()
        done = {(r["family"], r["tier"]) for r in map(json.loads, am.read_text().splitlines()) if r["why"].startswith("void-rule re-run: panel with delisted")}
    todo = [x for x in todo if (x[0], x[1]) not in done]
    # route every simulate through the real-borrow wrapper; collect ledger writes instead of appending them
    import importlib
    for mod in ("engine", "controls", "families", "switchbook", "shadow", "extended", "intraday"):
        try:
            m = importlib.import_module(mod)
        except Exception:
            continue
        if getattr(m, "simulate", None) is _orig_simulate:
            m.simulate = simulate_real_borrow
    captured = []
    _orig_append = controls._append
    # trials/ideas rows are captured (not appended); a first-ever holdout opening is still recorded (once per idea)
    controls._append = lambda name, row: (_orig_append(name, row) if name == "holdout_opens.jsonl"
                                          else captured.append((name, row)))
    mkt = Market(build_panel(7.0), funds())
    print(f"panel {mkt.T} days x {mkt.N} stocks, to {mkt.dates[-1].date()}", flush=True)
    today = dt.date.today().isoformat()
    for fam_name, tier, orig in todo:
        fam = families.BY_NAME.get(fam_name)
        if fam is None:
            print("missing family", fam_name); continue
        STATS.update(short_trades=0, repriced=0); captured.clear()
        try:
            r = controls.run_family(mkt, fam, tier, families.tier_mask(mkt, tier), today)
        except Exception as e:
            print("failed", fam_name, tier, e); continue
        finally:
            families.clear_cache(keep_borrow=True)
        row = {"date": today, "family": fam_name, "tier": tier, "original_verdict": orig,
               "new_verdict": r["verdict"], "failed_at": r.get("failed_at"),
               "oos_trades": r.get("oos_trades"), "oos_net": r.get("oos_net"), "by_year": r.get("by_year"),
               "random_p": r.get("random_p"), "matched_p": r.get("matched_p"), "dsr": r.get("dsr"),
               "account_5pct": r.get("account_5pct"), "holdout_stored": r.get("holdout"),
               "short_trades": STATS["short_trades"], "short_trades_real_fee": STATS["repriced"],
               "why": "void-rule re-run: panel with delisted 2022-26 stocks, real IBKR borrow for shorts, "
                      "matched-random and 5%-stake worst-fall gates (audit 11 Dec)"}
        with open(controls.LEDGER / "amendments.jsonl", "a") as fh:
            fh.write(json.dumps(row, default=float) + "\n")
        print(f"{fam_name:28s} {tier:5s} {orig:8s} -> {r['verdict']:8s} trades {r.get('oos_trades', 0):5d} "
              f"net {100 * (r.get('oos_net') or float('nan')):+.2f}%  {r.get('failed_at')}  "
              f"(shorts re-priced {STATS['repriced']}/{STATS['short_trades']})", flush=True)


if __name__ == "__main__":
    main()
