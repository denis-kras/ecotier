import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.presentation"))

import pytest


def test_format_money__thousands_separator():
    assert m.format_money(123456) == "$1,234.56"


def test_format_money__custom_symbol():
    assert m.format_money(5, "EUR ") == "EUR 0.05"


def test_format_money__zero():
    assert m.format_money(0) == "$0.00"


def test_format_money__negative_sign_before_symbol():
    assert m.format_money(-500) == "-$5.00"


def test_due_text__days_left():
    assert m.due_text(5) == "due in 5 days"


def test_due_text__tomorrow_and_today():
    assert (m.due_text(1), m.due_text(0)) == ("due tomorrow", "due today")


def test_due_text__one_day_late():
    assert m.due_text(-1) == "1 day overdue"


def test_due_text__many_days_late():
    assert m.due_text(-12) == "12 days overdue"


def test_line_label__simple():
    assert m.line_label("Widget", 3, 250) == "Widget x3 @ $2.50"


def test_line_label__thousands():
    assert m.line_label("Setup fee", 1, 120000) == "Setup fee x1 @ $1,200.00"


def test_line_label__free_item():
    assert m.line_label("Sample", 2, 0) == "Sample x2 @ $0.00"


def test_shorten_description__fits():
    assert m.shorten_description("Consulting hours", 20) == "Consulting hours"


def test_shorten_description__exact_limit_unchanged():
    assert m.shorten_description("abcde", 5) == "abcde"


def test_shorten_description__cut_with_dots():
    assert m.shorten_description("Annual maintenance contract", 15) == "Annual maint..."


def test_shorten_description__small_limit_raises():
    with pytest.raises(ValueError):
        m.shorten_description("abcdef", 3)
