import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.recurrence"))

from datetime import date

import pytest


def test_weekly_dates__every_two_weeks():
    assert m.weekly_dates(date(2024, 1, 1), 3, every=2) == [date(2024, 1, 1), date(2024, 1, 15), date(2024, 1, 29)]


def test_weekly_dates__default_is_every_week():
    assert m.weekly_dates(date(2024, 1, 1), 3) == [date(2024, 1, 1), date(2024, 1, 8), date(2024, 1, 15)]


def test_weekly_dates__zero_count():
    assert m.weekly_dates(date(2024, 1, 1), 0) == []


def test_weekly_dates__single_item_is_start():
    assert m.weekly_dates(date(2024, 2, 27), 1, every=4) == [date(2024, 2, 27)]


def test_weekly_dates__bad_every_raises():
    with pytest.raises(ValueError):
        m.weekly_dates(date(2024, 1, 1), 2, every=0)


def test_next_on_weekdays__same_week():
    assert m.next_on_weekdays(date(2024, 1, 1), {0, 2}) == date(2024, 1, 3)


def test_next_on_weekdays__strictly_after_day():
    assert m.next_on_weekdays(date(2024, 1, 5), [4]) == date(2024, 1, 12)


def test_next_on_weekdays__wraps_to_next_week():
    assert m.next_on_weekdays(date(2024, 1, 5), (0,)) == date(2024, 1, 8)


def test_next_on_weekdays__empty_raises():
    with pytest.raises(ValueError):
        m.next_on_weekdays(date(2024, 1, 5), [])


def test_occurrences_in_range__end_included():
    assert m.occurrences_in_range(date(2024, 1, 1), date(2024, 1, 10), 3) == [
        date(2024, 1, 1), date(2024, 1, 4), date(2024, 1, 7), date(2024, 1, 10)]


def test_occurrences_in_range__end_between_occurrences():
    assert m.occurrences_in_range(date(2024, 1, 1), date(2024, 1, 9), 3) == [
        date(2024, 1, 1), date(2024, 1, 4), date(2024, 1, 7)]


def test_occurrences_in_range__end_before_start():
    assert m.occurrences_in_range(date(2024, 1, 5), date(2024, 1, 1), 2) == []


def test_occurrences_in_range__bad_spacing_raises():
    with pytest.raises(ValueError):
        m.occurrences_in_range(date(2024, 1, 1), date(2024, 1, 9), 0)


def test_occurrence_number__third():
    assert m.occurrence_number(date(2024, 1, 1), date(2024, 1, 15), 7) == 3


def test_occurrence_number__start_is_first():
    assert m.occurrence_number(date(2024, 1, 1), date(2024, 1, 1), 7) == 1


def test_occurrence_number__off_schedule():
    assert m.occurrence_number(date(2024, 1, 1), date(2024, 1, 4), 7) is None


def test_occurrence_number__before_start():
    assert m.occurrence_number(date(2024, 1, 8), date(2024, 1, 1), 7) is None
