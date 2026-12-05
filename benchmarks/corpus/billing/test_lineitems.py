import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.lineitems"))

import pytest


def test_tax_amount__exact():
    assert m.tax_amount(1000, 20) == 200


def test_tax_amount__zero_rate():
    assert m.tax_amount(999, 0) == 0


def test_tax_amount__half_cent_rounds_up():
    assert m.tax_amount(5, 10) == 1


def test_tax_amount__below_half_rounds_down():
    assert m.tax_amount(4, 10) == 0


def test_tax_amount__negative_raises():
    with pytest.raises(ValueError):
        m.tax_amount(-1, 10)


def test_line_total__no_tax():
    assert m.line_total(3, 250) == 750


def test_line_total__with_tax():
    assert m.line_total(4, 500, 20) == 2400


def test_line_total__tax_on_whole_line():
    assert m.line_total(3, 500, 10) == 1650


def test_line_total__zero_quantity_raises():
    with pytest.raises(ValueError):
        m.line_total(0, 100)


def test_split_gross__exact():
    assert m.split_gross(1200, 20) == (1000, 200)


def test_split_gross__rounds_net():
    assert m.split_gross(100, 20) == (83, 17)


def test_split_gross__zero_rate():
    assert m.split_gross(500, 0) == (500, 0)


def test_invoice_subtotal__sums_lines():
    assert m.invoice_subtotal([(2, 150), (1, 400)]) == 700


def test_invoice_subtotal__return_subtracts():
    assert m.invoice_subtotal([(2, 100), (-1, 100)]) == 100


def test_invoice_subtotal__empty():
    assert m.invoice_subtotal([]) == 0
