"""Order-flow toxicity (VPIN) gate on the tick backfill: the reading must be right and must not look ahead."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "research" / "autolab" / "tape"))
import vpin_gate as V  # noqa: E402


def test_vpin_is_one_for_one_sided_flow_and_zero_for_balanced_flow():
    buy = np.full(40, 300.0)
    one = V.vpin_series(buy, np.zeros(40))
    assert np.isnan(one[:V.FIRST - 1]).all()
    assert np.allclose(one[np.isfinite(one)], 1.0) and np.isfinite(one[-1])
    flat = V.vpin_series(buy, buy)
    assert np.allclose(flat[np.isfinite(flat)], 0.0)


def test_bucket_size_comes_from_the_first_ten_minutes_only():
    rng = np.random.default_rng(1)
    buy, sell = rng.uniform(50, 500, 60), rng.uniform(50, 500, 60)
    base = V.vpin_series(buy, sell)
    b2, s2 = buy.copy(), sell.copy()
    b2[35:] *= 7
    s2[35:] /= 3                                   # change the future only
    later = V.vpin_series(b2, s2)
    assert np.allclose(base[:35], later[:35], equal_nan=True)
    assert not np.allclose(base[35:], later[35:], equal_nan=True)


def test_a_minute_larger_than_a_bucket_fills_several_buckets():
    buy = np.r_[np.full(10, 150.0), 3000.0, np.zeros(5)]       # bucket = 1,500 / 15 = 100
    sell = np.zeros(16)
    v = V.vpin_series(buy, sell, window=20)
    assert np.isnan(v[9])                                        # 15 buckets after ten minutes: not enough yet
    assert v[10] == 1.0                                          # the big minute fills 30 more


def test_rank_so_far_ignores_later_readings():
    x = np.array([np.nan, 1, 2, 3, 4, 5, 0.5, 9.0])
    r = V._rank_so_far(x, min_earlier=5)
    assert np.isnan(r[:6]).all() and r[6] == 0.0 and r[7] == 1.0
    y = x.copy()
    y[7] = -1
    assert V._rank_so_far(y, 5)[6] == r[6]


def _pool(n_days=4, n_bars=60, seed=3):
    rng = np.random.default_rng(seed)
    rows = []
    for d in range(n_days):
        day = pd.Timestamp(2025, 1, 6 + d, 9, 30, tz="America/New_York")
        for sym in ("AAA", "BBB"):
            mid = 5 + rng.normal(0, 0.02, n_bars).cumsum()
            for k in range(n_bars):
                rows.append({"date": day.strftime("%Y-%m-%d"), "bar": (day + pd.Timedelta(minutes=k)).value, "symbol": sym,
                             "mid": mid[k], "spread_bps": 50.0 if k < 30 else np.nan,
                             "buy_vol": rng.uniform(100, 900), "sell_vol": rng.uniform(100, 900), "pick": "gap",
                             "fwd_15": (mid[k + 15] / mid[k] - 1) if k + 15 < n_bars else np.nan})
    return pd.DataFrame(rows)


def test_trades_only_where_a_spread_was_recorded_and_one_at_a_time():
    df = V.features(_pool())
    assert df["vpin"].notna().sum() > 0 and (df.loc[df["minute"] < V.FIRST - 1, "vpin"].isna()).all()
    res = V.run(_pool(), draws=20)
    for side in ("tape_vpin_long_15", "tape_vpin_short_15"):
        r = res[side]
        assert r["trades"] <= 8 * 2                 # 8 name-days, entries 09:40-09:59, 15-minute holds
        assert r["pass"] is False                    # far too few trades to pass
    assert res["_data"]["name_days"] == 8


def test_holdout_sessions_and_non_gap_picks_are_never_loaded(tmp_path):
    a = _pool(1)
    b = a.copy()
    b["date"] = "2026-12-01"
    c = a.copy()
    c["pick"] = "move"
    c["symbol"] = "CCC"
    pd.concat([a, c]).to_parquet(tmp_path / "2025-01-06.parquet")
    b.to_parquet(tmp_path / "2026-12-01.parquet")
    df = V.load(str(tmp_path))
    assert set(df["date"]) == {"2025-01-06"} and set(df["symbol"]) == {"AAA", "BBB"}
