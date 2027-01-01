"""Research loop: the simulator and the luck controls behave as documented."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parents[1] / "research" / "autolab"))

import controls  # noqa: E402
from engine import HOLDOUT_START, Market, Rule, events, fees_pct, simulate  # noqa: E402


def market(T=400, N=30, seed=0, drift=0.0):
    rng = np.random.default_rng(seed)
    dates = pd.bdate_range("2017-01-02", periods=T)
    c = 50 * np.exp(np.cumsum(rng.normal(drift, 0.02, (T, N)), axis=0))
    o = np.vstack([c[:1], c[:-1]]) * (1 + rng.normal(0, 0.003, (T, N)))
    h = np.maximum(o, c) * 1.01
    l = np.minimum(o, c) * 0.99
    f = lambda a: pd.DataFrame(a, index=dates, columns=[f"S{i}" for i in range(N)])
    return Market({"open": f(o), "high": f(h), "low": f(l), "close": f(c),
                   "volume": f(np.full((T, N), 2e6)), "rclose": f(c)})


def test_entry_is_next_open_and_exit_is_close_of_last_day():
    m = market()
    tr = simulate(m, np.array([10]), np.array([3]), Rule(side=1, hold=5, slip=0))
    assert tr["entry_date"][0] == m.dates[11]
    assert np.isclose(tr["gross"][0], m.c[15, 3] / m.o[11, 3] - 1)
    assert tr["net"][0] < tr["gross"][0]


def test_gap_through_stop_fills_at_the_open():
    m = market()
    m.o[12, 3] = m.o[11, 3] * 0.80; m.l[12, 3] = m.o[12, 3] * 0.99
    m.l[11, 3] = m.o[11, 3] * 0.99
    tr = simulate(m, np.array([10]), np.array([3]), Rule(side=1, hold=5, stop=0.10, slip=0))
    assert np.isclose(tr["gross"][0], -0.20)


def test_short_profits_when_price_falls_and_pays_borrow():
    m = market()
    a = simulate(m, np.array([10]), np.array([3]), Rule(side=1, hold=5, slip=0))
    b = simulate(m, np.array([10]), np.array([3]), Rule(side=-1, hold=5, slip=0, borrow=0.5))
    assert np.isclose(a["gross"][0], -b["gross"][0])
    assert (b["gross"][0] - b["net"][0]) > (a["gross"][0] - a["net"][0])


def test_tiered_fees_minimum_bites_on_small_trades():
    assert np.isclose(fees_pct(np.array([50.0]))[0], 2 * (0.35 + 0.0032 * 10) / 500 + 0.00003)


def test_one_open_trade_per_stock_and_no_entries_in_the_locked_year():
    m = market(T=2600)
    sig = np.zeros((m.T, m.N), bool); sig[100:110, 0] = True; sig[-5:, 1] = True
    ti, ni = events(m, sig, hold=5)
    assert list(ti) == [100, 106]
    assert (m.dates[ti + 1] < HOLDOUT_START).all()


def test_luck_bar_rises_with_the_number_of_ideas():
    assert controls.expected_max_z(100) > controls.expected_max_z(10) > 1
    x = pd.Series(np.random.default_rng(1).normal(0.004, 0.03, 250))
    assert controls.deflated_sharpe(x, 5) > controls.deflated_sharpe(x, 500)


def test_noise_does_not_pass(tmp_path, monkeypatch):
    """A coin-flip signal on driftless prices must stop at the pass mark."""
    from families import Family
    monkeypatch.setattr(controls, "LEDGER", tmp_path)
    (tmp_path / "historic.json").write_text('{"studies": [{"ideas": 60, "variants": 26000}]}')
    m = market(T=2500, N=60, seed=3)
    rng = np.random.default_rng(5)
    noise = rng.random((m.T, m.N)) < 0.02
    fam = Family("noise", "coin flip", 1, {"hold": [3, 5, 10], "stop": [None, 0.1]}, lambda mk, t: noise)
    r = controls.run_family(m, fam, "main", np.ones((m.T, m.N), bool), "2026-12-04")
    assert r["verdict"] == "FAIL"
    assert len((tmp_path / "trials.jsonl").read_text().splitlines()) == 6


def test_other_threads_ideas_raise_the_luck_bar(tmp_path, monkeypatch):
    monkeypatch.setattr(controls, "LEDGER", tmp_path)
    (tmp_path / "historic.json").write_text('{"studies": [{"ideas": 60, "variants": 26000}]}')
    ext = tmp_path / "ext"; ext.mkdir()
    (ext / "ideas.jsonl").write_text('{"family": "a", "tier": "main"}\n{"family": "a", "tier": "small"}\n')
    (ext / "trials.jsonl").write_text("{}\n{}\n{}\n")
    (tmp_path / "external.json").write_text(
        '{"ledgers": [{"name": "x", "path": "%s", "last_seen": {"ideas": 1, "variants": 1}}, '
        '{"name": "gone", "path": "/nonexistent/", "last_seen": {"ideas": 5, "variants": 9}}]}' % ext)
    c = controls.counts()
    assert (c["external_ideas"], c["external_variants"]) == (7, 12)


def test_refdata_ssr_and_point_in_time_facts(monkeypatch):
    import refdata
    m = market(T=60, N=3)
    m.l[10, 0] = m.c[9, 0] * 0.85            # 15% below the prior close on day 10 -> SSR all of day 11
    s = refdata.ssr(m)
    assert s[11, 0] and not s[10, 0]
    assert refdata.ssr_intraday(m)[10, 0]
    d = str(m.dates[20].date())
    tab = pd.DataFrame({"cik": [1, 1], "ticker": [m.cols[1]] * 2, "form": ["10-Q", "10-K"], "fy": [1, 1], "fp": ["Q1", "FY"],
                        "start": ["2020-01-01", "2020-01-01"], "end": ["2020-03-31", "2020-12-31"],
                        "filed": [d, str(m.dates[40].date())], "val": [5.0, 30.0]})
    monkeypatch.setattr(refdata, "facts_table", lambda c: tab.copy())
    q = refdata.fact(m, "Revenues", period="q")
    assert np.isnan(q[20, 1]) and q[21, 1] == 5.0 and q[59, 1] == 5.0     # usable only from the next session
    a = refdata.fact(m, "Revenues", period="a")
    assert np.isnan(a[40, 1]) and a[41, 1] == 30.0


def test_refdata_threshold_list_and_fails_are_point_in_time(monkeypatch):
    import refdata
    m = market(T=60, N=3)
    d10, d30, d45 = (str(m.dates[i].date()) for i in (10, 30, 45))
    monkeypatch.setattr(refdata, "threshold_table", lambda: pd.DataFrame(
        {"date": [d10, d10, "1999-01-04"], "symbol": [m.cols[0], "NOTINPANEL", m.cols[1]], "market": ["nasdaq"] * 3}))
    th = refdata.threshold_list(m)
    assert th[10, 0] and th.sum() == 1                       # only the listed session; unknown names and dates ignored
    monkeypatch.setattr(refdata, "ftd_table", lambda: pd.DataFrame(
        {"settle_date": ["x"] * 3, "symbol": [m.cols[1], m.cols[1], m.cols[2]], "fails": [20000, 50000, 15000],
         "price": [1.0] * 3, "known": [d30, d30, d45]}))
    f = refdata.ftd_peak(m)
    assert np.isnan(f[29, 1]) and f[30, 1] == 50000 and f[44, 1] == 50000   # nothing before the file is public
    assert f[45, 1] == 0 and f[45, 2] == 15000 and f[44, 2] == 0             # next file replaces the last one


def test_delivery_failure_rules_fire_once_and_only_on_known_data(monkeypatch):
    import families, refdata, sec_shares
    m = market(T=200, N=3)
    on = np.zeros((m.T, m.N), bool)
    on[100:115, 0] = True                      # 15 sessions on the list
    on[130:133, 0] = True                      # back on within 60 sessions: not a fresh entry
    monkeypatch.setattr(refdata, "threshold_list", lambda mkt: on)
    monkeypatch.setattr(families, "tier_mask", lambda mkt, tier: np.ones((mkt.T, mkt.N), bool))
    assert np.argwhere(families.s_threshold_entry(m, "main")).tolist() == [[100, 0]]
    assert np.argwhere(families.s_threshold_closeout(m, "main", 10)).tolist() == [[109, 0]]
    pk = np.full((m.T, m.N), np.nan)
    pk[50:] = 0
    pk[60:90, 1] = 2e6                         # 2% of 100m shares for three files, then gone
    pk[120:140, 1] = 9e7                       # 90% of the share count: a data error, ignored
    monkeypatch.setattr(refdata, "ftd_peak", lambda mkt: pk)
    monkeypatch.setattr(sec_shares, "load", lambda mkt: np.full((mkt.T, mkt.N), 1e8))
    assert np.argwhere(families.s_ftd_heavy(m, "main", 0.01)).tolist() == [[60, 1]]


def test_signals_from_stale_short_volume_are_marked_provisional(monkeypatch):
    import families
    import shadow
    mkt = market(T=80, N=6)
    day, before = str(mkt.dates[-1].date()), str(mkt.dates[-2].date())
    hit = np.zeros((mkt.T, mkt.N), dtype=bool)
    hit[-1, 2] = True

    class Fam:
        name = "reads_short_volume"

        @staticmethod
        def sig(m, tier, p):
            families.SHORT_VOLUME["calls"] += 1          # what short_ratio_panel does on every read
            return hit

    class Plain(Fam):
        name = "price_only"

        @staticmethod
        def sig(m, tier, p):
            return hit

    rule = Rule(side=-1, hold=5)
    for through, want in ((before, True), (day, False), (None, False)):
        monkeypatch.setattr(shadow, "SIGNAL_ROWS", [])
        monkeypatch.setitem(families.SHORT_VOLUME, "through", through)
        shadow._collect_signals(mkt, Fam, "main", {}, rule)
        shadow._collect_signals(mkt, Plain, "main", {}, rule)
        rows = {r["family"]: r for r in shadow.SIGNAL_ROWS}
        assert set(rows) == {"reads_short_volume", "price_only"}
        assert ("provisional" in rows["reads_short_volume"]) is want
        assert "provisional" not in rows["price_only"]


def test_plan_filter_keeps_filings_made_after_the_plan_box_existed():
    # Form 4 has the 10b5-1 box only from April 2023: empty before, 0/1/true/false after (joined by | for a day
    # with several filings). Keeping only empty rows dropped every later filing (found 23 Dec 2026).
    import families
    col = pd.Series([None, "0", "false", "0|false", "1", "true", "0|1", "false|true", "1|true"])
    assert families._no_plan(col).tolist() == [True, True, True, True, False, False, False, False, False]


def test_forward_log_counts_apart_shorts_that_could_not_be_borrowed_on_the_entry_day(monkeypatch):
    import shadow
    from tradebot.data import shortdata
    monkeypatch.setattr(shadow, "FULL_LIST", 3)
    days = pd.to_datetime(["2026-12-21"] * 3 + ["2026-12-22"] * 3 + ["2026-12-04"])
    tab = pd.DataFrame({"date": days, "symbol": ["AAA", "BBB", "CCC", "AAA", "BBB", "DDD", "AAA"],
                        "fee": 5.0, "available": [1000.0, 0.0, 50.0, 1000.0, 200.0, 10.0, 1000.0]})
    monkeypatch.setattr(shortdata, "borrow", lambda refresh=True: tab.copy())
    monkeypatch.setattr(shadow, "_BORROW", {})
    assert shadow._borrowable_at_entry("AAA", "2026-12-21") is True
    assert shadow._borrowable_at_entry("BBB", "2026-12-21") is False          # listed, but no shares to lend
    assert shadow._borrowable_at_entry("DDD", "2026-12-21") is False          # not on that day's list at all
    assert shadow._borrowable_at_entry("DDD", "2026-12-22") is True
    assert shadow._borrowable_at_entry("AAA", "2026-12-04") is None           # the full list was not saved that day
    tr = pd.DataFrame({"sym": ["AAA", "DDD", "AAA"], "entry_date": pd.to_datetime(["2026-12-21", "2026-12-21", "2026-12-04"]),
                       "net": [0.02, 0.90, -0.04]})
    got = shadow._borrow_split(tr, -1)
    assert got["closed_not_borrowable"] == 1 and abs(got["net_borrowable"] + 0.01) < 1e-9
    assert shadow._borrow_split(tr, 1) == {}                                  # long ideas are left alone


def test_switcher_account_never_takes_a_short_it_could_not_borrow(monkeypatch):
    import shadow
    import switch_capped
    monkeypatch.setattr(shadow, "_borrowable_at_entry",
                        lambda sym, day: {"AAA": True, "BBB": False}.get(sym))      # CCC: day not on record
    book = pd.DataFrame({"side": [-1, -1, -1, 1], "sym": ["AAA", "BBB", "CCC", "BBB"],
                         "entry_date": pd.to_datetime(["2026-12-22"] * 4)})
    assert switch_capped.no_borrow(book).tolist() == [False, True, False, False]


def _reverting_market(T=1000, N=220, seed=3, change_after=None):
    """Stocks whose month-long moves partly reverse, so a model of the last 21 daily returns has something to find."""
    rng = np.random.default_rng(seed)
    e = rng.normal(0, 0.02, (T, N))
    if change_after is not None:
        e[change_after + 1:] = np.random.default_rng(seed + 1).normal(0, 0.02, (T - change_after - 1, N))
    r = np.zeros((T, N))
    for t in range(T):
        r[t] = e[t] - 0.03 * r[max(0, t - 21):t].sum(axis=0)
    dates = pd.bdate_range("2017-01-02", periods=T)
    c = 50 * np.exp(np.cumsum(r, axis=0))
    o = np.vstack([c[:1], c[:-1]])
    f = lambda a: pd.DataFrame(a, index=dates, columns=[f"S{i}" for i in range(N)])
    return Market({"open": f(o), "high": f(np.maximum(o, c)), "low": f(np.minimum(o, c)), "close": f(c),
                   "volume": f(np.full((T, N), 2e6)), "rclose": f(c)})


def test_daily_return_pattern_score_never_reads_later_prices():
    import families
    a = _reverting_market()
    ends = families._month_ends(a)
    cut = int(ends[-8])                                  # a month end with later months after it
    b = _reverting_market(change_after=cut)
    sa, sb = families._daily_return_info(a), families._daily_return_info(b)
    assert np.isfinite(sa[cut]).sum() >= 200             # the model found the planted pattern and scored that month
    assert np.allclose(sa[:cut + 1], sb[:cut + 1], equal_nan=True)   # nothing up to the cut depends on what came after
    assert not np.allclose(sa[cut + 1:], sb[cut + 1:], equal_nan=True)
    rows = np.flatnonzero(np.isfinite(sa).any(axis=1))
    assert set(rows) <= set(ends) and a.dates[rows[0]] >= a.dates[ends[24]]   # month ends only, after 24 months of history
    low = families.s_daily_return_info(a, "main", 10, -1)[cut]
    high = families.s_daily_return_info(a, "main", 10, 1)[cut]
    assert low.sum() == 10 and high.sum() == 10 and not (low & high).any()
    month = np.log(a.c[cut] / a.c[cut - 21])
    assert month[high].mean() < month[low].mean()        # buys what fell over the month, shorts what rose


def test_friday_evening_filings_and_meeting_runup_use_only_what_was_public(tmp_path, monkeypatch):
    import families
    m = market(T=600, N=4)                                   # sessions from Mon 2 Jan 2017, business days only
    fri = int(np.flatnonzero(m.dates == pd.Timestamp("2017-03-10"))[0])
    pd.DataFrame({"ticker": ["S0", "S1", "S2", "S3", "S0"],
                  "accepted": ["2017-03-10 22:30:00",        # Friday 17:30 New York: after the close
                               "2017-03-10 19:00:00",        # Friday 14:00 New York: during the session
                               "2017-03-12 15:00:00",        # Sunday
                               "2017-03-09 23:00:00",        # Thursday evening
                               "2017-04-03 14:00:00"],
                  "items": ["2.02,9.01", "2.02", "8.01", "2.02", "5.07"]}).to_csv(tmp_path / "sec_8k.csv.gz", index=False)
    monkeypatch.setattr(families, "_sec_dir", lambda: tmp_path)
    monkeypatch.setattr(families, "tier_mask", lambda mkt, tier: np.ones((mkt.T, mkt.N), bool))
    assert np.argwhere(families.s_friday_evening_8k(m, "main", "2.02")).tolist() == [[fri, 0]]
    assert np.argwhere(families.s_friday_evening_8k(m, "main", "any")).tolist() == [[fri, 0], [fri, 2]]
    vote = int(np.flatnonzero(m.dates == pd.Timestamp("2017-04-03"))[0])
    got = np.argwhere(families.s_meeting_runup(m, "main", 1.0)).tolist()
    assert got == [[vote + 212, 0]]                          # 40 sessions before the meeting is due a year on


def test_finance_chief_purchases_and_cash_flow_swings(tmp_path, monkeypatch):
    import families, refdata
    m = market(T=1300, N=4)
    day = "2017-03-10"
    t = int(np.flatnonzero(m.dates == pd.Timestamp(day))[0])
    pd.DataFrame({"ticker": ["S0", "S1", "S2", "S3", "S0"], "filing_date": [day] * 5,
                  "side": ["buy", "buy", "sell", "buy", "buy"], "value_usd": [30000, 80000, 90000, 70000, 30000],
                  "shares": 1, "filings": 1,
                  "roles": ["cfo|officer", "ceo|director|officer", "cfo|officer", "cfo|officer", "cfo|director|officer"],
                  "plan_10b5_1": [0, 0, 0, 1, 0]}).to_csv(tmp_path / "insider.csv.gz", index=False)
    monkeypatch.setattr(families, "_sec_dir", lambda: tmp_path)
    monkeypatch.setattr(families, "tier_mask", lambda mkt, tier: np.ones((mkt.T, mkt.N), bool))
    assert np.argwhere(families.s_cfo_buy(m, "main", 0.0)).tolist() == [[t + 1, 0]]       # the session after filing
    assert np.argwhere(families.s_cfo_buy(m, "main", 50000.0)).tolist() == [[t + 1, 0]]   # two filings, $60,000 in all
    assert not families.s_cfo_buy(m, "main", 100000.0).any()        # CEO buy, CFO sale and plan trade never count
    year = np.arange(m.T) // 252                                     # one new yearly figure every 252 sessions
    cf = np.stack([np.full(m.T, 10.0), 10.0 + 4 * (year % 2), 10.0 + 9 * (year % 2), -5.0 + 0 * year], axis=1)
    table = {"Assets": np.full((m.T, m.N), 100.0), "NetCashProvidedByUsedInOperatingActivities": cf,
             "revenue": np.full((m.T, m.N), 50.0)}
    monkeypatch.setattr(refdata, "fact", lambda mkt, concept, period="any": table[concept])
    sw = families._cashflow_swings(m)
    assert np.isnan(sw[1007]).all() and np.isfinite(sw[1008, :3]).all()    # needs five yearly figures
    assert np.isnan(sw[1100, 3])                                           # cash-burning company is left out
    assert sw[1100, 0] < sw[1100, 1] < sw[1100, 2]
    first = int(families._month_firsts(m)[families._month_firsts(m) > 1100][0])
    assert np.argwhere(families.s_cashflow_swings(m, "main", 1, 1)[first]).ravel().tolist() == [0]
    assert np.argwhere(families.s_cashflow_swings(m, "main", 1, -1)[first]).ravel().tolist() == [2]


def test_earnings_season_scores_the_usual_big_quarter_from_filed_years_only(monkeypatch):
    import families, refdata
    m = market(T=1900, N=2)                                  # sessions from January 2017
    rows = []
    for tk, big in (("S0", 3), ("S1", None)):                # S0: third quarter always biggest; S1: no pattern
        for fy in range(2017, 2023):
            vals = [10.0, 11.0, 30.0, 9.0] if big else [10.0 + (fy + k) % 4 for k in range(4)]
            for k, (a, b) in enumerate([("01-01", "03-31"), ("04-01", "06-30"), ("07-01", "09-30")]):
                filed = pd.Timestamp(f"{fy}-{b}") + pd.Timedelta(days=35)
                rows.append((tk, f"{fy}-{a}", f"{fy}-{b}", str(filed.date()), vals[k]))
            rows.append((tk, f"{fy}-01-01", f"{fy}-12-31", f"{fy + 1}-02-20", sum(vals)))
    table = pd.DataFrame(rows, columns=["ticker", "start", "end", "filed", "val"])
    monkeypatch.setattr(refdata, "facts_table", lambda c: table.copy())
    monkeypatch.setattr(families, "filings_8k", lambda mkt, pat: np.zeros((mkt.T, mkt.N), bool))
    monkeypatch.setattr(families, "tier_mask", lambda mkt, tier: np.ones((mkt.T, mkt.N), bool))
    s = families._earnings_season(m)
    t0 = np.flatnonzero(np.isfinite(s[:, 0]))
    assert len(t0) and m.dates[t0[0]] > pd.Timestamp("2021-02-20")     # needs four filed annual reports first
    assert set(np.round(s[t0, 0], 6)) == {1.0, 2.0, 3.0, 4.0}          # one score per quarter position
    q3 = [t for t in t0 if s[t, 0] == 4.0]
    filed_q3 = pd.Timestamp("2020-09-30") + pd.Timedelta(days=35)      # filing itself stands in for the results 8-K
    assert m.dates[q3[0]] == m.dates[m.dates.searchsorted(filed_q3) + 252 - 6]
    sig = families.s_earnings_season(m, "main", 3.6)
    assert sig[:, 0].sum() == len(q3) and not sig[:, 1].any()


def test_freshness_names_the_ideas_a_stale_store_silences():
    import freshness
    source = '''
def filings_8k(mkt, pattern):
    return read("sec_8k.csv.gz")


def _helper(mkt):
    return filings_8k(mkt, "2.02")


def s_uses_filings(mkt, tier):
    return _helper(mkt)


def s_uses_prices(mkt, tier):
    return mkt.c > 5


def s_uses_accounts(mkt, tier):
    return refdata.fact(mkt, "Assets") > 0
'''
    use = freshness.users(source, {"a_long": "s_uses_filings", "b_long": "s_uses_prices", "c_long": "s_uses_accounts"})
    assert use["8-K filings"] == ["a_long"] and use["company accounts"] == ["c_long"]
    assert not any("b_long" in v for v in use.values())
    held = {"8-K filings": "2026-12-03", "company accounts": "2026-12-17"}
    rep = freshness.report("2026-12-26", held, use, watched={"a_long"})
    rows = {r["store"]: r for r in rep["stores"]}
    assert rows["8-K filings"]["age_days"] == 23 and rows["8-K filings"]["stale"]
    assert rows["8-K filings"]["watched_near_misses"] == ["a_long"]
    assert not rows["company accounts"]["stale"]                 # 9 days old, limit 21
    assert rows["insider filings"]["stale"] and rows["insider filings"]["through"] is None   # unreadable counts as stale
    assert rep["ideas_on_a_stale_store"] == 1


def test_holiday_tape_marks_two_sessions_either_side_of_holidays_and_early_closes():
    import families
    days = pd.bdate_range("2024-06-24", "2024-12-31")
    closed = pd.to_datetime(["2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25"])
    dates = days[~days.isin(closed)]
    f = lambda v: pd.DataFrame(v, index=dates, columns=["S0", "S1"])
    m = Market({k: f(50.0) for k in ("open", "high", "low", "close", "rclose")} | {"volume": f(2e6)})
    band = pd.Series(families._holiday_tape(m), index=dates)
    on = lambda *ds: all(band[pd.Timestamp(x)] for x in ds)
    assert on("2024-07-01", "2024-07-02", "2024-07-03", "2024-07-05", "2024-07-08")      # 3 July early close widens it
    assert not band[pd.Timestamp("2024-06-28")] and not band[pd.Timestamp("2024-07-09")]
    assert on("2024-08-29", "2024-08-30", "2024-09-03", "2024-09-04") and not band[pd.Timestamp("2024-09-05")]
    assert on("2024-11-26", "2024-11-27", "2024-11-29", "2024-12-02", "2024-12-03")      # Friday after Thanksgiving
    assert not band[pd.Timestamp("2024-12-04")]
    assert on("2024-12-20", "2024-12-23", "2024-12-24", "2024-12-26", "2024-12-27")
    sig = np.ones((m.T, m.N), bool)
    kept = pd.Series(families._outside_holiday_tape(m, sig)[:, 0], index=dates)
    assert not kept[pd.Timestamp("2024-06-28")] and kept[pd.Timestamp("2024-06-27")]     # entry day decides, not signal day
    assert kept[pd.Timestamp("2024-07-08")] and not kept[pd.Timestamp("2024-07-05")]


def test_forward_log_separates_open_positions_of_pooled_ideas():
    """A pooled idea's trade list includes positions still open; the forward log must say how many and give the
    average of the trades that have really closed."""
    import types
    import pandas as pd
    import shadow
    mkt = types.SimpleNamespace(T=100)
    tr = pd.DataFrame({"ti": [80, 90, 96, 97], "days": [5, 3, 3, 2], "hold": [5, 5, 5, 5],
                       "net": [0.10, -0.02, 0.40, -0.30]})
    # row 1: full hold done; row 2: early exit; row 3: hold runs past the last day, marked at it; row 4: the same
    got = shadow._open_split(mkt, tr, {})
    assert got["open_marked"] == 2 and got["closed_only"] == 2
    assert abs(got["net_closed_only"] - 0.04) < 1e-9
    assert shadow._open_split(mkt, tr.drop(columns="hold"), {"hold": 5})["open_marked"] == 2
    assert shadow._open_split(mkt, tr.drop(columns="hold"), {}) == {}          # nothing to judge by: say nothing
    assert shadow._open_split(mkt, tr.iloc[:0], {}) == {}
    assert shadow._open_note({"open_marked": 0}, str) == ""
