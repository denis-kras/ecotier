import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.expiry"))

from datetime import date

import pytest


def test_expiry_date__adds_days():
    assert m.expiry_date(date(2026, 6, 1), 10) == date(2026, 6, 11)


def test_expiry_date__crosses_year():
    assert m.expiry_date(date(2026, 12, 25), 7) == date(2027, 1, 1)


def test_expiry_date__zero_shelf_life():
    assert m.expiry_date(date(2026, 3, 3), 0) == date(2026, 3, 3)


def test_expiry_date__negative_raises():
    with pytest.raises(ValueError):
        m.expiry_date(date(2026, 3, 3), -1)


def test_is_sellable__plenty_left():
    assert m.is_sellable(date(2026, 6, 20), date(2026, 6, 10), 10) is True


def test_is_sellable__exact_days_left():
    assert m.is_sellable(date(2026, 6, 20), date(2026, 6, 10), 10) is True


def test_is_sellable__too_few_days_left():
    assert m.is_sellable(date(2026, 6, 20), date(2026, 6, 15), 10) is False


def test_is_sellable__expired_never_sellable():
    assert m.is_sellable(date(2026, 6, 1), date(2026, 6, 5), 0) is False


def test_fefo_order__earliest_first():
    batches = [("B", date(2026, 7, 2)), ("A", date(2026, 7, 1))]
    assert [b[0] for b in m.fefo_order(batches)] == ["A", "B"]


def test_fefo_order__tie_broken_by_id():
    batches = [("B2", date(2026, 7, 1)), ("B1", date(2026, 7, 1))]
    assert [b[0] for b in m.fefo_order(batches)] == ["B1", "B2"]


def test_fefo_order__expiry_beats_id():
    batches = [("A", date(2026, 8, 1)), ("Z", date(2026, 7, 1))]
    assert [b[0] for b in m.fefo_order(batches)] == ["Z", "A"]


def test_fefo_order__empty():
    assert m.fefo_order([]) == []


def test_expired_batches__expiring_today_is_ok():
    batches = [("A", date(2026, 6, 1)), ("B", date(2026, 6, 2))]
    assert m.expired_batches(batches, date(2026, 6, 2)) == ["A"]


def test_expired_batches__sorted_ids():
    batches = [("C", date(2026, 1, 1)), ("A", date(2026, 1, 2))]
    assert m.expired_batches(batches, date(2026, 2, 1)) == ["A", "C"]


def test_expired_batches__none_expired():
    assert m.expired_batches([("A", date(2026, 9, 1))], date(2026, 6, 1)) == []
