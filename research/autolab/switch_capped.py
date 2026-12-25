"""The strategy switcher run as a real, capped account: which positions it would hold at the last close.

The research book (switchbook.book) takes up to 3 new trades a day with no limit on open positions. A real account
has a fixed number of slots, so what it holds depends on what it was already holding when each signal arrived.
This runs the gated version on James's benchmark schedule (GBP 2,000 on 1 Jan 2023 plus GBP 250 on the first
trading day of each month), same-day signals ranked by expected net, no second position in a stock already held,
and writes reports/switch_account.json (published to paper-log autolab/) as the starting point and the reference
for the pipeline's forward test. Records only: this places no orders.

Open results are entry open to last close on adjusted prices, before costs. The account value includes the
holdout year, which research has already seen, so it is a description and not a test result."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
LAYERS = ("vix", "spy_trend", "movers")
THR, MAX_DAY = 0.005, 3                     # the gated version (strategy_switch_book, 6 Dec 2026)
RULE = "GBP 2,000 on 1 Jan 2023 + GBP 250 a month, {f:.0%} of equity a position, max {s} open, " \
       "same-day signals ranked by expected net, no second position in a stock already held"


def account(mkt, book, slots=5, frac=0.05, start="2023-01-01", gbp=2000.0, dep=250.0, fx=1.27, size=None,
            end=None, lev=1.0, whole_short=False, skip=None) -> dict:
    """size: optional array (aligned with book rows) of stake fractions replacing frac per trade. end: stop the
    run at this date (open positions marked at that close). whole_short: skip a short whose one share costs more
    than the stake (shorts cannot be part shares; the live account's rule). skip: optional bool array aligned with
    book rows; True rows are never taken (e.g. borrow too dear). Skipped rows leave the slot for the next pick."""
    from engine import TRADE_USD, fees_pct
    T, t0 = mkt.T, mkt.idx(start)
    book = book.assign(_size=frac if size is None else size, _skip=False if skip is None else skip)
    if end is not None:
        T = mkt.idx(end)
        book = book[book.ti + 1 < T]
    tr = book[book.ti + 1 >= t0].sort_values(["ti", "expect"], ascending=[True, False]).reset_index(drop=True)
    ti = tr.ti.to_numpy().astype(int); ni = tr.ni.to_numpy().astype(int)
    ei = ti + 1; hold = tr.hold.to_numpy().astype(int)
    xi = np.maximum(ti + tr.days.to_numpy().astype(int), ei)
    still_open = (ti + hold > T - 1) & (xi >= T - 1)
    by = {}
    for k, e in enumerate(ei):
        by.setdefault(int(e), []).append(k)
    cash, paid, lastm, pos, taken, full, same = gbp, gbp, None, [], 0, 0, 0
    no_fit, barred = 0, 0
    px_in = mkt.rc[ti, ni] * np.nan_to_num(mkt.o[np.minimum(ei, mkt.T - 1), ni] / mkt.c[ti, ni], nan=1.0)   # raw entry price
    peak, peak_net, worst = gbp, 0.0, 0.0
    used, nday, nslot = 0.0, 0, 0
    for d in range(t0, T):
        m = (mkt.dates[d].year, mkt.dates[d].month)
        if lastm is not None and m != lastm:
            cash += dep; paid += dep
        lastm = m
        for k in by.get(d, []):
            if len(pos) >= slots:
                full += 1; continue
            if any(tr.sym[k] == tr.sym[j] for _, _, j in pos):
                same += 1; continue
            stake = tr["_size"][k] * (cash + sum(s for _, s, _ in pos))
            eq = cash + sum(s for _, s, _ in pos)
            if stake < 20 or sum(s for _, s, _ in pos) + stake > lev * eq:      # lev 1 = no borrowing
                continue
            if tr["_skip"][k]:
                barred += 1; continue
            if whole_short and tr.side[k] < 0 and px_in[k] > stake * fx:
                no_fit += 1; continue
            cash -= stake; pos.append((int(xi[k]), stake, k)); taken += 1
        keep = []
        for x, s, k in pos:
            if x <= d and not (still_open[k] and d == T - 1):
                px = np.array([mkt.rc[ti[k], ni[k]]])
                cash += s * (1 + tr.net[k] + fees_pct(px, TRADE_USD)[0] - fees_pct(px, s * fx)[0])
            else:
                keep.append((x, s, k))
        pos = keep
        mk = cash                                                # mark open positions at today's close
        for _, s, k in pos:
            r = tr.side[k] * (mkt.c[d, ni[k]] / mkt.o[ei[k], ni[k]] - 1)
            mk += s * (1 + (r if np.isfinite(r) else 0.0))
        used += sum(s for _, s, _ in pos) / max(mk, 1e-9); nday += 1; nslot += len(pos)
        peak_net = max(peak_net, mk - paid); peak = max(peak, mk)
        worst = min(worst, mk / peak - 1)
    rows, val = [], cash
    for _, s, k in pos:
        r = tr.side[k] * (mkt.c[T - 1, ni[k]] / mkt.o[ei[k], ni[k]] - 1)
        val += s * (1 + r)
        rows.append(dict(sym=str(tr.sym[k]), dir="short" if tr.side[k] < 0 else "long", part=str(tr.part[k]),
                         entry_date=str(tr.entry_date[k].date()), hold=int(hold[k]),
                         sessions_left=int(ei[k] + hold[k] - T), stake_gbp=round(s),
                         open_pnl_pct=round(float(r) * 100, 1), expect=round(float(tr.expect[k]), 3)))
        if tr.side[k] < 0:        # False = IBKR showed no shares to lend that morning: nobody could have opened it
            from shadow import _borrowable_at_entry
            rows[-1]["borrowable_at_entry"] = _borrowable_at_entry(rows[-1]["sym"], rows[-1]["entry_date"])
    return {"as_of": str(mkt.dates[-1].date()), "account": RULE.format(f=frac, s=slots), "slots": slots,
            "stake_frac": frac, "value_gbp": round(val), "paid_in_gbp": round(paid), "trades_taken": taken, "worst_fall": round(worst, 3), "days": nday,
            "avg_capital_in_use": round(used / max(nday, 1), 3), "avg_slots_used": round(nslot / max(nday, 1), 2),
            "skipped_slots_full": full, "skipped_stock_already_held": same,
            "skipped_share_above_stake": no_fit, "skipped_barred": barred, "free_slots": slots - len(rows),
            "positions": rows}


def no_borrow(book) -> np.ndarray:
    """True for a short whose stock IBKR showed no shares to lend on the entry day: the account never takes it, the
    same rule the live forward test follows (James, 6 Dec 2026). Known only for days IBKR's full list was saved
    (5 Dec 2026 on); earlier trades are left as they were."""
    from shadow import _borrowable_at_entry
    return np.array([sd < 0 and _borrowable_at_entry(str(sym), day) is False
                     for sd, sym, day in zip(book.side, book.sym, book.entry_date)], dtype=bool)


def build(mkt) -> dict:
    import switchbook as sb
    b = sb.book(mkt, THR, LAYERS, MAX_DAY)
    bar = no_borrow(b)
    out = account(mkt, b, skip=bar)
    out["also"] = {f"{s}x{int(f * 100)}pct": {k: v for k, v in account(mkt, b, s, f, skip=bar).items()
                                              if k in ("value_gbp", "paid_in_gbp", "positions")}
                   for s, f in ((5, 0.10), (10, 0.05))}
    out["not_borrowable"] = [{"sym": str(r.sym), "entry_date": str(r.entry_date.date()), "part": str(r.part)}
                             for r in b[bar].itertuples()]
    fs = HERE / "switch_forward_start.json"       # James 6 Dec: the forward test starts at GBP 2,000 at the 4 Dec close
    if fs.exists():
        out["forward_start"] = json.loads(fs.read_text())
    out["note"] = ("Open results are entry open to last close, before costs. The value includes the holdout year "
                   "that research had already seen. Shorts IBKR had no shares to lend on the entry day are not "
                   "taken (listed under not_borrowable; known from 5 Dec 2026). Records only.")
    (HERE / "reports").mkdir(exist_ok=True)
    (HERE / "reports" / "switch_account.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    from data import build_panel, funds
    from engine import Market
    o = build(Market(build_panel(1e9), funds()))
    print(f"{o['as_of']}: GBP {o['value_gbp']:,} on GBP {o['paid_in_gbp']:,} paid in, {len(o['positions'])} open, "
          f"{o['free_slots']} free")
    for r in o["positions"]:
        print("  ", r)
