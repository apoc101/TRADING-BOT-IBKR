"""Walk-forward scores for the movers lab's crash-prone "in play" short (backlog B028, James 5 Dec 2026).

The movers lab (thread "Explain moves with no news catalyst", research/movers/direction.py, PR 39) scores
"in play" stock-days with two boosted-tree classifiers (P next day +15%, P next day -15%); score = log ratio,
lowest = most crash-prone. Its model was trained once on 2017-21, which overlaps this loop's 2021 test year.
Here the SAME features and model settings are refitted walk-forward: rows of year y are scored by a model
trained only on rows before y (a 10-day purge for the next-day label), so every score this loop judges is out
of sample. Rows from 1 Dec 2025 (the locked holdout) are scored by a model trained before it.

Needs research/movers/direction.py + setups.py (movers branch; set MOVERS_SRC to a folder holding them) and
scikit-learn. Scores are cached (CACHE and project files autolab/cache/inplay_scores.npz).
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from data import CACHE, SHARED

KW = dict(max_depth=3, learning_rate=0.05, max_iter=250, min_samples_leaf=300, l2_regularization=1.0, random_state=0)
PERIODS = [(f"{y}-01-01", f"{y + 1}-01-01") for y in range(2018, 2025)] + [("2025-01-01", "2025-12-01"),
                                                                            ("2025-12-01", "2100-01-01")]


def _direction():
    here = Path(__file__).resolve().parents[1]
    for d in (os.environ.get("MOVERS_SRC"), here / "movers", "/tmp/movers_src"):
        if d and (Path(d) / "direction.py").exists():
            if str(d) not in sys.path:
                sys.path.insert(0, str(d))
            if str(here) not in sys.path:
                sys.path.insert(0, str(here))
            import direction
            return direction
    raise FileNotFoundError("research/movers/direction.py not found (movers branch, PR 39)")


def build_scores(force: bool = False) -> pd.DataFrame:
    path = CACHE / "inplay_scores.npz"
    for src in (path, SHARED / "inplay_scores.npz"):
        if not force and src.exists():
            z = np.load(src, allow_pickle=False)
            return pd.DataFrame({k: z[k] for k in z.files})
    from sklearn.ensemble import HistGradientBoostingClassifier
    di = _direction()
    t0 = time.time()
    B = di.build(live=True)
    ti, ni, XM, up, dn, d = B["ti"], B["ni"], B["XM"], B["up"], B["dn"], pd.DatetimeIndex(B["d"])
    T = B["T"]
    known = ti + 1 < T                                    # label exists
    sc = np.full(len(ti), np.nan)
    pdn = np.full(len(ti), np.nan)
    for a, b in PERIODS:
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        tr = known & (d < a - pd.Timedelta(days=10))
        te = (d >= a) & (d < b)
        if tr.sum() < 5000 or te.sum() == 0:
            continue
        cu = HistGradientBoostingClassifier(**KW).fit(XM[tr], up[tr])
        cd = HistGradientBoostingClassifier(**KW).fit(XM[tr], dn[tr])
        pd_te = cd.predict_proba(XM[te])[:, 1]
        pdn[te] = pd_te                                  # crash odds P(next day -15%) on their own (B029)
        sc[te] = np.log(cu.predict_proba(XM[te])[:, 1] + 1e-6) - np.log(pd_te + 1e-6)
        print(f"  inplay scores {a.date()}..{b.date()}: trained on {int(tr.sum()):,} rows, scored {int(te.sum()):,} "
              f"({time.time() - t0:.0f}s)", flush=True)
    ok = np.isfinite(sc)
    syms = np.asarray(B["cols"])[ni[ok]]
    out = pd.DataFrame({"date": d[ok].values.astype("datetime64[D]"), "sym": syms.astype(str), "score": sc[ok]})
    out["pdown"] = pdn[ok]
    arrays = {"date": out["date"].to_numpy().astype("datetime64[D]"), "sym": out["sym"].to_numpy().astype("U8"),
              "score": out["score"].to_numpy("float64"), "pdown": out["pdown"].to_numpy("float64")}
    CACHE.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    try:
        np.savez_compressed(SHARED / "inplay_scores.npz", **arrays)
    except OSError as e:
        print("shared copy skipped:", e)
    return out


def score_matrix(mkt, field: str = "score") -> np.ndarray:
    """[T, N] walk-forward score or crash odds ("pdown"); NaN where the stock is not in play that day."""
    df = build_scores()
    if field not in df:
        df = build_scores(force=True)
    M = np.full((mkt.T, mkt.N), np.nan)
    ri = mkt.dates.get_indexer(pd.to_datetime(df["date"]))
    col = {s: j for j, s in enumerate(mkt.cols)}
    ci = np.array([col.get(s, -1) for s in df["sym"]])
    ok = (ri >= 0) & (ci >= 0)
    M[ri[ok], ci[ok]] = df[field].to_numpy()[ok]
    return M
