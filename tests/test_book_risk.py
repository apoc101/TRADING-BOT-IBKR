"""Book-level risk caps: measurement only (docs/situations.md, config/book_risk.yaml)."""
import json

import numpy as np
import pandas as pd

from tradebot.risk import book, run

CAPS = {"gross": 100, "long": 80, "short": 40, "name": 10, "sector": 30, "strategy": 40, "situation": 30, "micro": 25, "cluster": 25}


def P(sym, pct=5, side="buy", **k):
    return {"symbol": sym, "side": side, "pct": pct, **k}


def test_config_is_records_only_and_complete():
    cfg = book.config()
    assert cfg["enforce"] is False
    assert set(cfg["caps"]) == set(CAPS)


def test_exposures_and_breaches():
    pos = [P("A", 20, sector="Tech", strategy="s1", event="offering"), P("B", 15, sector="Tech", strategy="s1", event="offering"),
           P("C", 30, "short", strategy="s2", event="offering", tier="micro"), P("D", 5, event="quiet")]
    e = book.exposures(pos)
    assert (e["gross"], e["long"], e["short"], e["net"], e["micro"]) == (70, 40, 30, 10, 30)
    assert e["sector"] == {"Tech": 35} and e["situation"] == {"offering (long)": 35, "offering (short)": 30}
    got = {(b["cap"], b["group"]) for b in book.breaches(pos, CAPS)}
    assert got == {("name", "A"), ("name", "B"), ("name", "C"), ("sector", "Tech"), ("situation", "offering (long)"), ("micro", "")}
    assert book.breaches([P("A"), P("B", side="short")], CAPS) == []


def test_clusters_offset_longs_against_shorts():
    rng = np.random.default_rng(0)
    base = rng.normal(0, 0.02, 60)
    r = pd.DataFrame({"A": base, "B": base + rng.normal(0, 0.002, 60), "C": base + rng.normal(0, 0.002, 60),
                      "X": rng.normal(0, 0.02, 60)})
    groups = book.clusters(r, 0.7)
    assert groups == [["A", "B", "C"]]
    assert book.cluster_exposure([P("A", 10), P("B", 10), P("X", 10)], groups) == {"A+B": 20}
    assert book.cluster_exposure([P("A", 10), P("B", 10, "short")], groups) == {"A+B": 0}
    assert [b["cap"] for b in book.breaches([P("A", 10), P("B", 10), P("C", 10)], CAPS, groups)] == ["cluster"]
    assert book.clusters(r[["A"]], 0.7) == [] and book.clusters(None, 0.7) == []


def test_check_reports_only_what_the_candidate_adds():
    pos = [P("A", 10, strategy="s1"), P("B", 10, strategy="s1"), P("C", 10, strategy="s1"), P("D", 10, strategy="s1")]
    assert book.check(pos, P("E", 5, strategy="s2"), CAPS) == []
    assert [b["cap"] for b in book.check(pos, P("E", 5, strategy="s1"), CAPS)] == ["strategy"]
    over = pos + [P("F", 10, strategy="s1")]                              # already over on s1
    assert book.check(over, P("G", 5, strategy="s2"), CAPS) == []         # a trade elsewhere is not blamed for it


def test_replay_compares_caps_with_none():
    days = pd.bdate_range("2025-01-02", periods=30)
    rows = [{"entry_date": days[i], "exit_date": days[i + 5], "sym": f"S{i}", "dir": "short", "strategy": "fade", "net_pct": 2.0}
            for i in range(20)]
    t = pd.DataFrame(rows)
    free = book.replay(t, None, stake_pct=10)
    capped = book.replay(t, CAPS, stake_pct=10)
    assert free["taken"] == 20 and free["peak_gross_pct"] == 50
    assert capped["peak_gross_pct"] == 40 and capped["skipped"] == {"short": 4} and capped["final"] < free["final"]
    assert book.replay(t, None, stake_pct=10, max_open=2)["peak_open"] == 2
    same = pd.DataFrame([rows[0], {**rows[0], "entry_date": days[1]}])
    assert book.replay(same, None)["skipped"] == {"already held": 1}


def test_step_writes_book_file_and_logs_a_breach_once(tmp_path):
    (tmp_path / "shadow").mkdir()
    bk = [{"symbol": f"S{i}", "side": "buy", "part": "new_low", "account": i < 2, "stake_gbp": 100.0 if i < 2 else None} for i in range(18)]
    (tmp_path / "shadow" / "switch.json").write_text(json.dumps({"book": bk, "account": {"value_gbp": 2000}}))
    (tmp_path / "situations").mkdir()
    (tmp_path / "situations" / "latest.json").write_text(json.dumps({"rows": [{"sym": "S0", "event": "offering", "tier": "micro"}]}))
    (tmp_path / "state.json").write_text(json.dumps({"positions": [{"symbol": "AAPL", "sleeve": "reclaim70", "entry": 127.0, "qty": 2}]}))
    now = pd.Timestamp("2026-12-11 15:47", tz="UTC")
    calls = []

    def fetch(syms, a, b):
        calls.append(syms)
        d = np.arange("2026-09-01", "2026-11-10", dtype="datetime64[D]")
        x = np.cumprod(1 + np.random.default_rng(1).normal(0, 0.02, len(d)))
        return {s: (d, np.column_stack([x] * 5).astype("float32") * (1 + 0.001 * (s == "S1"))) for s in syms if s in ("S0", "S1")}

    out = run.one_pass(tmp_path, now, clusters=True, fetch=fetch)
    b = out["books"]
    assert b["forward_account"]["long"] == 10 and b["forward_account"]["breaches"] == []
    assert b["forward_account"]["situation"] == {"offering (long)": 5.0} and b["forward_account"]["cluster"] == {"S0+S1": 10.0}
    assert {x["cap"] for x in b["forward_all"]["breaches"]} == {"long", "strategy"}
    assert b["alpaca_paper"]["name"] == {"AAPL": 20.0} and b["alpaca_paper"]["sector"] == {"Information Technology": 20.0}
    assert out["enforce"] is False and len(calls) == 1
    lines = (tmp_path / "risk" / "breaches.jsonl").read_text().splitlines()
    run.one_pass(tmp_path, now + pd.Timedelta(minutes=15))                # same breaches, same day: not logged twice
    assert (tmp_path / "risk" / "breaches.jsonl").read_text().splitlines() == lines
    assert json.loads((tmp_path / "risk" / "book.json").read_text())["clusters_as_of"] == "2026-12-11"


def test_sector_for_small_caps_comes_from_sec_industry_codes():
    from tradebot.risk import sic
    assert sic.sector(2834) == "Health Care" and sic.sector("7372") == "Information Technology" and sic.sector(6798) == "Real Estate"
    assert sic.sector(6021) == "Financials" and sic.sector(1311) == "Energy" and sic.sector(2844) == "Consumer Staples"
    assert sic.sector(None) == "" and sic.sector("x") == "" and sic.sector(9995) == ""
    m, sp = sic.by_ticker(), book.sectors()
    assert len(m) > 5000 and "TJX" in m
    both = [t for t in sp if t in m]
    assert sum(sp[t] == m[t] for t in both) / len(both) > 0.75           # close enough to the S&P file for a cap
    got = run.decorate([{"symbol": "AAPL", "side": "buy", "pct": 5}, {"symbol": "FLXS", "side": "buy", "pct": 5}, {"symbol": "ZZZZQ", "side": "buy", "pct": 5}], {})
    assert [g["sector"] for g in got] == ["Information Technology", "Consumer Discretionary", ""]
