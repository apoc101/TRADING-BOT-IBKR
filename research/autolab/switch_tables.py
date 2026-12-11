"""Builds today's switch table and capped-account view in a fresh process (run.py calls it; the long forward-log
process had grown enough by mid-December that these steps ran out of memory inside it)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data import build_panel, funds  # noqa: E402
from engine import Market  # noqa: E402


def main(max_age_days=7):
    mkt = Market(build_panel(max_age_days), funds())
    try:                                   # today's switch table for the bot's forward testing and the dashboard
        import switch_state
        st = switch_state.build(mkt)
        print("switcher:", st["cell"], "|", sum(x["on"] for x in st["strategies"]), "strategies on")
    except Exception as e:
        print("switch state skipped:", e)
    try:                                   # the same book as a capped 5-slot account: what it would hold now
        import switch_capped
        ac = switch_capped.build(mkt)
        print("switcher account:", ", ".join(f"{p['sym']} {p['dir']}" for p in ac["positions"]) or "flat",
              f"| GBP {ac['value_gbp']:,}")
    except Exception as e:
        print("switch account skipped:", e)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 7)
