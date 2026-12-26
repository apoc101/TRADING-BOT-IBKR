"""How fresh each research data store is, and which ideas go quiet when one falls behind.

An idea built on a filings store can only signal up to that store's newest row. The price panel is topped up every
night, so the forward log looks alive while every idea that needs, say, the 8-K store has stopped producing signals
on the day the store was last downloaded. This file makes that visible:

    python research/autolab/freshness.py        prints the table and writes reports/data_freshness.json

It reads the stores, it never downloads. Refreshing the filings stores takes the "Research backfill" job on GitHub
(sec.gov cannot be reached from the cloud sessions).
"""
from __future__ import annotations

import datetime as dt
import glob
import inspect
import io
import json
import os
import re
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent

# store -> (text that marks a signal's use of it, days it may lag before it counts as stale)
STORES = {
    "8-K filings": (("filings_8k(", "sec_8k.csv"), 7),
    "insider filings": (("insider.csv",), 7),
    "other SEC forms": (("sec_forms(",), 7),
    "company accounts": (("refdata.fact(", "facts_table("), 21),
    "share counts": (("sec_shares.",), 21),
    "S&P 500 membership": (("refdata.sp500(",), 120),
    "short interest": (("short_interest_panel(", "shortdata.short_interest("), 25),
    "short-sale volume": (("shortdata.short_volume(",), 5),
    "borrow fees": (("shortdata.borrow(", "borrow_est."), 5),
}
LEAVES = ("sec_forms", "filings_8k")       # these read other stores only to map company ids; do not look inside


def newest() -> dict:
    """store -> newest date held (ISO day), or None where the store could not be read."""
    import datasrc

    def rd(path, col):
        try:
            x = pd.read_csv(io.BytesIO(datasrc.show("research-data", path)), compression="gzip", usecols=[col],
                            dtype=str)[col]
            return str(pd.to_datetime(x, errors="coerce").max().date())
        except Exception as e:
            print("freshness: could not read", path, e)
            return None

    out = {"8-K filings": rd("sec/sec_8k.csv.gz", "filing_date"),
           "insider filings": rd("sec/insider.csv.gz", "filing_date"),
           "company accounts": rd("sec/facts/NetIncomeLoss.csv.gz", "filed"),
           "share counts": rd("sec/shares.csv.gz", "filed"),
           "short interest": rd("finra/short_interest.csv.gz", "settlement_date")}
    try:
        files = datasrc.ls("research-data", "finra")
        sv = sorted(f for f in files if f.startswith("shvol_"))[-1]
        out["short-sale volume"] = rd(f"finra/{sv}", "date")
        bo = sorted(f for f in files if re.fullmatch(r"ibkr_borrow_\d{4}-\d{2}\.csv\.gz", f))[-1]
        out["borrow fees"] = rd(f"finra/{bo}", "date")
    except Exception as e:
        print("freshness: could not list the short-side store:", e)
    try:                                    # the source note ends "... snapshot dates 1996-01-02..2026-08-18"
        note = datasrc.show("research-data", "index/sp500_source.txt").decode("utf-8", "replace")
        days = re.findall(r"\d{4}-\d{2}-\d{2}", note)
        out["S&P 500 membership"] = max(days) if days else None
    except Exception as e:
        print("freshness: could not read the S&P list:", e)
    fs = sorted(glob.glob(os.path.expanduser("~/.cache/autolab/sec_forms/forms-*.csv.gz")))
    if fs:
        out["other SEC forms"] = str(pd.read_csv(fs[-1], usecols=["filed_date"]).filed_date.max())[:10]
    return out


def users(source: str | None = None, signals: dict | None = None) -> dict:
    """store -> sorted idea names whose signal reads it (followed through the helpers a signal calls)."""
    if source is None:
        import families
        source = inspect.getsource(families)
        signals = {f.name: f.signal.__name__ for f in families.BY_NAME.values() if f.signal is not None}
    starts = [(m.group(1), m.start()) for m in re.finditer(r"^def (\w+)\(", source, re.M)]
    body = {n: source[a:(starts[i + 1][1] if i + 1 < len(starts) else len(source))] for i, (n, a) in enumerate(starts)}

    def reads(fn, seen):
        if fn in seen or fn not in body:
            return set()
        seen.add(fn)
        b = body[fn]
        out = {s for s, (marks, _) in STORES.items() if any(m in b for m in marks)}
        if fn in LEAVES:
            return out
        for m in re.finditer(r"\b(\w+)\(", b):
            out |= reads(m.group(1), seen)
        return out

    use = {s: [] for s in STORES}
    for idea, fn in sorted(signals.items()):
        for s in reads(fn, set()):
            use[s].append(idea)
    return use


def report(as_of: str, held: dict, use: dict, watched: set | None = None) -> dict:
    """The table: per store its newest day, its age in days on `as_of`, whether that is past its limit, how many
    ideas read it and which watched near misses do."""
    day = pd.Timestamp(as_of)
    rows = []
    for s, (_, limit) in STORES.items():
        through = held.get(s)
        age = None if not through else int((day - pd.Timestamp(through)).days)
        rows.append({"store": s, "through": through, "age_days": age, "limit_days": limit,
                     "stale": age is None or age > limit, "ideas": len(use.get(s, [])),
                     "watched_near_misses": sorted(set(use.get(s, [])) & (watched or set()))})
    quiet = sorted({i for r in rows if r["stale"] for i in use.get(r["store"], [])})
    return {"as_of": as_of, "stores": rows, "ideas_on_a_stale_store": len(quiet),
            "note": "An idea that reads a stale store makes no forward-log signals after that store's newest day."}


def write(as_of: str | None = None) -> dict:
    as_of = as_of or str(dt.date.today())
    watched = set()
    p = HERE / "ledger" / "shadow.json"
    if p.exists():
        watched = {s["family"] for s in json.loads(p.read_text())}
    out = report(as_of, newest(), users(), watched)
    (HERE / "reports").mkdir(exist_ok=True)
    (HERE / "reports" / "data_freshness.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(HERE))
    o = write()
    for r in o["stores"]:
        print(f"{r['store']:20s} to {r['through']}  {str(r['age_days']):>4s} days  "
              f"{'STALE' if r['stale'] else 'ok':5s}  {r['ideas']:3d} ideas  {', '.join(r['watched_near_misses'])}")
    print(o["ideas_on_a_stale_store"], "ideas read a stale store")
