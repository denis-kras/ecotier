import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.discounts"))

import pytest


def test_tier_discount_percent__highest_tier_reached():
    assert m.tier_discount_percent(60000, [(10000, 5), (50000, 10)]) == 10


def test_tier_discount_percent__unordered_tiers():
    assert m.tier_discount_percent(20000, [(50000, 10), (10000, 5)]) == 5


def test_tier_discount_percent__below_all_tiers():
    assert m.tier_discount_percent(5000, [(10000, 5)]) == 0


def test_tier_discount_percent__exact_threshold_counts():
    assert m.tier_discount_percent(10000, [(10000, 5)]) == 5


def test_tier_discount_percent__empty_tiers():
    assert m.tier_discount_percent(10000, []) == 0


def test_apply_percent_off__quarter():
    assert m.apply_percent_off(2000, 25) == 1500


def test_apply_percent_off__discount_rounds_down():
    assert m.apply_percent_off(999, 10) == 900


def test_apply_percent_off__full_discount():
    assert m.apply_percent_off(999, 100) == 0


def test_apply_percent_off__over_100_raises():
    with pytest.raises(ValueError):
        m.apply_percent_off(1000, 101)


def test_stack_discounts__two_steps():
    assert m.stack_discounts([10, 20]) == 28.0


def test_stack_discounts__empty():
    assert m.stack_discounts([]) == 0.0


def test_stack_discounts__rounded_two_places():
    assert m.stack_discounts([33, 33]) == 55.11


def test_best_offer_price__percent_wins():
    assert m.best_offer_price(10000, [("percent", 10), ("fixed", 500)]) == 9000


def test_best_offer_price__fixed_wins():
    assert m.best_offer_price(10000, [("percent", 2), ("fixed", 500)]) == 9500


def test_best_offer_price__fixed_not_below_zero():
    assert m.best_offer_price(300, [("fixed", 500)]) == 0


def test_best_offer_price__no_offers():
    assert m.best_offer_price(700, []) == 700


def test_best_offer_price__unknown_kind_raises():
    with pytest.raises(ValueError):
        m.best_offer_price(700, [("coupon", 5)])
