"""Today's switch table for the strategy switcher (switchbook.py): which strategies are ON in the market
conditions the next session opens in, with their expected net per trade. Written to reports/switch_today.json
(published to paper-log autolab/ each round) for the pipeline's forward-testing step and the dashboard.
Records only: this places no orders."""
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
LAYERS = ("vix", "spy_trend", "movers")
THR, K, MAX_DAY = 0.005, 30.0, 3          # the gated version (strategy_switch_book, 6 Dec 2026)


def build(mkt) -> dict:
    import scenarios
    import switchbook as sb
    from families import BY_NAME
    df = sb.pool(mkt)
    df = df.assign(cell=df[list(LAYERS)].astype(str).agg("|".join, axis=1))
    now = scenarios.today(mkt)
    cell = "|".join(str(now[k]) for k in LAYERS)
    train = df[df["entry_date"] < mkt.dates[-1] - pd.Timedelta(days=30)]
    pm = train.groupby("part")["net"].mean()
    g = train.groupby(["part", "cell"])["net"].agg(["size", "mean"])
    sh = (g["size"] * g["mean"] + K * pm.reindex(g.index.get_level_values(0)).to_numpy()) / (g["size"] + K)
    rows = []
    for name, tier in sb.PARTS:
        part = f"{name}|{tier}"
        picks = sb._picks(name, tier)
        e = sh.get((part, cell))
        n = int(g["size"].get((part, cell), 0))
        rows.append({"strategy": name, "tier": tier, "side": "short" if BY_NAME[name].side < 0 else "long",
                     "settings": picks.get(max(picks)) if picks else None,
                     "on": bool(e is not None and e > THR), "expected_net": None if e is None else round(float(e), 4),
                     "past_trades_in_these_conditions": n, "own_average": round(float(pm.get(part, float("nan"))), 4)})
    rows.sort(key=lambda r: -(r["expected_net"] or -9))
    out = {"as_of": now["as_of"], "conditions": {k: now[k] for k in LAYERS}, "cell": cell,
           "rule": {"switch_on_above": THR, "shrink_k": K, "max_new_trades_a_day": MAX_DAY,
                    "rank": "expected_net, highest first; one position per stock per day"},
           "strategies": rows, "note": "records only; shorts need a margin account and borrow"}
    (HERE / "reports").mkdir(exist_ok=True)
    (HERE / "reports" / "switch_today.json").write_text(json.dumps(out, indent=1, default=str))
    return out


if __name__ == "__main__":
    from data import build_panel, funds
    from engine import Market
    o = build(Market(build_panel(1e9), funds()))
    print(o["cell"])
    for r in o["strategies"]:
        print("ON " if r["on"] else "off", r["strategy"], r["tier"], r["expected_net"], r["past_trades_in_these_conditions"])
