import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.access.auditlevel"))

import pytest


def test_level_value__all_levels():
    names = ("verbose", "info", "notice", "warn", "error", "alert")
    assert [m.level_value(n) for n in names] == [10, 20, 30, 40, 50, 60]


def test_level_value__unknown_raises():
    with pytest.raises(ValueError):
        m.level_value("fatal")


def test_level_value__upper_case_rejected():
    with pytest.raises(ValueError):
        m.level_value("INFO")


def test_should_record__equal_level():
    assert m.should_record("warn", "warn") is True


def test_should_record__below_threshold():
    assert m.should_record("notice", "warn") is False


def test_should_record__above_threshold():
    assert m.should_record("error", "info") is True


def test_should_record__alert_always():
    assert m.should_record("alert", "alert") is True


def test_should_record__unknown_raises():
    with pytest.raises(ValueError):
        m.should_record("loud", "info")


def test_escalate__one_step_default():
    assert m.escalate("verbose") == "info"


def test_escalate__several_steps():
    assert m.escalate("info", 3) == "error"


def test_escalate__stops_at_alert():
    assert m.escalate("error", 10) == "alert"


def test_escalate__zero_steps():
    assert m.escalate("notice", 0) == "notice"


def test_escalate__negative_raises():
    with pytest.raises(ValueError):
        m.escalate("info", -1)


def test_redact_fields__hides_named_field():
    assert m.redact_fields({"a": 1, "pin": 2}, ["pin"]) == {"a": 1, "pin": "***"}


def test_redact_fields__case_insensitive():
    assert m.redact_fields({"Password": "x", "name": "y"}, ["password"]) == {"Password": "***", "name": "y"}


def test_redact_fields__input_untouched():
    original = {"token": "t"}
    m.redact_fields(original, ["token"])
    assert original == {"token": "t"}


def test_redact_fields__field_given_in_upper_case():
    assert m.redact_fields({"token": "t"}, ["TOKEN"]) == {"token": "***"}
