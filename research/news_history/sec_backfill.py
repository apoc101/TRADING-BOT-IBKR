"""Download SEC history for the news lab backfill. Runs on GitHub Actions (sec.gov is blocked from the
cloud sessions); see .github/workflows/research-backfill.yml and docs/news-lab.md.

Writes compact gzip CSVs into an output folder:
- tickers.csv.gz        cik, ticker, name (today's mapping: names of delisted companies are missing)
- sec_8k.csv.gz          one row per 8-K: cik, ticker, accepted (New York time), filing_date, items, accession
- insider.csv.gz         open-market insider buys (P) and sells (S), grouped per stock, filing day and side
- shares.csv.gz          shares outstanding as reported (dei:EntityCommonStockSharesOutstanding), for market caps

Usage: python research/news_history/sec_backfill.py --out out --from-year 2015
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
import os
import time
import zipfile
from pathlib import Path

import requests

# SEC fair-access policy: say who you are, with a real contact address. It answers 403 to a made-up one
# (seen 4 Dec 2026 with noreply@github.com), so the workflow passes the repo secret SEC_USER_AGENT,
# e.g. "Your Name you@example.com".
UA = {"User-Agent": os.environ.get("SEC_USER_AGENT") or "tradebot-research/1.0 (personal research; noreply@github.com)",
      "Accept-Encoding": "gzip, deflate"}
SEC = "https://www.sec.gov"


def get(url: str, stream: bool = False, tries: int = 6) -> requests.Response:
    for i in range(tries):
        try:
            r = requests.get(url, headers=UA, timeout=120, stream=stream)
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                r.raise_for_status()
            print(f"  {url} -> {r.status_code}, retry", flush=True)
        except requests.RequestException as e:
            if "404" in str(e):
                raise
            print(f"  {url} -> {e}, retry", flush=True)
        time.sleep(2 ** i)
    raise RuntimeError(f"gave up on {url}")


def download(url: str, dest: Path) -> Path:
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    with get(url, stream=True) as r, open(dest, "wb") as fh:
        for chunk in r.iter_content(1 << 20):
            fh.write(chunk)
    print(f"  downloaded {dest.name}: {dest.stat().st_size / 1e6:.0f} MB", flush=True)
    return dest


def writer(path: Path, cols: list[str]):
    fh = gzip.open(path, "wt", newline="")
    w = csv.writer(fh)
    w.writerow(cols)
    return fh, w


def tickers(out: Path) -> dict[int, str]:
    js = get(f"{SEC}/files/company_tickers.json").json()
    m = {}
    fh, w = writer(out / "tickers.csv.gz", ["cik", "ticker", "name"])
    for v in js.values():
        cik, t = int(v["cik_str"]), str(v["ticker"]).upper()
        m.setdefault(cik, t)                                   # first listed ticker = the main class
        w.writerow([cik, t, v.get("title", "")])
    fh.close()
    print(f"tickers: {len(m)} companies", flush=True)
    return m


def eight_ks(out: Path, work: Path, cik_ticker: dict[int, str], from_year: int) -> None:
    z = zipfile.ZipFile(download(f"{SEC}/Archives/edgar/daily-index/bulkdata/submissions.zip", work / "submissions.zip"))
    fh, w = writer(out / "sec_8k.csv.gz", ["cik", "ticker", "accepted", "filing_date", "items", "form", "accession"])
    n = 0
    for name in z.namelist():
        if not name.startswith("CIK"):
            continue
        cik = int(name[3:13])
        t = cik_ticker.get(cik)
        if not t:
            continue
        js = json.loads(z.read(name))
        f = js.get("filings", {}).get("recent", js)          # main file nests under filings.recent; extra pages are flat
        forms = f.get("form") or []
        for i, form in enumerate(forms):
            if form not in ("8-K", "8-K/A"):
                continue
            fd = f["filingDate"][i]
            if int(fd[:4]) < from_year:
                continue
            # EDGAR's acceptanceDateTime is UTC (Apple's 16:30 New York results 8-Ks show 20:30 in summer, 21:30 in winter);
            # the Z is stripped, so readers must treat the column as UTC
            acc = (f.get("acceptanceDateTime") or [""] * len(forms))[i].replace("Z", "").replace(".000", "")
            w.writerow([cik, t, acc, fd, (f.get("items") or [""] * len(forms))[i], form, f["accessionNumber"][i]])
            n += 1
    fh.close()
    print(f"8-K: {n} filings", flush=True)


def insider(out: Path, work: Path, cik_ticker: dict[int, str], from_year: int, to_year: int) -> dict[int, str]:
    """Open-market buys and sells (codes P and S, non-derivative) grouped per issuer, filing day and side."""
    groups: dict[tuple, dict] = {}
    old: dict[int, tuple[str, str]] = {}                      # delisted issuers: CIK -> (latest filing date, symbol then)
    for y in range(from_year, to_year + 1):
        for q in range(1, 5):
            url = f"{SEC}/files/structureddata/data/insider-transactions-data-sets/{y}q{q}_form345.zip"
            try:
                zp = download(url, work / f"{y}q{q}_form345.zip")
            except Exception as e:  # noqa: BLE001 - a quarter not published yet
                print(f"  skip {y}q{q}: {e}", flush=True)
                continue
            z = zipfile.ZipFile(zp)

            def rows(fname):
                with z.open(fname) as fh:
                    yield from csv.DictReader(io.TextIOWrapper(fh, "utf-8", errors="replace"), delimiter="\t")

            sub = {}
            for r in rows("SUBMISSION.tsv"):
                if r.get("DOCUMENT_TYPE") not in ("4", "4/A"):
                    continue
                try:
                    cik = int(r["ISSUERCIK"])
                except (ValueError, TypeError):
                    continue
                sym = (r.get("ISSUERTRADINGSYMBOL") or "").upper().strip()
                t = cik_ticker.get(cik) or sym
                if sym and cik not in cik_ticker:
                    fd0 = _date(r.get("FILING_DATE")) or ""
                    if fd0 >= old.get(cik, ("", ""))[0]:
                        old[cik] = (fd0, sym)
                if t:
                    sub[r["ACCESSION_NUMBER"]] = (cik, t, r["FILING_DATE"], (r.get("AFF10B5ONE") or "").strip())
            roles = {}
            for r in rows("REPORTINGOWNER.tsv"):
                a = r["ACCESSION_NUMBER"]
                if a in sub:
                    rel, title = (r.get("RPTOWNER_RELATIONSHIP") or "").lower(), (r.get("RPTOWNER_TITLE") or "").lower()
                    x = roles.setdefault(a, set())
                    if "director" in rel:
                        x.add("director")
                    if "officer" in rel:
                        x.add("officer")
                    if "tenpercent" in rel.replace(" ", "") or "10%" in rel:
                        x.add("ten_pct")
                    if "chief executive" in title or "ceo" in title.split():
                        x.add("ceo")
                    if "chief financial" in title or "cfo" in title.split():
                        x.add("cfo")
            n = 0
            for r in rows("NONDERIV_TRANS.tsv"):
                a = r["ACCESSION_NUMBER"]
                code = (r.get("TRANS_CODE") or "").strip()
                if a not in sub or code not in ("P", "S"):
                    continue
                try:
                    sh, px = float(r.get("TRANS_SHARES") or 0), float(r.get("TRANS_PRICEPERSHARE") or 0)
                except ValueError:
                    continue
                cik, t, fdate, plan = sub[a]
                fd = _date(fdate)
                if not fd:
                    continue
                g = groups.setdefault((t, fd, code), dict(cik=cik, filings=set(), value=0.0, shares=0.0, roles=set(), plan=set()))
                g["filings"].add(a)
                g["value"] += sh * px
                g["shares"] += sh
                g["roles"] |= roles.get(a, set())
                if plan:
                    g["plan"].add(plan)
                n += 1
            print(f"  {y}q{q}: {len(sub)} Form 4s, {n} open-market rows", flush=True)
            zp.unlink()                                       # keep the runner's disk free
    fh, w = writer(out / "insider.csv.gz", ["ticker", "cik", "filing_date", "side", "filings", "value_usd", "shares", "roles", "plan_10b5_1"])
    for (t, fd, code), g in sorted(groups.items()):
        w.writerow([t, g["cik"], fd, "buy" if code == "P" else "sell", len(g["filings"]), round(g["value"]), round(g["shares"]),
                    "|".join(sorted(g["roles"])), "|".join(sorted(g["plan"]))])
    fh.close()
    print(f"insider: {len(groups)} grouped events", flush=True)
    fh, w = writer(out / "tickers_old.csv.gz", ["cik", "ticker", "last_seen"])
    for cik, (fd, sym) in sorted(old.items()):
        w.writerow([cik, sym, fd])
    fh.close()
    print(f"delisted or renamed issuers found in Form 4s: {len(old)}", flush=True)
    return {cik: sym for cik, (fd, sym) in old.items()}


def _date(s: str) -> str | None:
    """SEC data sets write dates as 31-JAN-2024 or 2024-01-31."""
    s = (s or "").strip()
    for fmt in ("%d-%b-%Y", "%Y-%m-%d"):
        try:
            return time.strftime("%Y-%m-%d", time.strptime(s.title() if "-" in s and s[3:6].isalpha() else s, fmt))
        except ValueError:
            continue
    return None


def shares(out: Path, work: Path, cik_ticker: dict[int, str], from_year: int) -> None:
    z = zipfile.ZipFile(download(f"{SEC}/Archives/edgar/daily-index/xbrl/companyfacts.zip", work / "companyfacts.zip"))
    fh, w = writer(out / "shares.csv.gz", ["cik", "ticker", "as_of", "filed", "shares"])
    n = 0
    for name in z.namelist():
        try:
            cik = int(name[3:13])
        except ValueError:
            continue
        t = cik_ticker.get(cik)
        if not t:
            continue
        js = json.loads(z.read(name))
        units = js.get("facts", {}).get("dei", {}).get("EntityCommonStockSharesOutstanding", {}).get("units", {}).get("shares", [])
        seen = set()
        for u in units:
            if not u.get("filed") or int(u["filed"][:4]) < from_year - 1 or (u.get("end"), u["filed"]) in seen:
                continue
            seen.add((u.get("end"), u["filed"]))
            w.writerow([cik, t, u.get("end"), u["filed"], int(u["val"])])
            n += 1
    fh.close()
    print(f"shares: {n} rows", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default="work")
    ap.add_argument("--from-year", type=int, default=2015)
    ap.add_argument("--to-year", type=int, default=time.gmtime().tm_year)
    ap.add_argument("--only", default="8k,insider,shares")
    a = ap.parse_args()
    out, work = Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    m = tickers(out)
    only = set(a.only.split(","))
    if "insider" in only:
        # first, so its symbols for since-delisted issuers can be used below (cuts survivorship bias)
        m = {**insider(out, work, m, a.from_year, a.to_year), **m}
    if "8k" in only:
        eight_ks(out, work, m, a.from_year)
        (work / "submissions.zip").unlink(missing_ok=True)
    if "shares" in only:
        shares(out, work, m, a.from_year)
        (work / "companyfacts.zip").unlink(missing_ok=True)
    (out / "manifest.json").write_text(json.dumps(dict(made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), from_year=a.from_year,
                                                       files={p.name: p.stat().st_size for p in out.iterdir()}), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
