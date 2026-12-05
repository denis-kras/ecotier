import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.ratewindow"))

import pytest


def test_requests_in_window__counts_recent():
    assert m.requests_in_window([8, 9, 10], 10, 5) == 3


def test_requests_in_window__exact_edge_leaves():
    assert m.requests_in_window([4, 5, 9], 10, 6) == 2


def test_requests_in_window__future_ignored():
    assert m.requests_in_window([9, 11], 10, 6) == 1


def test_requests_in_window__bad_window_raises():
    with pytest.raises(ValueError):
        m.requests_in_window([1], 10, 0)


def test_is_allowed__under_limit():
    assert m.is_allowed([9], 10, 6, 2) is True


def test_is_allowed__at_limit_refused():
    assert m.is_allowed([8, 9], 10, 6, 2) is False


def test_is_allowed__zero_limit():
    assert m.is_allowed([], 10, 6, 0) is False


def test_is_allowed__old_requests_expire():
    assert m.is_allowed([1, 2, 3], 10, 6, 3) is True


def test_retry_after__already_allowed():
    assert m.retry_after([], 10, 6, 1) == 0


def test_retry_after__whole_seconds():
    assert m.retry_after([5, 9], 10, 6, 2) == 1


def test_retry_after__rounds_up_fraction():
    assert m.retry_after([5.5, 9], 10, 6, 2) == 2


def test_retry_after__uses_blocking_request():
    assert m.retry_after([6, 7, 9], 10, 6, 2) == 3


def test_retry_after__zero_limit_raises():
    with pytest.raises(ValueError):
        m.retry_after([], 10, 6, 0)


def test_window_start__inside_window():
    assert m.window_start(125, 60) == 120


def test_window_start__on_multiple():
    assert m.window_start(180, 60) == 180


def test_window_start__first_window():
    assert m.window_start(59, 60) == 0


def test_window_start__bad_window_raises():
    with pytest.raises(ValueError):
        m.window_start(10, 0)
