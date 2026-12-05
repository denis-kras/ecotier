import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.scheduling.timetable_gaps"))


def test_gaps_between__three_gaps():
    got = m.gaps_between([(540, 600), (660, 720)], 480, 780)
    assert got == [(480, 540), (600, 660), (720, 780)]


def test_gaps_between__fully_booked():
    assert m.gaps_between([(480, 780)], 480, 780) == []


def test_gaps_between__touching_periods_no_zero_gap():
    assert m.gaps_between([(480, 540), (540, 600)], 480, 600) == []


def test_gaps_between__unsorted_overlapping():
    assert m.gaps_between([(600, 700), (500, 620)], 480, 720) == [(480, 500), (700, 720)]


def test_gaps_between__no_periods():
    assert m.gaps_between([], 480, 600) == [(480, 600)]


def test_longest_gap__picks_longest():
    assert m.longest_gap([(480, 540), (600, 720), (750, 800)]) == (540, 600)


def test_longest_gap__tie_gives_earlier():
    assert m.longest_gap([(480, 500), (530, 560), (590, 600)]) == (500, 530)


def test_longest_gap__touching_has_none():
    assert m.longest_gap([(480, 540), (540, 600)]) is None


def test_longest_gap__single_period():
    assert m.longest_gap([(480, 540)]) is None


def test_longest_gap__later_gap_longer():
    assert m.longest_gap([(480, 500), (510, 600), (660, 700)]) == (600, 660)


def test_has_free_period__end_minute_is_free():
    assert m.has_free_period([(540, 600)], 600) is True


def test_has_free_period__start_minute_is_busy():
    assert m.has_free_period([(540, 600)], 540) is False


def test_has_free_period__last_busy_minute():
    assert m.has_free_period([(540, 600)], 599) is False


def test_has_free_period__back_to_back():
    assert m.has_free_period([(540, 600), (600, 660)], 600) is False


def test_idle_minutes__three_periods():
    assert m.idle_minutes([(480, 540), (600, 660), (690, 720)]) == 90


def test_idle_minutes__single_period():
    assert m.idle_minutes([(480, 540)]) == 0


def test_idle_minutes__overlaps_merged():
    assert m.idle_minutes([(480, 600), (540, 660), (700, 760)]) == 40


def test_idle_minutes__empty():
    assert m.idle_minutes([]) == 0
