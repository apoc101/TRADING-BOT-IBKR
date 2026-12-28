import importlib.util
import json
from pathlib import Path

spec = importlib.util.spec_from_file_location("ideas_index", Path(__file__).parents[1] / "research/index/ideas_index.py")
ix = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ix)


def _ideas(d: Path, rows):
    d.mkdir(parents=True)
    (d / "ideas.jsonl").write_text("\n".join(json.dumps(r) for r in rows))


def test_near_misses_and_search(tmp_path, monkeypatch):
    a, b = tmp_path / "a", tmp_path / "b"
    base = dict(date="2026-12-05", tier="small", idea="x", oos_trades=200)
    _ideas(a, [dict(base, family="deadcat_short", side=-1, verdict="FAIL", failed_at="too few out-of-sample trades", oos_net=0.04),
               dict(base, family="washout_long", side=1, verdict="FAIL", failed_at="pass mark (+0.5%/trade net)", oos_net=-0.01)])
    _ideas(b, [dict(base, family="news_insider_buy_long", side=1, verdict="FAIL", failed_at="could be luck (deflated Sharpe)", oos_net=0.011)])
    monkeypatch.setattr(ix, "AUTOLAB_LEDGERS", [a])
    monkeypatch.setattr(ix, "NEWS_LEDGERS", [b])
    monkeypatch.setattr(ix, "AUTOLAB_REPORTS", [a])
    monkeypatch.setattr(ix, "MOVERS", [a])
    monkeypatch.setattr(ix, "EXTERNAL", [])
    data = ix.collect()
    assert [i["family"] for i in ix.near_misses(data["ideas"])] == ["deadcat_short", "news_insider_buy_long"]
    assert "fade/short of an overextended or distressed stock" in data["ideas"][0]["themes"]
    assert len(ix.search(data, ["deadcat"])) == 1
    md = ix.render(data)
    assert "Near misses anywhere" in md and "washout_long" in md


def test_search_copes_with_a_movers_row_that_has_no_date():
    data = {"ideas": [], "backlog": [], "historic": [], "movers": [{"idea": "frenzy long", "verdict": "FAIL"}]}
    assert len(ix.search(data, ["frenzy"])) == 1


def test_other_threads_ledgers_join_the_index(tmp_path, monkeypatch):
    a, gated, summary = tmp_path / "a", tmp_path / "retest", tmp_path / "study"
    base = dict(date="2026-12-21", tier="main", idea="x", oos_trades=400, side=1, verdict="FAIL")
    _ideas(a, [dict(base, family="washout_long", failed_at="pass mark (+0.5%/trade net)", oos_net=-0.01)])
    _ideas(gated, [dict(base, family="washout_long__auction", failed_at="could be luck (deflated Sharpe)", oos_net=0.02)])
    summary.mkdir()
    (summary / "trials.jsonl").write_text(json.dumps({"date": "2026-12-11", "study": "dilution", "idea": "clean short", "ideas": 5}))
    cfg = tmp_path / "external.json"
    cfg.write_text(json.dumps({"ledgers": [
        {"name": "Limit-order retest (thread: Retest)", "path": str(gated) + "/"},
        {"name": "Dilution short study (thread: Research)", "path": str(summary) + "/", "format": "summary"},
        {"name": "already read", "path": str(a) + "/"},
        {"name": "gone", "path": str(tmp_path / "missing") + "/"}]}))
    monkeypatch.setattr(ix, "AUTOLAB_LEDGERS", [a])
    monkeypatch.setattr(ix, "NEWS_LEDGERS", [a])
    monkeypatch.setattr(ix, "AUTOLAB_REPORTS", [a])
    monkeypatch.setattr(ix, "MOVERS", [a])
    monkeypatch.setattr(ix, "EXTERNAL", [cfg])
    data = ix.collect()
    assert {(i["source"], i["family"]) for i in data["ideas"]} >= {("limit-order retest", "washout_long__auction")}
    assert sum(i["family"] == "washout_long" for i in data["ideas"]) == 2          # autolab + news copies only, not a third
    assert [i["family"] for i in ix.near_misses(data["ideas"])] == ["washout_long__auction"]
    assert len(ix.search(data, ["clean", "short"])) == 1 and "other studies 5 ideas" in ix.render(data)
