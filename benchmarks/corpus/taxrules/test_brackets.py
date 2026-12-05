import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.brackets"))

import pytest

TABLE = [(1000000, 10), (4000000, 20), (None, 30)]


def test_tax_on_income__first_bracket_only():
    assert m.tax_on_income(500000, TABLE) == 50000


def test_tax_on_income__spans_all_brackets():
    assert m.tax_on_income(5000000, TABLE) == 100000 + 600000 + 300000


def test_tax_on_income__rounds_half_up():
    assert m.tax_on_income(15, [(None, 10)]) == 2


def test_tax_on_income__negative_raises():
    with pytest.raises(ValueError):
        m.tax_on_income(-1, TABLE)


def test_marginal_rate__inside_bracket():
    assert m.marginal_rate(2500000, TABLE) == 20


def test_marginal_rate__top_bracket():
    assert m.marginal_rate(9000000, TABLE) == 30


def test_marginal_rate__first_limit_belongs_to_first_bracket():
    assert m.marginal_rate(1000000, TABLE) == 10


def test_marginal_rate__one_cent_over_limit():
    assert m.marginal_rate(1000001, TABLE) == 20


def test_marginal_rate__negative_raises():
    with pytest.raises(ValueError):
        m.marginal_rate(-5, TABLE)


def test_effective_rate_bp__zero_income():
    assert m.effective_rate_bp(0, TABLE) == 0


def test_effective_rate_bp__single_rate():
    assert m.effective_rate_bp(1000000, TABLE) == 1000


def test_effective_rate_bp__rounds_to_nearest():
    assert m.effective_rate_bp(3, [(None, 50)]) == 6667


def test_bracket_headroom__inside():
    assert m.bracket_headroom(2500000, TABLE) == 1500000


def test_bracket_headroom__at_limit_is_zero():
    assert m.bracket_headroom(1000000, TABLE) == 0


def test_bracket_headroom__top_bracket_is_none():
    assert m.bracket_headroom(4000001, TABLE) is None
