import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.calendar_rules.tenure"))

from datetime import date

import pytest


def test_leave_accrued__exact_half_days():
    assert m.leave_accrued(date(2024, 1, 10), date(2024, 5, 10)) == 7.0


def test_leave_accrued__two_months():
    assert m.leave_accrued(date(2024, 1, 10), date(2024, 3, 10)) == 3.5


def test_leave_accrued__rounds_down_to_half_day():
    assert m.leave_accrued(date(2024, 1, 10), date(2024, 4, 10)) == 5.0


def test_leave_accrued__rounds_down_quarter_day():
    assert m.leave_accrued(date(2024, 1, 10), date(2024, 2, 10)) == 1.5


def test_leave_accrued__custom_rate():
    assert m.leave_accrued(date(2024, 1, 1), date(2024, 7, 1), days_per_month=2) == 12.0


def test_leave_accrued__incomplete_month_earns_nothing():
    assert m.leave_accrued(date(2024, 1, 10), date(2024, 2, 9)) == 0.0


def test_leave_accrued__before_start_raises():
    with pytest.raises(ValueError):
        m.leave_accrued(date(2024, 1, 10), date(2024, 1, 9))


def test_probation_end__three_months():
    assert m.probation_end(date(2024, 1, 15)) == date(2024, 4, 14)


def test_probation_end__clamped_month_end():
    assert m.probation_end(date(2024, 1, 31), months=1) == date(2024, 2, 28)


def test_probation_end__first_of_month_start():
    assert m.probation_end(date(2024, 10, 1), months=3) == date(2024, 12, 31)


def test_probation_end__bad_months_raises():
    with pytest.raises(ValueError):
        m.probation_end(date(2024, 1, 15), months=0)


def test_service_band__mid():
    assert m.service_band(date(2020, 3, 1), date(2024, 2, 29)) == "mid"


def test_service_band__senior_on_anniversary():
    assert m.service_band(date(2020, 3, 1), date(2025, 3, 1)) == "senior"


def test_service_band__junior_just_before_two_years():
    assert m.service_band(date(2022, 3, 1), date(2024, 2, 29)) == "junior"


def test_service_band__mid_starts_on_second_anniversary():
    assert m.service_band(date(2022, 3, 1), date(2024, 3, 1)) == "mid"


def test_notice_deadline__weekday_result():
    assert m.notice_deadline(date(2024, 6, 28)) == date(2024, 5, 31)


def test_notice_deadline__saturday_moves_to_friday():
    assert m.notice_deadline(date(2024, 6, 29), notice_weeks=2) == date(2024, 6, 14)


def test_notice_deadline__sunday_moves_to_friday():
    assert m.notice_deadline(date(2024, 6, 30), notice_weeks=1) == date(2024, 6, 21)


def test_notice_deadline__zero_weeks_weekend_last_day():
    assert m.notice_deadline(date(2024, 6, 30), notice_weeks=0) == date(2024, 6, 28)


def test_notice_deadline__negative_weeks_raises():
    with pytest.raises(ValueError):
        m.notice_deadline(date(2024, 6, 28), notice_weeks=-1)
