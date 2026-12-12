"""One pass of the paper trader. Run it every 15 minutes in US market hours (GitHub Actions does).

Each pass: work out the evening scores (first pass of the day), check every open trade (stop filled?
ratchet? 15:45 sale?), then look for fresh VWAP reclaims and trade them, with a matched random entry
beside each. Every decision is written to <state>/days/<date>/events.jsonl with its reason; closed
trades go to <state>/trades.csv; <state>/days/<date>/summary.md is rewritten every pass.

Usage: python -m tradebot.paper.run --state paper-log [--dry-run]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from tradebot import control, execution
from tradebot.config import load_rulebook
from tradebot.crawler import news as crawler_news
from tradebot.paper import logic, scores
from tradebot.paper.alpaca import Alpaca, AlpacaError
from tradebot.pipeline import decide, setups

NY = "America/New_York"
ROOT = Path(__file__).resolve().parents[3]
TRADE_COLS = ["sleeve", "symbol", "date", "entry_time", "entry_price", "qty", "entry_method", "exit_time",
              "exit_price", "exit_reason", "gross_usd", "fees_usd", "net_usd", "score", "matched_to"]


class Trader:
    def __init__(self, state: Path, alp: Alpaca, cfg: dict, rules: dict, dry_run: bool = False, now=None):
        self.state, self.alp, self.cfg, self.rules, self.dry = state, alp, cfg, rules, dry_run
        self.now = (now or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
        self.today = self.now.normalize().tz_localize(None)
        self.day_dir = state / "days" / self.today.date().isoformat()
        self.day_dir.mkdir(parents=True, exist_ok=True)
        sp = state / "state.json"
        self.st = json.loads(sp.read_text()) if sp.exists() else {"positions": [], "date": None, "traded": []}
        if self.st["date"] != self.today.date().isoformat():
            self.st.update(date=self.today.date().isoformat(), traded=[], seen=[])
        self.st.setdefault("seen", [])
        tp = state / "trades.csv"
        self.trades = pd.read_csv(tp) if tp.exists() else pd.DataFrame(columns=TRADE_COLS)
        s = cfg["strategy"]
        self.minute = (self.now - self.now.normalize()).total_seconds() / 60 - 570    # minutes since 09:30
        self.last_done = int(self.minute // s["bar_minutes"]) - 1                      # last completed bar

    # --- records ------------------------------------------------------------------
    def log(self, kind: str, **f) -> None:
        f = {"time": pd.Timestamp.now(tz=NY).strftime("%H:%M:%S"), "kind": kind, **f}
        if kind in ("pass", "signal", "entry", "exit"):
            f["rules_version"] = execution.rules_version()         # which code and settings decided this
        with open(self.day_dir / "events.jsonl", "a") as fh:
            fh.write(json.dumps(f, default=str) + "\n")
        print(json.dumps(f, default=str))

    def save(self) -> None:
        (self.state / "state.json").write_text(json.dumps(self.st, indent=1, default=str))
        self.trades.to_csv(self.state / "trades.csv", index=False)

    # --- sleeve money -------------------------------------------------------------
    def sleeve_money(self, sleeve: str) -> dict:
        start = self.cfg["sleeves"][sleeve]["start_balance_usd"]
        t = self.trades[self.trades["sleeve"] == sleeve]
        today = self.today.date().isoformat()
        before = t.loc[t["date"] != today, "net_usd"].astype(float).sum()
        realised_today = t.loc[t["date"] == today, "net_usd"].astype(float).sum()
        opens = [p for p in self.st["positions"] if p["sleeve"] == sleeve]
        open_risk = sum(max(0.0, (p["entry"] - p["stop_price"]) * p["qty"]) for p in opens)
        used_today = t.loc[t["date"] == today].eval("entry_price * qty").astype(float).sum() if len(t) else 0.0
        used_today += sum(p["entry"] * p["qty"] for p in opens if p["date"] == today)
        day_start = start + before
        return dict(day_start=day_start, balance=day_start + realised_today, realised_today=realised_today,
                    open_risk=open_risk, settled_cash=day_start - used_today, open=len(opens),
                    new_today=int((t["date"] == today).sum()) + sum(p["date"] == today for p in opens))

    # --- data ---------------------------------------------------------------------
    def today_bars(self, symbols: list[str]) -> dict[str, pd.DataFrame]:
        """Completed 15-minute bars today per symbol: SIP where the free plan has them, IEX for the latest."""
        open_utc = (self.today + pd.Timedelta(minutes=570)).tz_localize(NY).tz_convert("UTC")
        now = self.now.tz_convert("UTC")
        sip_until = now - pd.Timedelta(minutes=15, seconds=5)
        sip = self.alp.bars(symbols, "15Min", open_utc, sip_until, feed="sip")
        iex = self.alp.bars(symbols, "15Min", open_utc, now, feed="iex")
        step = pd.Timedelta(minutes=15)
        sip = sip[sip["t"] + step <= sip_until].assign(src="sip")
        iex = iex[iex["t"] + step <= now].assign(src="iex")
        out = {}
        for sym in symbols:
            a = sip[sip["symbol"] == sym]
            b = iex[(iex["symbol"] == sym) & (~iex["t"].isin(a["t"]))]
            df = pd.concat([a, b]).sort_values("t")
            if df.empty:
                continue
            df["bar"] = ((df["t"] - open_utc) / step).astype(int)
            out[sym] = df.reset_index(drop=True)
        return out

    def ages(self, d: dict | None) -> float | None:
        if not d:
            return None
        return (pd.Timestamp.now(tz="UTC") - pd.Timestamp(d["t"])).total_seconds()

    # --- orders -------------------------------------------------------------------
    def coid(self, sleeve: str, sym: str, what: str) -> str:
        return f"{sleeve}-{sym}-{what}-{pd.Timestamp.now(tz='UTC').strftime('%m%d%H%M%S')}"

    def sell_now(self, p: dict, reason: str) -> None:
        """Sell a position at the bid (limit); if that does not fill, at market. Records Alpaca's fill only."""
        if p.get("stop_order_id"):
            self.alp.cancel(p["stop_order_id"])
            o = self.alp.order(p["stop_order_id"])
            if o["status"] == "filled":                     # the stop beat us to it
                return self.close(p, o, "stop" if p.get("ratchet") is None else "ratchet stop")
        q = self.alp.latest([p["symbol"]])[0].get(p["symbol"])
        price = logic.sell_price(q, self.ages(q), self.cfg)
        o = None
        if price.ok:
            o = self.alp.submit(symbol=p["symbol"], qty=str(p["qty"]), side="sell", type="limit",
                                limit_price=str(price.limit), time_in_force="day",
                                client_order_id=self.coid(p["sleeve"], p["symbol"], "sell"))
            o = self.alp.wait_final(o["id"], 15)
            if o["status"] != "filled":
                self.alp.cancel(o["id"])
                o = self.alp.order(o["id"])
        if o is None or o["status"] != "filled":
            left = p["qty"] - int(float(o["filled_qty"])) if o else p["qty"]
            self.log("sell_fallback_market", symbol=p["symbol"], sleeve=p["sleeve"], why=price.method if not price.ok else "bid not filled")
            m = self.alp.submit(symbol=p["symbol"], qty=str(left), side="sell", type="market", time_in_force="day",
                                client_order_id=self.coid(p["sleeve"], p["symbol"], "mkt"))
            m = self.alp.wait_final(m["id"], 30)
            if m["status"] != "filled":
                self.log("unresolved", symbol=p["symbol"], sleeve=p["sleeve"], what="sell", status=m["status"],
                         note="position still open; next pass retries")
                p["stop_order_id"] = None
                return
            if o and float(o["filled_qty"]) > 0:            # blend a part-filled limit with the market sale
                q1, q2 = float(o["filled_qty"]), float(m["filled_qty"])
                m = dict(m, filled_avg_price=(float(o["filled_avg_price"]) * q1 + float(m["filled_avg_price"]) * q2) / (q1 + q2))
            o = m
        self.close(p, o, reason, q=q)

    def close(self, p: dict, o: dict, reason: str, q: dict | None = None) -> None:
        px = float(o["filled_avg_price"])
        at = pd.Timestamp(o.get("filled_at") or pd.Timestamp.now(tz="UTC")).tz_convert(NY)
        execution.record(self.state, date=at.date().isoformat(), time=at.strftime("%H:%M:%S"), strategy="reclaim", sleeve=p["sleeve"],
                         symbol=p["symbol"], side="sell", why=reason, qty=p["qty"], order_type=execution.order_type(o), fill_price=px,
                         q=q, stop_price=None if q else p.get("stop_price"))
        gross = (px - p["entry"]) * p["qty"]
        fees = logic.fee(p["qty"], p["entry"], self.cfg) + logic.fee(p["qty"], px, self.cfg, "sell")
        row = dict(sleeve=p["sleeve"], symbol=p["symbol"], date=p["date"], entry_time=p["entry_time"],
                   entry_price=p["entry"], qty=p["qty"], entry_method=p["entry_method"],
                   exit_time=pd.Timestamp(o.get("filled_at") or pd.Timestamp.now(tz="UTC")).tz_convert(NY).strftime("%H:%M:%S"),
                   exit_price=px, exit_reason=reason, gross_usd=round(gross, 2), fees_usd=round(fees, 2),
                   net_usd=round(gross - fees, 2), score=p.get("score"), matched_to=p.get("matched_to"))
        self.trades = pd.concat([self.trades, pd.DataFrame([row])], ignore_index=True)
        self.st["positions"] = [x for x in self.st["positions"] if x is not p]
        self.log("exit", **row)

    # --- step 1: open trades ------------------------------------------------------
    def manage(self, bars: dict[str, pd.DataFrame]) -> None:
        s = self.cfg["strategy"]
        tp, step = s["target_pct"] / 100, s["ratchet_step_pct"] / 100
        for p in list(self.st["positions"]):
            if p["date"] != self.today.date().isoformat():
                self.log("error", symbol=p["symbol"], note="position left from an earlier day; selling now")
                self.sell_now(p, "left overnight")
                continue
            if p.get("stop_order_id"):
                o = self.alp.order(p["stop_order_id"])
                if o["status"] == "filled":
                    self.close(p, o, "stop" if p.get("ratchet") is None else "ratchet stop")
                    continue
                if o["status"] in ("canceled", "expired", "rejected"):
                    self.log("error", symbol=p["symbol"], note=f"stop order {o['status']}; selling now")
                    self.sell_now(p, "stop order lost")
                    continue
            if self.minute >= s["exit_bar"] * s["bar_minutes"]:
                self.sell_now(p, "15:45 sale")
                continue
            b = bars.get(p["symbol"])
            if b is None:
                continue
            new = b[(b["bar"] >= p["entry_bar"]) & (b["bar"] > p.get("checked_bar", -1))]
            for r in new.itertuples():
                h, c = r.h / p["entry"] - 1, r.c / p["entry"] - 1
                if p.get("ratchet") is None and h >= tp and c < tp:
                    self.log("ratchet", symbol=p["symbol"], sleeve=p["sleeve"], note="touched the target, closed back below: sell")
                    self.sell_now(p, "target touched, closed below")
                    break
                lvl = logic.ratchet_level(c, tp, step, p.get("ratchet"))
                if lvl is not None and lvl != p.get("ratchet"):
                    p["ratchet"] = lvl
                    new_stop = round(p["entry"] * (1 + lvl), 2)
                    try:
                        o = self.alp.replace(p["stop_order_id"], stop_price=str(new_stop))
                        p.update(stop_order_id=o["id"], stop_price=new_stop)
                        self.log("ratchet", symbol=p["symbol"], sleeve=p["sleeve"], level_pct=round(lvl * 100, 2), stop=new_stop)
                    except AlpacaError as e:
                        self.log("ratchet", symbol=p["symbol"], sleeve=p["sleeve"], note=f"stop move refused ({e}); selling")
                        self.sell_now(p, "ratchet, stop move refused")
                        break
                p["checked_bar"] = int(r.bar)

    # --- news from the crawler (notes only: it never decides a trade) --------------
    def news(self) -> dict:
        """Per-symbol crawler signals stored in the log, worked out once per pass. Empty on any trouble."""
        if not hasattr(self, "_news"):
            try:
                now = self.now.tz_convert("UTC")
                root = self.state / "crawler"
                self._news = dict(feed=crawler_news.feed_state(root, now), tags=crawler_news.tags(root, now),
                                  earnings=crawler_news.earnings(root, now))
            except Exception as e:  # noqa: BLE001 - news is a note on a decision; it must never stop a pass
                self._news = dict(feed=dict(ok=False, why=f"{type(e).__name__}: {e}"[:120]), tags={},
                                  earnings=dict(dates_ok=False, by_symbol={}))
        return self._news

    def news_note(self, sym: str) -> dict:
        """What the crawler knew about this stock when the bot decided, kept with the decision."""
        n, t = self.news(), self.news()["tags"].get(sym)
        note = dict(feed_ok=bool(n["feed"].get("ok")), n_24h=t["n_24h"] if t else 0, n_7d=t["n_7d"] if t else 0)
        if t:
            note.update(labels=t["labels"], warnings=t["warnings"], latest=t["latest"], weak_24h=t["weak_24h"],
                        halted_24h=t["halted_24h"], news_halt=t["news_halt"], confirmed=t["confirmed"])
        # the next earnings date on record; with earnings_dates_ok false, "none" is not proof there is none
        e = n["earnings"]
        note.update(earnings_dates_ok=e["dates_ok"], next_earnings=e["by_symbol"].get(sym))
        return note

    # --- step 2: new trades -------------------------------------------------------
    def signals(self, bars: dict[str, pd.DataFrame], sc: pd.DataFrame) -> list[dict]:
        s = self.cfg["strategy"]
        found = []
        for sym, b in bars.items():
            if b["bar"].iloc[0] != 0:
                continue                                        # missing the opening bar: VWAP would be wrong
            sipb = b[b["src"] == "sip"]
            vwap_sip = logic.session_vwap(sipb.vw.to_numpy(float), sipb.v.to_numpy(float), sipb.h.to_numpy(float),
                                          sipb.l.to_numpy(float), sipb.c.to_numpy(float))
            # IEX-only bars (the latest 15 minutes) are compared with the SIP VWAP so far
            vwap = np.concatenate([vwap_sip, np.full((b["src"] == "iex").sum(), vwap_sip[-1] if len(vwap_sip) else np.nan)])
            r = logic.reclaim_bar(b.c.to_numpy(float), vwap, b.bar.to_numpy(), s["drop_below_vwap_pct"],
                                  s["first_signal_bar"], s["last_signal_bar"])
            if r is None or r < self.last_done - s["late_bars_allowed"]:
                continue
            row = sc.loc[sym] if sym in sc.index else None
            found.append(dict(symbol=sym, bar=r, late=int(self.last_done - r),
                              score=None if row is None or pd.isna(row["score"]) else float(row["score"]),
                              eligible=bool(row is not None and row["eligible"]),
                              evening_score=None if row is None or "evening_score" not in row or pd.isna(row["evening_score"]) else float(row["evening_score"]),
                              close=float(b.c.iloc[-1]), vwap=round(float(vwap[-1]), 2)))
        return sorted(found, key=lambda x: -(x["score"] or -1))

    def limits(self, sleeve: str) -> tuple[str | None, float]:
        t = self.trades[self.trades["sleeve"] == sleeve]
        net = t.groupby("date")["net_usd"].sum().astype(float).to_dict() if len(t) else {}
        return logic.account_limits(net, self.cfg["sleeves"][sleeve]["start_balance_usd"],
                                    self.today.date().isoformat(), self.rules["risk"])

    def gate(self, sleeve: str, sym: str, min_score: float, score: float | None, eligible: bool) -> str | None:
        """Why this sleeve may not buy this symbol now, or None (decision stage: tradebot.pipeline.decide)."""
        def room():
            m = self.sleeve_money(sleeve)
            lim = logic.tier_limits(self.rules, m["balance"], self.cfg["gbp_usd"])
            if m["open"] >= lim["max_positions"]:
                return f"max open positions ({lim['max_positions']})"
            if m["new_today"] >= lim["max_new_per_day"]:
                return f"max new trades today ({lim['max_new_per_day']})"
            return None
        return decide.first_failure([
            lambda: decide.excluded(sym, self.rules),
            lambda: decide.kill_switch(self.state),
            lambda: None if eligible else "not eligible (price, liquidity or history)",
            lambda: f"score {score} below {min_score}" if score is None or score < min_score else None,
            lambda: "already traded today" if sym in self.st["traded"] else None,
            lambda: "symbol already held by a sleeve" if any(p["symbol"] == sym for p in self.st["positions"]) else None,
            lambda: "symbol held short by the squeeze test" if sym in decide.positions_in(self.state / "squeeze" / "state.json") else None,
            lambda: self.limits(sleeve)[0],
            room,
        ])

    def buy(self, sleeve: str, sym: str, quotes: dict, trades: dict, score, matched_to=None) -> bool:
        q, t = quotes.get(sym), trades.get(sym)
        price = logic.buy_price(q, t, self.ages(q), self.ages(t), self.cfg)
        if not price.ok:
            self.log("unresolved", sleeve=sleeve, symbol=sym, what="buy", why=price.method)
            return False
        n, why = logic.shares_for(price.limit, price.shown, self.cfg, self.limits(sleeve)[1])
        if n == 0:
            self.log("reject", sleeve=sleeve, symbol=sym, why=why)
            return False
        m = self.sleeve_money(sleeve)
        if n * price.limit > m["settled_cash"]:
            self.log("reject", sleeve=sleeve, symbol=sym, why=f"settled cash ${m['settled_cash']:.0f} < ${n * price.limit:.0f}")
            return False
        risk = n * price.limit * self.cfg["strategy"]["stop_pct"] / 100
        why = logic.halt_check(m["day_start"], m["realised_today"], m["open_risk"], risk, self.cfg)
        if why:
            self.log("reject", sleeve=sleeve, symbol=sym, why=why)
            return False
        if self.dry:
            self.log("dry_run_buy", sleeve=sleeve, symbol=sym, qty=n, limit=price.limit, method=price.method)
            return True
        o = self.alp.submit(symbol=sym, qty=str(n), side="buy", type="limit", limit_price=str(price.limit),
                            time_in_force="day", client_order_id=self.coid(sleeve, sym, "buy"))
        o = self.alp.wait_final(o["id"], self.cfg["orders"]["fill_wait_s"])
        if o["status"] != "filled":
            self.alp.cancel(o["id"])
            o = self.alp.order(o["id"])
        filled = int(float(o["filled_qty"] or 0))
        self.st["traded"].append(sym)
        if filled == 0:
            self.log("unfilled", sleeve=sleeve, symbol=sym, qty=n, limit=price.limit, method=price.method, status=o["status"])
            return False
        entry = float(o["filled_avg_price"])
        at = pd.Timestamp(o["filled_at"]).tz_convert(NY)
        execution.record(self.state, date=at.date().isoformat(), time=at.strftime("%H:%M:%S"), strategy="reclaim", sleeve=sleeve, symbol=sym,
                         side="buy", why=f"entry ({price.method})", qty=filled, order_type=execution.order_type(o), fill_price=entry, q=q)
        stop = round(entry * (1 - self.cfg["strategy"]["stop_pct"] / 100), 2)
        so = self.alp.submit(symbol=sym, qty=str(filled), side="sell", type="stop", stop_price=str(stop),
                             time_in_force="day", client_order_id=self.coid(sleeve, sym, "stop"))
        p = dict(sleeve=sleeve, symbol=sym, qty=filled, entry=entry, stop_price=stop, stop_order_id=so["id"],
                 entry_time=pd.Timestamp(o["filled_at"]).tz_convert(NY).strftime("%H:%M:%S"),
                 entry_bar=self.last_done + 1, checked_bar=self.last_done, date=self.today.date().isoformat(),
                 entry_method=price.method, limit=price.limit, score=score, matched_to=matched_to, ratchet=None)
        self.st["positions"].append(p)
        self.log("entry", **{k: p[k] for k in ("sleeve", "symbol", "qty", "entry", "stop_price", "entry_method", "limit", "score", "matched_to")},
                 slippage_vs_limit_pct=round((entry / price.limit - 1) * 100, 3))
        return True

    def pick_random(self, sym: str, sc: pd.DataFrame, quotes: dict) -> tuple[str | None, str]:
        """A random eligible stock in the same price band and liquidity fifth as the strategy's buy."""
        seed = int(hashlib.sha256(f"{self.today.date()}{sym}".encode()).hexdigest()[:8], 16)
        rng = np.random.default_rng(seed)
        el = sc[sc["eligible"]]
        el = el[~el.index.isin(self.st["traded"] + [p["symbol"] for p in self.st["positions"]] + [sym]
                               + self.rules["universe"]["excluded_symbols"])]
        price = quotes.get(sym, {}).get("ap") or sc.loc[sym, "close"]
        band = logic.price_band(price)
        same = el[[logic.price_band(c) == band for c in el["close"]]]
        for name, pool in [("same price band and liquidity", same[same["liq_q"] == sc.loc[sym, "liq_q"]]),
                           ("same price band", same), ("any eligible", el)]:
            if len(pool):
                return str(rng.choice(pool.index.to_numpy())), f"{name} (seed {seed})"
        return None, "no eligible stock left"

    def setups(self, bars: dict[str, pd.DataFrame], sc: pd.DataFrame) -> list[dict]:
        """Setup stage: this pass's new reclaim candidates, written to the shared setups file."""
        out = [setups.make("reclaim", g["symbol"], "buy", score=g["score"], eligible=g["eligible"],
                           stop_pct=self.cfg["strategy"]["stop_pct"], evidence=g)
               for g in self.signals(bars, sc) if f"{g['symbol']}@{g['bar']}" not in self.st["seen"]]
        setups.record(self.day_dir, out, self.now)
        return out

    def enter(self, bars: dict[str, pd.DataFrame], sc: pd.DataFrame) -> None:
        cands = self.setups(bars, sc)
        if not cands:
            return
        quotes, trades = self.alp.latest(sorted(sc.index.tolist()))
        cfg_s = self.cfg["sleeves"]
        for c in cands:                                         # decision stage, then the executor (buy)
            g = c["evidence"]
            sym = g["symbol"]
            if f"{sym}@{g['bar']}" in self.st["seen"]:
                continue
            self.st["seen"].append(f"{sym}@{g['bar']}")
            why = self.gate("reclaim70", sym, cfg_s["reclaim70"]["min_score"], g["score"], g["eligible"])
            if why:
                self.log("signal", decision="skip", why=why, news=self.news_note(sym), **g)
                continue
            self.log("signal", decision="buy", news=self.news_note(sym), **g)
            self.buy("reclaim70", sym, quotes, trades, g["score"])
            # benchmark: same minute, same size and exits, random stock
            rsym, how = self.pick_random(sym, sc, quotes)
            if rsym is None:
                self.log("reject", sleeve="random", symbol=None, why=how, matched_to=sym)
                continue
            rs = sc.loc[rsym]
            rwhy = self.gate("random", rsym, 0, float(rs["score"]) if pd.notna(rs["score"]) else 0.0, True)
            self.log("benchmark_pick", symbol=rsym, matched_to=sym, how=how, decision="skip" if rwhy else "buy", why=rwhy)
            if not rwhy:
                self.buy("random", rsym, quotes, trades, float(rs["score"]) if pd.notna(rs["score"]) else None, matched_to=sym)

    # --- the 15-minute scan ---------------------------------------------------------
    def live_scores(self, bars: dict[str, pd.DataFrame]) -> pd.DataFrame | None:
        """Scores on the latest completed 15-minute bars, or None if they could not be worked out."""
        try:
            return scores.live(scores.daily_history(self.alp, self.today), self.rules, self.today, bars)
        except Exception as e:  # noqa: BLE001 - scoring trouble must never stop a trading pass
            self.log("error", note=f"live scores failed, using last night's: {type(e).__name__}: {e}")
            return None

    def scan(self, bars: dict[str, pd.DataFrame], sc: pd.DataFrame, lv: pd.DataFrame | None) -> None:
        """Every eligible stock, re-scored on the latest prices, with where it stands on the reclaim pattern.

        Written to <day>/scan.csv each pass (overwritten) for the dashboard and the emails, with the
        current opportunities first.
        """
        s = self.cfg["strategy"]
        if lv is None:
            return
        min_score = self.cfg["sleeves"]["reclaim70"]["min_score"]
        rows, tags, earn = [], self.news()["tags"], self.news()["earnings"]["by_symbol"]
        for sym, b in bars.items():
            if sym not in sc.index:
                continue
            sipb = b[b["src"] == "sip"]
            vwap = logic.session_vwap(sipb.vw.to_numpy(float), sipb.v.to_numpy(float), sipb.h.to_numpy(float),
                                      sipb.l.to_numpy(float), sipb.c.to_numpy(float))
            full = b["bar"].iloc[0] == 0 and len(vwap) > 0
            vw_all = np.concatenate([vwap, np.full((b["src"] == "iex").sum(), vwap[-1])]) if full else None
            gap = (b.c.to_numpy(float) / vw_all - 1) * 100 if full else None
            in_window = (b.bar.to_numpy() >= s["first_signal_bar"]) if full else None
            low = float(np.nanmin(gap[in_window])) if full and in_window.any() else None
            rb = logic.reclaim_bar(b.c.to_numpy(float), vw_all, b.bar.to_numpy(), s["drop_below_vwap_pct"],
                                   s["first_signal_bar"], s["last_signal_bar"]) if full else None
            if rb is not None:
                status = "reclaimed"
            elif low is not None and low <= -s["drop_below_vwap_pct"]:
                status = "dropped, waiting for reclaim"
            else:
                status = "watching"
            prev = sc.loc[sym, "close"]
            rows.append(dict(symbol=sym, evening_score=sc.loc[sym, "score"],
                             live_score=lv["live_score"].get(sym), price=float(b.c.iloc[-1]),
                             day_change_pct=round((b.c.iloc[-1] / prev - 1) * 100, 2) if prev else None,
                             vs_vwap_pct=round(float(gap[-1]), 2) if full else None,
                             lowest_vs_vwap_pct=round(low, 2) if low is not None else None,
                             status=status, reclaim_bar=rb,
                             traded="yes" if sym in self.st["traded"] else "",
                             # crawler signals in the last 24 hours and what kind (a note, not a rule)
                             news_24h=tags[sym]["n_24h"] if sym in tags else 0,
                             news_labels="; ".join(tags[sym]["labels"]) if sym in tags else "",
                             news_warnings="; ".join(tags[sym]["warnings"]) if sym in tags else "",
                             earnings_in_days=earn[sym]["days_away"] if sym in earn else None,
                             halted_24h="yes" if sym in tags and tags[sym]["halted_24h"] else ""))
        df = pd.DataFrame(rows)
        if df.empty:
            return
        # first pass of the day: bar 0 is IEX-only, so the VWAP columns are all blank (None)
        for c in ("vs_vwap_pct", "lowest_vs_vwap_pct", "live_score", "evening_score"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df["score_change"] = df["live_score"] - df["evening_score"]
        ok = df["live_score"] >= min_score
        late = self.last_done > s["last_signal_bar"] + s["late_bars_allowed"]
        dropped, reclaimed = df["status"] == "dropped, waiting for reclaim", df["status"] == "reclaimed"
        df["to_reclaim_pct"] = (-df["vs_vwap_pct"]).where(dropped).round(2)
        # 1 = closest to a buy. Blank = not an opportunity now.
        df["opportunity"] = ""
        df.loc[ok & ~dropped & ~reclaimed, "opportunity"] = "4 high score, no drop yet"
        df.loc[~ok & (df["live_score"] >= min_score - 10) & dropped, "opportunity"] = "3 dropped, score just short"
        df.loc[ok & dropped, "opportunity"] = "2 dropped, buys if it climbs back to VWAP"
        df.loc[ok & reclaimed & (df["traded"] != "yes"), "opportunity"] = "1 reclaimed with a high score"
        df.loc[df["traded"] == "yes", "opportunity"] = "0 traded today"
        if late:
            df.loc[df["opportunity"].str[:1].isin(["1", "2", "3", "4"]), "opportunity"] += " (too late to buy today)"
        df["_o"] = df["opportunity"].str[:1].replace("", "9")
        df = df.sort_values(["_o", "to_reclaim_pct", "live_score"], ascending=[True, True, False]).drop(columns="_o")
        df.insert(0, "as_of_ny", self.now.strftime("%H:%M"))
        df.to_csv(self.day_dir / "scan.csv", index=False)
        self.log("scan", stocks=len(df), live_70_plus=int((df["live_score"] >= 70).sum()),
                 evening_70_plus=int((df["evening_score"] >= 70).sum()),
                 dropped_waiting=int((df["status"] == "dropped, waiting for reclaim").sum()),
                 reclaimed=int((df["status"] == "reclaimed").sum()),
                 opportunities=int(df["opportunity"].str[:1].isin(["1", "2", "3"]).sum()))

    # --- summary ------------------------------------------------------------------
    def summary(self) -> None:
        ev = []
        f = self.day_dir / "events.jsonl"
        if f.exists():
            ev = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        today = self.today.date().isoformat()
        t = self.trades[self.trades["date"] == today]
        lines = [f"# Paper trading, {today}", "", f"Updated {pd.Timestamp.now(tz=NY):%H:%M} New York.", "",
                 "| Sleeve | Balance | Today net | Trades today | Open |", "|---|---|---|---|---|"]
        for sl in self.cfg["sleeves"]:
            m = self.sleeve_money(sl)
            lines.append(f"| {sl} | ${m['balance']:.2f} | ${m['realised_today']:+.2f} | {int((t['sleeve'] == sl).sum())} | {m['open']} |")
        lines += ["", "## Closed trades today", ""]
        lines += [f"- {r.sleeve} {r.symbol}: {r.qty} @ {r.entry_price} -> {r.exit_price} ({r.exit_reason}), net ${r.net_usd:+.2f}"
                  for r in t.itertuples()] or ["None."]
        lines += ["", "## Open", ""]
        lines += [f"- {p['sleeve']} {p['symbol']}: {p['qty']} @ {p['entry']}, stop {p['stop_price']}" for p in self.st["positions"]] or ["None."]
        sig = [e for e in ev if e["kind"] == "signal"]
        lines += ["", f"## Signals: {len(sig)}", ""]
        reasons = pd.Series([e.get("why") or "bought" for e in sig]).value_counts()
        lines += [f"- {k}: {v}" for k, v in reasons.items()] or ["None."]
        other = [e for e in ev if e["kind"] in ("reject", "unresolved", "unfilled", "error", "sell_fallback_market")]
        lines += ["", f"## Rejections, unresolved orders and errors: {len(other)}", ""]
        lines += [f"- {e['time']} {e['kind']} {e.get('sleeve', '')} {e.get('symbol', '')}: {e.get('why') or e.get('note') or e.get('status', '')}"
                  for e in other] or ["None."]
        (self.day_dir / "summary.md").write_text("\n".join(lines) + "\n")

    # --- pre-market (James, 5 Dec 2026: start the scanner 30 minutes before the open) -----
    def premarket(self, clock: dict) -> bool:
        """Before the open: record gappers, news and earnings for every eligible stock. Never trades.

        Runs when the next open is today and at most `premarket.minutes_before_open` away. Writes
        <day>/premarket.csv (rewritten each pass) and a "premarket" event. Prices: consolidated (SIP)
        15-minute pre-market bars up to 15 minutes ago (the free plan's delay) and the latest IEX trade,
        whichever is newer; a stock with neither has no pre-market price. Live scores need today's
        regular-session bars, so they start with the 10:02 New York pass as before.
        Returns True if this was a pre-market pass.
        """
        pm = self.cfg.get("premarket", {})
        try:
            nxt = pd.Timestamp(clock["next_open"]).tz_convert(NY)
        except (KeyError, TypeError, ValueError):
            return False
        mins = (nxt - self.now).total_seconds() / 60
        if nxt.normalize().tz_localize(None) != self.today or not 0 < mins <= pm.get("minutes_before_open", 35):
            return False
        try:                                                     # strategy switcher forward test: fix today's picks (records only)
            from tradebot.pipeline import switcher
            sw = switcher.finalize(self.state, self.now, self.alp)
            if sw is not None:
                self.log("switcher", signal_date=sw.get("signal_date"), stale_conditions=sw.get("stale_conditions"),
                         picks=[f"{p['symbol']} {p['side']} ({p['strategy']} {p['tier']})" for p in sw.get("picks", [])])
        except Exception as e:                                   # noqa: BLE001 - records only; never stops the pass
            self.log("error", note=f"strategy switcher picks failed: {type(e).__name__}: {e}")
        self.switcher_recheck("premarket")                       # the candidates against pre-market prices (records only)
        try:                                                     # pre-market gap fade list, from 09:15 New York (records only)
            from tradebot.pipeline import extfade, switcher
            ef = extfade.scan(self.state, self.now, self.alp, switcher.read_switch(self.state),
                              self.rules["universe"]["excluded_symbols"])
            if ef is not None:
                self.log("extfade", universe=ef["universe"], active=ef["active_out_of_hours"],
                         signals=[f"{r['symbol']} {r['tier']} gap {100 * r['pm_gap']:+.0f}% vol {r['ext_ratio']:.1f}x" for r in ef["signals"]][:15])
        except Exception as e:                                   # noqa: BLE001 - records only; never stops the pass
            self.log("error", note=f"pre-market gap fade scan failed: {type(e).__name__}: {e}")
        sc = scores.load_or_compute(self.alp, self.rules, self.today, self.day_dir / "scores.csv")
        sc["eligible"] = sc["eligible"].astype(str) == "True"
        syms = sorted(sc.index[sc["eligible"]])
        start = (self.today + pd.Timedelta(hours=4)).tz_localize(NY).tz_convert("UTC")      # pre-market opens 04:00
        now = self.now.tz_convert("UTC")
        sip_until = now - pd.Timedelta(minutes=15, seconds=5)
        sip = self.alp.bars(syms, "15Min", start, sip_until, feed="sip") if sip_until > start else pd.DataFrame(columns=["symbol", "t", "c", "v"])
        _, trades = self.alp.latest(syms)
        tags, earn = self.news()["tags"], self.news()["earnings"]["by_symbol"]
        rows = []
        for sym in syms:
            b = sip[sip["symbol"] == sym]
            px, at, src = None, None, None
            if len(b):
                px, at, src = float(b["c"].iloc[-1]), b["t"].iloc[-1] + pd.Timedelta(minutes=15), "sip"
            t = trades.get(sym)
            if t and t.get("p") and pd.Timestamp(t["t"]) >= start and (at is None or pd.Timestamp(t["t"]) > at):
                px, at, src = float(t["p"]), pd.Timestamp(t["t"]), "iex"
            prev = float(sc.loc[sym, "close"])
            vol = float(b["v"].sum()) if len(b) else 0.0
            rows.append(dict(as_of_ny=self.now.strftime("%H:%M"), symbol=sym, evening_score=sc.loc[sym, "score"], prev_close=round(prev, 2),
                             premarket_price=px, price_time_ny=at.tz_convert(NY).strftime("%H:%M") if at is not None else None, source=src,
                             gap_pct=round((px / prev - 1) * 100, 2) if px and prev else None,
                             premarket_volume=int(vol), premarket_dollar_volume_k=round(vol * (px or prev) / 1e3, 1),
                             news_24h=tags[sym]["n_24h"] if sym in tags else 0,
                             news_labels="; ".join(tags[sym]["labels"]) if sym in tags else "",
                             news_warnings="; ".join(tags[sym]["warnings"]) if sym in tags else "",
                             earnings_in_days=earn[sym]["days_away"] if sym in earn else None))
        df = pd.DataFrame(rows)
        if len(df):
            df = df.assign(_a=df["gap_pct"].abs()).sort_values("_a", ascending=False, na_position="last").drop(columns="_a")
        df.to_csv(self.day_dir / "premarket.csv", index=False)
        g = pm.get("gapper_pct", 3.0)
        priced = df[df["gap_pct"].notna()] if len(df) else df
        up, down = priced[priced["gap_pct"] >= g], priced[priced["gap_pct"] <= -g]
        self.log("premarket", minutes_to_open=round(mins), stocks=len(df), priced=len(priced), gappers_up=len(up), gappers_down=len(down),
                 top_up=[f"{r.symbol} {r.gap_pct:+.1f}%" for r in up.head(5).itertuples()],
                 top_down=[f"{r.symbol} {r.gap_pct:+.1f}%" for r in down.head(5).itertuples()],
                 with_news=int((df["news_24h"] > 0).sum()) if len(df) else 0)
        self.save()
        return True

    # --- one pass -----------------------------------------------------------------
    def run(self) -> None:
        clock = self.alp.clock()
        if not clock["is_open"] and self.premarket(clock):
            return                                               # pre-market: scan and record only, no orders
        if not clock["is_open"]:
            print("Market closed; nothing to do.")
            if self.st["positions"]:
                self.log("error", note="market closed with positions still recorded", positions=[p["symbol"] for p in self.st["positions"]])
                self.save()
            return
        if 0 <= self.minute < self.cfg.get("premarket", {}).get("late_pick_minutes", 45):
            # no pre-market pass fixed the switcher's picks (GitHub was late or down): fix them now, flagged late.
            # Same inputs as 09:00 (last night's candidates); the entry is still scored at the official open.
            try:
                from tradebot.pipeline import switcher
                sw = switcher.finalize(self.state, self.now, self.alp, late=True)
                if sw is not None:
                    self.log("switcher", late=True, signal_date=sw.get("signal_date"),
                             picks=[f"{p['symbol']} {p['side']} ({p['strategy']} {p['tier']})" for p in sw.get("picks", [])])
            except Exception as e:                               # noqa: BLE001 - records only; never stops the pass
                self.log("error", note=f"strategy switcher late picks failed: {type(e).__name__}: {e}")
        sc = scores.load_or_compute(self.alp, self.rules, self.today, self.day_dir / "scores.csv")
        sc["eligible"] = sc["eligible"].astype(str) == "True"
        syms = sorted(set(sc.index[sc["eligible"]]) | {p["symbol"] for p in self.st["positions"]})
        bars = self.today_bars(syms) if self.last_done >= 0 else {}
        self.manage(bars)
        s = self.cfg["strategy"]
        lv = self.live_scores(bars) if bars else None
        trade_sc = sc
        if lv is not None and self.cfg["strategy"].get("score_source", "live") == "live":
            # trade on the score as it stands on the latest completed 15-minute bars
            trade_sc = sc.assign(evening_score=sc["score"], score=lv["live_score"].reindex(sc.index),
                                 eligible=sc["eligible"] & lv["live_eligible"].reindex(sc.index).fillna(False).astype(bool))
        if s["first_signal_bar"] <= self.last_done <= s["last_signal_bar"] + s["late_bars_allowed"]:
            self.enter(bars, trade_sc)
        if bars:
            try:
                self.scan(bars, sc, lv)
            except Exception as e:  # noqa: BLE001 - the scan is for display; it must never stop the state being saved
                self.log("error", note=f"scan failed: {type(e).__name__}: {e}")
        self.switcher_recheck("open" if self.last_done < 0 else "scan")
        self.log("pass", bar=self.last_done, open=len(self.st["positions"]))
        self.save()
        self.summary()

    def switcher_recheck(self, phase: str) -> None:
        """Strategy switcher forward test: log today's candidates against the live price (records only, no orders)."""
        try:
            from tradebot.crawler import news as cn
            from tradebot.pipeline import switcher
            halts = {}
            for sig in cn.read_signals(self.state / "crawler", self.now.tz_convert("UTC"), 1):
                if sig.get("type") == "trading-halt" and sig.get("ticker") and str(sig.get("first_seen_at", ""))[:10] == str(self.today.date()):
                    halts[sig["ticker"]] = sig["first_seen_at"]
            rows = switcher.recheck(self.state, self.now, self.alp, phase, self.last_done, halts)
            if rows:
                self.log("switcher_recheck", phase=phase, candidates=len(rows),
                         moved=[f"{r['symbol']} {r['move_pct']:+.1f}%" for r in rows if r.get("move_pct") is not None][:10])
        except Exception as e:                                   # noqa: BLE001 - records only; never stops the pass
            self.log("error", note=f"strategy switcher re-check failed: {type(e).__name__}: {e}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default=str(ROOT / "data" / "paper"))
    ap.add_argument("--config", default=str(ROOT / "config" / "paper.yaml"))
    ap.add_argument("--dry-run", action="store_true", help="decide and log, but send no orders")
    ap.add_argument("--shadow", action="store_true",
                    help="the server's shadow run (docs/server-jobs.md): --dry-run, and no order, change or cancel ever reaches Alpaca")
    ap.add_argument("--broker", choices=("alpaca", "ibkr"), default="alpaca",
                    help="where orders go; ibkr = IBKR paper via TWS/IB Gateway, market data still from Alpaca (docs/ibkr.md)")
    a = ap.parse_args()
    cfg = yaml.safe_load(open(a.config))
    broker = Alpaca()
    if a.shadow:
        from tradebot.paper.alpaca import ShadowAlpaca
        if a.broker != "alpaca":
            ap.error("--shadow works with the Alpaca broker only")
        broker, a.dry_run = ShadowAlpaca(), True
    if a.broker == "ibkr":
        from tradebot.broker.ibkr import IBKR, Hybrid
        broker = Hybrid(broker, IBKR())
    tr = Trader(Path(a.state), broker, cfg, load_rulebook(), dry_run=a.dry_run)
    try:
        tr.run()
    except Exception as e:  # noqa: BLE001 - always keep the log, then fail the job so it shows red
        tr.log("error", note=f"{type(e).__name__}: {e}", trace=traceback.format_exc()[-1500:])
        tr.save()
        tr.summary()
        return 1
    finally:
        if a.broker == "ibkr":
            broker.orders.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
