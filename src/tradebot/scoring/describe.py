"""A plain-English description of the score, built from the same settings the engine reads.

The dashboard's Scoring page shows this. It is rebuilt on every bot pass from config/rulebook.yaml and
config/paper.yaml, so a changed weight, band or threshold shows up by itself. The wording of each check
mirrors `_checks_v1` in engine.py: if a check is added, removed or redefined there, update it here too
(tests/test_scoring_describe.py fails when the two lists of checks disagree).
"""
from __future__ import annotations

import hashlib
import json


def _pts(x: float) -> float | int:
    return int(x) if float(x).is_integer() else round(float(x), 1)


def describe(rules: dict, paper: dict | None = None) -> dict:
    """The scoring system as data: checks with points and wording, who is scored, when, and the bar to buy."""
    sc, uni, ex = rules["scoring"], rules["universe"]["us_core"], rules["exits"]
    if rules.get("rulebook_version", 1) != 1:
        return dict(version=rules.get("rulebook_version"), total=None, checks=[],
                    note="This rulebook version has no plain-English description yet.")
    lo, hi = sc["volatility_band_pct"]
    top = sc["relative_strength_top_fraction"]
    top_txt = "top third" if abs(top - 1 / 3) < 0.01 else f"top {round(top * 100)}%"
    mh, tr = sc["market_health"], sc["stock_trend"]

    checks = [
        dict(key="market_health", name="Market health", points=_pts(mh),
             plain="Is the whole market in good shape? The same for every stock on a given day.",
             parts=[dict(points=_pts(mh * 10 / 15), text="The S&P 500 is above its 200-day average."),
                    dict(points=_pts(mh * 5 / 15), text="More than half the stocks on the list are above their own 50-day average.")]),
        dict(key="stock_trend", name="Stock trend", points=_pts(tr),
             plain="Is this stock in an uptrend?",
             parts=[dict(points=_pts(tr * 7 / 20), text="Price is above its 50-day average."),
                    dict(points=_pts(tr * 7 / 20), text="Price is above its 200-day average."),
                    dict(points=_pts(tr * 6 / 20), text="The 50-day average is above the 200-day average.")]),
        dict(key="relative_strength", name="Relative strength", points=_pts(sc["relative_strength"]),
             plain="Has it been beating the other stocks?",
             parts=[dict(points=_pts(sc["relative_strength"]),
                         text=f"Its average gain over the last 3 and 6 months is in the {top_txt} of the list.")]),
        dict(key="setup", name="Setup", points=_pts(sc["setup"]),
             plain="Is there a reason to buy now? Either one earns the points.",
             parts=[dict(points=_pts(sc["setup"]),
                         text="A dip in an uptrend: above its 200-day average, lower than 3 days ago, and at least one typical "
                              "daily range below its 10-day average price. Or a breakout: a close above the highest high of the "
                              "previous 20 days, out of a range tighter than usual.")]),
        dict(key="volume", name="Volume", points=_pts(sc["volume"]),
             plain="Does the trading volume back the setup up? Only scores when there is a setup.",
             parts=[dict(points=_pts(sc["volume"]),
                         text="On a dip, the last 3 days' volume is lighter than the 50-day average. "
                              "On a breakout, the day's volume is more than 1.5 times the 50-day average.")]),
        dict(key="volatility_fit", name="Volatility fit", points=_pts(sc["volatility_fit"]),
             plain="Does it move enough to be worth trading, without being wild?",
             parts=[dict(points=_pts(sc["volatility_fit"]),
                         text=f"Its typical daily range (14-day average) is between {lo}% and {hi}% of the price.")]),
        dict(key="room_to_run", name="Room to run", points=_pts(sc["room_to_run"]),
             plain="Is there space above before it meets its recent high?",
             parts=[dict(points=_pts(sc["room_to_run"]),
                         text=f"The 60-day high is at least {_pts(sc['room_to_run_min_ratio'] * ex['stop_atr'])} typical daily ranges above the price.")]),
    ]

    strat = (paper or {}).get("strategy", {})
    sleeve = (paper or {}).get("sleeves", {}).get("reclaim70", {})
    source = str(strat.get("score_source", "evening"))
    threshold = sleeve.get("min_score", uni["score_threshold"])
    out = dict(
        version=1, total=_pts(sum(c["points"] for c in checks)), threshold=threshold, score_source=source, checks=checks,
        eligibility=[
            "In today's S&P 500 list. This stands in for the rulebook's over $1bn and profitable rules.",
            f"Price above ${uni['min_price_usd']}.",
            f"More than ${uni['min_dollar_volume_usd'] / 1e6:g}m traded a day (20-day median).",
            "At least 200 trading days of price history.",
            "Never " + ", ".join(rules["universe"]["excluded_symbols"]) + ".",
        ],
        timing=[
            dict(name="Evening score", used=source != "live",
                 text="Worked out once a day on the first run, from daily prices up to yesterday's close."),
            dict(name="Live score", used=source == "live",
                 text="Recalculated on every 15-minute run as if today closed at the latest price. Today's volume so far is "
                      "scaled up to a full day so the volume check stays fair."),
        ],
        after_score=(f"A score of {threshold} or more does not buy anything by itself. The stock must also fall "
                     f"{strat.get('drop_below_vwap_pct', 2.5)}% below its average price for the day (VWAP) and then close a "
                     "15-minute bar back above it." if strat else None),
        caveat=("The 10-year test used evening scores. Live scores have not been tested on history."
                if source == "live" else None),
    )
    out["fingerprint"] = hashlib.sha256(json.dumps(out, sort_keys=True).encode()).hexdigest()[:12]
    return out
