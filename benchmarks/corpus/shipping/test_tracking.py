import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.tracking"))

import pytest


def test_next_status__listed_move():
    assert m.next_status("label_created", "pickup") == "in_transit"
    assert m.next_status("out_for_delivery", "attempt_failed") == "delivery_attempted"


def test_next_status__final_never_changes():
    assert m.next_status("delivered", "lost") == "delivered"
    assert m.next_status("returned", "pickup") == "returned"


def test_next_status__lost_gives_exception():
    assert m.next_status("in_transit", "lost") == "exception"


def test_next_status__unlisted_event_keeps_status():
    assert m.next_status("in_transit", "delivered") == "in_transit"


def test_is_final__final_statuses():
    assert m.is_final("delivered") is True and m.is_final("returned") is True


def test_is_final__other_statuses():
    assert m.is_final("exception") is False and m.is_final("label_created") is False


def test_is_final__exact_case():
    assert m.is_final("Delivered") is False


def test_attempts_left__some_left():
    assert m.attempts_left(1) == 2


def test_attempts_left__exactly_used():
    assert m.attempts_left(3) == 0


def test_attempts_left__never_negative():
    assert m.attempts_left(9) == 0


def test_attempts_left__custom_max():
    assert m.attempts_left(2, max_attempts=5) == 3


def test_attempts_left__negative_raises():
    with pytest.raises(ValueError):
        m.attempts_left(-1)


def test_return_due__final_status_never_due():
    assert m.return_due("delivered", 5, 20) is False


def test_return_due__attempts_reached():
    assert m.return_due("delivery_attempted", 3, 1) is True


def test_return_due__days_exceeded():
    assert m.return_due("in_transit", 0, 8) is True


def test_return_due__days_equal_not_due():
    assert m.return_due("in_transit", 2, 7) is False


def test_return_due__neither_condition():
    assert m.return_due("in_transit", 2, 3) is False


def test_return_due__custom_limits():
    assert m.return_due("in_transit", 1, 0, max_attempts=1) is True
