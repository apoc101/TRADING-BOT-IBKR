"""Push a weekly study (report.md, summary.json) and the inbox to paper-log `daily_review/weekly/`.

    python research/daily_review/publish_weekly.py 2026-12-04
"""
import sys

import common as C
from review_publish import publish

fri = sys.argv[1]
d = C.OUT / "weekly" / fri
files = {f"weekly/{fri}/report.md": d / "report.md", f"weekly/{fri}/summary.json": d / "summary.json",
         "weekly/latest.md": d / "report.md", "weekly/latest.json": d / "summary.json"}
inbox = C.OUT / "autolab_inbox.jsonl"
if inbox.exists():
    files["autolab_inbox.jsonl"] = inbox
publish(files, f"Weekly pattern study {fri}")
