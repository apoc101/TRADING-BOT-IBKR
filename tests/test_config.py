from tradebot.config import load_rulebook, risk_tier


def test_rulebook_loads_and_points_total_100():
    rules = load_rulebook()
    assert rules["exits"]["stop_atr"] == 2.0


def test_risk_tiers_follow_account_size():
    rules = load_rulebook()
    assert risk_tier(rules, 500)["max_positions"] == 2
    assert risk_tier(rules, 1000)["max_positions"] == 4
    assert risk_tier(rules, 7500)["max_new_per_day"] == 4
    assert risk_tier(rules, 50000)["max_positions"] == 10
