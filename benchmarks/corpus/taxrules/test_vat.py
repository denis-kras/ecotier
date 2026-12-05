import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.vat"))

import pytest


def test_vat_on_net__exact():
    assert m.vat_on_net(20000, 19) == 3800


def test_vat_on_net__rounds_half_up():
    assert m.vat_on_net(250, 21) == 53


def test_vat_on_net__zero_rate():
    assert m.vat_on_net(9999, 0) == 0


def test_vat_on_net__negative_raises():
    with pytest.raises(ValueError):
        m.vat_on_net(-1, 21)


def test_net_from_gross__exact():
    assert m.net_from_gross(11900, 19) == 10000


def test_net_from_gross__rounds_down_below_half():
    assert m.net_from_gross(1000, 20) == 833


def test_net_from_gross__rounds_up_above_half():
    assert m.net_from_gross(1100, 20) == 917


def test_net_from_gross__exact_half_goes_up():
    assert m.net_from_gross(3, 100) == 2


def test_net_from_gross__negative_raises():
    with pytest.raises(ValueError):
        m.net_from_gross(100, -5)


def test_reverse_charge_applies__cross_border_business():
    assert m.reverse_charge_applies("CC", "DD", True) is True


def test_reverse_charge_applies__consumer_buyer():
    assert m.reverse_charge_applies("CC", "DD", False) is False


def test_reverse_charge_applies__same_country():
    assert m.reverse_charge_applies("EE", "EE", True) is False


def test_reverse_charge_applies__country_outside_bloc():
    assert m.reverse_charge_applies("AA", "ZZ", True) is False
    assert m.reverse_charge_applies("ZZ", "AA", True) is False


def test_invoice_vat__normal_sale():
    assert m.invoice_vat(5000, 20) == 1000


def test_invoice_vat__reverse_charge_is_zero():
    assert m.invoice_vat(5000, 20, reverse_charge=True) == 0


def test_invoice_vat__rounds_half_up():
    assert m.invoice_vat(250, 21) == 53
