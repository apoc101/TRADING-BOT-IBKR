"""Nightly: compact finished days, upload them to Cloudflare R2, and prune old local days.

R2 is S3-compatible: the first 10 GB are free, then about $0.015 per GB a month, and downloads are free.
Settings (environment, from /srv/tradebot/.env on the server):
  R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_BUCKET (default "orderflow")
Objects: orderflow/<YYYY-MM-DD>/<file>. A day is pruned locally only once every file is in R2 with the same size,
and only when older than ``retention_days``. Without R2 settings nothing is uploaded or deleted.
"""
from __future__ import annotations

import json
import os
import re
from datetime import date, timedelta
from pathlib import Path

from tradebot.orderflow.store import compact

DAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def r2_client():
    acct = os.environ.get("R2_ACCOUNT_ID")
    key, secret = os.environ.get("R2_ACCESS_KEY_ID"), os.environ.get("R2_SECRET_ACCESS_KEY")
    if not (acct and key and secret):
        return None
    import boto3
    return boto3.client("s3", endpoint_url=f"https://{acct}.r2.cloudflarestorage.com", aws_access_key_id=key,
                        aws_secret_access_key=secret, region_name="auto")


def days(root: Path) -> list[Path]:
    return sorted(p for p in Path(root).iterdir() if p.is_dir() and DAY.match(p.name)) if Path(root).exists() else []


def upload_day(s3, bucket: str, day_dir: Path, prefix: str = "orderflow") -> dict:
    """Upload every top-level file of a day; returns {"uploaded": n, "verified": bool, "bytes": total}."""
    files = [f for f in day_dir.iterdir() if f.is_file() and not f.name.startswith(".")]
    total, ok = 0, True
    for f in files:
        key = f"{prefix}/{day_dir.name}/{f.name}"
        size = f.stat().st_size
        try:
            head = s3.head_object(Bucket=bucket, Key=key)
            if head.get("ContentLength") == size:
                total += size
                continue
        except Exception:
            pass
        s3.upload_file(str(f), bucket, key)
        head = s3.head_object(Bucket=bucket, Key=key)
        ok &= head.get("ContentLength") == size
        total += size
    return {"files": len(files), "verified": ok, "bytes": total}


def analyse(root: Path, d: Path) -> dict:
    """Features + tape report for a finished day (written into the day, so they go to R2 with it)."""
    try:
        from tradebot.orderflow import features, report
        f = features.build(d)
        if f.empty:
            return {"rows": 0}
        f.to_parquet(d / "features.parquet", compression="zstd", index=False)
        return {"rows": len(f), **report.write(d, root, f)}
    except Exception as e:   # analysis trouble never blocks the backup
        return {"error": f"{type(e).__name__}: {e}"}


def upload_history(s3, bucket: str, root: Path) -> dict:
    """Historical-ticks backfill (small files, kept locally): <root>/history/** -> history/** in R2."""
    h = root / "history"
    n = 0
    if not h.exists():
        return {"files": 0}
    files = [(f, "history/" + f.relative_to(h).as_posix()) for f in h.rglob("*.parquet")]
    e = root / "eod"     # end-of-day 1-minute bars: only the merged file per day
    if e.exists():
        files += [(f, "eod/" + f.relative_to(e).as_posix()) for f in e.glob("*/bars.parquet")]
    for f, key in files:
        try:
            if s3.head_object(Bucket=bucket, Key=key).get("ContentLength") == f.stat().st_size:
                continue
        except Exception:
            pass
        s3.upload_file(str(f), bucket, key)
        n += 1
    for f in ("progress.json", "status.json"):
        if (h / f).exists():
            s3.upload_file(str(h / f), bucket, f"history/{f}")
    return {"files": n}


def run(root: Path | str, today: str, retention_days: int = 21, s3=None, bucket: str | None = None,
        analyse_days: bool = True) -> dict:
    root = Path(root)
    s3 = s3 if s3 is not None else r2_client()
    bucket = bucket or os.environ.get("R2_BUCKET", "orderflow")
    report = {"today": today, "days": {}, "r2": bool(s3)}
    cutoff = date.fromisoformat(today) - timedelta(days=retention_days)
    for d in days(root):
        if d.name > today or (d.name == today and not (d / "summary.json").exists()):
            continue                   # today's session is still running (summary.json is written at its end)
        info = {"rows": compact(d)}
        if analyse_days and not (d / "features.parquet").exists():
            info["analysis"] = analyse(root, d)
        if s3:
            info.update(upload_day(s3, bucket, d))
            if info["verified"] and date.fromisoformat(d.name) < cutoff:
                for f in d.rglob("*"):
                    if f.is_file():
                        f.unlink()
                for sub in sorted(d.rglob("*"), reverse=True):
                    sub.rmdir()
                d.rmdir()
                info["pruned"] = True
        info["mb"] = round(sum(f.stat().st_size for f in d.rglob("*") if f.is_file()) / 1e6, 1) if d.exists() else 0
        report["days"][d.name] = info
    try:   # compact daily feature files for the research loop (paper-log server/orderflow_pool/)
        from tradebot.orderflow import pool
        report["pool"] = pool.export(root)
    except Exception as e:
        report["pool"] = {"error": f"{type(e).__name__}: {e}"}
    if s3:
        try:
            report["history"] = upload_history(s3, bucket, root)
        except Exception as e:
            report["history"] = {"error": f"{type(e).__name__}: {e}"}
    (root / "backup.json").write_text(json.dumps(report, indent=1))
    return report
