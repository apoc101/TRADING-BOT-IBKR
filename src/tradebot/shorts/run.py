"""Short book paper runner: paper-trades a tested short strategy from the signals research already publishes.

The squeeze paper sleeve's order handling (bid/ask limit then market, never a made-up price, IBKR Tiered fees,
borrow charged per day, the shared decision gate, the kill switch) with the squeeze-specific scan taken out.
A book is a list of parts in config/shorts.yaml; each part names where its signals come from:

  research_signals   paper-log autolab/signals/latest.jsonl, rows with status "new signal" for the LAST close
  extfade            paper-log shadow/switch_extfade.json, the pre-market scan's list for today's session

Each pass in market hours: cover what has reached its last day (15:45 New York) or hit the disaster stop, then,
in the first hour, short today's signals. Stale files give no signals. PAPER ONLY, on the Alpaca paper account:
Alpaca lends only easy-to-borrow shares, so many small caps are skipped, and every skip is logged with its reason.
State is separate from the other bots: <state>/shorts/state.json, trades.csv, days/<date>/.

Usage: python -m tradebot.shorts.run --state paper-log [--dry-run] [--shadow]
"""
from __future__ import annotations

import argparse
import json
import sys
import traceback
from pathlib import Path

import pandas as pd
import yaml

from tradebot.config import load_rulebook
from tradebot.paper.alpaca import Alpaca, AlpacaError
from tradebot.pipeline import decide, registry, setups
from tradebot.squeeze.run import ROOT, Squeeze

SIGNAL_COLS = ["symbol", "part", "tier", "signal_date", "hold_days", "price", "borrow_fee_pct", "shares_available", "source"]


def _json(f: Path, default=None):
    try:
        return json.loads(Path(f).read_text())
    except (OSError, ValueError):
        return default


def research_signals(state: Path, part: dict, last_close: str) -> list[dict]:
    """"new signal" rows of one family and tier whose signal day is the last close (a stale file gives nothing)."""
    f = Path(state) / "autolab" / "signals" / "latest.jsonl"
    out = []
    if not f.exists():
        return out
    for line in f.read_text().splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if (r.get("family") == part["family"] and r.get("tier") == part.get("tier") and r.get("status") == "new signal"
                and str(r.get("signal_date")) == last_close and r.get("sym")):
            out.append({"symbol": r["sym"], "part": part["family"], "tier": r.get("tier"), "signal_date": last_close,
                        "hold_days": part.get("hold_days") or (r.get("params") or {}).get("hold"), "price": r.get("price"),
                        "borrow_fee_pct": r.get("borrow_fee_pct"), "shares_available": r.get("shares_available"),
                        "source": "research_signals"})
    return out


def extfade_signals(state: Path, part: dict, today: str) -> list[dict]:
    """The pre-market scan's volume gap fade list for today's session (nothing if the file is for another day)."""
    x = _json(Path(state) / "shadow" / "switch_extfade.json", {}) or {}
    if x.get("for_session") != today or not (x.get("on") or {}).get(part.get("tier")):
        return []
    return [{"symbol": r["symbol"], "part": "ext_volume_gap_fade_short", "tier": r.get("tier"), "signal_date": x.get("signal_date"),
             "hold_days": part.get("hold_days"), "price": r.get("pm_px"), "borrow_fee_pct": None, "shares_available": None,
             "source": "extfade"}
            for r in x.get("signals") or [] if r.get("tier") == part.get("tier") and not r.get("suspect") and r.get("symbol")]


class ShortBook(Squeeze):
    SUBDIR = "shorts"
    EXTRA_COLS = ("part", "signal_date", "borrow_rate_pct_year")

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.book = self.cfg["book"]
        self.STRATEGY = self.book["strategy"]
        self.sleeve = self.book["sleeve"]
        for c in self.EXTRA_COLS:
            if c not in self.trades:
                self.trades[c] = None

    def last_close(self) -> str | None:
        """The trading day before today."""
        today = self.today.date().isoformat()
        try:
            cal = self.alp.calendar((self.today - pd.Timedelta(days=10)).date().isoformat(), today)
            days = [d["date"] for d in cal if d["date"] < today]
            return days[-1] if days else None
        except Exception:  # noqa: BLE001 - weekday arithmetic is the fallback; a holiday then only means "no signals"
            return (self.today - pd.offsets.BDay(1)).date().isoformat()

    def scan(self) -> pd.DataFrame:
        """Today's signals from every part, one row per stock (the first part to name a stock keeps it)."""
        today, last = self.today.date().isoformat(), self.last_close()
        rows, seen = [], set()
        for part in self.book["parts"]:
            got = research_signals(self.root_state, part, last) if part["source"] == "research_signals" and last else \
                extfade_signals(self.root_state, part, today) if part["source"] == "extfade" else []
            for r in got:
                if r["symbol"] not in seen:
                    seen.add(r["symbol"])
                    rows.append(r)
        df = pd.DataFrame(rows, columns=SIGNAL_COLS)
        df.to_csv(self.day_dir / "signals.csv", index=False)
        return df

    def held(self) -> set[str]:
        return super().held() | decide.positions_in(self.root_state / "squeeze" / "state.json")

    def gate(self, sleeve: str, sym: str, info: dict) -> str | None:
        cap = self.cfg["trade"].get("max_borrow_pct_year")
        fee = info.get("borrow_fee_pct")
        return decide.first_failure([
            lambda: None if registry.may_trade(self.STRATEGY) else f"{self.STRATEGY} is not on the paper step of the strategy ladder",
            lambda: f"IBKR borrow fee {fee:.0f}% a year is above the {cap}% limit" if cap and fee is not None and fee > cap else None,
            lambda: Squeeze.gate(self, sleeve, sym, info),
        ])

    def enter(self, scan: pd.DataFrame) -> None:
        tr = self.cfg["trade"]
        if not len(scan) or self.minute < 0 or self.minute > tr["entry_until_minute"]:
            return
        key = lambda s: f"{self.today.date()}:{s}"  # noqa: E731
        todo = [r for r in scan.to_dict("records") if key(r["symbol"]) not in self.st["done"]]
        shared = self.root_state / "days" / self.today.date().isoformat()       # one setups file for every strategy
        shared.mkdir(parents=True, exist_ok=True)
        setups.record(shared, [setups.make(self.STRATEGY, r["symbol"], "short", evidence={k: r[k] for k in ("part", "tier", "signal_date", "hold_days", "source")})
                               for r in todo], self.now)
        for r in todo:
            sym = r["symbol"]
            fee = None if pd.isna(r.get("borrow_fee_pct")) else float(r["borrow_fee_pct"])
            try:
                a = self.alp.asset(sym) or {}
            except AlpacaError as e:
                a = {}
                self.log("scan_note", note=f"{sym}: Alpaca has no such asset ({e})")
            info = dict(shortable=bool(a.get("shortable")), easy_to_borrow=bool(a.get("easy_to_borrow")), borrow_fee_pct=fee)
            why = self.gate(self.sleeve, sym, info)
            self.log("signal", symbol=sym, part=r["part"], signal_date=r["signal_date"], decision="skip" if why else "short", why=why,
                     shortable=info["shortable"], easy_to_borrow=info["easy_to_borrow"], borrow_fee_pct=fee)
            if why:
                if why.startswith(("not shortable", "hard to borrow", "IBKR borrow fee", "excluded")):
                    self.st["done"].append(key(sym))                              # will not change today
                continue
            hold = int(r["hold_days"]) if not pd.isna(r.get("hold_days")) else int(tr["hold_days"])
            self.short(self.sleeve, sym, None, float(tr["disaster_stop_pct"]), None, hold_days=hold,
                       extra=dict(part=r["part"], signal_date=r["signal_date"], exit_label=f"day {hold} exit",
                                  borrow_rate_pct_year=fee if fee is not None else float(tr["borrow_rate_pct_year"])))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    ap.add_argument("--config", default=str(ROOT / "config" / "shorts.yaml"))
    ap.add_argument("--paper-config", default=str(ROOT / "config" / "paper.yaml"))
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--shadow", action="store_true", help="server shadow run: no order reaches Alpaca")
    a = ap.parse_args()
    cfg, pcfg = yaml.safe_load(open(a.config)), yaml.safe_load(open(a.paper_config))
    if a.shadow:
        from tradebot.paper.alpaca import ShadowAlpaca
        alp = ShadowAlpaca()
    else:
        alp = Alpaca()
    sb = ShortBook(Path(a.state), alp, cfg, pcfg, load_rulebook(), dry_run=a.dry_run or a.shadow)
    try:
        sb.run()
    except Exception as e:  # noqa: BLE001 - keep the log, then fail so the step shows red
        sb.log("error", note=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-1500:])
        sb.save()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
