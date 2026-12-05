import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.warehouse.valuation"))

import pytest


def test_average_cost__exact():
    assert m.average_cost([(10, 100), (10, 200)]) == 150


def test_average_cost__half_rounds_up():
    assert m.average_cost([(1, 100), (1, 101)]) == 101


def test_average_cost__rounds_up_above_half():
    assert m.average_cost([(1, 100), (2, 101)]) == 101


def test_average_cost__rounds_down_below_half():
    assert m.average_cost([(2, 100), (1, 101)]) == 100


def test_average_cost__empty_raises():
    with pytest.raises(ValueError):
        m.average_cost([])


def test_fifo_issue_cost__spans_layers():
    assert m.fifo_issue_cost([(5, 100), (5, 120)], 7) == 740


def test_fifo_issue_cost__within_first_layer():
    assert m.fifo_issue_cost([(5, 100), (5, 120)], 3) == 300


def test_fifo_issue_cost__zero():
    assert m.fifo_issue_cost([(5, 100)], 0) == 0


def test_fifo_issue_cost__too_many_raises():
    with pytest.raises(ValueError):
        m.fifo_issue_cost([(5, 100)], 6)


def test_remaining_layers__partial_second():
    assert m.remaining_layers([(5, 100), (5, 120)], 7) == [(3, 120)]


def test_remaining_layers__exact_layer_dropped():
    assert m.remaining_layers([(5, 100), (5, 120)], 5) == [(5, 120)]


def test_remaining_layers__nothing_issued():
    assert m.remaining_layers([(5, 100)], 0) == [(5, 100)]


def test_remaining_layers__all_issued():
    assert m.remaining_layers([(5, 100), (2, 90)], 7) == []


def test_write_down__mixed_layers():
    assert m.write_down([(5, 100), (5, 120)], 110) == 50


def test_write_down__no_write_up():
    assert m.write_down([(5, 100)], 150) == 0


def test_write_down__equal_cost_no_loss():
    assert m.write_down([(4, 110)], 110) == 0


def test_write_down__empty():
    assert m.write_down([], 50) == 0
