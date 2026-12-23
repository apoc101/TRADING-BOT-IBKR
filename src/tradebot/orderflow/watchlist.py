"""Which names the recorder streams, and which few get tick-by-tick and Level 2.

Sources, strongest first (a name in several sources adds their weights):

* ``gap``      crawler /api/bot/premarket gappers (whole market, 10%+ at 09:00 NY, complete ~09:35 NY)
* ``scanner``  IBKR's own scanner (top % gainers / hot by volume / losers), live from 04:00 NY
* ``switcher`` the strategy switcher's candidates for today (paper-log shadow/switch_candidates.json)
* ``news``     crawler signals for a ticker in the last ``news_hours`` (roundups and repeats left out)
* ``crawler``  the crawler's ranked low-float catalyst watchlist

Within a source, names are ordered by that source's own measure (pre-market dollar volume, scanner rank, signal
weight, watchlist score). The pure functions here take plain dicts so they can be tested without IBKR or the web.
"""
from __future__ import annotations

import base64
import json
import math
import re
import os
from dataclasses import dataclass, field
from pathlib import Path

import requests

WEIGHTS = {"halt": 3.0, "gap": 3.0, "scanner": 2.5, "switcher": 2.5, "news": 2.0, "crawler": 1.5, "streaming": 1.0}


@dataclass
class Entry:
    symbol: str
    score: float = 0.0
    reasons: list[str] = field(default_factory=list)
    core: bool = False


def _sym(x) -> str | None:
    if not isinstance(x, str):
        return None
    s = x.strip().upper().replace(".", " ").replace("/", " ")
    return s if s and len(s) <= 8 and all(c.isalnum() or c == " " for c in s) else None


def from_premarket(body: dict, min_price: float = 1.0) -> list[tuple[str, float, str]]:
    """(symbol, measure, note) for each pre-market gapper, ranked by pre-market dollar volume."""
    out = []
    for r in (body or {}).get("gaps") or []:
        s = _sym(r.get("symbol"))
        px = r.get("price_0900") or r.get("price_0800") or 0
        if not s or px < min_price or str(r.get("security_type") or "").upper() in ("ETF", "ETN", "FUND"):
            continue
        dv = float(r.get("pm_dollar_volume") or 0)
        out.append((s, dv, f"gap {100 * float(r.get('gap') or 0):+.0f}% pm ${dv / 1e6:.1f}m"))
    return sorted(out, key=lambda t: -t[1])


def from_switcher(cands: dict | None, day: str) -> list[tuple[str, float, str]]:
    """Switcher candidates for `day` (its `for_session`), plus names near a close it is watching."""
    if not cands or cands.get("for_session") != day:
        return []
    out, seen = [], set()
    for c in cands.get("candidates") or []:
        s = _sym(c.get("symbol"))
        if s and s not in seen:
            seen.add(s)
            out.append((s, float(c.get("dollar_vol_m") or 0), f"switcher {c.get('strategy')} {c.get('side')}"))
    for s in (cands.get("near_close") or {}):
        s = _sym(s)
        if s and s not in seen:
            seen.add(s)
            out.append((s, 0.0, "switcher near close"))
    return out


def from_signals(signals: list[dict], min_price: float = 1.0) -> list[tuple[str, float, str]]:
    """News names: best weight per ticker; roundups, repeats and penny stocks left out."""
    best: dict[str, tuple[float, str]] = {}
    for g in signals or []:
        s = _sym(g.get("ticker"))
        if not s or g.get("label") == "news roundup" or g.get("repeat"):
            continue
        if (g.get("data") or {}).get("roundup"):
            continue
        lc = g.get("last_close")
        if lc is not None and lc < min_price:
            continue
        w = float(g.get("weight") or 0.5)
        if s not in best or w > best[s][0]:
            best[s] = (w, f"news {g.get('label')} #{g.get('id')}")
    return sorted(((s, w, n) for s, (w, n) in best.items()), key=lambda t: -t[1])


def from_crawler_watchlist(body: dict) -> list[tuple[str, float, str]]:
    out = []
    for it in (body or {}).get("items") or []:
        s = _sym(it.get("ticker") or it.get("symbol"))
        if s:
            out.append((s, float(it.get("score") or 0), f"crawler watchlist #{it.get('rank')}"))
    return sorted(out, key=lambda t: -t[1])


def from_scanner(rows: list[tuple[str, int, str]]) -> list[tuple[str, float, str]]:
    """IBKR scanner rows as (symbol, rank 0 = best, scan code)."""
    best: dict[str, tuple[float, str]] = {}
    for sym, rank, code in rows or []:
        s = _sym(sym)
        if s:
            m = 100.0 - rank
            if s not in best or m > best[s][0]:
                best[s] = (m, f"scanner {code} #{rank + 1}")
    return sorted(((s, m, n) for s, (m, n) in best.items()), key=lambda t: -t[1])


def rank(sources: dict[str, list[tuple[str, float, str]]], cap: int, core=(), excluded=()) -> list[Entry]:
    """Combine sources into one ranked list of at most `cap` names. Core names always come first."""
    excluded = {e.upper() for e in excluded}
    entries: dict[str, Entry] = {}
    for c in core:
        if c.upper() not in excluded:
            entries[c.upper()] = Entry(c.upper(), 1e9, ["core"], True)
    for src, rows in sources.items():
        w = WEIGHTS.get(src, 1.0)
        n = max(len(rows), 1)
        for i, (s, _m, note) in enumerate(rows):
            if s in excluded:
                continue
            e = entries.setdefault(s, Entry(s))
            if e.core:
                continue
            # source weight plus up to +1 for the top of that source's own ranking
            e.score += w + (1.0 - i / n)
            e.reasons.append(note)
    out = sorted(entries.values(), key=lambda e: (-e.score, e.symbol))
    return out[:cap]


# --- liquid in-play names (James, 19 Dec 2026; docs/orderflow.md "Liquid in-play slots") ----------------------------
# A fixed share of the Level 1 list goes to liquid names ($20+, $100m+ a day, config/orderflow_liquid.csv) that are
# in play today. The rule is labelled (watchlist.selection in config/orderflow.yaml) like the hot-slot rule: change
# it only with a new label (tests/test_orderflow.py checks this).
LIQUID = "liquid"


def liquid_rows(universe, news=(), gap=(), scanner=(), earnings=(), held=(), wide=(), excluded=(),
                scanner_rows: int = 50) -> list[tuple[str, float, str]]:
    """(symbol, score, note) for the liquid names that are in play, best first.

    In play = a crawler news signal, a pre-market gap on the crawler's list, earnings today, or a place on one of
    IBKR's scans run over $20+ stocks (top gainers / losers / hot by volume / most active by dollars). Each catalyst
    adds to the score, so a name with news AND a scanner place ranks above a name with one of them. `held` (liquid
    names already streaming) get +0.75 so the set doesn't churn; `wide` (names whose spread proved too wide today)
    and `excluded` are left out."""
    skip = set(wide) | {e.upper() for e in excluded}
    score: dict[str, float] = {}
    notes: dict[str, list[str]] = {}

    def add(sym, pts, note):
        if sym in universe and sym not in skip:
            score[sym] = score.get(sym, 0.0) + pts
            notes.setdefault(sym, []).append(note)
    for sym, w, note in news or []:
        add(sym, 2.0 + min(float(w or 0), 1.0), note.split(" #")[0])
    for sym, _dv, note in gap or []:
        add(sym, 2.5, note)
    for sym in earnings or []:
        add(sym, 2.0, "earnings today")
    best: dict[str, tuple[float, str]] = {}
    for sym, rnk, code in scanner or []:
        sym = _sym(sym)
        pts = 1.0 + max(0.0, 1.0 - rnk / max(scanner_rows, 1))
        if sym and (sym not in best or pts > best[sym][0]):
            best[sym] = (pts, f"scanner {code}")
    for sym, (pts, note) in best.items():
        add(sym, pts, note)
    for sym in held or []:
        if sym in score:
            score[sym] += 0.75
    return [(s2, round(v, 3), f"{LIQUID} " + ", ".join(notes[s2])) for s2, v in sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))]


def rank_reserved(sources: dict[str, list[tuple[str, float, str]]], cap: int, core=(), excluded=(),
                  liquid=(), reserve: int = 0) -> tuple[list[Entry], set[str]]:
    """The watchlist with up to `reserve` places kept for the best liquid in-play names.

    Order: core names, the reserved liquid names, then everyone else by the usual score (`rank`), `cap` in all.
    Also returns the names that are on the list ONLY because of the reservation (the usual ranking would not have
    included them): the frozen hot-slot rule must not see those, so what earns a Level 2 slot stays as it was."""
    usual = rank(sources, cap, core, excluded)
    if reserve <= 0 or not liquid:
        return usual, set()
    everyone = {e.symbol: e for e in rank(sources, 10 ** 6, core, excluded)}
    picks = [(s, v, note) for s, v, note in liquid if not (s in everyone and everyone[s].core)][:reserve]
    out = [e for e in everyone.values() if e.core]
    for s, v, note in picks:
        e = everyone.get(s) or Entry(s, 0.0, [])
        out.append(Entry(s, e.score, e.reasons + [note]))
    taken = {e.symbol for e in out}
    rest = sorted((e for e in everyone.values() if e.symbol not in taken), key=lambda e: (-e.score, e.symbol))
    out = (out + rest)[:max(cap, 0)]
    usual_syms = {e.symbol for e in usual}
    return out, {s for s, _v, _n in picks if s not in usual_syms and s in {e.symbol for e in out}}


def hot_score(dollar_vol_window: float, move_pct: float) -> float:
    """Live activity of a name over the last re-rank window: dollar volume, boosted by how far it has moved."""
    if dollar_vol_window <= 0:
        return 0.0
    return math.log10(1 + dollar_vol_window) * (1 + min(abs(move_pct), 100) / 10)


_LEV = re.compile(r"(\d+(?:\.\d+)?)\s*X\s+(LONG|SHORT|INVERSE|BULL|BEAR)\s+([A-Z][A-Z.]{0,5})\b")


def leveraged_underlying(name: str) -> tuple[str, str] | None:
    """("2x long", "AVAV") from a single-stock leveraged ETF's name, e.g. "Defiance Daily Target 2x Long AVAV ETF"."""
    m = _LEV.search((name or "").upper())
    if not m or m.group(3) in ("ETF", "SHARES", "DAILY", "FUND"):
        return None
    side = {"BULL": "long", "BEAR": "short", "INVERSE": "short"}.get(m.group(2), m.group(2).lower())
    return f"{m.group(1)}x {side}", m.group(3).replace(".", " ")


def pick_hot(scores: dict[str, float], current: dict[str, float], slots: int, now: float,
             min_hold_s: float, switch_ratio: float, never=()) -> list[str]:
    """Choose `slots` hot names with hysteresis.

    `current` maps each hot name to the time it got its slot. An incumbent younger than `min_hold_s` keeps its slot;
    otherwise a challenger replaces the weakest incumbent only with `switch_ratio` times its score.
    """
    never = set(never)
    keep = [s for s in current if s not in never]
    ranked = [s for s, v in sorted(scores.items(), key=lambda kv: -kv[1]) if v > 0 and s not in never]
    for s in ranked:
        if len(keep) < slots and s not in keep:
            keep.append(s)
    keep = keep[:slots] if len(keep) > slots else keep
    for s in ranked:
        if s in keep:
            continue
        movable = [k for k in keep if now - current.get(k, now) >= min_hold_s or k not in current]
        if not movable:
            break
        weakest = min(movable, key=lambda k: scores.get(k, 0.0))
        if scores[s] > switch_ratio * max(scores.get(weakest, 0.0), 1e-9):
            keep[keep.index(weakest)] = s
        else:
            break
    return keep


# --- frozen hot-slot design ----------------------------------------------------------------------------------
# The rule that decides which names get Level 2 and tick-by-tick is FROZEN (docs/orderflow.md "Hot-slot design"):
# research on the recordings is only valid if it knows how a name came to be recorded. Any change to the rule or
# its settings needs a new hot.selection label in config/orderflow.yaml (tests/test_orderflow.py checks this).
STRATA = ("catalyst", "nonews", "flex")
CATALYST_TAGS = {"news", "gap"}
EXPLAINED_TAGS = {"news", "gap", "switcher", "halt"}


def tags(reasons) -> set[str]:
    """Situation tags of a name from its watchlist reasons: news, gap, switcher, scanner, crawler, halt."""
    return {str(r).split(" ", 1)[0] for r in reasons or []}


def pick_strata(scores: dict[str, float], current: dict[str, float], slot_of: dict[str, int], strata,
                tag_of: dict[str, set], halted: dict[str, float], now: float, min_hold_s: float,
                switch_ratio: float, halt_window_s: float = 1800.0, never=()) -> list[tuple[str, int, str]]:
    """One hot name per slot, each slot reserved for a situation. Returns (symbol, slot, label) per filled slot.

    catalyst  the most active name with crawler news or a pre-market gap behind it
    nonews    the most active name with no news, gap, switcher pick or halt behind it (an unexplained mover)
    flex      a name halted or resumed in the last `halt_window_s` (the latest one), else a switcher candidate
              scoring at least half the best free name, else the most active free name
    A slot whose situation has no name takes the most active free name, labelled "fill". An incumbent keeps its
    slot for `min_hold_s`; after that it goes when it no longer fits the slot, or when a fitting challenger scores
    `switch_ratio` times as much.
    """
    never = set(never)
    inc = {i: s for s, i in slot_of.items() if s in current and s not in never}
    taken = set(inc.values())
    live_halt = {s: t for s, t in halted.items() if now - t <= halt_window_s and s not in never and s in tag_of}

    def free(pool=None):
        c = [s for s, v in scores.items() if v > 0 and s not in never and s not in taken]
        return sorted((s for s in c if pool is None or pool(s)), key=lambda s: -scores[s])

    def fits(st, s):
        t = tag_of.get(s, set())
        if st == "catalyst":
            return bool(t & CATALYST_TAGS)
        if st == "nonews":
            return not (t & EXPLAINED_TAGS) and s not in live_halt
        return True

    def best(st):
        """(symbol, label, rank class) of the best free name for a slot; class 2 halt, 1 fits, 0 fill."""
        if st == "flex":
            h = sorted((s for s in live_halt if s not in taken), key=lambda s: -live_halt[s])
            if h:
                return h[0], "flex:halt", 2
            anyone = free()
            sw = free(lambda s: "switcher" in tag_of.get(s, set()))
            if sw and scores[sw[0]] >= 0.5 * scores[anyone[0]]:
                return sw[0], "flex:switcher", 1
            return (anyone[0], "flex", 1) if anyone else (None, None, 0)
        c = free(lambda s: fits(st, s))
        if c:
            return c[0], st, 1
        anyone = free()
        return (anyone[0], "fill", 0) if anyone else (None, None, 0)

    out = []
    for i, st in enumerate(strata):
        cur = inc.get(i)
        ch, label, cls = best(st)
        if cur is None:
            if ch is not None:
                taken.add(ch)
                out.append((ch, i, label))
            continue
        cur_cls = 2 if (st == "flex" and cur in live_halt) else (1 if fits(st, cur) else 0)
        held = now - current.get(cur, now) >= min_hold_s
        swap = ch is not None and held and (
            cls > cur_cls or (cls == cur_cls and cls < 2 and scores[ch] > switch_ratio * max(scores.get(cur, 0.0), 1e-9)))
        if swap:
            taken.discard(cur)
            taken.add(ch)
            out.append((ch, i, label))
        else:
            out.append((cur, i, None))          # label unchanged
    return out


# --- fetching ------------------------------------------------------------------------------------------------

CODE_REPO = "apoc101/trading-bot-ibkr"


def data_repo(root: Path | None = None) -> str:
    """owner/name of the repository holding branch paper-log: the one line in config/data_repo.txt (comments
    ignored), or the code repository while that file is empty. Same rule as deploy/server/data_remote.sh."""
    p = (root or Path(__file__).resolve().parents[3]) / "config" / "data_repo.txt"
    try:
        for ln in p.read_text().splitlines():
            ln = ln.strip()
            if ln and not ln.startswith("#") and "/" in ln:
                return ln
    except OSError:
        pass
    return CODE_REPO


def read_switcher(paper_log: str | None = None, token: str | None = None,
                  repo: str | None = None, timeout: float = 20) -> dict | None:
    """The switcher's candidates: a local paper-log checkout if given (always the case on the server), else
    GitHub's contents API with a read token for the data repository. No token for it means no picks, quietly."""
    rel = "shadow/switch_candidates.json"
    repo = repo or data_repo()
    if paper_log and (Path(paper_log) / rel).exists():
        try:
            return json.loads((Path(paper_log) / rel).read_text())
        except (OSError, ValueError):
            return None
    token = token if token is not None else os.environ.get("GITHUB_TOKEN", "")
    if not token:
        return None
    try:
        r = requests.get(f"https://api.github.com/repos/{repo}/contents/{rel}", params={"ref": "paper-log"},
                         headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
                         timeout=timeout)
        if r.status_code != 200:
            return None
        return json.loads(base64.b64decode(r.json()["content"]))
    except (requests.RequestException, ValueError, KeyError):
        return None


def crawler_sources(cr, day: str, since_iso: str, min_price: float = 1.0) -> tuple[dict, dict]:
    """Fetch the crawler's three sources. Returns (sources, info). Failures leave a source empty and are noted."""
    from tradebot.crawler.client import CrawlerError
    src: dict[str, list] = {}
    info: dict = {"errors": []}
    if cr is None or not cr.configured:
        info["errors"].append("CRAWLER_BOT_TOKEN not set")
        return src, info
    # 09:00 NY list (complete ~09:35) when ready, else the earlier 08:00 list (complete ~08:35); only complete lists
    for snap in ("0900", "0800"):
        try:
            pm = cr.get("/api/bot/premarket", date=day, snapshot=snap)
        except CrawlerError as e:
            info["errors"].append(str(e))
            continue
        info[f"premarket_{snap}_complete"] = pm.get("complete")
        if pm.get("complete") is True:
            src["gap"] = from_premarket(pm, min_price)
            info["premarket_complete"] = True
            info["premarket_snapshot"] = snap
            break
    try:
        sigs, _, _ = cr.signals(None, since=since_iso, max_pages=20)
        src["news"] = from_signals(sigs, min_price)
        info["signals"] = [{"id": s.get("id"), "ticker": s.get("ticker"), "label": s.get("label")} for s in sigs]
    except CrawlerError as e:
        info["errors"].append(str(e))
    try:
        src["crawler"] = from_crawler_watchlist(cr.watchlist(day))
    except CrawlerError as e:
        info["errors"].append(str(e))
    return src, info


def crawler_halts(cr, after: int | None = None, since: str | None = None, max_pages: int = 5) -> tuple[list[dict], int | None]:
    """Halts new or newly resumed since the cursor (`after`), or since an ISO time on the first call.

    Returns (items, next_after). A halt comes back again when its resumption arrives, so callers key on `id`.
    On failure returns ([], after) so the cursor is kept.
    """
    from tradebot.crawler.client import CrawlerError
    if cr is None or not cr.configured:
        return [], after
    out: list[dict] = []
    for _ in range(max_pages):
        try:
            body = cr.get("/api/bot/halts", after=after, since=since if after is None else None)
        except CrawlerError:
            break
        if not isinstance(body, dict):
            break
        out += [h for h in body.get("halts") or [] if isinstance(h, dict)]
        after = body.get("next_after", after)
        if not body.get("more"):
            break
    return out, after
