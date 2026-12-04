"""Forward shadow log: near-miss ideas tracked on NEW data only, with no orders.

An idea that looked good but had too few trades cannot be re-tested on the same
history. The honest way to learn more is to wait: from the day it is added to
`ledger/shadow.json`, every signal it gives is recorded and scored once the
holding period has passed. Records only: nothing is sent to Alpaca or IBKR.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from controls import HERE, LEDGER
from engine import events, simulate
from families import BY_NAME


def run_shadow(mkt) -> list[dict]:
    path = LEDGER / "shadow.json"
    if not path.exists():
        return []
    out = []
    for s in json.loads(path.read_text()):
        fam, tier, p = BY_NAME[s["family"]], s["tier"], s["params"]
        rule = fam.rule(tier, p)
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, lo=pd.Timestamp(s["since"]),
                        hi=mkt.dates[-1] + pd.Timedelta(days=1))
        closed = ti + rule.hold < mkt.T          # holding period fully in the data
        tr = simulate(mkt, ti[closed], ni[closed], rule)
        open_now = [str(mkt.cols[n]) for n in ni[~closed]]
        latest = [str(mkt.cols[n]) for t, n in zip(ti, ni) if t == mkt.T - 1]
        out.append({**s, "closed_trades": len(tr), "net": float(tr["net"].mean()) if len(tr) else None,
                    "wins": int((tr["net"] > 0).sum()), "open_or_pending": open_now,
                    "signals_on_latest_day": latest, "as_of": str(mkt.dates[-1].date())})
    (HERE / "reports").mkdir(exist_ok=True)
    lines = ["# Shadow log (near misses, new data only, no orders)", "",
             "| Idea | Tier | Since | Closed trades | Net/trade | Wins | Open now | Signals on latest day |", "|---|---|---|---|---|---|---|---|"]
    for r in out:
        net = "n/a" if r["net"] is None else f"{100 * r['net']:+.2f}%"
        lines.append(f"| {r['family']} | {r['tier']} | {r['since']} | {r['closed_trades']} | {net} | {r['wins']} | "
                     f"{', '.join(r['open_or_pending']) or '-'} | {', '.join(r['signals_on_latest_day']) or '-'} |")
    (HERE / "reports" / "shadow.md").write_text("\n".join(lines) + "\n")
    (HERE / "reports" / "shadow.json").write_text(json.dumps(out, indent=1))
    return out
