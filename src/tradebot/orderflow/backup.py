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


RESTORE_EVERY_DAYS = 28


def backed_up_days(s3, bucket: str, prefix: str = "orderflow") -> list[str]:
    out, token = [], None
    while True:
        kw = {"Bucket": bucket, "Prefix": prefix + "/", "Delimiter": "/"}
        if token:
            kw["ContinuationToken"] = token
        r = s3.list_objects_v2(**kw)
        out += [p["Prefix"].rstrip("/").split("/")[-1] for p in r.get("CommonPrefixes") or []]
        token = r.get("NextContinuationToken")
        if not token:
            return sorted(d for d in out if DAY.match(d))


def restore_due(root: Path, today: str, every: int = RESTORE_EVERY_DAYS) -> bool:
    """Due when never run, when the last one is `every` days old, or the day after a failed one."""
    try:
        last = json.loads((Path(root) / "restore_test.json").read_text())
        age = (date.fromisoformat(today) - date.fromisoformat(str(last["at"])[:10])).days
        return age >= (every if last.get("ok") else 1)
    except (OSError, ValueError, KeyError, TypeError):
        return True


def restore_test(root: Path | str, s3, bucket: str, today: str, prefix: str = "orderflow", day: str | None = None) -> dict:
    """Prove a backup can be used (James, 12 Dec 2026): pull one whole day back from R2 into a scratch folder, check
    every file arrived at the size R2 lists, open every parquet file and count its rows, compare with the local copy
    when the day is still on the server (byte for byte), and rebuild the 1-minute features from the restored ticks.
    Prefers a day already pruned locally (the copy in R2 is then the only one), rotating through them by date.
    Nothing on the server or in R2 is changed; the scratch folder is removed. Result: <root>/restore_test.json."""
    import hashlib
    import shutil
    import tempfile
    import time
    root = Path(root)
    t0 = time.time()
    out: dict = {"at": today, "day": day, "ok": False, "problems": []}
    tmp = Path(tempfile.mkdtemp(prefix=".restore-", dir=root))
    try:
        if day is None:
            have = [d for d in backed_up_days(s3, bucket, prefix) if d < today]
            if not have:
                out["problems"].append("no backed-up day found in R2")
                return out
            pruned = [d for d in have if not (root / d).exists()]
            pool_ = pruned or have
            day = out["day"] = pool_[date.fromisoformat(today).toordinal() // RESTORE_EVERY_DAYS % len(pool_)]
        out["only_copy"] = not (root / day).exists()
        objs, token = [], None
        while True:
            kw = {"Bucket": bucket, "Prefix": f"{prefix}/{day}/"}
            if token:
                kw["ContinuationToken"] = token
            r = s3.list_objects_v2(**kw)
            objs += r.get("Contents") or []
            token = r.get("NextContinuationToken")
            if not token:
                break
        dst = tmp / day
        dst.mkdir()
        rows, total, same = {}, 0, None
        sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()   # noqa: E731
        for o in objs:
            name = o["Key"].split("/")[-1]
            f = dst / name
            s3.download_file(bucket, o["Key"], str(f))
            size = f.stat().st_size
            total += size
            if size != o.get("Size"):
                out["problems"].append(f"{name}: {size} bytes restored, R2 lists {o.get('Size')}")
            if name.endswith(".parquet"):
                try:
                    import pyarrow.parquet as pq
                    rows[name[:-8]] = pq.read_table(f).num_rows       # decodes every column, not only the footer
                except Exception as e:  # noqa: BLE001
                    out["problems"].append(f"{name}: unreadable ({type(e).__name__})")
            local = root / day / name
            if local.exists():
                same = (same is not False) and sha(local) == sha(f)
                if not same:
                    out["problems"].append(f"{name}: differs from the copy on the server")
        out.update(files=len(objs), bytes=total, rows=rows, matches_local=same)
        if not objs:
            out["problems"].append(f"{day}: no files in R2")
        elif not any(rows.get(k) for k in ("l1", "trades", "quotes", "depth")):
            out["problems"].append(f"{day}: no tick rows in the restored files")
        else:
            try:
                from tradebot.orderflow import features
                out["features_rows"] = int(len(features.build(dst)))
                if not out["features_rows"]:
                    out["problems"].append("features could not be rebuilt from the restored ticks (0 rows)")
            except Exception as e:  # noqa: BLE001
                out["problems"].append(f"features rebuild failed: {type(e).__name__}: {e}"[:200])
        out["ok"] = not out["problems"]
    except Exception as e:  # noqa: BLE001 - a failed test is a result, never a crashed backup
        out["problems"].append(f"{type(e).__name__}: {e}"[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        out["seconds"] = round(time.time() - t0, 1)
        try:
            prev = json.loads((root / "restore_test.json").read_text()).get("history") or []
        except (OSError, ValueError, AttributeError):
            prev = []
        out["history"] = (prev + [{k: out.get(k) for k in ("at", "day", "ok", "files", "bytes")}])[-12:]
        (root / "restore_test.json").write_text(json.dumps(out, indent=1))
    return out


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
        try:   # weekly: the liquid universe behind the recorder's liquid in-play places (orderflow/liquid.py)
            from tradebot.orderflow import liquid
            report["liquid_universe"] = liquid.refresh(root)
        except Exception as e:
            report["liquid_universe"] = {"error": f"{type(e).__name__}: {e}"}
        if restore_due(root, today):
            r = restore_test(root, s3, bucket, today)
            report["restore_test"] = {k: r.get(k) for k in ("day", "ok", "problems", "seconds")}
    (root / "backup.json").write_text(json.dumps(report, indent=1))
    return report
