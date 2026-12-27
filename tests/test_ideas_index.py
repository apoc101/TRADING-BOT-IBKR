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
    data = ix.collect()
    assert [i["family"] for i in ix.near_misses(data["ideas"])] == ["deadcat_short", "news_insider_buy_long"]
    assert "fade/short of an overextended or distressed stock" in data["ideas"][0]["themes"]
    assert len(ix.search(data, ["deadcat"])) == 1
    md = ix.render(data)
    assert "Near misses anywhere" in md and "washout_long" in md


def test_search_copes_with_a_movers_row_that_has_no_date():
    data = {"ideas": [], "backlog": [], "historic": [], "movers": [{"idea": "frenzy long", "verdict": "FAIL"}]}
    assert len(ix.search(data, ["frenzy"])) == 1
