import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.dosage"))

import pytest


def test_lb_to_kg__adult():
    assert m.lb_to_kg(150) == 68.04


def test_lb_to_kg__zero():
    assert m.lb_to_kg(0) == 0.0


def test_lb_to_kg__negative_raises():
    with pytest.raises(ValueError):
        m.lb_to_kg(-1)


def test_dose_mg__plain():
    assert m.dose_mg(20, 15) == 300.0


def test_dose_mg__cap_applies():
    assert m.dose_mg(70, 15, max_mg=500) == 500.0


def test_dose_mg__exactly_at_cap():
    assert m.dose_mg(50, 10, max_mg=500) == 500.0


def test_dose_mg__below_cap_unchanged():
    assert m.dose_mg(8.4, 12.5, max_mg=500) == 105.0


def test_dose_mg__zero_weight_raises():
    with pytest.raises(ValueError):
        m.dose_mg(0, 10)


def test_liquid_volume_ml__exact():
    assert m.liquid_volume_ml(250, 125) == 10.0


def test_liquid_volume_ml__rounds_up_to_half():
    assert m.liquid_volume_ml(100, 160) == 3.5


def test_liquid_volume_ml__zero_dose():
    assert m.liquid_volume_ml(0, 125) == 0.0


def test_liquid_volume_ml__zero_strength_raises():
    with pytest.raises(ValueError):
        m.liquid_volume_ml(100, 0)


def test_dose_schedule_hours__no_wrap():
    assert m.dose_schedule_hours(8, 6) == [6, 14, 22]


def test_dose_schedule_hours__once_a_day():
    assert m.dose_schedule_hours(24, 9) == [9]


def test_dose_schedule_hours__wraps_past_midnight_in_taking_order():
    assert m.dose_schedule_hours(8, 20) == [20, 4, 12]


def test_dose_schedule_hours__short_interval_count():
    assert len(m.dose_schedule_hours(5, 0)) == 4


def test_dose_schedule_hours__bad_interval_raises():
    with pytest.raises(ValueError):
        m.dose_schedule_hours(0, 6)
