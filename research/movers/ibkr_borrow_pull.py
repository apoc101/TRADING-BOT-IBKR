"""Read-only borrow history pull, run ON JAMES'S PC (Remote Control) against TWS / IB Gateway.

Never places orders: connects with readonly=True on clientId 11 and only makes market-data requests
(contract details, historical FEE_RATE daily bars, generic tick 236 shortable shares). Reads no account data.
Also downloads iBorrowDesk's public daily history (IBKR fee/availability), which refuses GitHub runners.

Usage (Windows or any OS, Python 3.10+):
    pip install ib_async requests
    python ibkr_borrow_pull.py --symbols borrow_symbols.txt --out borrow_out --probe     # 5 symbols, checks a Cash login sees the data
    python ibkr_borrow_pull.py --symbols borrow_symbols.txt --out borrow_out             # full run
Outputs in --out: iborrowdesk.csv.gz, ibkr_fee_history.csv.gz, ibkr_shortable_now.csv, pull_log.txt
"""
from __future__ import annotations

import argparse
import csv
import gzip
import json
import time
from datetime import datetime, timezone
from pathlib import Path

LOG: list[str] = []


def log(msg: str, out: Path | None = None):
    line = f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z {msg}"
    print(line, flush=True)
    LOG.append(line)
    if out is not None:
        with open(out / "pull_log.txt", "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


def iborrowdesk(symbols: list[str], out: Path):
    import requests
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (research script)"
    path = out / "iborrowdesk.csv.gz"
    ok = fails = rows = 0
    with gzip.open(path, "wt", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["symbol", "date", "fee", "rebate", "available"])
        for i, sym in enumerate(symbols):
            try:
                r = s.get(f"https://iborrowdesk.com/api/ticker/{sym}", timeout=20)
                js = r.json() if r.status_code == 200 else None
            except Exception:  # noqa: BLE001
                js = None
            if not js:
                fails += 1
                if fails >= 25 and ok == 0:
                    log("iborrowdesk: 25 failures and no success, giving up", out)
                    break
            else:
                ok += 1
                for x in js.get("daily") or []:
                    w.writerow([sym, x.get("date"), x.get("fee"), x.get("rebate"), x.get("available")])
                    rows += 1
            if i % 100 == 0:
                log(f"iborrowdesk: {i}/{len(symbols)} done, {ok} ok, {rows} rows", out)
            time.sleep(1.0)
    log(f"iborrowdesk: {ok} ok, {fails} failed, {rows} rows", out)


def ibkr(symbols: list[str], out: Path, host: str, port: int, duration: str):
    from ib_async import IB, Stock
    ib = IB()
    ib.connect(host, port, clientId=11, readonly=True, timeout=20)
    ib.reqMarketDataType(3)  # delayed is fine; tick 236 still returns shortable data
    log(f"connected to {host}:{port} read-only, server version {ib.client.serverVersion()}", out)
    fh = gzip.open(out / "ibkr_fee_history.csv.gz", "wt", newline="")
    w = csv.writer(fh)
    w.writerow(["symbol", "date", "fee_open", "fee_high", "fee_low", "fee_close"])
    now = open(out / "ibkr_shortable_now.csv", "w", newline="")
    wn = csv.writer(now)
    wn.writerow(["symbol", "time_utc", "shortable_level", "shortable_shares"])
    got = miss = 0
    for i, sym in enumerate(symbols):
        c = Stock(sym, "SMART", "USD")
        try:
            if not ib.qualifyContracts(c):
                miss += 1
                continue
            bars = ib.reqHistoricalData(c, endDateTime="", durationStr=duration, barSizeSetting="1 day",
                                        whatToShow="FEE_RATE", useRTH=True, formatDate=1, timeout=60)
            for b in bars or []:
                w.writerow([sym, b.date, b.open, b.high, b.low, b.close])
            got += bool(bars)
            t = ib.reqMktData(c, "236", snapshot=False)
            ib.sleep(2)
            wn.writerow([sym, f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}", t.shortable, t.shortableShares])
            ib.cancelMktData(c)
        except Exception as e:  # noqa: BLE001
            log(f"ibkr {sym}: {e}", out)
        if i % 50 == 0:
            log(f"ibkr: {i}/{len(symbols)} done, fee history for {got}, unknown contracts {miss}", out)
            fh.flush(); now.flush()
        ib.sleep(1.0)
    fh.close(); now.close()
    ib.disconnect()
    log(f"ibkr: fee history for {got} of {len(symbols)}, unknown contracts {miss}", out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbols", required=True)
    ap.add_argument("--out", default="borrow_out")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7497)
    ap.add_argument("--duration", default="5 Y")
    ap.add_argument("--probe", action="store_true", help="5 liquid + hard-to-borrow names only")
    ap.add_argument("--skip", default="", help="comma list: iborrowdesk,ibkr")
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    syms = [s.strip().upper() for s in Path(a.symbols).read_text().split() if s.strip() and s.strip().upper() != "TJX"]
    if a.probe:
        syms = ["AAPL", "GME", "BYND", "SMX", "CHSN"]
    skip = set(filter(None, a.skip.split(",")))
    log(f"start: {len(syms)} symbols, probe={a.probe}", out)
    if "iborrowdesk" not in skip:
        iborrowdesk(syms, out)
    if "ibkr" not in skip:
        ibkr(syms, out, a.host, a.port, a.duration)
    log("done", out)


if __name__ == "__main__":
    main()
