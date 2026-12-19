"""Live view of the IBKR paper account for the dashboard ("IBKR paper" page).

James (8 Dec 2026) wants to watch what the bot does on IBKR as it happens. He can't open the paper account in TWS
while the server's Gateway holds it (IBKR allows one session per paper username), so this small always-on
service on the server reads the account and pushes a snapshot to the dashboard Worker:

* within about ``WATCH_POLL_S`` seconds (default 10) of any change to positions, open orders, today's fills or the
  bot's own decisions (``<state>/days/<date>/events.jsonl``), and
* a heartbeat with fresh prices and P&L every ``WATCH_HEARTBEAT_S`` seconds (180 in US hours, 600 while the order-flow
  recorder runs (04:00-20:00 New York), 1,800 otherwise). The recorder's heartbeat rides along (``recorder``).

That keeps Cloudflare KV well under its free 1,000 writes a day (about 150-300 on a trading day).

Read-only. It connects with its own client id (51, ``WATCH_CLIENT_ID``), never places, changes or cancels an
order, refuses live ports and non-paper (DU...) accounts like the order adapter, and needs no market data lines
(prices come from the account's portfolio updates). Run: ``python -m tradebot.broker.watch``.

Env: ``IBKR_HOST``/``IBKR_PORT`` (Gateway paper 4002), ``DASHBOARD_URL``, ``IBKR_PUSH_TOKEN`` (same value as the
Worker secret of that name), ``PAPER_LOG_DIR`` (the bot's state is ``$PAPER_LOG_DIR/ibkr``).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from tradebot.broker.ibkr import LIVE_PORTS, IBKRRefused, alpaca_status

NY = ZoneInfo("America/New_York")
KEEP_EVENTS = 60            # newest decisions shown on the page
EVENT_KINDS_SKIP = {"scan_row"}


def _f(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if v != v or abs(v) > 1e300 else round(v, 4)    # NaN and IBKR's "unset" (1.79e308) -> None


def us_hours(now: datetime) -> bool:
    """09:00-16:15 New York on weekdays: the bot's pre-market scan to just after the close."""
    t = now.astimezone(NY)
    return t.weekday() < 5 and 9 * 60 <= t.hour * 60 + t.minute <= 16 * 60 + 15


def account_part(ib, account: str) -> dict:
    vals = {}
    for v in ib.accountValues(account):
        if v.currency in ("BASE", "") or v.tag in ("NetLiquidation", "TotalCashValue", "BuyingPower"):
            vals.setdefault(v.tag, (v.value, v.currency))
    pick = lambda k: (_f(vals[k][0]), vals[k][1]) if k in vals else (None, None)  # noqa: E731
    nl, cur = pick("NetLiquidation")
    return {"id": account, "currency": cur, "net_liquidation": nl, "cash": pick("TotalCashValue")[0],
            "buying_power": pick("BuyingPower")[0], "unrealized_pnl": pick("UnrealizedPnL")[0],
            "realized_pnl": pick("RealizedPnL")[0]}


def positions_part(ib, account: str) -> list[dict]:
    out = []
    for p in ib.portfolio(account):
        if not p.position:
            continue
        out.append({"symbol": p.contract.symbol, "qty": _f(p.position), "avg_cost": _f(p.averageCost),
                    "price": _f(p.marketPrice), "value": _f(p.marketValue), "unrealized_pnl": _f(p.unrealizedPNL),
                    "currency": p.contract.currency})
    return sorted(out, key=lambda r: r["symbol"])


def orders_part(ib) -> list[dict]:
    out = []
    for t in ib.openTrades():
        o, s = t.order, t.orderStatus
        out.append({"id": o.permId or o.orderId, "client": o.clientId, "symbol": t.contract.symbol,
                    "side": o.action.lower(), "qty": _f(o.totalQuantity), "type": o.orderType,
                    "limit": _f(o.lmtPrice), "stop": _f(o.auxPrice), "tif": o.tif,
                    "status": alpaca_status(s.status, s.filled or 0, o.totalQuantity or 0),
                    "filled": _f(s.filled), "ref": o.orderRef or None})
    return sorted(out, key=lambda r: (r["symbol"], str(r["id"])))


def _fee(c):
    """ib_async 3.x renamed CommissionReport.commission to commissionAndFees (the old name warns, and goes in v4)."""
    if c is None:
        return None
    v = getattr(c, "commissionAndFees", None)
    return v if v is not None else getattr(c, "commission", None)


def fills_part(ib, now: datetime | None = None) -> list[dict]:
    out = []
    for f in ib.fills():
        e, c = f.execution, f.commissionReport
        when = e.time if isinstance(e.time, datetime) else None
        out.append({"time": when.astimezone(timezone.utc).isoformat() if when else str(e.time),
                    "symbol": f.contract.symbol, "side": "buy" if e.side == "BOT" else "sell",
                    "qty": _f(e.shares), "price": _f(e.price), "client": e.clientId, "order": e.permId or e.orderId,
                    "commission": _f(_fee(c)), "exec_id": e.execId})
    today = (now or datetime.now(timezone.utc)).astimezone(NY).date().isoformat()
    out = [x for x in out if x["time"][:10] >= today or not x["time"][:4].isdigit()]
    return sorted(out, key=lambda r: r["time"], reverse=True)


def _slim(e: dict) -> dict:
    """One decision for the page: scalar fields, short lists as text, no code-version stamp."""
    out = {}
    for k, v in e.items():
        if k == "rules_version" or isinstance(v, dict):
            continue
        out[k] = ", ".join(map(str, v[:8])) + (" …" if len(v) > 8 else "") if isinstance(v, list) else v
    return out


def bot_part(state: Path, now: datetime) -> dict:
    """The bot's own view: its open positions with stops, today's decisions, and when it last ran."""
    out: dict = {"positions": [], "events": [], "last_pass": None, "events_total": 0}
    sp = state / "state.json"
    if sp.exists():
        try:
            st = json.loads(sp.read_text())
            out["positions"] = [{k: p.get(k) for k in ("sleeve", "symbol", "qty", "entry", "stop_price", "entry_time")}
                                for p in st.get("positions", [])]
        except (OSError, ValueError):
            pass
    ev_file = state / "days" / now.astimezone(NY).date().isoformat() / "events.jsonl"
    if ev_file.exists():
        evs = []
        for line in ev_file.read_text().splitlines():
            try:
                e = json.loads(line)
            except ValueError:
                continue
            if e.get("kind") in EVENT_KINDS_SKIP:
                continue
            evs.append(e)
        out["events_total"] = len(evs)
        passes = [e for e in evs if e.get("kind") in ("pass", "premarket")]
        out["last_pass"] = passes[-1] if passes else None
        out["events"] = [_slim(e) for e in evs[-KEEP_EVENTS:]][::-1]
    lp = state.parent.parent / "last_pass.txt"            # written by run_pass.sh (/srv/tradebot/last_pass.txt)
    if lp.exists():
        out["last_pass_at"] = lp.read_text().strip() or None
    return out


def recorder_part(root: Path | None, now: datetime) -> dict | None:
    """The order-flow recorder's heartbeat (``<root>/status.json``) plus server upkeep flags, slimmed for the page.

    James (8 Dec 2026) wants to check the server from his phone, never from his PC.
    """
    if root is None or not (root / "status.json").exists():
        return None
    try:
        st = json.loads((root / "status.json").read_text())
    except (OSError, ValueError):
        return {"error": "status.json unreadable"}
    try:
        age = (now - datetime.fromisoformat(st["time"])).total_seconds()
    except (KeyError, TypeError, ValueError):
        age = None
    out = {k: st.get(k) for k in ("time", "state", "day", "connected", "delayed", "streaming", "hot",
                                  "last_tick_age_s", "competing_session", "rows", "depth_direct", "l1_rows_per_min",
                                  "line_cap", "selection", "hot_slots")}
    out["line_refused"] = len(st.get("line_refused") or [])
    out["status_age_s"] = round(age) if age is not None else None
    out["errors"] = [str(e)[:160] for e in (st.get("errors") or [])[-3:]]
    out["no_data"] = len(st.get("no_data") or [])
    srv = root.parent / "deploy_state"
    try:
        out["code"] = (srv / "deployed").read_text().strip()[:7]
    except OSError:
        out["code"] = None
    out["reboot_required"] = Path("/var/run/reboot-required").exists()
    try:
        out["backfill"] = json.loads((root / "history" / "status.json").read_text())
    except (OSError, ValueError):
        out["backfill"] = None
    rep = sorted((root / "reports").glob("*.md")) if (root / "reports").exists() else []
    out["last_report"] = rep[-1].stem if rep else None
    return out


def server_part(root: Path | None, now: datetime) -> dict | None:
    """Detail for the dashboard's Server page: what the recorder tracks and why, hot-slot changes, data lines, holes
    in today's recording, and the server's own upkeep (services, deploy log) as tradebot-sync last wrote it."""
    if root is None:
        return None
    out: dict = {}
    try:
        st = json.loads((root / "status.json").read_text())
        out["recorder"] = {k: st.get(k) for k in ("watching", "hot_slots", "hot_log", "quiet", "selection", "line_cap",
                                                  "line_refused", "l1_rows_per_min", "depth_slots", "depth_venues",
                                                  "watch_selection", "liquid", "liquid_universe")}
    except (OSError, ValueError):
        out["recorder"] = None
    try:
        out["sync"] = json.loads(Path("/tmp/server_status.json").read_text())
    except (OSError, ValueError):
        out["sync"] = None
    try:
        out["deploys"] = (root.parent / "deploy_state" / "history.log").read_text().splitlines()[-15:]
    except OSError:
        out["deploys"] = []
    try:                                   # monthly proof that an R2 backup can be restored (orderflow/backup.py)
        rt = json.loads((root / "restore_test.json").read_text())
        out["restore"] = {k: rt.get(k) for k in ("at", "day", "ok", "files", "bytes", "rows", "matches_local",
                                                 "only_copy", "features_rows", "problems", "seconds")}
    except (OSError, ValueError):
        out["restore"] = None
    try:
        bk = json.loads((root / "backup.json").read_text())
        dd = bk.get("days") or {}
        out["backup"] = {"today": bk.get("today"), "r2": bk.get("r2"), "days": len(dd),
                         "unverified": [k for k, v in dd.items() if v.get("verified") is False]}
    except (OSError, ValueError):
        out["backup"] = None
    gaps = sorted((root / "pool" / "gaps").glob("*.json")) if (root / "pool" / "gaps").exists() else []
    out["gap_days"] = []
    for g in gaps[-5:]:
        try:
            j = json.loads(g.read_text())
            out["gap_days"].append({k: j.get(k) for k in ("date", "rth_coverage_pct", "gap_minutes", "names_usual_rth")}
                                   | {"gaps": [x for x in j.get("gaps", []) if x.get("from", "") >= "09:30"
                                                and x.get("from", "") < "16:00"][:12]})
        except (OSError, ValueError):
            pass
    return out


def snapshot(ib, account: str, state: Path, now: datetime | None = None, recorder_root: Path | None = None) -> dict:
    now = now or datetime.now(timezone.utc)
    return {"at": now.isoformat(timespec="seconds"), "connected": ib.isConnected(), "account": account_part(ib, account),
            "positions": positions_part(ib, account), "orders": orders_part(ib), "fills": fills_part(ib, now),
            "bot": bot_part(state, now), "us_hours": us_hours(now), "recorder": recorder_part(recorder_root, now),
            "server": server_part(recorder_root, now)}


def material(snap: dict) -> str:
    """Fingerprint of what counts as news: holdings, orders, fills, decisions. Price moves alone don't count."""
    key = {"pos": [(p["symbol"], p["qty"]) for p in snap["positions"]],
           "ord": [(o["id"], o["status"], o["filled"], o["limit"], o["stop"]) for o in snap["orders"]],
           "fills": [f["exec_id"] for f in snap["fills"]], "ev": snap["bot"]["events_total"],
           "bot": [(p["symbol"], p["qty"], p["stop_price"]) for p in snap["bot"]["positions"]],
           "conn": snap["connected"],
           # recorder trouble is news too: a competing IBKR login, a dropped connection, a stopped stream
           "rec": [(r.get("state"), r.get("connected"), r.get("competing_session"),
                    (r.get("last_tick_age_s") or 0) > 300, r.get("hot")) for r in [snap.get("recorder") or {}]]}
    return hashlib.sha256(json.dumps(key, default=str).encode()).hexdigest()


def push(url: str, token: str, snap: dict) -> int:
    req = urllib.request.Request(url.rstrip("/") + "/api/ibkr", data=json.dumps(snap, default=str).encode(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "tradebot-ibkr-watch"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.status


def history_files(rec_root: Path | None, paper_log: Path | None) -> list[Path]:
    """The two files behind the Server page's History section: what the recorder tracked each day, and what the
    research loop says it learned from the recordings (autolab/tape_learnings.json in paper-log)."""
    out = []
    if rec_root is not None:
        out.append(rec_root / "pool" / "tracked_history.json")
    if paper_log is not None:
        out.append(paper_log / "autolab" / "tape_learnings.json")
    return out


def history_stamp(files: list[Path]) -> tuple:
    return tuple((str(f), f.stat().st_mtime_ns) if f.exists() else (str(f), 0) for f in files)


def history_payload(files: list[Path]) -> dict:
    out = {"history": None, "findings": None}
    for key, f in zip(("history", "findings"), files):
        try:
            out[key] = json.loads(f.read_text())
        except (OSError, ValueError):
            pass
    return out


def push_history(url: str, token: str, payload: dict) -> int:
    req = urllib.request.Request(url.rstrip("/") + "/api/push/history", data=json.dumps(payload, default=str).encode(),
                                 method="POST", headers={"Authorization": f"Bearer {token}",
                                                         "Content-Type": "application/json",
                                                         "User-Agent": "tradebot-ibkr-watch"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.status


def tape_pending(rec_root: Path | None, sent: dict) -> list[Path]:
    """Per-stock minute files (orderflow/dash/tape/<date>.json, behind the ticker panel's chart) that are new or
    changed since they were last pushed, oldest first."""
    if rec_root is None:
        return []
    out = []
    for f in sorted((rec_root / "dash" / "tape").glob("20??-??-??.json")):
        try:
            if sent.get(f.name) != f.stat().st_mtime_ns:
                out.append(f)
        except OSError:
            pass
    return out


def tape_sent(rec_root: Path | None) -> dict:
    try:
        return json.loads((rec_root / "dash" / "tape" / "pushed.json").read_text())
    except (OSError, ValueError, TypeError):
        return {}


def push_tape(url: str, token: str, f: Path) -> int:
    req = urllib.request.Request(url.rstrip("/") + "/api/push/tape?date=" + f.stem, data=f.read_bytes(), method="POST",
                                 headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                                          "User-Agent": "tradebot-ibkr-watch"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status


def push_tapes(url: str, token: str, rec_root: Path | None, sent: dict, limit: int = 5, send=push_tape) -> int:
    """Push up to `limit` pending days and remember them (in the file when it can be written, else in memory)."""
    n = 0
    for f in tape_pending(rec_root, sent)[:limit]:
        m = f.stat().st_mtime_ns
        send(url, token, f)
        sent[f.name] = m
        n += 1
    if n:
        try:
            (rec_root / "dash" / "tape" / "pushed.json").write_text(json.dumps(sent))
        except OSError:
            pass
    return n


def connect(ib, host: str, port: int, client_id: int) -> str:
    if port in LIVE_PORTS:
        raise IBKRRefused(f"port {port} is a LIVE port; the watcher is paper only")
    ib.connect(host, port, clientId=client_id, readonly=True, timeout=20)
    accts = ib.managedAccounts()
    if not accts or any(not a.startswith("DU") for a in accts):
        ib.disconnect()
        raise IBKRRefused(f"not a paper account: {accts}")
    ib.reqAllOpenOrders()                      # orders the bot (client 31) placed, not only this client's
    ib.reqExecutions()                         # today's fills
    return accts[0]


def main() -> int:
    from ib_async import IB

    host, port = os.environ.get("IBKR_HOST", "127.0.0.1"), int(os.environ.get("IBKR_PORT", "4002"))
    cid = int(os.environ.get("WATCH_CLIENT_ID", "51"))
    url, token = os.environ.get("DASHBOARD_URL", ""), os.environ.get("IBKR_PUSH_TOKEN", "")
    state = Path(os.environ.get("PAPER_LOG_DIR", "/srv/tradebot/paper-log")) / "ibkr"
    poll = float(os.environ.get("WATCH_POLL_S", "10"))
    rec_root = Path(os.environ.get("ORDERFLOW_ROOT", "/srv/tradebot/orderflow"))
    if not url or not token:
        print("DASHBOARD_URL or IBKR_PUSH_TOKEN not set; nothing to push to", file=sys.stderr)
        return 2
    ib, account, last_key, last_push, last_sync = IB(), None, None, 0.0, 0.0
    hist_files, hist_stamp, hist_checked = history_files(rec_root, state.parent), None, 0.0
    sent_tapes = tape_sent(rec_root)
    while True:
        try:
            if not ib.isConnected():
                account = connect(ib, host, port, cid)
                last_key, last_sync = None, time.time()
                print(f"connected to {host}:{port} as client {cid}, account {account[:2]}…{account[-2:]}", flush=True)
            if time.time() - last_sync > 60:          # pick up fills from other clients (the bot) every minute
                ib.reqExecutions()
                ib.reqAllOpenOrders()
                last_sync = time.time()
            now = datetime.now(timezone.utc)
            snap = snapshot(ib, account, state, now, rec_root)
            key = material(snap)
            rec_on = (snap.get("recorder") or {}).get("state") == "recording"
            beat = 180 if snap["us_hours"] else 600 if rec_on else float(os.environ.get("WATCH_HEARTBEAT_S", "1800"))
            if key != last_key or time.time() - last_push >= beat:
                status = push(url, token, snap)
                print(f"{now:%H:%M:%S} pushed ({'change' if key != last_key else 'heartbeat'}) HTTP {status}", flush=True)
                last_key, last_push = key, time.time()
            if time.time() - hist_checked > 300:       # the history files change once a night and once a research round
                hist_checked = time.time()
                stamp = history_stamp(hist_files)
                if stamp != hist_stamp and any(m for _f, m in stamp):
                    try:
                        print(f"{now:%H:%M:%S} pushed history HTTP {push_history(url, token, history_payload(hist_files))}",
                              flush=True)
                        hist_stamp = stamp
                    except Exception as e:  # noqa: BLE001 - never let the history push disturb the live view
                        print(f"history push failed: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
                try:
                    k = push_tapes(url, token, rec_root, sent_tapes)
                    if k:
                        print(f"{now:%H:%M:%S} pushed {k} chart day(s)", flush=True)
                except Exception as e:  # noqa: BLE001
                    print(f"chart push failed: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        except IBKRRefused as e:
            print(f"refused: {e}", file=sys.stderr, flush=True)
            return 1
        except Exception as e:  # noqa: BLE001 - keep watching: Gateway restarts nightly, the network blips
            print(f"watch error: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
            try:
                ib.disconnect()
            except Exception:  # noqa: BLE001
                pass
            time.sleep(30)
            continue
        ib.sleep(poll)


if __name__ == "__main__":
    raise SystemExit(main())
