"""Forward log: every idea the loop has tested, scored on NEW data only, with no orders.

History can only be used once per idea. After that the honest way to keep
learning is to wait: from the day an idea entered the ledger, each new signal
is recorded and scored once its holding period has passed. A failed idea that
starts working, or a near miss that keeps working, shows up here over the
following weeks. Records only: nothing is sent to Alpaca or IBKR.

Settings used: the ones walk-forward picked for the latest test year. Ideas
listed in `ledger/shadow.json` are near misses and are flagged for attention.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from controls import HERE, LEDGER, _rows
from engine import events, simulate
from families import BY_NAME, clear_cache
import families as _families


SIGNAL_ROWS: list = []
SIGNAL_DAYS = 45


def _collect_signals(mkt, fam, tier, p, rule, meta=None):
    """Rows for the day's signals file (one per idea, stock and signal day over the last SIGNAL_DAYS calendar days):
    the nightly review and the pipeline read this instead of recomputing every idea themselves."""
    try:
        lo = mkt.dates[-1] - pd.Timedelta(days=SIGNAL_DAYS)
        calls = _families.SHORT_VOLUME["calls"]
        sig = fam.sig(mkt, tier, p)
        late = _late_short_volume(mkt) if _families.SHORT_VOLUME["calls"] != calls else None
        ti, ni = events(mkt, sig, rule.hold, lo=lo, hi=mkt.dates[-1] + pd.Timedelta(days=1))
        last = mkt.T - 1
        # events() drops the panel's last day (no next open yet): take today's signals straight from the array,
        # skipping stocks already inside an open trade for this idea (nightly review, 11 Dec)
        busy = {int(n) for t, n in zip(ti, ni) if t + rule.hold >= last}
        today = [int(n) for n in np.flatnonzero(np.asarray(sig[last], bool)) if int(n) not in busy]
        ti = np.concatenate([ti, np.full(len(today), last, dtype=ti.dtype if len(ti) else int)]).astype(int)
        ni = np.concatenate([ni, np.array(today, dtype=int)]).astype(int)
        if not len(ti):
            return
        new = ti == last
        tr = simulate(mkt, ti[~new], ni[~new], rule) if (~new).any() else pd.DataFrame()
        meta = meta or {}
        for t, n in zip(ti[new], ni[new]):
            SIGNAL_ROWS.append({"family": fam.name, "tier": tier, "sym": str(mkt.cols[n]), "side": int(rule.side),
                                "signal_date": str(mkt.dates[t].date()), "price": _f(mkt.rc[t, n]), "status": "new signal",
                                "net": None, "days": 0, "entry_date": None, "params": p, **meta})
            if late:
                SIGNAL_ROWS[-1]["provisional"] = late
        for r in tr.itertuples():
            t = int(r.ti)
            end = t + 1 + rule.hold - 1                      # last day of the hold
            if end > last:
                status = "open"
            elif t + int(r.days) == last or end == last:
                status = "closed today"
            else:
                status = "closed"
            SIGNAL_ROWS.append({"family": fam.name, "tier": tier, "sym": str(r.sym), "side": int(rule.side),
                                "signal_date": str(mkt.dates[t].date()), "price": _f(mkt.rc[t, int(r.ni)]),
                                "status": status, "net": _f(r.net), "days": int(r.days),
                                "entry_date": str(pd.Timestamp(r.entry_date).date()), "params": p, **meta})
            if rule.side < 0:
                SIGNAL_ROWS[-1]["borrowable_at_entry"] = _borrowable_at_entry(str(r.sym), r.entry_date)
    except Exception as e:                                    # never let the signals file break the forward log
        print("signals file: skipped", fam.name, tier, e)


def _late_short_volume(mkt):
    """A note for today's new signals from an idea that reads FINRA short-sale volume, when the shared store has no
    rows for the signal day yet (FINRA posts them in the US evening). Such a signal was worked out on the days before
    and can vanish once the day's own figure is in, so readers should treat it as provisional. None when up to date."""
    through = _families.SHORT_VOLUME.get("through")
    day = str(mkt.dates[-1].date())
    if through is None or through >= day:
        return None
    return (f"short-sale volume for {day} was not published when this was written (data to {through}); "
            "the signal may be gone in tomorrow's file")


_BORROW = {}


def _borrow_now(sym):
    """Latest IBKR borrow fee (% a year) and shares available for a stock (shared short-side store), for short rows
    in the signals file (dilution-short thread, 11 Dec). (None, None) where unknown."""
    if "t" not in _BORROW:
        try:
            from tradebot.data import shortdata
            b = shortdata.borrow(refresh=True)
            last = b.sort_values("date").groupby("symbol").tail(1).set_index("symbol")
            _BORROW["t"] = {k: (v.fee, v.available, str(v.date.date())) for k, v in last.iterrows()}
        except Exception as e:
            print("signals file: borrow lookup skipped:", e)
            _BORROW["t"] = {}
    return _BORROW["t"].get(sym, (None, None, None))


FULL_LIST = 5000        # a day counts as "IBKR's list was saved" only with at least this many stocks on it


def _borrowable_at_entry(sym, day):
    """Could this short have been opened at IBKR on its entry day? True or False for a day IBKR's full shortable
    list was saved (7 Dec 2026 on; the ~09:35 New York snapshot where one was taken, else the night file), None for
    any other day. False = the stock was missing from the list or showed no shares. Such a trade stays in the log
    but is counted apart, because nobody could have made it: the day after a share consolidation the new shares are
    often not on the list yet."""
    if "days" not in _BORROW:
        _BORROW["days"] = {}
        try:
            import datasrc  # noqa: F401  (puts the repo's src/ on the path when run outside run.py)
            from tradebot.data import shortdata
            b = shortdata.borrow(refresh=True)
            for d, x in b.groupby("date"):
                col = "available"
                if "available_open" in x.columns and x["available_open"].notna().sum() >= FULL_LIST:
                    col = "available_open"
                x = x[x[col].notna()]
                if len(x) >= FULL_LIST:
                    _BORROW["days"][str(pd.Timestamp(d).date())] = dict(zip(x["symbol"], x[col].astype(float)))
        except Exception as e:
            print("forward log: entry-day borrow lookup skipped:", e)
    listed = _BORROW["days"].get(str(pd.Timestamp(day).date()))
    if listed is None:
        return None
    return bool(listed.get(sym, 0.0) > 0)


def _borrow_split(tr, side):
    """For a short idea's closed trades: how many could not have been opened at IBKR on the entry day, and the
    average net of the rest. ({}, when the idea is not a short or the trades carry no stock and entry day.)"""
    if side >= 0 or not len(tr) or not {"sym", "entry_date", "net"} <= set(tr.columns):
        return {}
    ok = np.array([_borrowable_at_entry(str(s), d) is not False for s, d in zip(tr["sym"], tr["entry_date"])])
    return {"closed_not_borrowable": int((~ok).sum()),
            "net_borrowable": float(tr["net"][ok].mean()) if ok.any() else None}


def _open_split(mkt, tr, p):
    """For a pooled idea (one that builds its own trade list): how many of its counted trades are positions still
    OPEN and only marked at the latest close, and the average net of the ones that have really closed. A pooled
    idea's own list carries its open positions, so its `closed_trades` and `net` move with every day's marks (a
    single open short swung the pass-labelled average by 2 points on 31 Dec 2026). Same rule as the research
    account: open = the holding period runs past the last day and no early exit has happened. ({} when the list
    has no entry row or holding period to judge by.)"""
    if not len(tr) or "ti" not in tr.columns or "days" not in tr.columns:
        return {}
    if "hold" in tr.columns:
        hold = tr["hold"].to_numpy().astype(int)
    elif isinstance(p, dict) and p.get("hold") is not None:
        hold = int(p["hold"])
    else:
        return {}
    ti = tr["ti"].to_numpy().astype(int)
    xi = np.maximum(ti + tr["days"].to_numpy().astype(int), ti + 1)
    still = (ti + hold > mkt.T - 1) & (xi >= mkt.T - 1)
    done = tr["net"].to_numpy()[~still]
    return {"open_marked": int(still.sum()), "closed_only": int((~still).sum()),
            "net_closed_only": float(done.mean()) if len(done) else None}


def _open_note(r, pct):
    return f" ({r['open_marked']} open; {pct(r.get('net_closed_only'))} closed only)" if r.get("open_marked") else ""


def _f(x):
    x = float(x)
    return None if not np.isfinite(x) else round(x, 6)


def write_signals(mkt, out_dirs):
    day = str(mkt.dates[-1].date())
    for r in SIGNAL_ROWS:
        if r["side"] < 0 and r["status"] in ("new signal", "open"):
            fee, avail, asof = _borrow_now(r["sym"])
            r["borrow_fee_pct"] = _f(fee) if fee is not None else None
            r["shares_available"] = _f(avail) if avail is not None else None
            r["borrow_as_of"] = asof
    body = "".join(json.dumps(r, default=str) + "\n" for r in SIGNAL_ROWS)
    for d in out_dirs:
        try:
            d.mkdir(parents=True, exist_ok=True)
            (d / f"{day}.jsonl").write_text(body)
        except OSError as e:
            print("signals file: could not write", d, e)
    return day, len(SIGNAL_ROWS)


def run_shadow(mkt) -> list[dict]:
    watch = {}
    if (LEDGER / "shadow.json").exists():
        watch = {(s["family"], s["tier"]): s for s in json.loads((LEDGER / "shadow.json").read_text())}
    todo = {}
    for r in _rows("ideas.jsonl"):
        if r["family"] in BY_NAME and r.get("picks"):
            p = r["picks"][max(r["picks"], key=int)]
            todo[(r["family"], r["tier"])] = {"family": r["family"], "tier": r["tier"], "params": p, "since": r["date"],
                                              "backtest_net": r.get("oos_net"), "verdict": r["verdict"]}
    for key, s in watch.items():
        todo[key] = {**todo.get(key, {}), **s, "near_miss": True}
    out = []
    for i, s in enumerate(todo.values()):
        if i and i % 8 == 0:
            clear_cache(keep_borrow=True)        # memoised panels pile up over 60+ ideas (OOM-killed 5 Dec)
        fam, tier, p = BY_NAME[s["family"]], s["tier"], s["params"]
        rule = fam.rule(tier, p)
        if getattr(fam, "trades", None):
            tr = fam.trades(mkt, tier, p, pd.Timestamp(s["since"]), mkt.dates[-1] + pd.Timedelta(days=1))
            clear_cache(keep_borrow=True)        # book / model families hold GBs of arrays
            out.append({**s, "closed_trades": len(tr), "net": float(tr["net"].mean()) if len(tr) else None,
                        "wins": int((tr["net"] > 0).sum()), "open_or_pending": [], "signals_on_latest_day": [],
                        "as_of": str(mkt.dates[-1].date()), **_borrow_split(tr, rule.side), **_open_split(mkt, tr, p)})
            continue
        ti, ni = events(mkt, fam.sig(mkt, tier, p), rule.hold, lo=pd.Timestamp(s["since"]),
                        hi=mkt.dates[-1] + pd.Timedelta(days=1))
        closed = ti + rule.hold < mkt.T          # holding period fully in the data
        tr = simulate(mkt, ti[closed], ni[closed], rule)
        _collect_signals(mkt, fam, tier, p, rule, {"verdict": s.get("verdict"), "near_miss": bool(s.get("near_miss"))})
        out.append({**s, "closed_trades": len(tr), "net": float(tr["net"].mean()) if len(tr) else None,
                    "wins": int((tr["net"] > 0).sum()), "open_or_pending": [str(mkt.cols[n]) for n in ni[~closed]],
                    "signals_on_latest_day": [str(mkt.cols[n]) for t, n in zip(ti, ni) if t == mkt.T - 1],
                    "as_of": str(mkt.dates[-1].date()), **_borrow_split(tr, rule.side)})
    out.sort(key=lambda r: (not r.get("near_miss", False), r["family"], r["tier"]))
    (HERE / "reports").mkdir(exist_ok=True)
    pct = lambda x: "n/a" if x is None else f"{100 * x:+.2f}%"
    lines = ["# Forward log (new data only, no orders)", "",
             "Every idea the loop has tested, scored on data that arrived after it was tested. * = near miss being watched.",
             "Last column, shorts only: closed trades whose stock IBKR had no shares to lend on the entry day, and the "
             "net per trade without them.",
             "Pooled ideas (books, switcher versions) count their open positions at the latest close: where a count "
             "reads like 28 (3 open; -1.2% closed only), 3 of the 28 are still open and the second figure is the "
             "average of the 25 that have closed.", "",
             "| Idea | Tier | Since | Backtest net/trade | Closed trades since | Net/trade since | Wins | Open now | Signals on latest day | Not borrowable at entry |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for r in out:
        lines.append(f"| {r['family']}{' *' if r.get('near_miss') else ''} | {r['tier']} | {r['since']} | {pct(r.get('backtest_net'))} | "
                     f"{r['closed_trades']}{_open_note(r, pct)} | {pct(r['net'])} | {r['wins']} | {', '.join(r['open_or_pending'][:8]) or '-'} | "
                     f"{', '.join(r['signals_on_latest_day'][:8]) or '-'} | "
                     + (f"{r['closed_not_borrowable']} ({pct(r.get('net_borrowable'))} without)"
                        if r.get("closed_not_borrowable") else "-") + " |")
    (HERE / "reports" / "forward.md").write_text("\n".join(lines) + "\n")
    (HERE / "reports" / "forward.json").write_text(json.dumps(out, indent=1))
    return out
