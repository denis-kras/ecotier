import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.billing.dunning"))


def test_reminder_stage__first_stage():
    assert m.reminder_stage(10) == 1


def test_reminder_stage__scheduled_day_counts():
    assert m.reminder_stage(14) == 2


def test_reminder_stage__not_overdue():
    assert m.reminder_stage(0) == 0


def test_reminder_stage__custom_schedule():
    assert m.reminder_stage(5, schedule=(3, 6)) == 1


def test_dunning_queue__single_overdue():
    assert m.dunning_queue([("A-1", 5), ("A-2", 0)]) == ["A-1"]


def test_dunning_queue__most_overdue_first():
    assert m.dunning_queue([("A", 5), ("B", 40), ("C", 12)]) == ["B", "C", "A"]


def test_dunning_queue__ties_by_id():
    assert m.dunning_queue([("Z", 9), ("M", 9), ("B", 20)]) == ["B", "M", "Z"]


def test_dunning_queue__empty():
    assert m.dunning_queue([]) == []


def test_late_fee__percent_above_minimum():
    assert m.late_fee(50000, 2, 500) == 1000


def test_late_fee__minimum_applies():
    assert m.late_fee(10000, 2, 500) == 500


def test_late_fee__rounds_up():
    assert m.late_fee(101, 1) == 2


def test_late_fee__zero_balance_no_fee():
    assert m.late_fee(0, 2, 500) == 0


def test_next_reminder_day__strictly_later():
    assert m.next_reminder_day(7) == 14


def test_next_reminder_day__between_days():
    assert m.next_reminder_day(8) == 14


def test_next_reminder_day__none_left():
    assert m.next_reminder_day(30) is None
