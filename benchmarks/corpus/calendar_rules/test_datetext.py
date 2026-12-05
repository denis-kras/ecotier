import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.datetext"))

from datetime import date

import pytest

TODAY = date(2024, 3, 15)


def test_describe_offset__today_tomorrow_yesterday():
    assert m.describe_offset(TODAY, TODAY) == "today"
    assert m.describe_offset(date(2024, 3, 16), TODAY) == "tomorrow"
    assert m.describe_offset(date(2024, 3, 14), TODAY) == "yesterday"


def test_describe_offset__days_ahead():
    assert m.describe_offset(date(2024, 3, 18), TODAY) == "in 3 days"


def test_describe_offset__thirteen_days_still_days():
    assert m.describe_offset(date(2024, 3, 28), TODAY) == "in 13 days"


def test_describe_offset__fourteen_days_ago_is_two_weeks():
    assert m.describe_offset(date(2024, 3, 1), TODAY) == "2 weeks ago"


def test_describe_offset__weeks_round_down():
    assert m.describe_offset(date(2024, 4, 4), TODAY) == "in 2 weeks"


def test_describe_offset__twenty_days_past_is_two_weeks():
    assert m.describe_offset(date(2024, 2, 24), TODAY) == "2 weeks ago"


def test_ordinal_date_text__third():
    assert m.ordinal_date_text(date(2024, 3, 3)) == "March 3rd"


def test_ordinal_date_text__teens_take_th():
    assert [m.ordinal_date_text(date(2024, 12, d)) for d in (11, 12, 13)] == [
        "December 11th", "December 12th", "December 13th"]


def test_ordinal_date_text__first_second_twentysecond():
    assert m.ordinal_date_text(date(2024, 5, 1)) == "May 1st"
    assert m.ordinal_date_text(date(2024, 5, 2)) == "May 2nd"
    assert m.ordinal_date_text(date(2024, 5, 22)) == "May 22nd"


def test_ordinal_date_text__thirty_first():
    assert m.ordinal_date_text(date(2024, 1, 31)) == "January 31st"


def test_parse_compact_date__valid():
    assert m.parse_compact_date("20240315") == date(2024, 3, 15)


def test_parse_compact_date__leap_day():
    assert m.parse_compact_date("20240229") == date(2024, 2, 29)


def test_parse_compact_date__nonexistent_day_raises():
    with pytest.raises(ValueError):
        m.parse_compact_date("20230229")


def test_parse_compact_date__separators_rejected():
    with pytest.raises(ValueError):
        m.parse_compact_date("2024-03-1")


def test_parse_compact_date__wrong_length_raises():
    with pytest.raises(ValueError):
        m.parse_compact_date("2024031")


def test_month_grid__february_leap_first_row():
    assert m.month_grid(2024, 2)[0] == [0, 0, 0, 1, 2, 3, 4]


def test_month_grid__february_leap_last_row():
    assert m.month_grid(2024, 2)[-1] == [26, 27, 28, 29, 0, 0, 0]


def test_month_grid__exact_four_weeks():
    grid = m.month_grid(2027, 2)
    assert len(grid) == 4 and grid[0][0] == 1 and grid[-1][-1] == 28


def test_month_grid__six_rows():
    assert len(m.month_grid(2024, 9)) == 6
