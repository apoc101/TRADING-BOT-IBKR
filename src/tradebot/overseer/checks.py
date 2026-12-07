"""The overseer's checks, as plain functions of data already gathered (no network, easy to test).

Each returns a list of findings. A finding has a level: "warn" (shown on the dashboard) or "alert"
(also raised with James), and halt=True when new trades must stop until James has looked.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

LIVE_ORDER = {"new", "accepted", "pending_new", "accepted_for_bidding", "held", "partially_filled", "replaced", "pending_replace"}


@dataclass
class Finding:
    key: str            # stable name: one open alert per key
    level: str          # "warn" | "alert"
    message: str
    halt: bool = False

    def as_dict(self) -> dict:
        return asdict(self)


def expected_positions(reclaim: list[dict], squeeze: list[dict]) -> dict[str, int]:
    """Signed share count per symbol from the bots' own records: longs positive, squeeze shorts negative."""
    out: dict[str, int] = {}
    for p in reclaim:
        out[p["symbol"]] = out.get(p["symbol"], 0) + int(p["qty"])
    for p in squeeze:
        out[p["symbol"]] = out.get(p["symbol"], 0) - int(p["qty"])
    return {s: q for s, q in out.items() if q}


def broker_positions(rows: list[dict]) -> dict[str, int]:
    """Alpaca's /positions as signed share counts (its qty is already negative for shorts)."""
    out = {}
    for r in rows:
        q = int(round(float(r["qty"])))
        if r.get("side") == "short" and q > 0:
            q = -q
        if q:
            out[r["symbol"]] = q
    return out


def reconcile(expected: dict[str, int], broker: dict[str, int]) -> list[str]:
    """One line per symbol where the broker and the records disagree."""
    out = []
    for s in sorted(set(expected) | set(broker)):
        e, b = expected.get(s, 0), broker.get(s, 0)
        if e != b:
            out.append(f"{s}: records say {e:+d} shares, broker holds {b:+d}")
    return out


def check_reconcile(diffs: list[str], seen_before: int, confirm: int) -> list[Finding]:
    """seen_before = checks in a row that already showed a mismatch."""
    if not diffs:
        return []
    n = seen_before + 1
    if n < confirm:
        return [Finding("reconcile", "warn", f"Broker and records differ (check {n} of {confirm} before acting): " + "; ".join(diffs))]
    return [Finding("reconcile", "alert", "Broker and the bot's records disagree: " + "; ".join(diffs), halt=True)]


def check_excluded(expected: dict[str, int], broker: dict[str, int], excluded) -> list[Finding]:
    bad = sorted((set(expected) | set(broker)) & set(excluded))
    if not bad:
        return []
    return [Finding("excluded", "alert", f"A never-trade symbol is held: {', '.join(bad)}", halt=True)]


def check_stops(positions: list[dict], order_status: dict[str, str | None], seen_before: dict[str, int], confirm: int) -> list[Finding]:
    """Every open trade must have a live stop order. order_status maps stop order id -> Alpaca status.
    A filled stop is fine (the bot closes the trade on its next pass)."""
    out = []
    for p in positions:
        oid = p.get("stop_order_id")
        st = order_status.get(oid) if oid else None
        if st in LIVE_ORDER or st == "filled":
            continue
        n = seen_before.get(p["symbol"], 0) + 1
        what = f"{p['symbol']} ({p.get('sleeve')}) has no live stop order (status: {st or 'none'})"
        out.append(Finding(f"stop:{p['symbol']}", "alert" if n >= confirm else "warn", what, halt=n >= confirm))
    return out


def check_loss(realised_today: dict[str, float], day_start: dict[str, float], warn_pct: float, halt_pct: float) -> list[Finding]:
    """realised_today: net USD per sleeve today; day_start: the sleeve's balance at the start of the day."""
    out = []
    for sleeve, net in sorted(realised_today.items()):
        base = day_start.get(sleeve) or 0
        if base <= 0 or net >= 0:
            continue
        pct = -net / base * 100
        if pct >= halt_pct:
            out.append(Finding(f"loss:{sleeve}", "alert", f"{sleeve} has lost {pct:.1f}% today (${-net:.0f}); the 2% daily limit did not hold", halt=True))
        elif pct >= warn_pct:
            out.append(Finding(f"loss:{sleeve}", "warn", f"{sleeve} has lost {pct:.1f}% today (${-net:.0f}); it should be opening no new trades"))
    return out


def check_heartbeat(gap_minutes: float | None, max_gap: float) -> list[Finding]:
    """gap_minutes: time since the previous check in this same session, or None on the day's first."""
    if gap_minutes is None or gap_minutes <= max_gap:
        return []
    return [Finding("heartbeat", "alert", f"No pass ran for {gap_minutes:.0f} minutes in market hours (expected every 15)")]


def check_coverage(passes: int, slots: int, min_pct: float) -> list[Finding]:
    """End of day: how many of the session's 15-minute slots had a pass."""
    if slots <= 0:
        return []
    pct = passes / slots * 100
    if pct >= min_pct:
        return []
    return [Finding("coverage", "alert", f"Only {passes} of {slots} passes ran today ({pct:.0f}%)")]


def check_errors(new_errors: list[str], streak_before: int, alert_after: int) -> list[Finding]:
    if not new_errors:
        return []
    n = streak_before + 1
    msg = f"{len(new_errors)} new error(s) in the bots' logs: " + " | ".join(e[:160] for e in new_errors[:3])
    return [Finding("errors", "alert" if n >= alert_after else "warn", msg + (f" ({n} checks in a row)" if n > 1 else ""))]


def check_step(name: str, outcome: str | None) -> list[Finding]:
    """A workflow step that failed (outcome from GitHub Actions: success / failure / cancelled / skipped)."""
    if outcome in (None, "", "success", "skipped"):
        return []
    return [Finding(f"step:{name}", "alert", f"The {name} step ended as '{outcome}' on this pass")]


def check_crawler(age_minutes: float | None, healthy: bool | None, max_age: float) -> list[Finding]:
    if age_minutes is None:
        return []                                   # not set up: nothing to watch
    if age_minutes > max_age:
        return [Finding("crawler", "warn", f"The news feed was last read {age_minutes:.0f} minutes ago")]
    if healthy is False:
        return [Finding("crawler", "warn", "The news crawler reports itself unhealthy")]
    return []


def check_scores(exists: bool, minutes_since_open: float) -> list[Finding]:
    if exists or minutes_since_open < 20:
        return []
    return [Finding("scores", "warn", "Today's scores file is missing; the trader has nothing to trade on")]


def check_switcher(for_session: str | None, today: str, fixed: bool, minutes_since_open: float, after: float = 50) -> list[Finding]:
    """The strategy switcher's forward test: were today's picks fixed? Never halts (it places no orders)."""
    if minutes_since_open < after or fixed:
        return []
    if for_session != today:
        return [Finding("switcher_candidates", "alert", f"Strategy switcher: last night's step made no candidates for today "
                        f"(latest are for {for_session or 'no session'}), so today has no picks. Run \"Strategy switcher (run now)\" tonight.")]
    return [Finding("switcher_picks", "alert", "Strategy switcher: today's picks were not fixed (no pass ran between 2:01 PM UK "
                    "and 45 minutes after the open). Today has no picks; nothing is filled in later.")]


def overall(findings: list[Finding]) -> str:
    if any(f.level == "alert" for f in findings):
        return "alert"
    return "warn" if findings else "ok"
