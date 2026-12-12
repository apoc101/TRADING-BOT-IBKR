"""Short-side data download for the movers lab's short picker (5 Dec 2026). Runs in GitHub Actions because
cdn.finra.org, api.finra.org, IBKR's FTP and iborrowdesk are not reachable from the cloud sessions.

Parts (--parts, comma list):
  shvol        FINRA Reg SHO daily short sale volume (consolidated NMS file, off-exchange venues only) since --from,
               one csv.gz per year: date, symbol, short_volume, total_volume (rows with total_volume < 10k dropped)
  shortint     FINRA equity short interest, twice a month: tries api.finra.org consolidatedShortInterest, then the
               cdn biweekly files. short_interest.csv.gz: settlement_date, symbol, short_interest, avg_daily_volume,
               days_to_cover (whatever the source gives)
  ibkr         IBKR's public borrow file (ftp3, user shortstock): today's fee, rebate and shares available for every
               US stock: ibkr_borrow_<date>.csv.gz
  iborrowdesk  daily IBKR borrow history per symbol from iborrowdesk.com for the symbols in
               research/movers/borrow_symbols.txt: iborrowdesk.csv.gz (symbol, date, fee, rebate, available)
A log of what worked goes to finra_log.txt.
Nightly: --update <research-data>/finra adds only new days (short volume, new short-interest dates, today's IBKR
borrow file folded into ibkr_borrow_<YYYY-MM>.csv.gz). Nothing already stored is downloaded again. Every part is best effort: a failing source is logged, not fatal.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import ftplib
import gzip
import io
import json
import time
from datetime import date, timedelta
from pathlib import Path

import requests

UA = {"User-Agent": "research-backfill/1.0 (private research)", "Accept": "application/json, text/plain, */*"}
LOG: list[str] = []


def log(msg: str):
    print(msg, flush=True)
    LOG.append(msg)


def weekdays(start: date, end: date):
    d = start
    while d <= end:
        if d.weekday() < 5:
            yield d
        d += timedelta(days=1)


def get(url, **kw):
    last = None
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=60, **kw)
            if r.status_code in (429, 500, 502, 503):
                time.sleep(5 * (i + 1))
                continue
            return r
        except requests.RequestException as e:  # noqa: PERF203
            last = e
            time.sleep(3 * (i + 1))
    if last is not None:
        log(f"  request failed {url}: {last}")
    return None


# ---------------- Reg SHO daily short volume ----------------
def shvol(out: Path, start: date):
    def one(d):
        r = get(f"https://cdn.finra.org/equity/regsho/daily/CNMSshvol{d:%Y%m%d}.txt")
        if r is None or r.status_code != 200 or not r.text.startswith("Date"):
            return d, None
        rows = []
        for line in r.text.splitlines()[1:]:
            p = line.split("|")
            if len(p) < 5 or not p[0].isdigit():
                continue
            try:
                sv, tv = int(float(p[2])), int(float(p[4]))
            except ValueError:
                continue
            if tv >= 10_000:
                rows.append(f"{p[0]},{p[1]},{sv},{tv}")
        return d, rows

    days = list(weekdays(start, date.today()))
    by_year: dict[int, list[str]] = {}
    ok = 0
    with cf.ThreadPoolExecutor(8) as ex:
        for d, rows in ex.map(one, days):
            if rows:
                ok += 1
                by_year.setdefault(d.year, []).extend(rows)
    for y, rows in by_year.items():
        with gzip.open(out / f"shvol_{y}.csv.gz", "wt") as f:
            f.write("date,symbol,short_volume,total_volume\n" + "\n".join(rows) + "\n")
    log(f"shvol: {ok} of {len(days)} weekdays downloaded, years {sorted(by_year)}")


# ---------------- short interest ----------------
def parse_rows(text: str) -> list[dict]:
    """FINRA answers JSON or CSV depending on the Accept header it honours."""
    text = text.strip()
    if not text:
        return []
    try:
        js = json.loads(text)
        return js if isinstance(js, list) else []
    except json.JSONDecodeError:
        import csv
        return list(csv.DictReader(io.StringIO(text)))


def si_api(start: date):
    base = "https://api.finra.org"
    r = get(f"{base}/partitions/group/otcMarket/name/consolidatedShortInterest")
    if r is None or r.status_code != 200:
        log(f"si api partitions: {None if r is None else r.status_code} {'' if r is None else r.text[:200]}")
        return None
    parts = sorted({p for blk in r.json().get("availablePartitions", []) for p in blk.get("partitions", [])})
    parts = [p for p in parts if p >= start.isoformat()]
    log(f"si api: {len(parts)} settlement dates from {parts[:1]} to {parts[-1:]}")
    rows = []
    for sd in parts:
        off = 0
        while True:
            body = {"limit": 5000, "offset": off,
                    "compareFilters": [{"compareType": "EQUAL", "fieldName": "settlementDate", "fieldValue": sd}]}
            try:
                rr = requests.post(f"{base}/data/group/otcMarket/name/consolidatedShortInterest", json=body,
                                   headers={**UA, "Accept": "application/json"}, timeout=120)
            except requests.RequestException as e:
                log(f"  si api {sd} offset {off}: {e}")
                break
            if rr.status_code != 200:
                log(f"  si api {sd}: {rr.status_code} {rr.text[:200]}")
                break
            data = parse_rows(rr.text)
            for x in data:
                rows.append((sd, x.get("symbolCode"), x.get("currentShortPositionQuantity"),
                             x.get("averageDailyVolumeQuantity"), x.get("daysToCoverQuantity"), x.get("marketClassCode")))
            if len(data) < 5000:
                break
            off += 5000
            time.sleep(0.5)
        time.sleep(0.5)
    return rows


def si_cdn(start: date):
    rows, hits = [], 0
    for d in weekdays(start, date.today()):
        if not (10 <= d.day <= 17 or d.day >= 25):
            continue
        r = get(f"https://cdn.finra.org/equity/otcmarket/biweekly/shrt{d:%Y%m%d}.csv")
        if r is None or r.status_code != 200 or "|" not in r.text[:500]:
            continue
        hits += 1
        lines = r.text.splitlines()
        head = [h.strip() for h in lines[0].split("|")]
        ix = {h: i for i, h in enumerate(head)}
        for line in lines[1:]:
            p = line.split("|")
            if len(p) < len(head):
                continue
            def g(*names):
                for nm in names:
                    if nm in ix:
                        return p[ix[nm]]
                return ""
            rows.append((d.isoformat(), g("symbolCode", "Symbol"), g("currentShortPositionQuantity", "Current Short"),
                         g("averageDailyVolumeQuantity", "Avg Daily Vol"), g("daysToCoverQuantity", "Days to Cover"),
                         g("marketClassCode", "Market Category")))
        time.sleep(0.2)
    log(f"si cdn: {hits} files, {len(rows)} rows")
    return rows


def si(out: Path, start: date):
    rows = si_api(start)
    src = "api"
    if not rows:
        rows, src = si_cdn(start), "cdn"
    if rows:
        with gzip.open(out / "short_interest.csv.gz", "wt") as f:
            f.write("settlement_date,symbol,short_interest,avg_daily_volume,days_to_cover,market\n")
            for r in rows:
                f.write(",".join("" if v is None else str(v).replace(",", " ") for v in r) + "\n")
    log(f"si: source {src}, {len(rows)} rows")


# ---------------- IBKR borrow file ----------------
def ibkr(out: Path):
    buf = None
    for host in ("ftp3.interactivebrokers.com", "ftp2.interactivebrokers.com"):
        try:
            ftp = ftplib.FTP(host, timeout=60)
            ftp.login("shortstock", "")
            b = io.BytesIO()
            ftp.retrbinary("RETR usa.txt", b.write)
            ftp.quit()
            buf = b
            break
        except Exception as e:  # noqa: BLE001
            log(f"ibkr ftp {host} failed: {e}")
    if buf is None:
        return
    text = buf.getvalue().decode("latin-1")
    lines = text.splitlines()
    stamp = lines[0].split("|")[1].replace(".", "-") if lines and lines[0].startswith("#BOF") else date.today().isoformat()
    head = None
    rows = []
    for line in lines:
        if line.startswith("#SYM"):
            head = [h.strip("#").lower() for h in line.split("|")]
            continue
        if line.startswith("#") or head is None:
            continue
        rows.append(line.replace(",", " ").replace("|", ","))
    with gzip.open(out / f"ibkr_borrow_{stamp}.csv.gz", "wt") as f:
        f.write(",".join(h for h in head if h is not None) + "\n" + "\n".join(rows) + "\n")
    log(f"ibkr: {len(rows)} rows, file date {stamp}, header {head}")


# ---------------- iborrowdesk history ----------------
def iborrowdesk(out: Path, symbols: list[str]):
    rows, ok, fails = [], 0, 0
    for i, s in enumerate(symbols):
        r = get(f"https://iborrowdesk.com/api/ticker/{s}")
        if r is None or r.status_code != 200:
            fails += 1
            if fails == 1 or fails % 50 == 0:
                log(f"iborrowdesk {s}: {None if r is None else r.status_code} {'' if r is None else r.text[:150]}")
            if fails >= 25 and ok == 0:
                log("iborrowdesk: giving up, no successes")
                break
            time.sleep(1.0)
            continue
        try:
            js = r.json()
        except json.JSONDecodeError:
            fails += 1
            continue
        ok += 1
        for x in js.get("daily", []) or []:
            rows.append(f"{s},{x.get('date')},{x.get('fee')},{x.get('rebate')},{x.get('available')}")
        time.sleep(1.0)
        if i % 100 == 0:
            log(f"iborrowdesk: {i} done, {ok} ok, {len(rows)} rows")
    if rows:
        with gzip.open(out / "iborrowdesk.csv.gz", "wt") as f:
            f.write("symbol,date,fee,rebate,available\n" + "\n".join(rows) + "\n")
    log(f"iborrowdesk: {ok} symbols ok, {fails} failed, {len(rows)} rows")


# ---------------- nightly incremental update ----------------
def merge_csv(path: Path, new_path: Path, key: list[str]):
    """Append rows of new_path to path (both csv.gz), dropping duplicates on key; path is created if missing."""
    import pandas as pd
    new = pd.read_csv(new_path, dtype=str)
    if path.exists():
        old = pd.read_csv(path, dtype=str)
        new = pd.concat([old, new]).drop_duplicates(key, keep="last")
    new.to_csv(path, index=False, compression="gzip")
    return len(new)


def ibkr_to_month(tmp: Path, store: Path, snap: str = "close"):
    """Fold today's IBKR borrow file into ibkr_borrow_<YYYY-MM>.csv.gz (date, snap, sym, feerate, rebaterate, available).
    snap is "open" (the ~09:35 New York pass) or "close" (the post-day run); rows written before 11 Dec have no
    snap and count as "close". Keyed on (date, snap, sym), so the open snapshot never overwrites the night one."""
    import pandas as pd
    for f in sorted(tmp.glob("ibkr_borrow_*.csv.gz")):
        day = f.name[len("ibkr_borrow_"):len("ibkr_borrow_") + 10]
        df = pd.read_csv(f, dtype=str)
        keep = [c for c in ("sym", "feerate", "rebaterate", "available") if c in df.columns]
        df = df[keep].assign(date=day, snap=snap)
        out = tmp / f"_m_{day[:7]}.csv.gz"
        df.to_csv(out, index=False, compression="gzip")
        path = store / f"ibkr_borrow_{day[:7]}.csv.gz"
        if path.exists():   # back-fill snap on rows from before 11 Dec so the key is complete
            old = pd.read_csv(path, dtype=str)
            if "snap" not in old.columns or old.snap.isna().any():
                old["snap"] = old.get("snap", pd.Series(index=old.index, dtype=str)).fillna("close")
                old.to_csv(path, index=False, compression="gzip")
        n = merge_csv(path, out, ["date", "snap", "sym"])
        log(f"ibkr month file {day[:7]}: {n} rows")


def update(store: Path, parts: set[str], snap: str = "close"):
    """Add only what is new since the last run to the files already in store (research-data finra/)."""
    import pandas as pd
    tmp = store.parent / "_finra_new"
    tmp.mkdir(exist_ok=True)
    if "ibkr" in parts:
        try:
            ibkr(tmp)
            ibkr_to_month(tmp, store, snap)
        except Exception as e:  # noqa: BLE001
            log(f"ibkr update failed: {e}")
    if "shvol" in parts:
        try:
            files = sorted(store.glob("shvol_*.csv.gz"))
            last = pd.read_csv(files[-1], usecols=["date"]).date.max() if files else 20170101
            start = (pd.Timestamp(str(int(last))) + pd.Timedelta(days=1)).date()
            shvol(tmp, start)
            for f in sorted(tmp.glob("shvol_*.csv.gz")):
                n = merge_csv(store / f.name, f, ["date", "symbol"])
                log(f"shvol {f.name}: {n} rows")
        except Exception as e:  # noqa: BLE001
            log(f"shvol update failed: {e}")
    if "shortint" in parts:
        try:
            f = store / "short_interest.csv.gz"
            last = pd.read_csv(f, usecols=["settlement_date"]).settlement_date.max() if f.exists() else "2017-01-01"
            si(tmp, (pd.Timestamp(last) + pd.Timedelta(days=1)).date())
            if (tmp / "short_interest.csv.gz").exists():
                n = merge_csv(f, tmp / "short_interest.csv.gz", ["settlement_date", "symbol"])
                log(f"short interest: {n} rows")
        except Exception as e:  # noqa: BLE001
            log(f"shortint update failed: {e}")
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    with open(store / "finra_log.txt", "a") as fh:
        fh.write("\n".join(LOG) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out_finra")
    ap.add_argument("--parts", default="shvol,shortint,ibkr,iborrowdesk")
    ap.add_argument("--from", dest="start", default="2017-01-01")
    ap.add_argument("--symbols", default="research/movers/borrow_symbols.txt")
    ap.add_argument("--update", default="", help="folder holding the existing files: add only new days to them")
    ap.add_argument("--snap", default="close", choices=["open", "close"], help="IBKR borrow snapshot label (open = ~09:35 NY pass)")
    a = ap.parse_args()
    if a.update:
        update(Path(a.update), {p.strip() for p in a.parts.split(",")}, a.snap)
        return
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    start = date.fromisoformat(a.start)
    parts = {p.strip() for p in a.parts.split(",")}
    # quick ones first so a slow part can't starve them
    syms = [s.strip() for s in Path(a.symbols).read_text().split() if s.strip()] if Path(a.symbols).exists() else []
    jobs = [("ibkr", lambda: ibkr(out)), ("shortint", lambda: si(out, start)), ("shvol", lambda: shvol(out, start)),
            ("iborrowdesk", lambda: iborrowdesk(out, syms))]
    for name, fn in jobs:
        if name in parts:
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                log(f"{name} failed: {type(e).__name__}: {e}")
    (out / "finra_log.txt").write_text("\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
