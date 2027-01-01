"""Delivery-failure data for the research loop (20 Dec 2026). Runs in GitHub Actions through
.github/workflows/research-backfill.yml (parts "ftd" and "threshold") because sec.gov, nasdaqtrader.com and nyse.com
are not reachable from the cloud sessions. Output goes to branch research-data, folder fails/:

  ftd        SEC fails-to-deliver files (two a month). fails/ftd_<year>.csv.gz: settle_date, symbol, fails, price,
             known. `fails` is the balance of shares not delivered on that settlement date (rows under MIN_FAILS
             dropped). `known` is a cautious first date the row could be used: the SEC posts days 1-15 at about the end
             of the month and days 16-31 at about the 15th of the next month, with no promise, so we use the 5th and
             the 22nd of the next month. Also fails/cusip_ticker.csv.gz (cusip, symbol, first_seen, last_seen), a free
             CUSIP-to-ticker map for later work on fund holdings.
  threshold  The exchanges' daily Regulation SHO threshold lists (stocks with 10,000+ shares and 0.5% of the share
             count undelivered for 5 settlement days in a row). Published each evening, so a row is known that night.
             fails/threshold.csv.gz: date, symbol, market (nasdaq, nyse, american, arca).

A log of what worked goes to fails/fails_log.txt. Every source is best effort: a missing day is logged, not fatal.
The first run (21 Dec 2026) got the SEC files in 4 minutes, then an exchange source went silent and the job ran into
its 3-hour limit with nothing saved. Since then: 20-second requests, a source is dropped after 40 misses in a row,
the lists stop at a 40-minute budget, and the workflow step is capped so the save step always runs.
Usage: python research/news_history/fails_backfill.py --out out_fails --parts ftd,threshold --from-year 2017
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import io
import re
import sys
import time
import zipfile
from datetime import date, timedelta
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sec_backfill import SEC, get as sec_get, writer  # noqa: E402

MIN_FAILS = 10_000                      # the threshold rule's own floor; smaller balances are noise for our purpose
FTD_PATHS = ("files/data/fails-deliver-data", "files/data/frequently-requested-foia-document-fails-deliver-data")
NASDAQ_TH = "https://www.nasdaqtrader.com/dynamic/symdir/regsho/nasdaqth{d:%Y%m%d}.txt"
NYSE_TH = "https://www.nyse.com/api/regulatory/threshold-securities/download"
NYSE_MARKETS = {"nyse": "NYSE", "american": "NYSE American", "arca": "NYSE Arca"}
UA = {"User-Agent": "research-backfill/1.0 (private research)", "Accept": "text/plain, */*"}
GIVE_UP = 40                            # requests in a row with no usable list before a source is dropped
SYM = re.compile(r"^[A-Z][A-Z0-9.\-]{0,7}$")
LOG: list[str] = []


def log(msg: str) -> None:
    print(msg, flush=True)
    LOG.append(msg)


# ---------------- SEC fails to deliver ----------------
def ftd_known(year: int, month: int, half: str) -> str:
    """Cautious first usable date for a half-month file (see the module note)."""
    ny, nm = (year + 1, 1) if month == 12 else (year, month + 1)
    return date(ny, nm, 5 if half == "a" else 22).isoformat()


def parse_ftd(text: str, known: str, cusips: dict[str, list[str]]) -> list[list]:
    rows = []
    for line in text.splitlines():
        p = line.split("|")
        if len(p) < 6 or not p[0].isdigit() or len(p[0]) != 8:
            continue                                            # header, trailer and broken lines
        sym = p[2].strip().upper()
        if not SYM.match(sym):
            continue
        d = f"{p[0][:4]}-{p[0][4:6]}-{p[0][6:]}"
        seen = cusips.setdefault(p[1].strip() + "|" + sym, [d, d])
        seen[0], seen[1] = min(seen[0], d), max(seen[1], d)
        try:
            q = int(float(p[3]))
        except ValueError:
            continue
        if q < MIN_FAILS:
            continue
        try:
            px = f"{float(p[5]):.4f}"
        except ValueError:
            px = ""
        rows.append([d, sym, q, px, known])
    return rows


def ftd_file(year: int, month: int, half: str) -> str | None:
    for path in FTD_PATHS:
        try:
            r = sec_get(f"{SEC}/{path}/cnsfails{year}{month:02d}{half}.zip", tries=4)
        except Exception as e:  # noqa: BLE001  (404 = not posted under this folder)
            if "404" not in str(e):
                log(f"  ftd {year}-{month:02d}{half}: {type(e).__name__}: {e}")
            continue
        z = zipfile.ZipFile(io.BytesIO(r.content))
        return z.read(z.namelist()[0]).decode("latin-1")
    return None


def ftd(out: Path, from_year: int) -> None:
    today, cusips, total, missing = date.today(), {}, 0, []
    for year in range(from_year, today.year + 1):
        rows = []
        for month in range(1, 13):
            for half in "ab":
                if date(year, month, 1 if half == "a" else 16) > today:
                    continue
                text = ftd_file(year, month, half)
                time.sleep(0.2)
                if text is None:
                    missing.append(f"{year}-{month:02d}{half}")
                    continue
                rows += parse_ftd(text, ftd_known(year, month, half), cusips)
        if rows:
            fh, w = writer(out / f"ftd_{year}.csv.gz", ["settle_date", "symbol", "fails", "price", "known"])
            w.writerows(sorted(rows))
            fh.close()
        total += len(rows)
        log(f"ftd {year}: {len(rows)} rows of {MIN_FAILS}+ shares")
    fh, w = writer(out / "cusip_ticker.csv.gz", ["cusip", "symbol", "first_seen", "last_seen"])
    w.writerows(sorted(k.split("|") + v for k, v in cusips.items()))
    fh.close()
    log(f"ftd: {total} rows, {len(cusips)} cusip-ticker pairs; files not found: {missing[-12:] if missing else 'none'}"
        f"{' (and earlier)' if len(missing) > 12 else ''}")


# ---------------- Reg SHO threshold lists ----------------
def parse_threshold(text: str) -> list[str]:
    """Symbols in one day's list. Nasdaq: Symbol|Name|Market Category|Reg SHO Threshold Flag|Rule 3210|Filler, then a
    time stamp line. NYSE: the same idea, pipe or comma separated; the layout is checked from the logged sample."""
    out = []
    for line in text.splitlines():
        p = [x.strip() for x in (line.split("|") if "|" in line else line.split(","))]
        if len(p) < 2 or p[0].lower() == "symbol":
            continue
        if len(p) >= 4 and p[3] in ("Y", "N") and p[3] != "Y":
            continue                                            # Nasdaq lists Rule 3210-only names with flag N
        s = p[0].upper().replace(" ", ".")
        if SYM.match(s):
            out.append(s)
    return out


def _fetch(url: str, params: dict | None = None) -> str | None:
    for i in range(2):
        try:
            r = requests.get(url, headers=UA, params=params, timeout=20)
        except requests.RequestException:
            time.sleep(1 + i)
            continue
        if r.status_code == 200:
            return r.text
        if r.status_code in (400, 401, 403, 404):
            return None
        time.sleep(2 * (i + 1))
    return None


def threshold(out: Path, from_year: int, budget_min: float = 40.0) -> None:
    """Newest days first, one source at a time, so a slow or blocking source costs minutes, not the run: a source is
    dropped after GIVE_UP requests in a row with no usable file, and everything stops at the time budget."""
    days = [d for d in (date(from_year, 1, 1) + timedelta(days=i) for i in range((date.today() - date(from_year, 1, 1)).days + 1))
            if d.weekday() < 5][::-1]
    t_end = time.time() + budget_min * 60
    rows: list[tuple[str, str, str]] = []

    def nasdaq(d):
        return _fetch(NASDAQ_TH.format(d=d))

    def nyse(mk):
        return lambda d: _fetch(NYSE_TH, {"selectedDate": f"{d:%d-%b-%Y}", "market": NYSE_MARKETS[mk]})

    for mk, fn in [("nasdaq", nasdaq)] + [(mk, nyse(mk)) for mk in NYSE_MARKETS]:
        hits: dict[int, int] = {}
        sample, misses, asked, why = "NONE", 0, 0, "all days asked"
        with cf.ThreadPoolExecutor(4) as ex:
            for i in range(0, len(days), 40):
                if time.time() > t_end:
                    why = "time budget reached"
                    break
                if misses >= GIVE_UP:
                    why = f"{GIVE_UP} requests in a row gave no usable file"
                    break
                chunk = days[i:i + 40]
                for d, text in zip(chunk, ex.map(fn, chunk)):
                    asked += 1
                    if not text or not text.lstrip()[:6].lower().startswith("symbol"):
                        misses += 1                              # holidays are a handful; a blocked source is every day
                        continue
                    syms = parse_threshold(text)                 # a real list can be empty (header only)
                    misses = 0
                    hits[d.year] = hits.get(d.year, 0) + 1
                    if sample == "NONE":
                        sample = text[:300].replace("\r", "").replace("\n", " // ")
                    rows += [(d.isoformat(), s, mk) for s in syms]
        log(f"threshold {mk}: asked {asked} of {len(days)} days ({why}); days with a list by year "
            f"{dict(sorted(hits.items()))}; sample: {sample}")
        fh, w = writer(out / "threshold.csv.gz", ["date", "symbol", "market"])    # rewritten after each source
        w.writerows(sorted(set(rows)))
        fh.close()
        (out / "fails_log.txt").write_text("\n".join(LOG) + "\n")
    log(f"threshold: {len(set(rows))} rows")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out_fails")
    ap.add_argument("--parts", default="ftd,threshold")
    ap.add_argument("--from-year", type=int, default=2017)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    parts = {p.strip() for p in a.parts.split(",")}
    for name, fn in (("ftd", ftd), ("threshold", threshold)):
        if name in parts:
            try:
                fn(out, a.from_year)
            except Exception as e:  # noqa: BLE001
                log(f"{name} FAILED: {type(e).__name__}: {e}")
    (out / "fails_log.txt").write_text("\n".join(LOG) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
