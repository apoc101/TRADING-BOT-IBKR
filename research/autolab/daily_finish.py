"""Second half of run.py's once-per-panel-date jobs, in a fresh process (run.py execs it so the panel's memory is
gone): switcher tables (own subprocess, as before), the daily-state stamp, publish.

    python research/autolab/daily_finish.py <panel_date> <today> <max_age_days> [--no-publish]
"""
from __future__ import annotations

import datetime as dt
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))


def main():
    panel_date, today, max_age = sys.argv[1], sys.argv[2], sys.argv[3]
    r = subprocess.run([sys.executable, str(HERE / "switch_tables.py"), max_age])
    if r.returncode == 0:
        p = HERE / "reports" / "daily_state.json"
        p.parent.mkdir(exist_ok=True)
        p.write_text(json.dumps({"panel_date": panel_date,
                                 "done_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="minutes")}))
    else:
        print(f"switch tables failed (exit {r.returncode}); daily state not stamped, next round redoes the daily jobs")
    from controls import counts
    if "--no-publish" not in sys.argv:
        from publish import publish
        publish(today)
    print(counts())


if __name__ == "__main__":
    main()
