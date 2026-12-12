"""Hourly intraday pattern engine: movers, control bands, pattern tags, revisits and the research hand-off.

One call of `Engine.run()` does whatever is due and nothing else, so it is safe to call on every 15-minute
bot pass: it returns at once (no network) until the next hourly window is both finished and visible on the
15-minute-delayed feed. Missed runs are caught up from the bars: the queue of work is "every window with no
submission file" plus "every row whose later outcome is still blank".

Files, all under <state>/intraday_patterns/ (branch paper-log):
    days/<date>/obs_<HHMM>.csv.gz     rows recorded for the window ending HH:MM New York (features and tags)
    days/<date>/outcomes.csv          what each row did 1 hour, 2 hours and at the close later
    days/<date>/early.csv             whole-market table: move after 15/30/45 minutes -> how the hour ended
    days/<date>/transitions.csv       whole-market table: this hour's band -> next hour's move
    days/<date>/bands.csv             how many stocks landed in each band
    days/<date>/hourly/<HHMM>.json    the hourly submission to the research loop (.md beside it)
    knowledge.json / knowledge.md     running statistics per pattern, band, time of day
    autolab_inbox.jsonl               strategy ideas for the research loop's backlog (ids H-...)
    queue.json                        submissions the research loop has not acknowledged yet
    latest.json, latest.md, status.json
"""
from __future__ import annotations

import json
import math
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd

from . import clock, patterns
from .clock import NY, Window

BASE = "intraday_patterns"
HORIZONS = ("1h", "2h", "close")
_FUND = re.compile(r"\b(ETF|ETFs|ETN|ETNs|Fund|ProShares|Direxion|iShares|SPDR|Invesco|VanEck|WisdomTree|2X|3X|Daily|Bull|Bear|"
                   r"Acquisition Corp\w*|Warrants?|Units?|Rights?|Preferred|Notes|Depositary Shares)\b", re.I)
FEATURES = ["win_ret", "up_ext", "dn_ext", "close_loc", "range_pct", "day_ret_open", "gap", "day_ret", "max_5m_move",
            "mins_to_extreme", "ret_15m", "ret_30m", "ret_45m", "volshare_15m", "volshare_30m", "volshare_45m", "win_vol",
            "win_dollar_vol", "rvol", "vol_half_ratio", "vol_spike", "up_vol_share", "flow", "vwap_dist", "above_vwap_share",
            "range_vs_prior", "dollar_vol_vs_prior", "dist_day_high", "dist_day_low", "swings"]
COMPARE = ["rvol", "vol_spike", "volshare_15m", "up_vol_share", "flow", "vwap_dist", "above_vwap_share", "range_pct",
           "close_loc", "gap", "day_ret_open", "dist_day_high", "dollar_vol_vs_prior", "range_vs_prior", "win_dollar_vol"]
FORMATIONS = ["bull_flag", "bear_flag", "asc_triangle", "desc_triangle", "double_top", "double_bottom", "head_shoulders",
              "inv_head_shoulders", "breakout_confirmed", "breakout_unconfirmed", "breakdown_confirmed", "breakdown_unconfirmed",
              "consolidation", "higher_highs_lows", "lower_highs_lows"]
# Order-flow features from the server's recorder (tape.py), tested against the stock's next hour
TAPE_FEATURES = ["trade_imb", "trade_imb_last15", "buy_share", "ofi_norm_last15", "l1_imb", "l1_imb_last15", "depth_imb5_last",
                 "block_share", "spread_bps", "of_ret"]
TAPE_MIN_MINUTES = 30          # a stock must have streamed for half the hour to count
FAILURES = ["failed_breakout", "false_breakdown", "exhaustion_up", "exhaustion_down", "vwap_reject", "vwap_loss"]


def band_name(r: float, edges=(0.05, 0.10, 0.15)) -> str:
    a = abs(r)
    names = [f"{int(lo * 100)}-{int(hi * 100)}%" for lo, hi in zip((0,) + tuple(edges[:-1]), edges)] + [f"{int(edges[-1] * 100)}%+"]
    return ("up " if r >= 0 else "down ") + names[sum(a >= e for e in edges)]


def bucket(idx: int) -> str:
    return "early" if idx <= 1 else "mid" if idx <= 4 else "late"


def _r(x, nd=4):
    if x is None or (isinstance(x, float) and (math.isnan(x) or math.isinf(x))):
        return None
    return round(float(x), nd) if isinstance(x, (float, np.floating)) else (int(x) if isinstance(x, np.integer) else x)


def _pct(x, nd=2):
    return None if x is None or pd.isna(x) else round(float(x) * 100, nd)


class Engine:
    def __init__(self, state: Path, alp, cfg: dict, now: pd.Timestamp | None = None, log=print):
        self.state, self.alp, self.cfg, self.log = Path(state), alp, cfg, log
        self.base = self.state / BASE
        self.now = (now or pd.Timestamp.now(tz="UTC")).tz_convert("UTC")
        s = cfg["schedule"]
        self.delay, self.margin, self.wmin = s["data_delay_minutes"], s["margin_seconds"], s["window_minutes"]
        self.edges = tuple(cfg["bands"])
        self.requests, self.pause = 0, 0.0        # pause: seconds between requests (backfills share the bots' rate limit)
        self._symbols: list[str] | None = None

    # ------------------------------------------------------------------ small file helpers
    def _json(self, name: str, default):
        f = self.base / name
        try:
            return json.loads(f.read_text()) if f.exists() else default
        except ValueError:
            return default

    def _put(self, name: str, obj) -> None:
        f = self.base / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(obj if isinstance(obj, str) else json.dumps(obj, indent=1, default=str))

    def day_dir(self, day: str) -> Path:
        return self.base / "days" / day

    # ------------------------------------------------------------------ order flow from the server (tape.py)
    def tape(self, day: str, key: str) -> pd.DataFrame | None:
        """The server's order-flow features for one window, or None if they have not arrived yet."""
        f = self.state / "server" / "intraday_tape" / day / f"{key}.csv"
        if not f.exists():
            return None
        try:
            return pd.read_csv(f, dtype={"symbol": str, "window": str})
        except (ValueError, OSError):
            return None

    def tape_history(self) -> pd.DataFrame:
        """Every window's order-flow rows, with what the stock did the NEXT hour (its next window's mid against this
        window's closing mid). Only stocks that streamed for half of both hours count."""
        root = self.state / "server" / "intraday_tape"
        days = sorted(p.name for p in root.glob("20??-??-??") if p.is_dir())[-self.cfg["knowledge"]["history_days"]:]
        frames = []
        for d in days:
            fs = sorted((root / d).glob("*.csv"))
            if not fs:
                continue
            t = pd.concat([pd.read_csv(f, dtype={"symbol": str, "window": str}) for f in fs], ignore_index=True)
            if t.empty:
                continue
            t = t[t["minutes"] >= TAPE_MIN_MINUTES].sort_values(["symbol", "window"])
            nxt = t.groupby("symbol")[["mid_end", "window"]].shift(-1)
            t["fwd_next"] = np.where(nxt["window"].notna(), nxt["mid_end"] / t["mid_end"] - 1, np.nan)
            frames.append(t.assign(date=d))
        return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()

    def tape_knowledge(self, today: str) -> list[dict]:
        """For each order-flow feature: does it line up with the next hour? Rank correlation within each hour across
        the streamed stocks, averaged by day (t by day), and the next-hour gap between the top and bottom thirds."""
        t, k = self.tape_history(), self.cfg["knowledge"]
        if t.empty or "fwd_next" not in t:
            return []
        t = t[t["fwd_next"].notna()].copy()
        t["fwd_next"] = t["fwd_next"].clip(-k["clip_pct"] / 100, k["clip_pct"] / 100)
        out = []
        for ftr in TAPE_FEATURES:
            x = t[t[ftr].notna()] if ftr in t else pd.DataFrame()
            if len(x) < 20:
                continue
            per_hour, spreads = [], []
            for (d, w), g in x.groupby(["date", "window"]):
                if len(g) < 6 or g[ftr].nunique() < 3:
                    continue
                per_hour.append((d, g[ftr].rank().corr(g["fwd_next"].rank())))
                q = g[ftr].rank(pct=True)
                spreads.append((d, g.loc[q >= 2 / 3, "fwd_next"].mean() - g.loc[q <= 1 / 3, "fwd_next"].mean()))
            if not per_hour:
                continue
            ic = pd.DataFrame(per_hour, columns=["date", "ic"]).dropna().groupby("date")["ic"].mean()
            sp = pd.DataFrame(spreads, columns=["date", "sp"]).dropna().groupby("date")["sp"].mean()
            tt = ic.mean() / (ic.std(ddof=1) / np.sqrt(len(ic))) if len(ic) >= 3 and ic.std(ddof=1) > 0 else None
            row = {"feature": ftr, "rows": int(len(x)), "stocks": int(x["symbol"].nunique()), "days": int(ic.size),
                   "hours": len(per_hour), "rank_corr_next_hour": _r(ic.mean(), 3), "t_by_day": _r(tt, 2),
                   "top_minus_bottom_third_pct": _pct(sp.mean()), "first_seen": x["date"].min()}
            ho, inv = k["handoff"], k["investigate"]
            a = abs(tt) if tt is not None else 0
            row["status"] = ("strategy candidate (needs the research loop's backtest)"
                             if row["days"] >= ho["days"] and a >= ho["t"] and abs(row["top_minus_bottom_third_pct"] or 0)
                             >= ho["net_pct"] + k["est_round_trip_cost_pct"]
                             else "needs further investigation" if row["days"] >= 5 and a >= inv["t"]
                             else "new today" if row["first_seen"] == today else "tracking (too little evidence)")
            out.append(row)
        return sorted(out, key=lambda r: -(abs(r["t_by_day"]) if r["t_by_day"] is not None else 0))

    # ------------------------------------------------------------------ data in
    def symbols(self) -> list[str]:
        if self._symbols is None:
            u = self.cfg["universe"]
            self._symbols = sorted(a["symbol"] for a in self.alp.assets()
                                   if a.get("tradable") and a.get("exchange") in u["exchanges"]
                                   and a["symbol"] not in u["exclude"] and not _FUND.search(a.get("name") or "")
                                   and a["symbol"].isalpha())
        return self._symbols

    def bars(self, symbols: list[str], timeframe: str, start: str, end: str, chunk: int, adjustment: str = "raw") -> pd.DataFrame:
        """Consolidated (SIP) bars; `end` is the START time of the last bar wanted, so nothing unfinished comes back."""
        cols = {k: [] for k in ("symbol", "t", "o", "h", "l", "c", "v", "vw", "n")}
        for i in range(0, len(symbols), chunk):
            p = {"symbols": ",".join(symbols[i:i + chunk]), "timeframe": timeframe, "start": start, "end": end,
                 "limit": 10000, "feed": "sip", "adjustment": adjustment, "sort": "asc"}
            while True:
                js = self.alp.bars_page(p)
                self.requests += 1
                if self.pause:
                    time.sleep(self.pause)
                for sym, bs in (js.get("bars") or {}).items():
                    for b in bs:
                        cols["symbol"].append(sym)
                        for k in ("t", "o", "h", "l", "c", "v"):
                            cols[k].append(b[k])
                        cols["vw"].append(b.get("vw") or b["c"])
                        cols["n"].append(b.get("n") or 0)
                if not js.get("next_page_token"):
                    break
                p["page_token"] = js["next_page_token"]
        df = pd.DataFrame(cols)
        df["t"] = pd.to_datetime(df["t"], utc=True)
        return df

    def scan(self, w: Window) -> pd.DataFrame:
        """Every stock's move over one finished window, from 15-minute bars. Index: symbol."""
        df = self.bars(self.symbols(), "15Min", w.start.isoformat(), (w.end - pd.Timedelta(minutes=15)).isoformat(), 2000)
        if df.empty:
            return pd.DataFrame()
        df["slot"] = ((df["t"] - w.start).dt.total_seconds() // 900).astype(int)
        df["dv"] = df["v"] * df["vw"]
        g = df.groupby("symbol", sort=True)
        out = pd.DataFrame({"o": g["o"].first(), "c": g["c"].last(), "h": g["h"].max(), "l": g["l"].min(), "v": g["v"].sum(),
                            "n": g["n"].sum(), "dv": g["dv"].sum(), "nbars": g["o"].size(), "first_slot": g["slot"].min()})
        out["ret"] = out["c"] / out["o"] - 1
        for m in (15, 30, 45):
            if m >= w.minutes:
                continue
            gg = df[df["slot"] < m // 15].groupby("symbol")
            out[f"c{m}"], out[f"dv{m}"], out[f"n{m}"] = gg["c"].last(), gg["dv"].sum(), gg["n"].sum()
        u, scale = self.cfg["universe"], w.minutes / 60
        need_bars = math.ceil(0.75 * w.minutes / 15)
        out["eligible"] = ((out[["o", "c"]].min(axis=1) >= u["min_price"]) & (out["dv"] >= u["min_dollar_volume"] * scale)
                           & (out["n"] >= u["min_trades"] * scale) & (out["nbars"] >= need_bars) & (out["first_slot"] == 0))
        out["band"] = [band_name(r, self.edges) for r in out["ret"]]
        return out

    def daily(self, symbols: list[str], day: str) -> dict[str, tuple[float, float]]:
        """Previous close and 20-day average volume (split-adjusted), from days BEFORE `day` only."""
        if not symbols:
            return {}
        start = (pd.Timestamp(day) - pd.Timedelta(days=45)).strftime("%Y-%m-%d")
        end = (pd.Timestamp(day) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
        df = self.bars(symbols, "1Day", start, end, 1000, adjustment="split")
        return {s: (float(d["c"].iloc[-1]), float(d["v"].tail(20).mean())) for s, d in df.groupby("symbol")}

    # ------------------------------------------------------------------ one window
    def select(self, sc: pd.DataFrame, w: Window, day: str) -> pd.DataFrame:
        """Who gets a full row: every 10%+ mover, a random sample of the 5-10% band and a random control group
        from the 0-5% band. `weight` = how many stocks each sampled row stands for."""
        s, e = self.cfg["sample"], sc[sc["eligible"]]
        rng = np.random.default_rng([s["seed"], int(day.replace("-", "")), w.idx])
        a = e["ret"].abs()
        parts = [e[a >= s["keep_all_from"]].assign(sample="mover", weight=1.0)]
        for side in (e["ret"] >= 0, e["ret"] < 0):
            mid = e[(a >= self.edges[0]) & (a < s["keep_all_from"]) & side]
            take = mid if len(mid) <= s["mid_band_per_side"] else mid.loc[rng.choice(mid.index, s["mid_band_per_side"], replace=False)]
            parts.append(take.assign(sample="mover", weight=len(mid) / max(len(take), 1)))
        ctl = e[a < self.edges[0]]
        take = ctl if len(ctl) <= s["controls"] else ctl.loc[rng.choice(ctl.index, s["controls"], replace=False)]
        parts.append(take.assign(sample="control", weight=len(ctl) / max(len(take), 1)))
        return pd.concat(parts)[["sample", "band", "weight", "n", "ret"]].rename(columns={"n": "n_trades", "ret": "scan_ret"})

    def tables(self, sc: pd.DataFrame, prev: pd.DataFrame | None, w: Window, prev_w: Window | None) -> tuple[list, list, list]:
        """Whole-market tables (no sampling). early: where a stock stood after 15/30/45 minutes, judged with what
        was known at that minute, against how the hour ended. transitions: last hour's band against this hour's move."""
        u, early, trans = self.cfg["universe"], [], []
        for m in (15, 30, 45):
            if f"c{m}" not in sc:
                continue
            ok = ((sc["o"] >= u["min_price"]) & (sc[f"dv{m}"] >= u["min_dollar_volume"] * m / 60)
                  & (sc[f"n{m}"] >= u["min_trades"] * m / 60) & (sc["first_slot"] == 0))
            d = sc[ok].copy()
            d["r"] = d[f"c{m}"] / d["o"] - 1
            d["rest"] = (d["c"] / d[f"c{m}"] - 1).clip(-0.5, 0.5)
            d["eb"] = [band_name(r, self.edges) for r in d["r"]]
            big = d["ret"].abs() >= self.edges[-1]
            for eb, x in d.groupby("eb"):
                same = np.sign(x["ret"]) == np.sign(x["r"])
                early.append({"window": w.key, "minute": m, "early_band": eb, "n": len(x), "sum_rest": _r(x["rest"].sum(), 6),
                              "sumsq_rest": _r((x["rest"] ** 2).sum(), 6), "n_end_15": int((big[x.index] & same).sum()),
                              "n_faded": int((~same | (x["ret"].abs() < 0.5 * x["r"].abs())).sum())})
        if prev is not None and len(prev):
            d = prev[prev["eligible"]].join(sc[["c"]].rename(columns={"c": "c_next"}), how="inner")
            d["nx"] = (d["c_next"] / d["c"] - 1).clip(-0.5, 0.5)
            for b, x in d.groupby("band"):
                trans.append({"window": prev_w.key, "band": b, "n": len(x), "sum_next": _r(x["nx"].sum(), 6),
                              "sumsq_next": _r((x["nx"] ** 2).sum(), 6), "n_up5": int((x["nx"] >= 0.05).sum()),
                              "n_dn5": int((x["nx"] <= -0.05).sum())})
        e = sc[sc["eligible"]]
        bands = [{"window": w.key, "band": b, "n": int(n)} for b, n in e["band"].value_counts().items()]
        bands.append({"window": w.key, "band": "scanned", "n": len(sc)})
        return early, trans, bands

    # ------------------------------------------------------------------ one day
    def process_day(self, day: str, now: pd.Timestamp, backfill: bool = False) -> dict:
        sess = clock.session(self.alp, day)
        if sess is None:
            return {"day": day, "market": "closed"}
        open_, close = sess
        wins = clock.windows(open_, close, self.wmin, self.delay, self.margin)
        vis = min(clock.visible_until(now, self.delay, self.margin), close)
        dd = self.day_dir(day)
        done = {f.stem for f in (dd / "hourly").glob("*.json")} if (dd / "hourly").exists() else set()
        due = [w for w in wins if w.end <= vis and w.key not in done]
        nvis, nclose = int((vis - open_).total_seconds() // 300), int((close - open_).total_seconds() // 300)
        out = pd.read_csv(dd / "outcomes.csv", dtype={"symbol": str, "window": str}) if (dd / "outcomes.csv").exists() else \
            pd.DataFrame(columns=["window", "symbol", "at"] + [f"{k}_{h}" for h in HORIZONS for k in ("fwd", "best", "worst")])
        targets = {"1h": 12, "2h": 24}

        def pending(o: pd.DataFrame) -> pd.Series:
            p = pd.Series(False, index=o.index)
            for h in HORIZONS:
                tgt = o["at"] + targets[h] if h in targets else pd.Series(nclose, index=o.index)
                p |= o[f"fwd_{h}"].isna() & (tgt <= nclose) & (tgt <= nvis) & (tgt > o["at"])
            return p

        res = {"day": day, "open": open_, "close": close, "wins": wins, "due": [w.key for w in due], "visible_until": vis}
        if not due and not pending(out).any():
            res["finished"] = vis >= close
            return res

        # 1. whole-market scans for the windows that are due (and the one before each, for the transition table)
        scans: dict[int, pd.DataFrame] = {}
        metas: dict[int, pd.DataFrame] = {}
        for w in due:
            scans[w.idx] = self.scan(w)
            if scans[w.idx].empty:
                continue
            prev_w = wins[w.idx - 1] if w.idx else None
            if prev_w is not None and prev_w.idx not in scans:
                scans[prev_w.idx] = self.scan(prev_w)
            early, trans, bands = self.tables(scans[w.idx], scans.get(w.idx - 1), w, prev_w)
            for name, rows in (("early", early), ("transitions", trans), ("bands", bands)):
                if rows:
                    f = dd / f"{name}.csv"
                    f.parent.mkdir(parents=True, exist_ok=True)
                    new = pd.DataFrame(rows)
                    if f.exists():                     # a re-run of a window replaces its lines, never doubles them
                        old = pd.read_csv(f, dtype={"window": str})
                        new = pd.concat([old[~old["window"].isin(set(new["window"]))], new], ignore_index=True)
                    new.to_csv(f, index=False)
            metas[w.idx] = self.select(scans[w.idx], w, day)
        # 2. what a 10%+ mover looked like one window earlier (recorded with that window's information only)
        pre: dict[int, pd.DataFrame] = {}
        for w in due:
            if w.idx == 0 or w.idx not in metas:
                continue
            sc = scans[w.idx]
            movers = sc.index[sc["eligible"] & (sc["ret"].abs() >= self.cfg["sample"]["precursor_from"])]
            f = dd / f"obs_{wins[w.idx - 1].key}.csv.gz"
            have = set(metas[w.idx - 1].index) if w.idx - 1 in metas else \
                set(pd.read_csv(f, usecols=["symbol"], dtype=str)["symbol"]) if f.exists() else set()
            new = [s for s in movers if s not in have]
            if new:
                pre[w.idx - 1] = pd.DataFrame({"sample": "precursor", "band": "", "weight": np.nan, "n_trades": np.nan,
                                               "scan_ret": np.nan}, index=new)
        # 3. 5-minute bars for the recorded stocks (new rows and rows still waiting for an outcome)
        need = set(out.loc[pending(out), "symbol"])
        for m in list(metas.values()) + list(pre.values()):
            need |= set(m.index)
        need = sorted(need)
        b5 = self.bars(need, "5Min", open_.isoformat(), (vis - pd.Timedelta(minutes=5)).isoformat(), 400) if need and nvis > 0 else pd.DataFrame()
        grids = {s: patterns.grid(d, open_, vis) for s, d in b5.groupby("symbol")} if len(b5) else {}
        new_syms = sorted({s for m in list(metas.values()) + list(pre.values()) for s in m.index})
        daily = self.daily(new_syms, day)
        # 4. describe each new row with bars up to its own window's end
        new_obs: dict[str, pd.DataFrame] = {}
        added: list[dict] = []
        for idx in sorted(set(metas) | set(pre)):
            w = wins[idx]
            ws, we = int((w.start - open_).total_seconds() // 300), int((w.end - open_).total_seconds() // 300)
            rows = []
            for src in (metas.get(idx), pre.get(idx)):
                if src is None:
                    continue
                for sym, m in src.iterrows():
                    g = grids.get(sym)
                    if g is None or g["first"] >= we:
                        continue
                    pc, adv = daily.get(sym, (None, None))
                    f, tags = patterns.describe(g, ws, we, pc, adv, idx)
                    row = {"date": day, "window": w.key, "window_idx": idx, "symbol": sym, "sample": m["sample"],
                           "band": m["band"] or band_name(f["win_ret"], self.edges), "weight": _r(m["weight"], 2),
                           "n_trades": _r(m["n_trades"]), "price": f["price"], "prev_close": _r(pc), "adv20": _r(adv, 0),
                           "move_class": f["move_class"], "tags": ";".join(tags)}
                    row.update({k: _r(f.get(k), 5) for k in FEATURES})
                    rows.append(row)
                    added.append({"window": w.key, "symbol": sym, "at": we})
            if rows:
                df = pd.DataFrame(rows)
                f = dd / f"obs_{w.key}.csv.gz"
                if f.exists() and idx not in metas:    # precursor rows join a window written an hour ago
                    df = pd.concat([pd.read_csv(f, dtype={"symbol": str, "window": str}), df], ignore_index=True)
                df = df.drop_duplicates("symbol", keep="first")
                f.parent.mkdir(parents=True, exist_ok=True)
                df.to_csv(f, index=False)
                new_obs[w.key] = df
                self.write_triggers(day, w, df)
        # 5. revisit: fill in what every waiting row did 1 hour, 2 hours and at the close later
        if added:
            out = pd.concat([out, pd.DataFrame(added)], ignore_index=True).drop_duplicates(["window", "symbol"], keep="first").reset_index(drop=True)
        out["at"] = out["at"].astype(int)
        revisited = []
        for i in out.index[pending(out)]:
            g, at = grids.get(out.at[i, "symbol"]), int(out.at[i, "at"])
            for h in HORIZONS:
                tgt = at + targets[h] if h in targets else nclose
                if pd.isna(out.at[i, f"fwd_{h}"]) and at < tgt <= min(nvis, nclose):
                    oc = patterns.outcome(g, at, tgt)
                    if oc:
                        out.at[i, f"fwd_{h}"], out.at[i, f"best_{h}"], out.at[i, f"worst_{h}"] = (round(oc[k], 5) for k in ("ret", "best", "worst"))
                        revisited.append((out.at[i, "window"], out.at[i, "symbol"], h))
        dd.mkdir(parents=True, exist_ok=True)
        out.to_csv(dd / "outcomes.csv", index=False)
        res.update(new_obs=new_obs, revisited=revisited, scans=scans, metas=metas, finished=vis >= close)
        return res

    def write_triggers(self, day: str, w: Window, obs: pd.DataFrame) -> None:
        """One line per pattern that fired, keyed for the research loop to join the recorder's tape and book at the
        trigger: symbol + `trigger_ns` (window end, ns UTC; use recorder minutes with bar < trigger_ns). `streamed`
        says whether the recorder had the stock that hour (filled in when the server's file has arrived; blank = not
        known yet). Outcomes are in outcomes.csv (same date/window/symbol)."""
        t = self.tape(day, w.key)
        streamed = set(t.loc[t["minutes"] >= TAPE_MIN_MINUTES, "symbol"]) if t is not None else None
        rows = []
        for _, r in obs.iterrows():
            for tag in [x for x in str(r["tags"]).split(";") if x]:
                rows.append({"date": day, "window": w.key, "trigger_ns": int(w.end.value), "symbol": r["symbol"],
                             "pattern": tag, "direction": patterns.direction(tag), "time_of_day": bucket(w.idx),
                             "sample": r["sample"], "band": r["band"], "move_pct": _pct(r["win_ret"]),
                             "streamed": (r["symbol"] in streamed) if streamed is not None else None})
        f = self.day_dir(day) / f"triggers_{w.key}.csv"
        pd.DataFrame(rows, columns=["date", "window", "trigger_ns", "symbol", "pattern", "direction", "time_of_day", "sample",
                                    "band", "move_pct", "streamed"]).to_csv(f, index=False)

    def refresh_triggers(self, day: str) -> None:
        """Fill in `streamed` for windows whose order-flow file arrived after the hour was written."""
        for f in sorted(self.day_dir(day).glob("triggers_*.csv")):
            t = pd.read_csv(f, dtype={"symbol": str, "window": str})
            if len(t) and t["streamed"].isna().any():
                tp = self.tape(day, f.stem.split("_")[1])
                if tp is not None:
                    have = set(tp.loc[tp["minutes"] >= TAPE_MIN_MINUTES, "symbol"])
                    t["streamed"] = t["symbol"].isin(have)
                    t.to_csv(f, index=False)

    def tape_notes(self) -> dict:
        """The research loop's verdicts per pattern from joining the tape at each trigger
        (autolab/intraday_ack.json, field tape_notes: {pattern id or name: {...}})."""
        try:
            return json.loads((self.state / "autolab" / "intraday_ack.json").read_text()).get("tape_notes") or {}
        except (OSError, ValueError):
            return {}

    # ------------------------------------------------------------------ knowledge base
    def history(self) -> pd.DataFrame:
        """Every recorded row with its outcomes, across the days kept."""
        days = sorted(p.name for p in (self.base / "days").glob("*") if p.is_dir())[-self.cfg["knowledge"]["history_days"]:]
        frames = []
        for d in days:
            fs = sorted(self.day_dir(d).glob("obs_*.csv.gz"))
            if not fs:
                continue
            obs = pd.concat([pd.read_csv(f, dtype={"symbol": str, "window": str}) for f in fs], ignore_index=True)
            oc = self.day_dir(d) / "outcomes.csv"
            if oc.exists():
                obs = obs.merge(pd.read_csv(oc, dtype={"symbol": str, "window": str}).drop(columns=["at"])
                                .drop_duplicates(["window", "symbol"]), on=["window", "symbol"], how="left")
            frames.append(obs)
        if not frames:
            return pd.DataFrame()
        h = pd.concat(frames, ignore_index=True)
        h["tags"] = h["tags"].fillna("")
        h["bucket"] = [bucket(int(i)) for i in h["window_idx"]]
        for k in HORIZONS:
            if f"fwd_{k}" not in h:
                h[f"fwd_{k}"] = np.nan
        return h

    def _table(self, name: str) -> pd.DataFrame:
        fs = sorted((self.base / "days").glob(f"*/{name}.csv"))[-self.cfg["knowledge"]["history_days"]:]
        return pd.concat([pd.read_csv(f, dtype={"window": str}).assign(date=f.parent.name) for f in fs], ignore_index=True) if fs else pd.DataFrame()

    def knowledge(self, today: str) -> dict:
        k, h = self.cfg["knowledge"], self.history()
        kb = {"updated": self.now.isoformat(), "days": 0, "rows": 0, "patterns": [], "bands_next_hour": [], "early_signals": [],
              "precursors": [], "mover_profile": [], "order_flow": self.tape_knowledge(today),
              "tape_notes": self.tape_notes()}
        if h.empty:
            return kb
        clip, cost = k["clip_pct"] / 100, k["est_round_trip_cost_pct"] / 100
        kb["days"], kb["rows"] = int(h["date"].nunique()), int(len(h))
        live = h[h["sample"] != "precursor"].copy()
        first_seen: dict[str, str] = {}
        for hz in HORIZONS:
            col = f"fwd_{hz}"
            d = live[live[col].notna()].copy()
            if d.empty:
                continue
            d["f"] = d[col].clip(-clip, clip)
            d["x"] = d["f"] - d.groupby("band")["f"].transform("mean")          # move beyond what its band did anyway
            ctl = d.loc[d["sample"] == "control", "f"].mean()
            for tag in patterns.ALL_TAGS:
                has = d["tags"].str.split(";").map(lambda t: tag in t)
                for bk in ("all", "early", "mid", "late"):
                    x = d[has & ((d["bucket"] == bk) | (bk == "all"))]
                    if len(x) < 5:
                        continue
                    sgn = patterns.direction(tag)
                    per_day = x.groupby("date")["x"].mean()
                    t = per_day.mean() / (per_day.std(ddof=1) / math.sqrt(len(per_day))) if len(per_day) >= 3 and per_day.std(ddof=1) > 0 else None
                    signed = x["f"] * (sgn or 1)
                    row = {"pattern": tag, "direction": {1: "bullish", -1: "bearish", 0: "neutral"}[sgn], "time_of_day": bk,
                           "horizon": hz, "rows": len(x), "days": int(x["date"].nunique()), "stocks": int(x["symbol"].nunique()),
                           "mean_pct": _pct(x["f"].mean()), "median_pct": _pct(x["f"].median()),
                           "vs_same_band_pct": _pct(x["x"].mean()), "t_by_day": _r(t, 2), "control_mean_pct": _pct(ctl),
                           "followed_through_pct": _pct((signed > 0).mean(), 1) if sgn else None,
                           "net_in_direction_pct": _pct(signed.mean() - cost) if sgn else None,
                           "best_median_pct": _pct((x[f"best_{hz}"] if sgn >= 0 else -x[f"worst_{hz}"]).median()),
                           "worst_median_pct": _pct((x[f"worst_{hz}"] if sgn >= 0 else -x[f"best_{hz}"]).median()),
                           "first_seen": x["date"].min()}
                    row["status"] = self._status(row, today)
                    kb["patterns"].append(row)
                    first_seen.setdefault(tag, row["first_seen"])
        # whole market: this hour's band -> next hour (no sampling)
        tr = self._table("transitions")
        if len(tr):
            widx = {w: i for i, w in enumerate(sorted(tr["window"].unique()))}
            tr["bucket"] = [bucket(widx[w]) for w in tr["window"]]
            for (b, bk), x in list(tr.groupby(["band", "bucket"])) + [((b, "all"), x) for b, x in tr.groupby("band")]:
                n = x["n"].sum()
                mean, t = self._by_day(x, "sum_next")
                kb["bands_next_hour"].append({"band": b, "time_of_day": bk, "stocks": int(n), "days": int(x["date"].nunique()),
                                              "next_hour_mean_pct": _pct(mean), "t_by_day": _r(t, 2),
                                              "next_up_5_pct": _pct(x["n_up5"].sum() / n, 1), "next_down_5_pct": _pct(x["n_dn5"].sum() / n, 1)})
        # whole market: where a stock stood part-way through the hour -> how the hour ended
        ea = self._table("early")
        if len(ea):
            for (m, eb), x in ea.groupby(["minute", "early_band"]):
                n = x["n"].sum()
                mean, t = self._by_day(x, "sum_rest")
                kb["early_signals"].append({"after_minutes": int(m), "move_so_far": eb, "stocks": int(n), "days": int(x["date"].nunique()),
                                            "rest_of_hour_mean_pct": _pct(mean), "t_by_day": _r(t, 2),
                                            "ended_15_plus_same_way_pct": _pct(x["n_end_15"].sum() / n, 1),
                                            "gave_back_half_pct": _pct(x["n_faded"].sum() / n, 1)})
        # what set the next hour's big movers apart beforehand (case-control: differences, not hit rates)
        if "fwd_1h" in h:
            ctl = h[(h["sample"] == "control")]
            for side, case in (("up 10%+ in the next hour", h[h["fwd_1h"] >= 0.10]), ("down 10%+ in the next hour", h[h["fwd_1h"] <= -0.10])):
                if len(case) < 5 or len(ctl) < 20:
                    continue
                for ftr in COMPARE:
                    a, b = case[ftr].dropna(), ctl[ftr].dropna()
                    spread = (b.quantile(0.75) - b.quantile(0.25)) / 1.349        # robust: a few 100x volume prints must not set the scale
                    if len(a) < 5 or spread <= 0:
                        continue
                    kb["precursors"].append({"group": side, "feature": ftr, "cases": len(a), "case_median": _r(a.median()),
                                             "control_median": _r(b.median()), "gap_in_sd": _r((a.median() - b.median()) / spread, 2)})
            # movers against the control bands, in the hour they moved
            for bnd, x in live.groupby("band"):
                kb["mover_profile"].append({"band": bnd, "rows": len(x), **{f: _r(x[f].median()) for f in COMPARE},
                                            "sustained_pct": _pct((x["move_class"] == "sustained").mean(), 1),
                                            "reversed_pct": _pct((x["move_class"] == "reversed").mean(), 1),
                                            "top_tags": [t for t, _ in pd.Series(";".join(x["tags"]).split(";")).value_counts().head(5).items() if t]})
        notes = kb["tape_notes"]
        for r in kb["patterns"]:
            n = notes.get(r["pattern"]) or notes.get(f"H-{r['pattern']}-{r['time_of_day']}-{r['horizon']}")
            if n:
                r["tape_note"] = n
        kb["patterns"].sort(key=lambda r: (-(abs(r["t_by_day"]) if r["t_by_day"] is not None else 0), -r["rows"]))
        return kb

    @staticmethod
    def _by_day(x: pd.DataFrame, col: str) -> tuple[float, float | None]:
        """Mean over all stocks, and a t-statistic that treats each DAY as one observation (stocks on one day move together)."""
        n = x["n"].sum()
        d = x.groupby("date")[[col, "n"]].sum()
        daily = d[col] / d["n"]
        t = daily.mean() / (daily.std(ddof=1) / math.sqrt(len(daily))) if len(daily) >= 3 and daily.std(ddof=1) > 0 else None
        return x[col].sum() / n, t

    def _status(self, r: dict, today: str) -> str:
        k = self.cfg["knowledge"]
        t = abs(r["t_by_day"]) if r["t_by_day"] is not None else 0
        ho = k["handoff"]
        if (r["direction"] != "neutral" and r["rows"] >= ho["rows"] and r["days"] >= ho["days"] and t >= ho["t"]
                and (r["net_in_direction_pct"] or -9) >= ho["net_pct"] and (r["vs_same_band_pct"] or 0) * (1 if r["direction"] == "bullish" else -1) > 0):
            return "strategy candidate (needs the research loop's backtest)"
        if r["rows"] >= k["established"]["rows"] and r["days"] >= k["established"]["days"] and t >= k["established"]["t"]:
            return "established"
        if r["first_seen"] == today:
            return "new today"
        if r["rows"] >= k["investigate"]["rows"] and t >= k["investigate"]["t"]:
            return "needs further investigation"
        return "tracking (too little evidence)"

    def ideas(self, kb: dict, today: str) -> list[dict]:
        """Patterns strong enough over time become backlog ideas for the research loop. Evidence here is live
        observation only; the loop must rebuild each on intraday history and pass its gates before it counts."""
        f = self.base / "autolab_inbox.jsonl"
        already = set()
        if f.exists():
            for line in f.read_text().splitlines():
                try:
                    already.add(json.loads(line)["id"])
                except (ValueError, KeyError):
                    pass
        new = []
        for r in kb.get("order_flow", []):
            cid = f"H-orderflow-{r['feature']}-1h"
            if not r["status"].startswith("strategy candidate") or cid in already:
                continue
            up = (r["rank_corr_next_hour"] or 0) > 0
            new.append({
                "id": cid, "added": today, "source": "hourly intraday pattern engine, order flow (paper-log server/intraday_tape)",
                "side": "long + short book (short leg needs margin + borrow)",
                "idea": (f"Each hour, across the stocks the order-flow recorder streams, buy the top third by '{r['feature']}' "
                         f"(tradebot.intraday.tape) and {'short' if up else 'buy'} the bottom third"
                         f"{'' if up else ' (the sign is reversed: low values did better)'}, hold one hour."),
                "why": (f"{r['hours']} hours on {r['days']} days, {r['stocks']} stocks: rank correlation with the next hour "
                        f"{r['rank_corr_next_hour']} (t {r['t_by_day']} by day), top third minus bottom third {r['top_minus_bottom_third_pct']}% "
                        "a hour before costs. The streamed set is a watchlist of hot names, not the market. No order-flow history "
                        "exists before 9 Dec 2026 except the backfill of top movers' first hour (history/ on the server), so it "
                        "can only be judged forward or on that backfill."),
                "stats": {x: r[x] for x in ("rows", "stocks", "days", "hours", "rank_corr_next_hour", "t_by_day", "top_minus_bottom_third_pct")},
                "status": "queued for autolab gates (forward-only unless rebuilt on the backfill)", "needs_tape": True})
        for r in kb["patterns"]:
            if not r["status"].startswith("strategy candidate"):
                continue
            cid = f"H-{r['pattern']}-{r['time_of_day']}-{r['horizon']}"
            if cid in already or any(x["id"].startswith(f"H-{r['pattern']}-") for x in new):
                continue
            long = r["direction"] == "bullish"
            hold = {"1h": "1 hour", "2h": "2 hours", "close": "to the close"}[r["horizon"]]
            new.append({
                "id": cid, "added": today, "source": "hourly intraday pattern engine (paper-log intraday_patterns/knowledge.json)",
                "side": "long" if long else "short (needs margin + borrow)",
                "idea": (f"{'Buy' if long else 'Short'} a stock when '{r['pattern']}' (tradebot.intraday.patterns.describe) completes in a finished "
                         f"hourly window{'' if r['time_of_day'] == 'all' else ' in the ' + r['time_of_day'] + ' session'}; enter at the next price after the "
                         f"window ends, hold {hold}. Universe: US common stocks, $1+, $250k+ traded in the hour. Confirmation: the tag itself "
                         f"(its rules use volume and VWAP where relevant). Stop: {abs(r['worst_median_pct'] or 0) * 2:.1f}% against (twice the median "
                         f"adverse move). Target: {abs(r['best_median_pct'] or 0):.1f}% (the median best move) or the time exit."),
                "why": (f"{r['rows']} live observations on {r['days']} days ({r['stocks']} stocks): {r['net_in_direction_pct']:+.2f}% per trade in the "
                        f"pattern's direction after an estimated {self.cfg['knowledge']['est_round_trip_cost_pct']}% round trip, "
                        f"{r['vs_same_band_pct']:+.2f}% versus stocks that moved the same amount without the pattern (t {r['t_by_day']} by day), "
                        f"followed through {r['followed_through_pct']}% of the time. Measured from delayed bars at the window's last price, with no "
                        "spread, borrow or fill model. Smart-money/ICT patterns, EMA retests, ORB and VWAP dips already failed on history "
                        "(FAILED_ALREADY.md): check for overlap. Needs the gates on intraday history (autolab gappers_5min cache) before it counts."),
                "stats": {x: r[x] for x in ("rows", "days", "stocks", "mean_pct", "vs_same_band_pct", "t_by_day", "followed_through_pct",
                                            "net_in_direction_pct", "best_median_pct", "worst_median_pct")},
                "status": "queued for autolab gates",
                # a 1-2 hour hold lives or dies on the entry: test it against the tape (recorder backfill) first
                "needs_tape": r["horizon"] in ("1h", "2h"),
                "triggers": "intraday_patterns/days/<date>/triggers_<HHMM>.csv (symbol + trigger_ns to join the recorder)"})
        if new:
            f.parent.mkdir(parents=True, exist_ok=True)
            with open(f, "a") as fh:
                for x in new:
                    fh.write(json.dumps(x) + "\n")
        return new

    # ------------------------------------------------------------------ the hourly submission
    def submission(self, day: str, w: Window, res: dict, kb: dict, new_ideas: list[dict], backfill: bool) -> dict:
        obs = res["new_obs"].get(w.key, pd.DataFrame())
        sc = res["scans"].get(w.idx, pd.DataFrame())
        live = obs[obs["sample"] != "precursor"] if len(obs) else obs
        stat = {(r["pattern"], r["time_of_day"], r["horizon"]): r for r in kb["patterns"]}

        def hist(tag):
            r = stat.get((tag, "all", "1h")) or stat.get((tag, "all", "close"))
            return None if r is None else {k: r.get(k) for k in ("horizon", "rows", "days", "mean_pct", "vs_same_band_pct", "t_by_day",
                                                                 "followed_through_pct", "net_in_direction_pct", "status", "tape_note")}

        def mover(r):
            return {"symbol": r["symbol"], "move_pct": _pct(r["win_ret"]), "day_move_pct": _pct(r.get("day_ret")), "gap_pct": _pct(r.get("gap")),
                    "price": r["price"], "relative_volume": _r(r.get("rvol"), 1), "dollar_volume": _r(r.get("win_dollar_vol"), 0),
                    "vs_vwap_pct": _pct(r.get("vwap_dist")), "minutes_to_extreme": _r(r.get("mins_to_extreme")),
                    "ended": r["move_class"], "patterns": [t for t in str(r["tags"]).split(";") if t]}

        top = self.edges[-1]
        ups = [mover(r) for _, r in live[live["win_ret"] >= top].sort_values("win_ret", ascending=False).iterrows()] if len(live) else []
        downs = [mover(r) for _, r in live[live["win_ret"] <= -top].sort_values("win_ret").iterrows()] if len(live) else []
        tags = pd.Series([t for ts in live["tags"] for t in str(ts).split(";") if t]).value_counts() if len(live) else pd.Series(dtype=int)
        by_tag = {t: sorted(live.loc[live["tags"].str.split(";").map(lambda x: t in x), "symbol"])[:25] for t in tags.index}
        compare = []
        if len(live):
            for b, x in live.groupby("band"):
                compare.append({"band": b, "stocks_in_band": int(round(x["weight"].sum())), "rows": len(x),
                                **{f: _r(x[f].median(), 3) for f in COMPARE},
                                "sustained_pct": _pct((x["move_class"] == "sustained").mean(), 1),
                                "reversed_pct": _pct((x["move_class"] == "reversed").mean(), 1)})
        fails = [{"symbol": r["symbol"], "move_pct": _pct(r["win_ret"]), "high_pct": _pct(r["up_ext"]), "low_pct": _pct(r["dn_ext"]),
                  "what": [t for t in str(r["tags"]).split(";") if t in FAILURES] + (["reversed"] if r["move_class"] == "reversed" else [])}
                 for _, r in live.iterrows() if r["move_class"] == "reversed" or any(t in FAILURES for t in str(r["tags"]).split(";"))] if len(live) else []
        early_now = [r for r in (pd.read_csv(self.day_dir(day) / "early.csv", dtype={"window": str}).to_dict("records")
                                 if (self.day_dir(day) / "early.csv").exists() else []) if r["window"] == w.key]
        rev = pd.DataFrame(res["revisited"], columns=["window", "symbol", "horizon"]) if res["revisited"] else pd.DataFrame()
        cls = {"established": [], "new": [], "needs_further_investigation": [], "strategy_candidates_needing_backtest": []}
        for t in tags.index:
            sts = {r["status"] for (p, _, _), r in stat.items() if p == t}
            key = ("strategy_candidates_needing_backtest" if any(s.startswith("strategy") for s in sts) else
                   "established" if "established" in sts else "needs_further_investigation" if "needs further investigation" in sts else "new")
            cls[key].append(t)
        e = sc[sc["eligible"]] if len(sc) else sc
        return {
            "id": f"{day}T{w.key}", "trading_date": day, "analysis_period": w.label,
            "period_start": w.start.tz_convert(NY).isoformat(), "period_end": w.end.tz_convert(NY).isoformat(),
            "data_available_at": w.available_at.tz_convert(NY).isoformat(), "generated_at": self.now.isoformat(),
            "backfilled": backfill,
            "data": (f"Alpaca consolidated (SIP) bars, {self.delay} minutes delayed. Finished bars only, stamped with exchange time. "
                     "These are research observations of a past hour, never live trading signals."),
            "market": {"stocks_scanned": len(sc), "liquid_enough": len(e), "bands": {b: int(n) for b, n in e["band"].value_counts().items()} if len(e) else {}},
            "1_significant_movers": {"up_15_plus": ups, "down_15_plus": downs},
            "2_strongest_patterns": [{"pattern": t, "stocks_this_hour": int(n), "history": hist(t)} for t, n in tags.head(15).items()],
            "3_chart_formations_detected": {t: by_tag[t] for t in FORMATIONS if t in by_tag},
            "4_repeating_from_earlier_sessions": [{"pattern": t, "stocks_this_hour": int(tags[t]), "history": hist(t)} for t in tags.index
                                                 if (hist(t) or {}).get("days", 0) >= 2],
            "5_movers_vs_control_group": compare,
            "6_early_warning_signals": {"this_hour_after_15_30_45_minutes": early_now, "all_days": kb["early_signals"],
                                        "before_big_next_hour_moves": kb["precursors"]},
            "7_failed_setups": fails[:60],
            "8_strategy_ideas": [{"id": x["id"], "idea": x["idea"], "why": x["why"]} for x in new_ideas],
            "9_examples_and_statistics": {
                "revisits_filled_this_run": int(len(rev)),
                "revisited_windows": sorted(rev["window"].unique()) if len(rev) else [],
                "next_hour_by_band_all_days": kb["bands_next_hour"],
                "pattern_statistics": "intraday_patterns/knowledge.json (every pattern by time of day and horizon)"},
            "10_confidence_and_limits": {
                "days_of_history": kb["days"], "rows_of_history": kb["rows"],
                "confidence": ("very low: under 10 days of history" if kb["days"] < 10 else "low: under 60 days" if kb["days"] < 60 else "moderate"),
                "limits": ["Delayed data: every figure describes an hour that ended at least 15 minutes ago.",
                           "Prices are bar closes with no spread, borrow, halt or fill model; small caps trade far worse than their bars.",
                           "Pattern rules are fixed and simple; a tag describes a shape, it is not a signal.",
                           "Rows from one day move together, so significance is judged by day (t_by_day), and many patterns are tested at once.",
                           "Nothing here has passed the research loop's gates (out-of-sample, luck test, Tiered fees)."]},
            "classification": cls,
            "11_order_flow": self.flow_section(day, w, live),
        }

    def flow_section(self, day: str, w: Window, live: pd.DataFrame) -> dict:
        """What the recorder's tape showed this hour, for the stocks it streamed (about 85; trades and the book only
        for the hottest few). Real-time data from the server, aggregated after the window ended."""
        t = self.tape(day, w.key)
        if t is None:
            return {"status": "not received yet (the server's 10-minute sync); it joins the knowledge base when it arrives"}
        t = t[t["minutes"] >= TAPE_MIN_MINUTES].reindex(columns=list(dict.fromkeys(list(t.columns) + ["trade_imb", "l1_imb", "of_ret",
                                                                                                 "spread_bps", "tape_minutes", "depth_minutes"])))
        def pick(df, col, asc, n=5):
            d = df[df[col].notna()].sort_values(col, ascending=asc).head(n)
            return [{"symbol": r["symbol"], col: _r(r[col], 3), "move_pct": _pct(r["of_ret"]), "spread_bps": _r(r["spread_bps"], 1)}
                    for _, r in d.iterrows()]
        movers = []
        if len(live) and len(t):
            m = live[live["win_ret"].abs() >= self.edges[0]][["symbol", "win_ret", "band", "tags"]].merge(t, on="symbol")
            m = m.reindex(columns=list(dict.fromkeys(list(m.columns) + ["trade_imb", "trade_imb_last15", "buy_share", "l1_imb",
                                                                       "depth_imb5_last", "spread_bps", "block_share"])))
            movers = [{"symbol": r["symbol"], "band": r["band"], "move_pct": _pct(r["win_ret"]),
                       **{c: _r(r[c], 3) for c in ("trade_imb", "trade_imb_last15", "buy_share", "l1_imb", "depth_imb5_last",
                                                   "spread_bps", "block_share") if pd.notna(r[c])}}
                      for _, r in m.iterrows()]
        return {"status": "received", "stocks_streamed": int(len(t)), "with_trades": int((t["tape_minutes"] > 0).sum()),
                "with_book": int((t["depth_minutes"] > 0).sum()), "movers_with_order_flow": movers,
                "strongest_buying_tape": pick(t, "trade_imb", False), "strongest_selling_tape": pick(t, "trade_imb", True),
                "most_bid_heavy_quotes": pick(t, "l1_imb", False), "most_offer_heavy_quotes": pick(t, "l1_imb", True),
                "history": "knowledge.json order_flow (each feature against the next hour)"}

    def markdown(self, s: dict) -> str:
        L = [f"# Intraday patterns: {s['trading_date']}, {s['analysis_period']}", "",
             f"Data visible from {s['data_available_at'][11:16]} New York (15-minute delayed feed). Research observations only, not signals.", "",
             f"Stocks scanned {s['market']['stocks_scanned']}, liquid enough {s['market']['liquid_enough']}. Bands: "
             + ", ".join(f"{b} {n}" for b, n in sorted(s["market"]["bands"].items())), ""]
        for title, key in (("Up 15% or more", "up_15_plus"), ("Down 15% or more", "down_15_plus")):
            L.append(f"## {title}")
            rows = s["1_significant_movers"][key]
            L += [f"- {m['symbol']} {m['move_pct']:+.1f}% (rel. volume {m['relative_volume']}, {m['ended']}; {', '.join(m['patterns']) or 'no pattern'})"
                  for m in rows[:20]] or ["- none"]
            L.append("")
        L.append("## Patterns this hour (history so far)")
        for p in s["2_strongest_patterns"]:
            h = p["history"]
            L.append(f"- {p['pattern']}: {p['stocks_this_hour']} stocks" + (
                f"; {h['rows']} rows on {h['days']} days, {h['horizon']} later {h['mean_pct']:+.2f}% "
                f"({h['vs_same_band_pct']:+.2f}% vs same-size movers, t {h['t_by_day']}); {h['status']}" if h else "; no history yet"))
        L += ["", "## Movers against the control group (medians)"]
        for c in sorted(s["5_movers_vs_control_group"], key=lambda c: c["band"]):
            L.append(f"- {c['band']} ({c['stocks_in_band']} stocks): relative volume {c['rvol']}, volume spike {c['vol_spike']}x, "
                     f"first-15-minute volume share {c['volshare_15m']}, vs VWAP {(_pct(c['vwap_dist']) or 0):+.1f}%, "
                     f"sustained {c['sustained_pct']}%, reversed {c['reversed_pct']}%")
        L += ["", f"## Failed setups: {len(s['7_failed_setups'])}", "",
              "## Strategy ideas sent to the research loop"] + ([f"- {x['id']}: {x['idea']}" for x in s["8_strategy_ideas"]] or ["- none this hour"])
        of = s.get("11_order_flow", {})
        L += ["", "## Order flow (recorder, real time)"]
        if of.get("status") != "received":
            L.append(f"- {of.get('status', 'not available')}")
        else:
            L.append(f"- {of['stocks_streamed']} stocks streamed, {of['with_trades']} with every trade, {of['with_book']} with the book")
            for m in of["movers_with_order_flow"][:10]:
                L.append(f"- {m['symbol']} {m['move_pct']:+.1f}%: " + ", ".join(f"{k} {v}" for k, v in m.items() if k not in ("symbol", "band", "move_pct")))
            for title, key, col in (("Most buying on the tape", "strongest_buying_tape", "trade_imb"),
                                    ("Most bid-heavy quotes", "most_bid_heavy_quotes", "l1_imb")):
                L.append(f"- {title}: " + (", ".join(f"{x['symbol']} ({x[col]})" for x in of[key]) or "none"))
        c = s["10_confidence_and_limits"]
        L += ["", f"Confidence: {c['confidence']} ({c['days_of_history']} days, {c['rows_of_history']} rows)."]
        return "\n".join(L) + "\n"

    # ------------------------------------------------------------------ delivery queue
    def deliver(self, subs: list[dict]) -> dict:
        """Hand-off = files on paper-log that the research loop reads each round. A submission stays in the
        queue until the loop acknowledges it in autolab/intraday_ack.json ({"read_through": "<id>"}), so
        nothing is dropped if the loop is down; unread items are listed again in every later submission."""
        q = self._json("queue.json", {"pending": []})
        d = self.cfg["delivery"]
        ack = {}
        try:
            ack = json.loads((self.state / "autolab" / "intraday_ack.json").read_text())
        except (OSError, ValueError):
            pass
        for s in subs:
            if not any(p["id"] == s["id"] for p in q["pending"]):
                q["pending"].append({"id": s["id"], "file": f"days/{s['trading_date']}/hourly/{s['id'][-4:]}.json", "queued_at": self.now.isoformat()})
        through = str(ack.get("read_through") or "")
        q["pending"] = sorted((p for p in q["pending"] if p["id"] > through), key=lambda p: p["id"])
        q.update(acknowledged_through=through or None, acknowledged_at=ack.get("at"), updated=self.now.isoformat())
        oldest = min((pd.Timestamp(p["queued_at"]) for p in q["pending"]), default=None)
        q["alert"] = (f"The research loop has not acknowledged {len(q['pending'])} hourly submissions; the oldest has waited "
                      f"{(self.now - oldest).total_seconds() / 3600:.0f} hours. They are kept and re-listed until it does."
                      if oldest is not None and (self.now - oldest).total_seconds() > d["ack_alarm_hours"] * 3600 else None)
        self._put("queue.json", q)
        return q

    # ------------------------------------------------------------------ entry point
    def run(self, day: str | None = None, backfill: bool = False, force: bool = False, light: bool = False) -> dict:
        """`light` (multi-day rebuilds): record the day but leave the knowledge base alone; the caller rebuilds it
        once at the end with `refresh()`. Rebuilding it after each of 25 days made the seeding run too slow."""
        st = self._json("status.json", {})
        today = self.now.tz_convert(NY).strftime("%Y-%m-%d")
        if day is None and not force and st.get("next_due") and self.now < pd.Timestamp(st["next_due"]):
            return {"did": "nothing due", "next_due": st["next_due"]}
        recent = (pd.Timestamp(today) - pd.Timedelta(days=5)).strftime("%Y-%m-%d")          # an unfinished day is retried for 5 days
        days = [day] if day else sorted({d for d in st.get("unfinished", []) if d >= recent} | {today})
        summary = {"did": [], "requests": 0}
        unfinished, next_due = [], None
        for d in days:
            now = self.now if not backfill else clock.rule_session(d)[1] + pd.Timedelta(hours=1) if clock.rule_session(d) else self.now
            res = self.process_day(d, now, backfill)
            if res.get("market") == "closed":
                summary["did"].append(f"{d}: market closed")
                continue
            self.refresh_triggers(d)
            if res.get("new_obs") is not None:
                kb = self.knowledge(d) if not light else {"updated": self.now.isoformat(), "days": 0, "rows": 0, "patterns": [],
                                                          "bands_next_hour": [], "early_signals": [], "precursors": [], "mover_profile": []}
                new_ideas = [] if light or (backfill and not res["finished"]) else self.ideas(kb, d)
                subs = []
                for w in res["wins"]:
                    if w.key in res["due"] and w.idx in res["scans"]:
                        s = self.submission(d, w, res, kb, new_ideas if w.key == res["due"][-1] else [], backfill)
                        self._put(f"days/{d}/hourly/{w.key}.json", s)
                        self._put(f"days/{d}/hourly/{w.key}.md", self.markdown(s))
                        subs.append(s)
                q = self.deliver([] if backfill else subs)
                if subs:
                    subs[-1]["queue"] = {"waiting_for_research_loop": [p["id"] for p in q["pending"]], "alert": q["alert"]}
                    self._put(f"days/{d}/hourly/{subs[-1]['id'][-4:]}.json", subs[-1])
                    self._put("latest.json", subs[-1])
                    self._put("latest.md", self.markdown(subs[-1]))
                if not light:
                    self._put("knowledge.json", kb)
                    self._put("knowledge.md", knowledge_md(kb))
                summary["did"].append(f"{d}: windows {res['due'] or '-'}, {sum(len(v) for v in res['new_obs'].values())} rows, "
                                      f"{len(res['revisited'])} revisits, {len(new_ideas)} ideas")
            missing = [w.key for w in res["wins"] if not (self.day_dir(d) / "hourly" / f"{w.key}.json").exists()]
            if not res.get("finished") or missing:
                unfinished.append(d)
            if d == today:
                left = [w for w in res["wins"] if w.end > res["visible_until"]]
                next_due = left[0].available_at if left else None
        if day is None:
            nd = next_due or (pd.Timestamp(today, tz=NY) + pd.Timedelta(days=1, hours=9)).tz_convert("UTC")
            self._put("status.json", {"updated": self.now.isoformat(), "day": today, "next_due": nd.isoformat(), "unfinished": unfinished,
                                      "last": summary["did"], "queue_alert": self._json("queue.json", {}).get("alert")})
        summary["requests"] = self.requests
        return summary


def refresh(eng: Engine, today: str) -> list[dict]:
    """Rebuild the knowledge base from everything recorded, and send any idea that now clears the bar."""
    kb = eng.knowledge(today)
    new = eng.ideas(kb, today)
    eng._put("knowledge.json", kb)
    eng._put("knowledge.md", knowledge_md(kb))
    return new


def knowledge_md(kb: dict) -> str:
    L = ["# Intraday pattern knowledge base", "", f"{kb['days']} days, {kb['rows']} recorded rows. Updated {kb['updated'][:16]} UTC.",
         "Live observations from delayed bars. Nothing here has passed the research loop's gates.", "",
         "## Patterns (move after the pattern, against stocks that moved the same amount without it)", "",
         "| Pattern | Time of day | After | Rows | Days | Mean % | vs same band % | t by day | Followed through % | Net in direction % | Status |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in kb["patterns"][:80]:
        L.append(f"| {r['pattern']} | {r['time_of_day']} | {r['horizon']} | {r['rows']} | {r['days']} | {r['mean_pct']} | {r['vs_same_band_pct']} | "
                 f"{r['t_by_day']} | {r['followed_through_pct']} | {r['net_in_direction_pct']} | {r['status']} |")
    L += ["", "## Whole market: after an hour in each band, the next hour", "", "| Band | Time of day | Stocks | Days | Next hour mean % | t by day | Up 5%+ % | Down 5%+ % |",
          "|---|---|---|---|---|---|---|---|"]
    for r in sorted(kb["bands_next_hour"], key=lambda r: (r["time_of_day"], r["band"])):
        L.append(f"| {r['band']} | {r['time_of_day']} | {r['stocks']} | {r['days']} | {r['next_hour_mean_pct']} | {r['t_by_day']} | {r['next_up_5_pct']} | {r['next_down_5_pct']} |")
    L += ["", "## Whole market: where a stock stood part-way through the hour, and how the hour ended", "",
          "| After (min) | Move so far | Stocks | Days | Rest of hour mean % | t by day | Ended 15%+ same way % | Gave back half % |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(kb["early_signals"], key=lambda r: (r["after_minutes"], r["move_so_far"])):
        L.append(f"| {r['after_minutes']} | {r['move_so_far']} | {r['stocks']} | {r['days']} | {r['rest_of_hour_mean_pct']} | {r['t_by_day']} | "
                 f"{r['ended_15_plus_same_way_pct']} | {r['gave_back_half_pct']} |")
    if kb.get("tape_notes"):
        L += ["", "## The research loop's tape verdicts per pattern (joined at each trigger)", ""]
        L += [f"- {k}: {json.dumps(v)[:300]}" for k, v in kb["tape_notes"].items()]
    L += ["", "## Order flow against the next hour (streamed stocks only, from the server's recorder)", "",
          "| Feature | Rows | Stocks | Days | Hours | Rank corr. with next hour | t by day | Top minus bottom third % | Status |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in kb.get("order_flow", []):
        L.append(f"| {r['feature']} | {r['rows']} | {r['stocks']} | {r['days']} | {r['hours']} | {r['rank_corr_next_hour']} | {r['t_by_day']} | "
                 f"{r['top_minus_bottom_third_pct']} | {r['status']} |")
    if not kb.get("order_flow"):
        L.append("| (no order-flow hours yet) | | | | | | | | |")
    L += ["", "## Before a 10%+ next-hour move, against the control group (largest gaps first; gap = medians apart, in control-group spreads)", "",
          "| Group | Feature | Cases | Case median | Control median | Gap (sd) |", "|---|---|---|---|---|---|"]
    for r in sorted(kb["precursors"], key=lambda r: -abs(r["gap_in_sd"]))[:24]:
        L.append(f"| {r['group']} | {r['feature']} | {r['cases']} | {r['case_median']} | {r['control_median']} | {r['gap_in_sd']} |")
    return "\n".join(L) + "\n"
