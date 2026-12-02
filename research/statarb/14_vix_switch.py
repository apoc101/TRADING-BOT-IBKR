"""Cross-check: the index-core overlay with the volatility thread's VIX switch (VIX >= 30 or >= 25 at the
close) in place of my crowded-day count. Same engine as 13_core_overlay.py, cash-account delay of one day.
VIX series: /mnt/project-files/reference-data/volatility_regime_daily.csv (ends 31 Jul 2025).
"""
import importlib.util

import numpy as np
import pandas as pd

from common import CHECK, DESIGN, OUT

spec = importlib.util.spec_from_file_location("ov", "13_core_overlay.py")
V = importlib.util.module_from_spec(spec)
spec.loader.exec_module(V)
D, spy = V.D, V.spy
reg = pd.read_csv("/mnt/project-files/reference-data/volatility_regime_daily.csv", parse_dates=["date"]).set_index("date")
vix = reg["vix"].reindex(D.dates).to_numpy()
rows = []
idx = lambda d: int(np.searchsorted(D.dates, pd.Timestamp(d)))
for lab, (a, b) in {"design 2017-2021": DESIGN, "check 2022-Jul 2025": (CHECK[0], "2025-07-31")}.items():
    lo, hi = idx(a), idx(b) - 1
    yrs = (D.dates[hi] - D.dates[lo]).days / 365.25
    c = spy[lo:hi + 1]
    spy_yr = ((c[-1] / c[0]) ** (1 / yrs) - 1) * 100
    for name, lvl in (("VIX 30+", 30), ("VIX 25+", 25)):
        stress = (np.nan_to_num(vix) >= lvl) & (V.NSIG > 0)
        for H in (5, 10):
            for start, K in ((1270, 3), (12700, 3)):
                g = lambda e: ((e / start) ** (1 / yrs) - 1) * 100
                res = [V.sim(lo, hi, stress, H, K, start, 1, np.random.default_rng(s), False) for s in range(30)]
                ctl = [V.sim(lo, hi, stress, H, K, start, 1, np.random.default_rng(100 + s), True) for s in range(30)]
                r = np.array([g(x[0]) for x in res])
                rows.append({"switch": name, "hold": H, "account £": round(start / 1.27), "period": lab,
                             "stress days": int(stress[lo:hi + 1].sum()), "switches/yr": round(np.mean([x[1] for x in res]) / yrs),
                             "strategy %/yr": round(np.median(r), 1), "low": round(r.min(), 1), "high": round(r.max(), 1),
                             "random stocks %/yr": round(np.median([g(x[0]) for x in ctl]), 1), "SPY %/yr": round(spy_yr, 1),
                             "runs beating SPY %": round((r > spy_yr).mean() * 100),
                             "worst fall %": round(np.median([x[2] for x in res]) * 100),
                             "SPY worst fall %": round((c / np.maximum.accumulate(c) - 1).min() * 100)})
df = pd.DataFrame(rows)
df.to_csv(OUT / "vix_switch.csv", index=False)
pd.set_option("display.width", 260)
print(df.to_string(index=False))
