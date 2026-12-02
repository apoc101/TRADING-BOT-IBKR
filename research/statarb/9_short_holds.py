"""Day-trading version: the quiet peer bounce held 1 to 3 days at most.

Same signal as 6_peers.py (5-day move 2+ or 3+ sd against same-sector, similar-size peers, no loud day),
bought at the signal day's close. Exits: next open (overnight only), next close (1 day), or after at most
2 or 3 days (earlier if the gap has closed to 0.5 sd). Also the pure intraday leg: buy next open, sell
that close. Buy side and short side. Edge = side-adjusted return minus the average stock over the same span.
"""
import importlib.util
import pickle

import numpy as np
import pandas as pd

from common import CACHE, CHECK, DESIGN, OUT, SLIP, tstat

spec = importlib.util.spec_from_file_location("peers", "6_peers.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)
D, U, st, T = P.D, P.U, P.st, P.T
sc = np.array([D.col[x] for x in st])
C, O = D.C[:, sc], D.O[:, sc]
Cf = pd.DataFrame(C).ffill().to_numpy()
FEES = {"fixed £300": 2 * (1 / 381 + SLIP), "tiered £300": 2 * (0.40 / 381 + SLIP),
        "tiered £1,000": 2 * (0.40 / 1270 + SLIP)}

z5, LOUD = P.signals("size")
pickle.dump((z5, LOUD), open(CACHE / "size_peer_signals.pkl", "wb"))
rows = []
for enter in (2.0, 3.0):
    for side, sgn in (("buy", 1), ("short", -1)):
        v = sgn * z5
        sig = (v < -enter) & U & ~LOUD
        sig[-4:] = False
        ts, js = np.nonzero(sig)
        for name in ("overnight", "intraday next day", "1 day", "up to 2 days", "up to 3 days"):
            if name == "overnight":
                a, b = C[ts, js], O[ts + 1, js]
                ma, mb = C[ts], O[ts + 1]
            elif name == "intraday next day":
                a, b = O[ts + 1, js], C[ts + 1, js]
                ma, mb = O[ts + 1], C[ts + 1]
            else:
                H = {"1 day": 1, "up to 2 days": 2, "up to 3 days": 3}[name]
                out = ts + H
                for h in range(1, H):                       # leave early once the gap has closed
                    early = (v[ts + h, js] > -0.5) & (out == ts + H)
                    out = np.where(early, ts + h, out)
                a, b = C[ts, js], Cf[out, js]
                ma, mb = C[ts], Cf[out]
            r = sgn * (b / a - 1)
            with np.errstate(invalid="ignore"):
                mk = np.array([np.nanmean(np.where(U[t], y / x - 1, np.nan)) for t, x, y in zip(ts, ma, mb)])
            df = pd.DataFrame(dict(date=D.dates[ts], r=r, edge=r - sgn * mk)).dropna()
            for lab, (lo, hi) in {"design": DESIGN, "check": CHECK}.items():
                p = df[(df.date >= lo) & (df.date <= hi)]
                yrs = (pd.Timestamp(hi) - pd.Timestamp(lo)).days / 365.25
                rows.append(dict(sd=enter, side=side, hold=name, period=lab, trades=len(p), per_year=round(len(p) / yrs),
                                 win=round((p.r > 0).mean() * 100, 1), raw=round(p.r.mean() * 100, 3),
                                 edge=round(p.edge.mean() * 100, 3), t=round(tstat(p.edge, p.date), 2),
                                 **{f"net {k}": round((p.r.mean() - c) * 100, 3) for k, c in FEES.items()}))
out = pd.DataFrame(rows)
out.to_csv(OUT / "short_holds.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 500)
print(out.to_string(index=False))
