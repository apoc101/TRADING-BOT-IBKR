"""Research data upgrade (James, 12 Dec 2026): company fundamentals, sector codes and S&P 500 membership history.

Runs on GitHub Actions (sec.gov and Wikipedia are not reachable from the cloud sessions); see
.github/workflows/research-backfill.yml, parts "facts", "sic" and "sp500". Output goes to branch research-data:

- sec/facts/<concept>.csv.gz   point-in-time XBRL facts from 10-K/10-Q/20-F/40-F filings: one row per company, concept and
                               period, the FIRST filed value only (later restatements would leak hindsight).
                               Columns: cik, ticker, form, fy, fp, start, end, filed, val. Flows keep quarterly
                               (75-105 day) and annual (340-390 day) periods only; balances (instants) keep every end.
- sec/sic.csv.gz               cik, ticker, tickers, name, sic, sic_desc, exchanges, entity_type, state_inc, fye
                               (today's values; SIC codes rarely change)
- index/sp500_changes.csv      date, added, removed, reason (Wikipedia's change table)
- index/sp500_members.csv      ticker, start, end: membership spells rebuilt backwards from today's list and the changes

Usage: python research/news_history/fundamentals_backfill.py --out out --parts facts,sic,sp500 [--old-tickers old.csv.gz]
"""
from __future__ import annotations

import argparse
import csv
import gzip
import io
import json
import sys
import time
import zipfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sec_backfill import SEC, download, get, tickers, writer  # noqa: E402

# (taxonomy, concept, unit, kind): kind "flow" = has a start date (income/cash flow), "stock" = balance at a date
CONCEPTS = [
    ("us-gaap", "Revenues", "USD", "flow"),
    ("us-gaap", "RevenueFromContractWithCustomerExcludingAssessedTax", "USD", "flow"),
    ("us-gaap", "SalesRevenueNet", "USD", "flow"),
    ("us-gaap", "GrossProfit", "USD", "flow"),
    ("us-gaap", "OperatingIncomeLoss", "USD", "flow"),
    ("us-gaap", "NetIncomeLoss", "USD", "flow"),
    ("us-gaap", "ResearchAndDevelopmentExpense", "USD", "flow"),
    ("us-gaap", "InterestExpense", "USD", "flow"),
    ("us-gaap", "NetCashProvidedByUsedInOperatingActivities", "USD", "flow"),
    ("us-gaap", "PaymentsToAcquirePropertyPlantAndEquipment", "USD", "flow"),
    ("us-gaap", "PaymentsForRepurchaseOfCommonStock", "USD", "flow"),
    ("us-gaap", "ProceedsFromIssuanceOfCommonStock", "USD", "flow"),
    ("us-gaap", "PaymentsOfDividends", "USD", "flow"),
    ("us-gaap", "EarningsPerShareDiluted", "USD/shares", "flow"),
    ("us-gaap", "WeightedAverageNumberOfDilutedSharesOutstanding", "shares", "flow"),
    ("us-gaap", "Assets", "USD", "stock"),
    ("us-gaap", "AssetsCurrent", "USD", "stock"),
    ("us-gaap", "Liabilities", "USD", "stock"),
    ("us-gaap", "LiabilitiesCurrent", "USD", "stock"),
    ("us-gaap", "StockholdersEquity", "USD", "stock"),
    ("us-gaap", "CashAndCashEquivalentsAtCarryingValue", "USD", "stock"),
    ("us-gaap", "LongTermDebt", "USD", "stock"),
    ("us-gaap", "LongTermDebtNoncurrent", "USD", "stock"),
    ("us-gaap", "InventoryNet", "USD", "stock"),
    ("us-gaap", "AccountsReceivableNetCurrent", "USD", "stock"),
    # added 18 Dec 2026 (research loop: tax, deferred revenue, costs, deals, pay in stock, order book)
    ("us-gaap", "IncomeTaxExpenseBenefit", "USD", "flow"),
    ("us-gaap", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "USD", "flow"),
    ("us-gaap", "IncomeTaxesPaidNet", "USD", "flow"),
    ("us-gaap", "SellingGeneralAndAdministrativeExpense", "USD", "flow"),
    ("us-gaap", "OperatingExpenses", "USD", "flow"),
    ("us-gaap", "CostOfRevenue", "USD", "flow"),
    ("us-gaap", "CostOfGoodsAndServicesSold", "USD", "flow"),
    ("us-gaap", "ShareBasedCompensation", "USD", "flow"),
    ("us-gaap", "DepreciationDepletionAndAmortization", "USD", "flow"),
    ("us-gaap", "PaymentsToAcquireBusinessesNetOfCashAcquired", "USD", "flow"),
    ("us-gaap", "EarningsPerShareBasic", "USD/shares", "flow"),
    ("us-gaap", "CommonStockDividendsPerShareDeclared", "USD/shares", "flow"),
    ("us-gaap", "ContractWithCustomerLiabilityCurrent", "USD", "stock"),
    ("us-gaap", "ContractWithCustomerLiability", "USD", "stock"),
    ("us-gaap", "DeferredRevenueCurrent", "USD", "stock"),
    ("us-gaap", "DeferredRevenue", "USD", "stock"),
    ("us-gaap", "RevenueRemainingPerformanceObligation", "USD", "stock"),
    ("us-gaap", "Goodwill", "USD", "stock"),
    ("us-gaap", "IntangibleAssetsNetExcludingGoodwill", "USD", "stock"),
    ("us-gaap", "PropertyPlantAndEquipmentNet", "USD", "stock"),
    ("us-gaap", "AccountsPayableCurrent", "USD", "stock"),
    ("us-gaap", "LongTermDebtCurrent", "USD", "stock"),
    ("dei", "EntityCommonStockSharesOutstanding", "shares", "stock"),
    ("dei", "EntityPublicFloat", "USD", "stock"),
]
FORMS = {"10-K", "10-Q", "10-K/A", "10-Q/A", "20-F", "40-F", "10-KT", "10-QT"}
COLS = ["cik", "ticker", "form", "fy", "fp", "start", "end", "filed", "val"]


def _days(a: str, b: str) -> int:
    return (date.fromisoformat(b) - date.fromisoformat(a)).days


def _old_tickers(path: str | None) -> dict[int, str]:
    """cik -> last ticker of issuers that left the exchange (sec/tickers_old.csv.gz from the insider backfill)."""
    if not path or not Path(path).exists():
        return {}
    out = {}
    with gzip.open(path, "rt") as fh:
        for r in csv.DictReader(fh):
            try:
                out[int(r["cik"])] = r.get("ticker") or r.get("symbol") or ""
            except (KeyError, ValueError):
                continue
    return out


def facts(out: Path, work: Path, cik_ticker: dict[int, str], from_year: int) -> None:
    z = zipfile.ZipFile(download(f"{SEC}/Archives/edgar/daily-index/xbrl/companyfacts.zip", work / "companyfacts.zip"))
    d = out / "facts"
    d.mkdir(parents=True, exist_ok=True)
    files = {c: writer(d / f"{c}.csv.gz", COLS) for _, c, _, _ in CONCEPTS}
    counts = {c: 0 for c in files}
    n_co = 0
    for name in z.namelist():
        try:
            cik = int(name[3:13])
        except ValueError:
            continue
        t = cik_ticker.get(cik)
        if t is None:
            continue
        js = json.loads(z.read(name))
        allf = js.get("facts", {})
        hit = False
        for tax, concept, unit, kind in CONCEPTS:
            rows = allf.get(tax, {}).get(concept, {}).get("units", {}).get(unit, [])
            first: dict[tuple, dict] = {}
            for u in rows:
                filed, end = u.get("filed"), u.get("end")
                if not filed or not end or int(filed[:4]) < from_year - 1:
                    continue
                if tax == "us-gaap" and u.get("form") not in FORMS:
                    continue
                start = u.get("start") or ""
                if kind == "flow":
                    if not start:
                        continue
                    span = _days(start, end)
                    if not (75 <= span <= 105 or 340 <= span <= 390):
                        continue
                key = (start, end)
                if key not in first or filed < first[key]["filed"]:
                    first[key] = u
            fh, w = files[concept]
            for (start, end), u in sorted(first.items(), key=lambda kv: kv[1]["filed"]):
                w.writerow([cik, t, u.get("form", ""), u.get("fy", ""), u.get("fp", ""), start, end, u["filed"], u["val"]])
                counts[concept] += 1
                hit = True
        n_co += hit
    for fh, _ in files.values():
        fh.close()
    print(f"facts: {n_co} companies; rows per concept: {json.dumps(counts)}", flush=True)


def sic(out: Path, work: Path, cik_ticker: dict[int, str]) -> None:
    z = zipfile.ZipFile(download(f"{SEC}/Archives/edgar/daily-index/bulkdata/submissions.zip", work / "submissions.zip"))
    fh, w = writer(out / "sic.csv.gz", ["cik", "ticker", "tickers", "name", "sic", "sic_desc", "exchanges",
                                        "entity_type", "state_inc", "fye"])
    n = 0
    for name in z.namelist():
        if not name.startswith("CIK") or "-submissions-" in name:
            continue
        try:
            cik = int(name[3:13])
        except ValueError:
            continue
        js = json.loads(z.read(name))
        if not js.get("sic") or (cik not in cik_ticker and not js.get("tickers")):
            continue
        w.writerow([cik, cik_ticker.get(cik, ""), "|".join(js.get("tickers") or []), js.get("name", ""), js.get("sic"),
                    js.get("sicDescription", ""), "|".join(x or "" for x in (js.get("exchanges") or [])),
                    js.get("entityType", ""), js.get("stateOfIncorporation", ""), js.get("fiscalYearEnd", "")])
        n += 1
    fh.close()
    print(f"sic: {n} companies", flush=True)


def sp500_snapshots(out: Path) -> None:
    """S&P 500 membership from the public dataset github.com/fja05680/sp500 ("S&P 500 Historical Components &
    Changes" CSV: one row per change date with the full member list), rebuilt into spells. Preferred over Wikipedia
    because it lists every member on every change date back to 1996."""
    import requests
    ls = requests.get("https://api.github.com/repos/fja05680/sp500/contents", timeout=60).json()
    import re
    from datetime import datetime

    def stamp(n):                                   # newest dated file wins: "...Changes(MM-DD-YYYY).csv"
        m = re.search(r"\((\d{2})-(\d{2})-(\d{4})\)", n)
        return datetime(int(m[3]), int(m[1]), int(m[2])) if m else datetime(1900, 1, 1)
    names = [x["name"] for x in ls if x["name"].startswith("S&P 500 Historical Components") and x["name"].endswith(".csv")]
    name = max(names, key=stamp)
    raw = requests.get("https://raw.githubusercontent.com/fja05680/sp500/master/" + requests.utils.quote(name), timeout=120).text
    rows = []
    for r in csv.DictReader(io.StringIO(raw)):
        d = r.get("date") or r.get("Date")
        ts = {t.strip().upper().replace(".", "-") for t in (r.get("tickers") or r.get("Tickers") or "").split(",") if t.strip()}
        if d and ts:
            rows.append((d[:10], ts))
    rows.sort()
    spells, open_ = [], {}
    prev: set = set()
    for d, ts in rows:
        for t in ts - prev:
            open_[t] = d
        for t in prev - ts:
            spells.append((t, open_.pop(t, ""), d))
        prev = ts
    spells += [(t, s, "") for t, s in open_.items()]
    idx = out.parent / "index"
    idx.mkdir(parents=True, exist_ok=True)
    with open(idx / "sp500_members.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["ticker", "start", "end"]); w.writerows(sorted(spells))
    (idx / "sp500_source.txt").write_text(f"github.com/fja05680/sp500 {name}; {len(rows)} snapshot dates {rows[0][0]}..{rows[-1][0]}\n")
    print(f"sp500: {name}: {len(rows)} dates {rows[0][0]}..{rows[-1][0]}, {len(prev)} members now, {len(spells)} spells", flush=True)


def sp500(out: Path) -> None:
    """Today's S&P 500 list and its change history from Wikipedia, rebuilt into membership spells (fallback)."""
    import pandas as pd

    html = get("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies").text
    tabs = pd.read_html(io.StringIO(html))
    print("sp500 wikipedia tables:", [list(map(str, t.columns))[:6] for t in tabs], flush=True)

    def flat(df):
        df = df.copy()
        df.columns = ["_".join(str(x) for x in c if not str(x).startswith("Unnamed")).strip("_") if isinstance(c, tuple)
                      else str(c) for c in df.columns]
        return df

    tabs = [flat(t) for t in tabs]
    # today's list: the table with a Symbol column; changes: the table with Added and Removed columns (the page has
    # other small tables, so don't rely on position)
    now = next(t for t in tabs if any(c.lower() == "symbol" for c in t.columns))
    sym = next(c for c in now.columns if c.lower() == "symbol")
    cur = set(now[sym].astype(str).str.replace(".", "-", regex=False).str.upper())
    ch = next(t for t in tabs if any("added" in c.lower() for c in t.columns) and any("removed" in c.lower() for c in t.columns))
    col = {c.lower(): c for c in ch.columns}
    print(f"sp500: change table columns {list(ch.columns)}", flush=True)
    dcol = next((c for k, c in col.items() if "date" in k), ch.columns[0])
    acol = next((c for k, c in col.items() if k.startswith("added") and ("ticker" in k or "symbol" in k)),
                next(c for k, c in col.items() if k.startswith("added")))
    rcol = next((c for k, c in col.items() if k.startswith("removed") and ("ticker" in k or "symbol" in k)),
                next(c for k, c in col.items() if k.startswith("removed")))
    why = next((c for k, c in col.items() if "reason" in k), None)
    rows = []
    for _, r in ch.iterrows():
        dt = pd.to_datetime(r[dcol], errors="coerce")
        if pd.isna(dt):
            continue
        clean = lambda v: "" if pd.isna(v) else str(v).replace(".", "-").upper().strip()
        rows.append((dt.date().isoformat(), clean(r[acol]), clean(r[rcol]), "" if why is None or pd.isna(r[why]) else str(r[why])))
    rows.sort(reverse=True)
    idx = out.parent / "index"
    idx.mkdir(parents=True, exist_ok=True)
    with open(idx / "sp500_changes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["date", "added", "removed", "reason"]); w.writerows(sorted(rows))
    # walk back from today: an addition on date d means the stock was not a member before d; a removal means it was
    end_open = {t: "" for t in cur}                       # ticker -> spell end ("" = still a member)
    spells = []
    members = set(cur)
    for d, add, rem in ((r[0], r[1], r[2]) for r in rows):
        if add and add in members:
            spells.append((add, d, end_open.pop(add, "")))
            members.discard(add)
        if rem and rem not in members:
            members.add(rem)
            end_open[rem] = d
    first = rows[-1][0] if rows else ""
    for t in members:
        spells.append((t, "", end_open.get(t, "")))       # member since before the first recorded change
    with open(idx / "sp500_members.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["ticker", "start", "end"]); w.writerows(sorted(spells))
    print(f"sp500: {len(cur)} members today, {len(rows)} changes back to {first}, {len(spells)} spells", flush=True)


# Extra SEC form types for event research (added 19 Dec 2026). The crawler project's form history covers offerings,
# 13D/G, tender offers and delistings; these are the event forms it does not hold.
EXTRA_FORMS = {
    "10-12B", "10-12B/A", "10-12G", "10-12G/A",                 # spin-offs and new registrations
    "NT 10-K", "NT 10-Q", "NT 20-F",                            # late filing notices
    "10-K", "10-K/A", "10-Q", "10-Q/A", "20-F", "10-KT",        # report dates (and amended reports)
    "S-8",                                                      # shares registered for staff stock plans
    "SC 13E3", "SC 13E3/A",                                     # going private
    "8-A12B", "8-A12G", "CERT", "CERTNYS", "CERTNAS",           # new exchange listing
    "DEFM14A", "PREM14A", "DEFM14C", "SC TO-C", "SC 14F1",      # mergers and control changes
    "DEFC14A", "PREC14A", "DFAN14A",                            # proxy fights
    "144", "D", "D/A",                                          # insider notice of sale; private placements
}


def forms(out: Path, work: Path, cik_ticker: dict[int, str], from_year: int) -> None:
    """sec/forms_extra.csv.gz: one row per filing of an EXTRA_FORMS type by a company with a ticker (delisted issuers
    through tickers_old). `accepted` is UTC, as in sec_8k.csv.gz."""
    z = zipfile.ZipFile(download(f"{SEC}/Archives/edgar/daily-index/bulkdata/submissions.zip", work / "submissions.zip"))
    fh, w = writer(out / "forms_extra.csv.gz", ["cik", "ticker", "form", "filing_date", "accepted", "accession"])
    counts: dict[str, int] = {}
    for name in z.namelist():
        if not name.startswith("CIK"):
            continue
        t = cik_ticker.get(int(name[3:13]))
        if not t:
            continue
        js = json.loads(z.read(name))
        f = js.get("filings", {}).get("recent", js)          # main file nests under filings.recent; extra pages are flat
        fl = f.get("form") or []
        acc_t = f.get("acceptanceDateTime") or [""] * len(fl)
        for i, form in enumerate(fl):
            if form not in EXTRA_FORMS:
                continue
            fd = f["filingDate"][i]
            if int(fd[:4]) < from_year:
                continue
            w.writerow([int(name[3:13]), t, form, fd, acc_t[i].replace("Z", "").replace(".000", ""), f["accessionNumber"][i]])
            counts[form] = counts.get(form, 0) + 1
    fh.close()
    print(f"forms: {sum(counts.values())} filings; per form: {json.dumps(dict(sorted(counts.items())))}", flush=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--work", default="work")
    ap.add_argument("--from-year", type=int, default=2015)
    ap.add_argument("--parts", default="facts,sic,sp500")
    ap.add_argument("--old-tickers", default=None)
    a = ap.parse_args()
    out, work = Path(a.out), Path(a.work)
    out.mkdir(parents=True, exist_ok=True)
    work.mkdir(parents=True, exist_ok=True)
    parts = set(a.parts.split(","))
    m = {}
    if parts & {"facts", "sic", "forms"}:
        tmp = work / "tick"
        tmp.mkdir(exist_ok=True)
        m = {**_old_tickers(a.old_tickers), **tickers(tmp)}     # today's tickers win; old ones fill in delisted issuers
    if "facts" in parts:
        facts(out, work, m, a.from_year)
        (work / "companyfacts.zip").unlink(missing_ok=True)
    if "sic" in parts:
        sic(out, work, m)
    if "forms" in parts:
        forms(out, work, m, a.from_year)
    (work / "submissions.zip").unlink(missing_ok=True)
    if "sp500" in parts:
        try:                                    # a source failure must not lose the SEC parts above
            sp500_snapshots(out)
        except Exception as e:                  # noqa: BLE001
            print(f"sp500 snapshots FAILED, trying Wikipedia: {type(e).__name__}: {e}", flush=True)
            try:
                sp500(out)
            except Exception as e2:             # noqa: BLE001
                print(f"sp500 FAILED (other parts kept): {type(e2).__name__}: {e2}", flush=True)
    (out / "manifest_fundamentals.json").write_text(json.dumps(dict(
        made=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), parts=sorted(parts), from_year=a.from_year), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
