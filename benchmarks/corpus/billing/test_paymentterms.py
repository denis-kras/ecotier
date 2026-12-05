import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.paymentterms"))

from datetime import date

import pytest


def test_due_date__explicit_days():
    assert m.due_date(date(2026, 1, 20), 15) == date(2026, 2, 4)


def test_due_date__zero_days_same_day():
    assert m.due_date(date(2026, 3, 1), 0) == date(2026, 3, 1)


def test_due_date__default_is_thirty():
    assert m.due_date(date(2026, 1, 1)) == date(2026, 1, 31)


def test_due_date__none_means_default():
    assert m.due_date(date(2026, 1, 1), None) == date(2026, 1, 31)


def test_due_date__negative_raises():
    with pytest.raises(ValueError):
        m.due_date(date(2026, 1, 1), -1)


def test_parse_terms__with_discount():
    assert m.parse_terms("2/10 net 30") == (2, 10, 30)


def test_parse_terms__net_only_ignores_case_and_spaces():
    assert m.parse_terms(" NET 45 ") == (0, 0, 45)


def test_parse_terms__garbage_raises():
    with pytest.raises(ValueError):
        m.parse_terms("pay soon")


def test_early_payment_discount__inside_window():
    assert m.early_payment_discount(10000, 8, "2/10 net 30") == 200


def test_early_payment_discount__last_day_counts():
    assert m.early_payment_discount(10000, 10, "2/10 net 30") == 200


def test_early_payment_discount__too_late():
    assert m.early_payment_discount(10000, 11, "2/10 net 30") == 0


def test_early_payment_discount__rounds_down():
    assert m.early_payment_discount(999, 1, "2/10 net 30") == 19


def test_days_overdue__ten_days():
    assert m.days_overdue(date(2026, 2, 1), date(2026, 2, 11)) == 10


def test_days_overdue__on_due_date():
    assert m.days_overdue(date(2026, 2, 1), date(2026, 2, 1)) == 0


def test_days_overdue__before_due_date():
    assert m.days_overdue(date(2026, 2, 10), date(2026, 2, 1)) == 0
