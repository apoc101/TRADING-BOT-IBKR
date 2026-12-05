from tradebot.data import borrow


def test_snapshot_save_load(tmp_path):
    assets = [
        dict(symbol="BBB", exchange="NASDAQ", tradable=True, shortable=True, easy_to_borrow=False, marginable=True),
        dict(symbol="AAA", exchange="NYSE", tradable=True, shortable=True, easy_to_borrow=True, marginable=True, fractionable=True),
        dict(symbol="OTCX", exchange="OTC", tradable=True, shortable=False),
        dict(symbol="DEAD", exchange="NYSE", tradable=False, shortable=True, easy_to_borrow=True),
    ]
    df = borrow.snapshot(assets)
    assert list(df.symbol) == ["AAA", "BBB"]
    assert df.set_index("symbol").loc["BBB", "easy_to_borrow"] == 0
    borrow.save(tmp_path, df, "2026-12-04")
    assert borrow.load(tmp_path, "2026-12-03") is None
    got = borrow.load(tmp_path, "2026-12-07")          # weekend: falls back to Friday's file
    assert list(got.symbol) == ["AAA", "BBB"] and got.easy_to_borrow.tolist() == [1, 0]
