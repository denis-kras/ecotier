import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.savings"))

import pytest


def test_monthly_saving_needed__even_split():
    assert m.monthly_saving_needed(120000, 20000, 8) == 12500


def test_monthly_saving_needed__rounds_up():
    assert m.monthly_saving_needed(1000, 0, 3) == 334


def test_monthly_saving_needed__goal_already_met():
    assert m.monthly_saving_needed(1000, 1500, 4) == 0


def test_monthly_saving_needed__zero_months_raises():
    with pytest.raises(ValueError):
        m.monthly_saving_needed(1000, 0, 0)


def test_months_to_goal__part_month_counts():
    assert m.months_to_goal(50000, 10000, 15000) == 3


def test_months_to_goal__exact():
    assert m.months_to_goal(50000, 20000, 15000) == 2


def test_months_to_goal__already_met_needs_no_deposit():
    assert m.months_to_goal(50000, 60000, 0) == 0


def test_months_to_goal__no_deposits_raises():
    with pytest.raises(ValueError):
        m.months_to_goal(50000, 0, 0)


def test_goal_progress_pct__quarter():
    assert m.goal_progress_pct(2500, 10000) == 25


def test_goal_progress_pct__rounds_down():
    assert m.goal_progress_pct(9999, 10000) == 99


def test_goal_progress_pct__capped_at_hundred():
    assert m.goal_progress_pct(12000, 10000) == 100


def test_goal_progress_pct__negative_balance_is_zero():
    assert m.goal_progress_pct(-300, 10000) == 0


def test_emergency_fund_target__default_three_months():
    assert m.emergency_fund_target(200000) == 600000


def test_emergency_fund_target__custom_months():
    assert m.emergency_fund_target(200000, months_cover=4) == 800000


def test_emergency_fund_target__variable_income_doubles_months():
    assert m.emergency_fund_target(200000, variable_income=True) == 1200000


def test_emergency_fund_target__zero_months_raises():
    with pytest.raises(ValueError):
        m.emergency_fund_target(200000, months_cover=0)
