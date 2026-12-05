import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.taxrules.penalties"))


def test_late_interest__within_grace_is_free():
    assert m.late_interest(500000, 14, 800, 14) == 0


def test_late_interest__full_year_without_grace():
    assert m.late_interest(3650000, 365, 100) == 36500


def test_late_interest__only_days_beyond_grace_count():
    assert m.late_interest(3650000, 20, 100, 10) == 1000


def test_late_interest__rounds_half_up():
    assert m.late_interest(3650, 5, 100) == 1


def test_surcharge__not_late():
    assert m.surcharge(20000, 0) == 0


def test_surcharge__first_tier_edge():
    assert m.surcharge(20000, 30) == 1000


def test_surcharge__second_tier():
    assert m.surcharge(20000, 31) == 2000


def test_surcharge__top_tier_and_rounds_up():
    assert m.surcharge(1001, 91) == 201


def test_penalty_cap__below_cap():
    assert m.penalty_cap(300, 1000) == 300


def test_penalty_cap__above_default_cap():
    assert m.penalty_cap(2500, 1000) == 1000


def test_penalty_cap__custom_cap_rounds_down():
    assert m.penalty_cap(900, 1001, cap_percent=50) == 500


def test_amnesty_discount__last_day_of_window():
    assert m.amnesty_discount(1000, 30) == 500


def test_amnesty_discount__day_after_window():
    assert m.amnesty_discount(1000, 31) == 1000


def test_amnesty_discount__half_rounded_up():
    assert m.amnesty_discount(7, 0) == 4


def test_amnesty_discount__custom_window():
    assert m.amnesty_discount(1000, 15, window_days=14) == 1000
