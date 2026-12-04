"""The squeeze bot's gate gives the same reason, in the same order, after moving to the shared decision
stage (tradebot.pipeline.decide). Expected reasons were checked against the pre-split code."""
import json

import pandas as pd
import pytest
import yaml

from tradebot.config import load_rulebook
from tradebot.paper.run import ROOT
from tradebot.squeeze.run import Squeeze

OK = dict(shortable=True, easy_to_borrow=True)


@pytest.fixture
def sq(tmp_path):
    cfg = yaml.safe_load(open(ROOT / "config" / "squeeze.yaml"))
    pcfg = yaml.safe_load(open(ROOT / "config" / "paper.yaml"))
    (tmp_path / "state.json").write_text(json.dumps({"positions": [{"symbol": "PAPR"}]}))
    s = Squeeze(tmp_path, None, cfg, pcfg, load_rulebook(), now=pd.Timestamp("2026-12-07 09:46", tz="America/New_York"))
    s.st["done"] = ["2026-12-07:DONE"]
    s.st["positions"] = [{"symbol": f"OWN{i}", "sleeve": "squeeze"} for i in range(cfg["trade"]["max_open"] - 1)]
    return s


@pytest.mark.parametrize("sym,info,want", [
    ("TJX", OK, "excluded symbol (TJX)"),
    ("DONE", OK, "already tried today"),
    ("OWN0", OK, "already held by a sleeve"),
    ("PAPR", OK, "already held by a sleeve"),
    ("NEW", dict(shortable=False, easy_to_borrow=False), "not shortable at Alpaca (no shares to borrow)"),
    ("NEW", dict(shortable=True, easy_to_borrow=False), "hard to borrow at Alpaca (paper can't short it)"),
    ("NEW", OK, None),
])
def test_gate_reasons(sq, sym, info, want):
    assert sq.gate("squeeze", sym, info) == want


def test_max_open_and_kill_switch(sq, tmp_path):
    sq.st["positions"].append({"symbol": "OWNX", "sleeve": "squeeze"})
    assert sq.gate("squeeze", "NEW", OK).startswith("max open shorts")
    (tmp_path / "control").mkdir()
    (tmp_path / "control" / "halt.json").write_text(json.dumps({"halted": True, "reason": "test", "by": "test", "at": "x"}))
    assert sq.gate("squeeze", "NEW", OK) is not None and "max open" not in sq.gate("squeeze", "NEW", OK)
