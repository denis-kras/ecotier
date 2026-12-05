import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.finance.envelopes"))

import pytest


def test_envelope_remaining__some_purchases():
    assert m.envelope_remaining(20000, [4500, 1250]) == 14250


def test_envelope_remaining__no_purchases():
    assert m.envelope_remaining(5000, []) == 5000


def test_envelope_remaining__overspent_is_negative():
    assert m.envelope_remaining(1000, [700, 500]) == -200


def test_overspent_envelopes__one_over():
    budgets = {"food": 30000, "fun": 5000}
    assert m.overspent_envelopes(budgets, {"food": 31000, "fun": 4000}) == ["food"]


def test_overspent_envelopes__exactly_on_budget_is_not_over():
    assert m.overspent_envelopes({"rent": 90000}, {"rent": 90000}) == []


def test_overspent_envelopes__sorted_by_amount_then_name():
    budgets = {"a": 100, "b": 100, "c": 100}
    spent = {"a": 150, "b": 300, "c": 150}
    assert m.overspent_envelopes(budgets, spent) == ["b", "a", "c"]


def test_overspent_envelopes__unbudgeted_spending_counts():
    assert m.overspent_envelopes({}, {"gifts": 2500}) == ["gifts"]


def test_overspent_envelopes__nothing_spent():
    assert m.overspent_envelopes({"food": 100}, {}) == []


def test_rollover__surplus_below_cap():
    assert m.rollover(20000, 15000, 8000) == 5000


def test_rollover__surplus_above_cap():
    assert m.rollover(20000, 5000, 8000) == 8000


def test_rollover__overspent_carries_nothing():
    assert m.rollover(20000, 25000, 8000) == 0


def test_rollover__negative_cap_raises():
    with pytest.raises(ValueError):
        m.rollover(100, 50, -1)


def test_daily_allowance__rounds_down():
    assert m.daily_allowance(10000, 7) == 1428


def test_daily_allowance__nothing_left():
    assert m.daily_allowance(-500, 3) == 0


def test_daily_allowance__zero_days_raises():
    with pytest.raises(ValueError):
        m.daily_allowance(1000, 0)
