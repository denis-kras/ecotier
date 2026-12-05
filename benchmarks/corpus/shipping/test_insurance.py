import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.insurance"))

import pytest


def test_declared_value_fee_cents__free_up_to_limit():
    assert m.declared_value_fee_cents(10000) == 0 and m.declared_value_fee_cents(0) == 0


def test_declared_value_fee_cents__minimum_fee():
    assert m.declared_value_fee_cents(10001) == 150


def test_declared_value_fee_cents__one_percent():
    assert m.declared_value_fee_cents(50000) == 500


def test_declared_value_fee_cents__rounds_up():
    assert m.declared_value_fee_cents(50001) == 501


def test_declared_value_fee_cents__negative_raises():
    with pytest.raises(ValueError):
        m.declared_value_fee_cents(-1)


def test_claim_payout_cents__deductible():
    assert m.claim_payout_cents(3000, 5000, 500) == 2500


def test_claim_payout_cents__capped_at_insured():
    assert m.claim_payout_cents(9000, 5000) == 5000


def test_claim_payout_cents__cap_before_deductible():
    assert m.claim_payout_cents(9000, 5000, 500) == 4500


def test_claim_payout_cents__never_negative():
    assert m.claim_payout_cents(300, 5000, 500) == 0


def test_claim_payout_cents__negative_raises():
    with pytest.raises(ValueError):
        m.claim_payout_cents(100, -1)


def test_claim_in_time__last_day_inclusive():
    assert m.claim_in_time(30) is True


def test_claim_in_time__late():
    assert m.claim_in_time(31) is False


def test_claim_in_time__custom_window():
    assert m.claim_in_time(14, window_days=14) is True and m.claim_in_time(15, window_days=14) is False


def test_claim_in_time__negative_raises():
    with pytest.raises(ValueError):
        m.claim_in_time(-1)


def test_oldest_claims_first__longest_first():
    assert m.oldest_claims_first([("a", 3), ("b", 9), ("c", 5)]) == ["b", "c", "a"]


def test_oldest_claims_first__ties_by_id():
    assert m.oldest_claims_first([("c", 4), ("a", 4), ("b", 4)]) == ["a", "b", "c"]


def test_oldest_claims_first__empty():
    assert m.oldest_claims_first([]) == []


def test_oldest_claims_first__tie_inside_order():
    assert m.oldest_claims_first([("z", 1), ("y", 8), ("x", 8)]) == ["x", "y", "z"]
