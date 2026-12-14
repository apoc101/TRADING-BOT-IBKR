"""Short-after-squeeze paper trader and morning scan. Runs after the main paper-trader pass, every 15 minutes.

Each pass in market hours:
1. Once a day (first pass): scan every active US stock on daily bars to yesterday's close and write
   <state>/squeeze/days/<date>/scan.csv: every stock that ran +200% in 10 days recently and where it stands
   (still running, stalling day 1/2, short signal today, gave back half, ...), with Alpaca's shortable flags.
2. Manage open shorts: record stop fills, cover on day 10 at the 15:45 pass.
3. In the first hour: short today's signals (3 days with no new high), each with a random matched short.

Paper only, on Alpaca; IBKR fees and a modelled borrow fee are deducted. Separate state from the VWAP
trader (<state>/squeeze/state.json, trades.csv) so neither touches the other's positions.

Usage: python -m tradebot.squeeze.run --state paper-log [--dry-run] [--scan-only]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from tradebot import control, execution
from tradebot.config import load_rulebook
from tradebot.paper import logic
from tradebot.paper.alpaca import Alpaca, AlpacaError
from tradebot.pipeline import decide, setups
from tradebot.squeeze import rules as R

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]
EXCHANGES = {"NYSE", "NASDAQ", "AMEX", "ARCA", "BATS"}
TRADE_COLS = ["sleeve", "symbol", "entry_date", "entry_time", "entry_price", "qty", "stop_price", "exit_date", "exit_time",
              "exit_price", "exit_reason", "days_held", "gross_usd", "fees_usd", "borrow_usd", "net_usd", "run_pct", "matched_to"]


def scan_universe(alp: Alpaca, cfg: dict, rules: dict, today: pd.Timestamp, log=print) -> pd.DataFrame:
    """Every recent +200% run-up with its stall status as of yesterday's close."""
    f, s = cfg["find"], cfg["stall"]
    assets = [a for a in alp.assets() if a.get("tradable") and a.get("exchange") in EXCHANGES
              and re.fullmatch(r"[A-Z]{1,5}", a["symbol"]) and not (len(a["symbol"]) == 5 and a["symbol"][-1] in "WRUZ")
              and a["symbol"] not in rules["universe"]["excluded_symbols"]]
    info = {a["symbol"]: a for a in assets}
    start = (today - pd.Timedelta(days=f["history_days"])).tz_localize(NY).tz_convert("UTC")
    end = today.tz_localize(NY).tz_convert("UTC")                          # bars up to yesterday's close only
    bars = alp.bars(sorted(info), "1Day", start, end, feed="sip", adjustment="split")
    log(f"squeeze scan: {len(info)} stocks, {len(bars)} daily bars")
    rows = []
    for sym, g in bars.groupby("symbol"):
        g = g.sort_values("t")
        c, h, v = g["c"].to_numpy(float), g["h"].to_numpy(float), g["v"].to_numpy(float)
        if len(c) < f["lookback_days"] + 2:
            continue
        evs = [e for e in R.events(c, v, f) if e[2] >= f["min_run"]]
        if not evs:
            continue
        t, base, run = evs[-1]
        main = R.stall_state(h, c, t, base, run, s["days_without_new_high"], s)
        alt = R.stall_state(h, c, t, base, run, s["compare_days"], s)
        if main["status"] == "expired" or (main["status"] == "entered" and len(c) - main["entry"] > cfg["trade"]["hold_days"]) \
                or (main["status"] == "gave back" and len(c) - 1 - t > 15):
            continue
        a = info.get(sym, {})
        last = float(c[-1])
        dates = g["t"].dt.tz_convert(NY).dt.date.astype(str).to_numpy()
        rows.append(dict(symbol=sym, event_date=dates[t], run_pct=round(run * 100), base=round(base, 4), peak=round(main["peak"], 4),
                         peak_date=dates[main["peak_i"]], days_since_peak=int(main["days_since_peak"]), last_close=round(last, 4),
                         last_date=dates[-1], from_peak_pct=round((last / main["peak"] - 1) * 100, 1),
                         kept_of_gain_pct=round((last - base) / (base * run) * 100) if run > 0 else None,
                         dollar_vol_m=round(last * v[-1] / 1e6, 1), status=main["status"],
                         entry_date=dates[main["entry"]] if main["status"] == "entered" else (today.date().isoformat() if main["status"] == "signal" else ""),
                         status_2day=alt["status"], price_ok=last >= f["min_price"],
                         shortable=bool(a.get("shortable")), easy_to_borrow=bool(a.get("easy_to_borrow")), name=a.get("name", "")))
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    order = {"signal": 0, "stalling": 1, "running": 2, "entered": 3, "gave back": 4}
    df["_o"] = df["status"].map(order).fillna(9)
    return df.sort_values(["_o", "price_ok", "run_pct"], ascending=[True, False, False]).drop(columns="_o").reset_index(drop=True)


class Squeeze:
    SUBDIR = "squeeze"            # state folder under the paper log; tradebot.shorts.run reuses this class for other short books
    STRATEGY = "squeeze"          # name in the fill-quality log
    EXTRA_COLS: tuple = ()        # position fields a subclass also wants on each closed trade

    def __init__(self, state: Path, alp: Alpaca, cfg: dict, pcfg: dict, rules: dict, dry_run=False, now=None):
        self.alp, self.cfg, self.pcfg, self.rules, self.dry = alp, cfg, pcfg, rules, dry_run
        self.root_state = state
        self.state = state / self.SUBDIR
        self.now = (now or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
        self.today = self.now.normalize().tz_localize(None)
        self.day_dir = self.state / "days" / self.today.date().isoformat()
        self.day_dir.mkdir(parents=True, exist_ok=True)
        sp = self.state / "state.json"
        self.st = json.loads(sp.read_text()) if sp.exists() else {"positions": [], "done": []}
        tp = self.state / "trades.csv"
        self.trades = pd.read_csv(tp) if tp.exists() and tp.stat().st_size else pd.DataFrame(columns=TRADE_COLS)
        self.minute = (self.now - self.now.normalize()).total_seconds() / 60 - 570
        self.size_mult: dict[str, float] = {}

    # --- records ------------------------------------------------------------------
    def log(self, kind: str, **f) -> None:
        f = {"time": pd.Timestamp.now(tz=NY).strftime("%H:%M:%S"), "kind": kind, **f}
        if kind in ("pass", "signal", "entry", "exit"):
            f["rules_version"] = execution.rules_version()
        with open(self.day_dir / "events.jsonl", "a") as fh:
            fh.write(json.dumps(f, default=str) + "\n")
        print(json.dumps(f, default=str))

    def save(self) -> None:
        (self.state / "state.json").write_text(json.dumps(self.st, indent=1, default=str))
        self.trades.to_csv(self.state / "trades.csv", index=False)

    def balance(self, sleeve: str) -> float:
        t = self.trades[self.trades["sleeve"] == sleeve]
        return self.cfg["sleeves"][sleeve]["start_balance_usd"] + float(t["net_usd"].astype(float).sum())

    def coid(self, sleeve: str, sym: str, what: str) -> str:
        return f"{sleeve}-{sym}-{what}-{pd.Timestamp.now(tz='UTC').strftime('%m%d%H%M%S')}"[:48]

    def ages(self, q: dict | None) -> float | None:
        return None if not q or not q.get("t") else (pd.Timestamp.now(tz="UTC") - pd.Timestamp(q["t"])).total_seconds()

    def trading_day(self, start: str, n: int) -> str:
        """The n-th trading day counting `start` as day 1."""
        cal = self.alp.calendar(start, (pd.Timestamp(start) + pd.Timedelta(days=n * 2 + 10)).date().isoformat())
        days = [d["date"] for d in cal if d["date"] >= start]
        return days[n - 1] if len(days) >= n else (pd.Timestamp(start) + pd.offsets.BDay(n - 1)).date().isoformat()

    # --- scan -----------------------------------------------------------------------
    def scan(self) -> pd.DataFrame:
        p = self.day_dir / "scan.csv"
        if p.exists():
            return pd.read_csv(p, keep_default_na=False)
        df = scan_universe(self.alp, self.cfg, self.rules, self.today, log=lambda m: self.log("scan_note", note=m))
        df.insert(0, "as_of_ny", self.now.strftime("%Y-%m-%d %H:%M"))
        df.to_csv(p, index=False)
        self.log("scan", candidates=len(df), signals=int((df.get("status") == "signal").sum()) if len(df) else 0)
        return pd.read_csv(p, keep_default_na=False) if len(df) else df

    # --- orders ---------------------------------------------------------------------
    def fill(self, sleeve: str, sym: str, qty: int, side: str) -> dict | None:
        """Short (side='sell') or cover (side='buy'): limit at the bid/ask if the quote is usable, else market.
        Returns Alpaca's filled order, or None. Never a made-up price."""
        tr = self.cfg["trade"]
        q = self.alp.latest([sym])[0].get(sym)
        age = self.ages(q)
        o = None
        usable = q and q.get("bp") and q.get("ap") and age is not None and age <= tr["quote_max_age_s"] \
            and (q["ap"] / q["bp"] - 1) * 100 <= tr["quote_max_spread_pct"]
        if usable:
            lim = q["bp"] * (1 - tr["limit_buffer_pct"] / 100) if side == "sell" else q["ap"] * (1 + tr["limit_buffer_pct"] / 100)
            o = self.alp.submit(symbol=sym, qty=str(qty), side=side, type="limit", limit_price=str(round(lim, 2 if lim >= 1 else 4)),
                                time_in_force="day", client_order_id=self.coid(sleeve, sym, side))
            o = self.alp.wait_final(o["id"], tr["fill_wait_s"])
            if o["status"] != "filled":
                self.alp.cancel(o["id"])
                o = self.alp.order(o["id"])
        done = int(float(o["filled_qty"] or 0)) if o else 0
        if done < qty:
            self.log("market_order", sleeve=sleeve, symbol=sym, side=side, why="no usable quote" if not usable else "limit not filled")
            m = self.alp.submit(symbol=sym, qty=str(qty - done), side=side, type="market", time_in_force="day",
                                client_order_id=self.coid(sleeve, sym, side + "m"))
            m = self.alp.wait_final(m["id"], 30)
            if m["status"] != "filled":
                # Never leave a live order behind: on 14 Dec 2026 two market shorts filled after this wait and the
                # records did not know. Cancel it, then read what it really did and keep any shares it got.
                try:
                    self.alp.cancel(m["id"])
                except AlpacaError:
                    pass
                m = self.alp.wait_final(m["id"], 10)
                if m["status"] not in ("filled", "canceled", "expired", "rejected"):
                    m = self.alp.order(m["id"])
                got = float(m.get("filled_qty") or 0)
                self.log("unresolved", sleeve=sleeve, symbol=sym, side=side, status=m["status"], filled_qty=got)
                if got <= 0:
                    return o if done else None
            if done:
                q1, q2 = float(o["filled_qty"]), float(m["filled_qty"])
                m = dict(m, filled_qty=str(q1 + q2), filled_avg_price=(float(o["filled_avg_price"]) * q1 + float(m["filled_avg_price"]) * q2) / (q1 + q2))
            o = m
        if o and float(o.get("filled_qty") or 0) > 0:
            at = pd.Timestamp(o.get("filled_at") or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
            execution.record(self.root_state, date=at.date().isoformat(), time=at.strftime("%H:%M:%S"), strategy=self.STRATEGY, sleeve=sleeve,
                             symbol=sym, side="short" if side == "sell" else "cover", why="entry" if side == "sell" else "exit",
                             qty=int(float(o["filled_qty"])), order_type=execution.order_type(o), fill_price=float(o["filled_avg_price"]),
                             q=q if usable else None)
        return o

    def close(self, p: dict, o: dict, reason: str) -> None:
        px = float(o["filled_avg_price"])
        if reason == "stop":                                              # stop fills have no decision quote: measure against the stop price
            at = pd.Timestamp(o.get("filled_at") or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
            execution.record(self.root_state, date=at.date().isoformat(), time=at.strftime("%H:%M:%S"), strategy=self.STRATEGY, sleeve=p["sleeve"],
                             symbol=p["symbol"], side="cover", why="stop", qty=p["qty"], order_type="stop", fill_price=px, stop_price=p["stop_price"])
        exit_at = pd.Timestamp(o.get("filled_at") or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
        days = (exit_at.normalize().tz_localize(None) - pd.Timestamp(p["entry_date"])).days + 1
        gross = (p["entry"] - px) * p["qty"]
        fees = logic.fee(p["qty"], p["entry"], self.pcfg, "sell") + logic.fee(p["qty"], px, self.pcfg, "buy")
        borrow = R.borrow_cost(p["entry"] * p["qty"], days, p.get("borrow_rate_pct_year") or self.cfg["trade"]["borrow_rate_pct_year"])
        row = dict(sleeve=p["sleeve"], symbol=p["symbol"], entry_date=p["entry_date"], entry_time=p["entry_time"], entry_price=p["entry"],
                   qty=p["qty"], stop_price=p["stop_price"], exit_date=exit_at.date().isoformat(), exit_time=exit_at.strftime("%H:%M:%S"),
                   exit_price=px, exit_reason=reason, days_held=days, gross_usd=round(gross, 2), fees_usd=round(fees, 2),
                   borrow_usd=round(borrow, 2), net_usd=round(gross - fees - borrow, 2), run_pct=p.get("run_pct"), matched_to=p.get("matched_to"))
        row.update({k: p.get(k) for k in self.EXTRA_COLS})
        self.trades = pd.concat([self.trades, pd.DataFrame([row])], ignore_index=True)
        self.st["positions"] = [x for x in self.st["positions"] if x is not p]
        self.log("exit", **row)

    # --- step 1: open shorts ---------------------------------------------------------
    def manage(self) -> None:
        today = self.today.date().isoformat()
        for p in list(self.st["positions"]):
            if p.get("stop_order_id"):
                o = self.alp.order(p["stop_order_id"])
                if o["status"] == "filled":
                    self.close(p, o, "stop")
                    continue
                if o["status"] in ("canceled", "expired", "rejected"):
                    self.log("error", symbol=p["symbol"], sleeve=p["sleeve"], note=f"stop order {o['status']}; placing it again")
                    p["stop_order_id"] = self.place_stop(p)
            if today >= p["exit_date"] and self.minute >= 375:            # 15:45 New York on the last day
                if p.get("stop_order_id"):
                    self.alp.cancel(p["stop_order_id"])
                    o = self.alp.order(p["stop_order_id"])
                    if o["status"] == "filled":
                        self.close(p, o, "stop")
                        continue
                if self.dry:
                    self.log("dry_run_cover", symbol=p["symbol"], sleeve=p["sleeve"])
                    continue
                o = self.fill(p["sleeve"], p["symbol"], p["qty"], "buy")
                if o is None:
                    p["stop_order_id"] = self.place_stop(p)          # keep protected; retry next pass
                    continue
                self.close(p, o, p.get("exit_label") or "day 10 exit")

    def place_stop(self, p: dict) -> str | None:
        if self.dry:
            return None
        try:
            so = self.alp.submit(symbol=p["symbol"], qty=str(p["qty"]), side="buy", type="stop", stop_price=str(p["stop_price"]),
                                 time_in_force="gtc", client_order_id=self.coid(p["sleeve"], p["symbol"], "stop"))
            return so["id"]
        except AlpacaError as e:
            self.log("error", symbol=p["symbol"], sleeve=p["sleeve"], note=f"stop order refused: {e}")
            return None

    # --- step 2: new shorts ----------------------------------------------------------
    def held(self) -> set[str]:
        return {p["symbol"] for p in self.st["positions"]} | decide.positions_in(self.root_state / "state.json")  # + the VWAP trader's

    def gate(self, sleeve: str, sym: str, info: dict) -> str | None:
        """Why this sleeve may not short this symbol now, or None (decision stage: tradebot.pipeline.decide)."""
        tr = self.cfg["trade"]

        def limits():
            if not tr.get("use_rulebook_drawdown_limits", True):
                return None
            t = self.trades[self.trades["sleeve"] == sleeve]
            net = t.groupby("exit_date")["net_usd"].sum().astype(float).to_dict() if len(t) else {}
            why, mult = decide.account_limits(net, self.cfg["sleeves"][sleeve]["start_balance_usd"], self.today.date().isoformat(), self.rules)
            if why:
                return why
            self.size_mult[sleeve] = mult                                  # half size for 2 weeks after a pause
            return None
        return decide.first_failure([
            lambda: decide.excluded(sym, self.rules),
            lambda: decide.kill_switch(self.root_state),
            lambda: "already tried today" if f"{self.today.date()}:{sym}" in self.st["done"] else None,
            lambda: "already held by a sleeve" if sym in self.held() else None,
            lambda: f"max open shorts ({tr['max_open']})" if sum(p["sleeve"] == sleeve for p in self.st["positions"]) >= tr["max_open"] else None,
            limits,
            lambda: None if info.get("shortable") else "not shortable at Alpaca (no shares to borrow)",
            lambda: None if info.get("easy_to_borrow") else "hard to borrow at Alpaca (paper can't short it)",
        ])

    def short(self, sleeve: str, sym: str, peak: float | None, stop_pct: float | None, run_pct, matched_to=None,
              hold_days: int | None = None, extra: dict | None = None) -> dict | None:
        tr = self.cfg["trade"]
        q = self.alp.latest([sym])[0].get(sym) or {}
        ref = q.get("bp") or q.get("ap")
        if not ref:
            t = self.alp.latest([sym])[1].get(sym) or {}
            ref = t.get("p")
        if not ref:
            self.log("unresolved", sleeve=sleeve, symbol=sym, why="no price to size the order")
            return None
        size = self.balance(sleeve) * tr["size_pct_of_balance"] / 100 * self.size_mult.get(sleeve, 1.0)
        qty = int(size // ref)
        if qty < 1:
            self.log("reject", sleeve=sleeve, symbol=sym, why=f"one share (${ref:.2f}) is more than the ${size:.0f} trade size")
            return None
        self.st["done"].append(f"{self.today.date()}:{sym}")
        if self.dry:
            self.log("dry_run_short", sleeve=sleeve, symbol=sym, qty=qty, ref=ref)
            return None
        o = self.fill(sleeve, sym, qty, "sell")
        if o is None:
            return None
        entry = float(o["filled_avg_price"])
        stop = R.stop_price(entry, peak, tr) if peak else round(entry * (1 + stop_pct / 100), 2)
        p = dict(sleeve=sleeve, symbol=sym, qty=int(float(o["filled_qty"])), entry=entry, stop_price=stop, peak=peak,
                 entry_date=self.today.date().isoformat(), entry_time=pd.Timestamp(o["filled_at"]).tz_convert(NY).strftime("%H:%M:%S"),
                 exit_date=self.trading_day(self.today.date().isoformat(), hold_days or tr["hold_days"]), run_pct=run_pct, matched_to=matched_to)
        p.update(extra or {})
        p["stop_order_id"] = self.place_stop(p)
        self.st["positions"].append(p)
        self.log("entry", **{k: p[k] for k in ("sleeve", "symbol", "qty", "entry", "stop_price", "exit_date", "run_pct", "matched_to")},
                 stop_pct=round((stop / entry - 1) * 100, 1))
        return p

    def pick_random(self, sym: str, exclude: set[str]) -> tuple[str | None, str]:
        """A random shortable, liquid stock ($3+, $5m+ traded yesterday) that isn't a run-up name."""
        pool = self.st.get("random_pool") or []
        pool = [s for s in pool if s not in exclude and s != sym]
        if not pool:
            return None, "no eligible stock"
        seed = int(hashlib.sha256(f"{self.today.date()}{sym}".encode()).hexdigest()[:8], 16)
        return str(np.random.default_rng(seed).choice(sorted(pool))), f"random liquid shortable stock (seed {seed})"

    def random_pool(self, scan: pd.DataFrame) -> list[str]:
        """Built once a day: easy-to-borrow stocks at $3+ with $5m+ traded on the last day."""
        if self.st.get("random_pool_date") == self.today.date().isoformat():
            return self.st["random_pool"]
        etb = [a["symbol"] for a in self.alp.assets() if a.get("tradable") and a.get("shortable") and a.get("easy_to_borrow")
               and a.get("exchange") in EXCHANGES and re.fullmatch(r"[A-Z]{1,5}", a["symbol"])]
        start = (self.today - pd.Timedelta(days=7)).tz_localize(NY).tz_convert("UTC")
        b = self.alp.bars(etb, "1Day", start, self.today.tz_localize(NY).tz_convert("UTC"), feed="sip")
        last = b.sort_values("t").groupby("symbol").tail(1)
        ok = last[(last["c"] >= self.cfg["find"]["min_price"]) & (last["c"] * last["v"] >= self.cfg["find"]["min_dollar_volume"])]
        runups = set(scan["symbol"]) if len(scan) else set()
        pool = sorted(set(ok["symbol"]) - runups - set(self.rules["universe"]["excluded_symbols"]))
        self.st.update(random_pool=pool, random_pool_date=self.today.date().isoformat())
        return pool

    def enter(self, scan: pd.DataFrame) -> None:
        if not len(scan) or self.minute > self.cfg["trade"]["entry_until_minute"]:
            return
        sig = scan[(scan["status"] == "signal") & (scan["price_ok"].astype(str) == "True")]
        shared = self.root_state / "days" / self.today.date().isoformat()   # one setups file for every strategy
        shared.mkdir(parents=True, exist_ok=True)
        setups.record(shared,
                      [setups.make("squeeze", r.symbol, "short", score=None, eligible=True,
                                   evidence=dict(run_pct=r.run_pct, peak=r.peak, shortable=str(r.shortable) == "True",
                                                 easy_to_borrow=str(r.easy_to_borrow) == "True"))
                       for r in sig.itertuples() if f"{self.today.date()}:{r.symbol}" not in self.st["done"]], self.now)
        for r in sig.itertuples():
            if f"{self.today.date()}:{r.symbol}" in self.st["done"]:
                continue
            info = dict(shortable=str(r.shortable) == "True", easy_to_borrow=str(r.easy_to_borrow) == "True")
            why = self.gate("squeeze", r.symbol, info)
            self.log("signal", symbol=r.symbol, run_pct=r.run_pct, peak=r.peak, decision="skip" if why else "short", why=why,
                     shortable=info["shortable"], easy_to_borrow=info["easy_to_borrow"])
            if why:
                if why.startswith(("not shortable", "hard to borrow")):
                    self.st["done"].append(f"{self.today.date()}:{r.symbol}")
                continue
            p = self.short("squeeze", r.symbol, float(r.peak), None, r.run_pct)
            if p is None:
                continue
            self.random_pool(scan)
            rsym, how = self.pick_random(r.symbol, self.held())
            if rsym is None:
                self.log("reject", sleeve="squeeze_random", why=how, matched_to=r.symbol)
                continue
            rwhy = self.gate("squeeze_random", rsym, dict(shortable=True, easy_to_borrow=True))
            self.log("benchmark_pick", symbol=rsym, matched_to=r.symbol, how=how, decision="skip" if rwhy else "short", why=rwhy)
            if not rwhy:
                rp = self.short("squeeze_random", rsym, None, (p["stop_price"] / p["entry"] - 1) * 100, None, matched_to=r.symbol)
                if rp:                                                        # same exit day as the strategy trade
                    rp["exit_date"] = p["exit_date"]

    # --- one pass ---------------------------------------------------------------------
    def run(self, scan_only: bool = False) -> None:
        clock = self.alp.clock()
        if not clock["is_open"] and not scan_only:
            print("Market closed; nothing to do.")
            return
        scan = self.scan()
        if scan_only:
            return
        self.manage()
        self.enter(scan)
        self.log("pass", open=len(self.st["positions"]))
        self.save()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    ap.add_argument("--config", default=str(ROOT / "config" / "squeeze.yaml"))
    ap.add_argument("--paper-config", default=str(ROOT / "config" / "paper.yaml"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--scan-only", action="store_true")
    a = ap.parse_args()
    cfg, pcfg = yaml.safe_load(open(a.config)), yaml.safe_load(open(a.paper_config))
    sq = Squeeze(Path(a.state), Alpaca(), cfg, pcfg, load_rulebook(), dry_run=a.dry_run)
    try:
        sq.run(scan_only=a.scan_only)
    except Exception as e:  # noqa: BLE001 - keep the log, then fail so the step shows red
        sq.log("error", note=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-1500:])
        sq.save()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
