"""News-type tracker: tagging, reaction day, moves vs SPY, storage and the summary (records only)."""
import json

import numpy as np
import pandas as pd

from tradebot.newslab import tags as T
from tradebot.newslab import tracker as tk


def test_tags_keep_daily_review_names_and_fix_weak_spots():
    assert T.tag_title("Acme Prices $20 Million Registered Direct Offering") == "offering"
    assert T.tag_title("", "8-K 2.02") == "earnings" and T.tag_title("x", "mover 25%") == T.PRICE_ONLY
    assert T.tag_title("Acme Announces Inducement Grants Under Nasdaq Listing Rule 5635(c)(4)") == T.OTHER
    assert T.tag_title("Acme to Report Third Quarter Results on November 5") == T.OTHER
    assert T.tag_title("Acme Wins Industry Award for Best Workplace") != "contract/deal"     # a prize, not a deal
    assert T.tag_title("Acme Awarded $40 Million Navy Contract") == "contract/deal"
    assert T.direction("Goldman cuts Acme price target to $40") == "down" and T.direction("Acme upgraded to Buy") == "up"
    assert T.best_tag(["contract/deal", "offering", T.PRICE_ONLY]) == "offering" and T.best_tag([]) == T.NONE


def test_law_firm_adverts_and_feed_alerts_are_not_catalysts():
    ads = ["ROSEN, A LEADING NATIONAL FIRM, Encourages J.B. Hunt Transport Services, Inc. Investors to Inquire About "
           "Securities Class Action Investigation", "Law Firms Investigate Cloudastructure, Inc. Regarding Merger",
           "Ademi LLP Investigates Proposed Acquisition of Nu Skin Enterprises",
           "SMR Investors Have Opportunity to Lead NuScale Power Corporation Securities Fraud Lawsuit"]
    for t in ads:
        for label in ("legal", "merger acquisition", "offering", "news", ""):   # whatever the crawler called it
            assert T.tag_title(t, label) == T.LAW_AD, (t, label)
    assert T.tag_title("OPTT halted 10:09:00.218 ET: regulatory concern (H11)", "regulatory halt") == T.FEED_ALERT
    assert T.tag_title("CAN resumes trading 09:00:00 ET after news and resumption times halt", "news") == T.FEED_ALERT
    # a company's own legal news and ordinary news are untouched
    assert T.tag_title("American Express Agrees to $180 Million Settlement in Antitrust Class Actions") == "legal"
    assert T.tag_title("Class Action Lawsuit Filed Against Acme, Inc.", "legal") == "legal"
    assert T.tag_title("KinderCare Opens Scholarship Applications for 2027-2028 Academic Year") == T.OTHER
    assert T.tag_title("Acme to Be Acquired by Bigco for $41.00 Per Share", "merger acquisition") == "m&a"
    assert T.best_tag([T.LAW_AD, T.FEED_ALERT, T.PRICE_ONLY]) == T.NONE
    assert T.best_tag([T.LAW_AD, "earnings"]) == "earnings"


def _panel(days=30):
    idx = pd.bdate_range("2026-11-02", periods=days)
    syms = ["AAA", "BBB", "SPY"]
    c = pd.DataFrame(100.0, index=idx, columns=syms)
    o = c.copy()
    c.loc[idx[10]:, "AAA"] = 80.0                      # offering: gaps to 85 at the open, closes 80, stays
    o.loc[idx[10], "AAA"] = 85.0
    o.loc[idx[11]:, "AAA"] = 80.0
    c.loc[idx[15:], "AAA"] = 76.0                      # then 5% lower within 5 sessions
    o.loc[idx[15:], "AAA"] = 76.0
    c.loc[idx[12]:, "SPY"] = 101.0                     # SPY +1% on BBB's day
    o.loc[idx[12]:, "SPY"] = 100.5
    c.loc[idx[12]:, "BBB"] = 106.0
    o.loc[idx[12]:, "BBB"] = 100.0
    v = pd.DataFrame(1e5, index=idx, columns=syms)
    return {"open": o, "high": c * 1.01, "low": c * 0.99, "close": c, "volume": v, "rclose": c.copy()}


def _news(p):
    d = p["close"].index
    return [{"created_at": f"{d[10].date()}T13:00:00Z", "symbols": ["AAA"], "headline": "Acme Prices $20 Million Public Offering"},
            {"created_at": f"{d[10].date()}T13:30:00Z", "symbols": ["AAA"], "headline": "Acme Announces Pricing of Offering"},
            {"created_at": f"{d[12].date()}T17:00:00Z", "symbols": ["BBB"], "headline": "Analyst upgrades Bravo to Buy"},
            {"created_at": f"{d[12].date()}T21:30:00Z", "symbols": ["BBB"], "headline": "Bravo Reports Third Quarter Results"},
            {"created_at": f"{d[12].date()}T17:00:00Z", "symbols": list("ABCDEFG"), "headline": "Market wrap: offering news"}]


def test_reaction_day_moves_and_excess():
    p = _panel()
    d = p["close"].index
    ev = tk.measure(tk.to_events(tk.headlines_from_alpaca(_news(p)), d), p)
    a = ev[ev["symbol"] == "AAA"].iloc[0]
    assert a["tag"] == "offering" and a["n_headlines"] == 2 and not a["in_hours"] and a["reaction_date"] == str(d[10].date())
    assert np.isclose(a["gap"], -0.15) and np.isclose(a["day"], -0.20) and np.isclose(a["d1"], 0) and np.isclose(a["d5"], -0.05)
    up = ev[(ev["symbol"] == "BBB") & (ev["tag"] == "analyst")].iloc[0]
    assert up["direction"] == "up" and up["in_hours"] and pd.isna(up["gap"])        # the open came before the news
    assert np.isclose(up["day"], 0.06) and np.isclose(up["x_day"], 0.05)            # minus SPY's +1%
    late = ev[(ev["symbol"] == "BBB") & (ev["tag"] == "earnings")].iloc[0]           # 16:30 NY: next session
    assert late["reaction_date"] == str(d[13].date())
    assert len(ev) == 3                                                              # the 7-stock round-up is left out


def test_run_stores_compact_rows_and_summary(tmp_path):
    p = _panel()
    now = pd.Timestamp(f"{p['close'].index[-1].date()} 22:00", tz="UTC")
    s = tk.run(tmp_path, now, build=lambda n, e: (p, set()), news=lambda a, b: _news(p))
    assert s["events"] == 3 and {r["tag"] for r in s["types"]} >= {"offering", "analyst up", "earnings"}
    files = sorted((tmp_path / "news_tracker" / "events").glob("*.csv.gz"))
    assert files and "title" not in pd.read_csv(files[0]).columns
    assert json.loads((tmp_path / "news_tracker" / "state.json").read_text())["alpaca_until"]
    assert (tmp_path / "analysis" / "news_tracker.md").read_text().startswith("# News-type tracker")
    s2 = tk.run(tmp_path, now + pd.Timedelta(days=1), build=lambda n, e: (p, set()), news=lambda a, b: [])
    assert s2["events"] == 3                                                         # nothing counted twice


def test_shrinkage_pulls_thin_cells_toward_the_tag_mean():
    n = np.array([5.0, 500.0]); mean = np.array([0.10, 0.01]); var = np.array([0.01, 0.01])
    sh, k = tk.shrink(n, mean, var, 0.012)
    assert abs(sh[0] - 0.012) < abs(0.10 - 0.012) and abs(sh[1] - 0.01) < 0.002 and 5 <= k <= 500


def test_cells_need_enough_events():
    rows = []
    for i in range(60):
        rows.append(dict(symbol=f"S{i}", reaction_date="2026-11-10", tag="offering", direction="", in_hours=False,
                         sources="alpaca", mcap=1e8 if i < 40 else 5e9, dollar_vol_m=1, price=3, run_up_20d=0,
                         spy_trend="up", gap=-0.05, day=-0.06, d1=0, d5=-0.08 if i < 40 else 0.0,
                         x_gap=-0.05, x_day=-0.06, x_d1=0, x_d5=-0.08 if i < 40 else 0.0))
    s = tk.summarise(pd.DataFrame(rows), "2026-11-20")
    small = [c for c in s["cells"] if c["trait"] == "size" and c["band"] == "under $300m" and c["measure"] == "x_d5"]
    big = [c for c in s["cells"] if c["trait"] == "size" and c["band"] == "$1-10bn" and c["measure"] == "x_d5"]
    assert small[0]["enough"] and not big[0]["enough"] and small[0]["shrunk"] < 0
    assert all(c["enough"] for c in s["standouts"])


def test_seed_then_nightly(tmp_path):
    p = _panel()
    d = p["close"].index
    now = pd.Timestamp(f"{d[-1].date()} 22:00", tz="UTC")
    items = _news(p)

    def news(a, b, pause=0.3):
        return [n for n in items if a <= pd.Timestamp(n["created_at"]) < b]
    s = tk.seed(tmp_path, str(d[0].date()), now, news=news, build=lambda n, e: (p, set()))
    assert s["events"] == 3
    st = json.loads((tmp_path / "news_tracker" / "state.json").read_text())
    assert st["seeded_from"] == str(d[0].date())
    s2 = tk.run(tmp_path, now + pd.Timedelta(hours=1), build=lambda n, e: (p, set()), news=lambda a, b: [])
    assert s2["events"] == 3


def test_strong_persistent_cells_go_to_the_research_loop_once(tmp_path):
    def cell(**k):
        c = dict(tag="offering", trait="size", band="under $300m", measure="x_d5", events=800, mean=-5.5, shrunk=-5.4,
                 tag_mean=-1.6, lift=-3.8, band_mean=-2.8, lift_vs_band=-2.6, months=8, months_vs_tag_same_sign=8)
        return {**c, **k}
    cells = [cell(), cell(band="under $5", trait="price", lift_vs_band=-2.0),        # same tag+measure: one is enough
             cell(tag="m&a", lift_vs_band=-0.3),                                    # just the small-cap drift: no
             cell(tag="legal", months_vs_tag_same_sign=4),                         # not steady over time: no
             cell(tag="earnings", events=40),                                       # too few: no
             cell(tag="analyst up", measure="x_day")]                               # not tradable from the close: no
    new = tk.write_handoff(tmp_path, cells, "2026-12-07")
    assert [x["id"] for x in new] == ["N-offering-size-under_300m-x_d5"] and new[0]["side"].startswith("short")
    assert "hold 5 sessions" in new[0]["idea"] and new[0]["status"] == "queued for autolab gates"
    assert tk.write_handoff(tmp_path, cells, "2026-12-08") == []                     # sent once only
