import inspect
import re

import pytest
import yaml

from tradebot.config import load_rulebook
from tradebot.paper.run import ROOT
from tradebot.scoring import engine
from tradebot.scoring.describe import describe


@pytest.fixture(scope="module")
def paper():
    return yaml.safe_load(open(ROOT / "config" / "paper.yaml"))


def test_described_checks_are_the_checks_the_engine_computes():
    src = inspect.getsource(engine._checks_v1)
    literal = src[src.rindex("checks = {"):]
    in_engine = re.findall(r'"(\w+)":', literal[:literal.index("}")])
    assert [c["key"] for c in describe(load_rulebook())["checks"]] == in_engine


def test_points_match_the_rulebook_and_add_up(paper):
    rules = load_rulebook()
    d = describe(rules, paper)
    for c in d["checks"]:
        assert c["points"] == rules["scoring"][c["key"]]
        assert sum(p["points"] for p in c["parts"]) == pytest.approx(c["points"])
    assert d["total"] == 100
    assert d["threshold"] == paper["sleeves"]["reclaim70"]["min_score"]
    assert d["score_source"] == paper["strategy"].get("score_source", "evening")


def test_a_changed_setting_changes_the_text_and_fingerprint(paper):
    rules = load_rulebook()
    before = describe(rules, paper)
    rules["scoring"]["volatility_band_pct"] = [2.0, 7.5]
    rules["scoring"]["stock_trend"] = 25
    after = describe(rules, paper)
    assert after["fingerprint"] != before["fingerprint"]
    vol = next(c for c in after["checks"] if c["key"] == "volatility_fit")
    assert "2.0% and 7.5%" in vol["parts"][0]["text"]
    assert next(c for c in after["checks"] if c["key"] == "stock_trend")["points"] == 25


def test_tjx_is_named_as_never_scored():
    assert any("TJX" in line for line in describe(load_rulebook())["eligibility"])
