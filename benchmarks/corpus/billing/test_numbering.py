import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.numbering"))

import pytest


def test_format_invoice_number__default_width():
    assert m.format_invoice_number("INV", 2026, 42) == "INV-2026-00042"


def test_format_invoice_number__custom_width():
    assert m.format_invoice_number("INV", 2026, 7, 3) == "INV-2026-007"


def test_format_invoice_number__fills_width_exactly():
    assert m.format_invoice_number("INV", 2026, 99999) == "INV-2026-99999"


def test_format_invoice_number__too_wide_raises():
    with pytest.raises(ValueError):
        m.format_invoice_number("INV", 2026, 123456)


def test_format_invoice_number__zero_sequence_raises():
    with pytest.raises(ValueError):
        m.format_invoice_number("INV", 2026, 0)


def test_parse_invoice_number__simple():
    assert m.parse_invoice_number("INV-2026-00042") == ("INV", 2026, 42)


def test_parse_invoice_number__hyphen_in_prefix():
    assert m.parse_invoice_number("EU-INV-2025-00007") == ("EU-INV", 2025, 7)


def test_parse_invoice_number__bad_text_raises():
    with pytest.raises(ValueError):
        m.parse_invoice_number("garbage")


def test_next_invoice_number__same_year():
    assert m.next_invoice_number("INV-2026-00042", 2026) == "INV-2026-00043"


def test_next_invoice_number__new_year_restarts():
    assert m.next_invoice_number("INV-2026-00042", 2027) == "INV-2027-00001"


def test_next_invoice_number__keeps_prefix():
    assert m.next_invoice_number("EU-INV-2026-00009", 2026) == "EU-INV-2026-00010"


def test_invoice_check_digit__plain_digits():
    assert m.invoice_check_digit("12") == 5


def test_invoice_check_digit__ignores_letters():
    assert m.invoice_check_digit("INV-2026-00042") == 2


def test_invoice_check_digit__sum_multiple_of_ten():
    assert m.invoice_check_digit("55") == 0


def test_invoice_check_digit__no_digits():
    assert m.invoice_check_digit("abc") == 0
