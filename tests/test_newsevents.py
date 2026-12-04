import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "newsevents"))
import sec_events as se  # noqa: E402


def test_reaction_day_rules():
    dates = pd.DatetimeIndex(["2026-12-01", "2026-12-02", "2026-12-03", "2026-12-04", "2026-12-07"])
    t = pd.Series(pd.to_datetime(["2026-12-02 08:00", "2026-12-02 12:00", "2026-12-02 16:30", "2026-12-05 10:00"]))
    late = (t.dt.hour * 60 + t.dt.minute) >= 16 * 60
    ri = se._reaction_index(dates, t, late)
    # pre-market and intraday -> same day; after the close -> next day; Saturday -> Monday
    assert list(ri) == [1, 1, 2, 4]


def test_trailing_sum_has_no_lookahead():
    a = np.array([[1.0], [0.0], [2.0], [0.0], [5.0]])
    out = se.trailing_sum(a, 2)
    assert out[:, 0].tolist() == [1.0, 1.0, 2.0, 2.0, 5.0]


def test_grid_scatter():
    g = se.grid(3, 2, np.array([0, 2, 2]), np.array([1, 0, 0]), np.array([1.0, 2.0, 3.0]), "sum")
    assert g[2, 0] == 5.0 and g[0, 1] == 1.0
    b = se.grid(3, 2, np.array([1]), np.array([1]))
    assert b.dtype == bool and b.sum() == 1
