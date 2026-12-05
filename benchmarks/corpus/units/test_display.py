import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.units.display"))

import pytest


def test_pixels_per_inch__monitor():
    assert m.pixels_per_inch(1920, 1080, 24) == 91.8


def test_pixels_per_inch__triangle():
    assert m.pixels_per_inch(3, 4, 5) == 1.0


def test_pixels_per_inch__zero_diagonal_raises():
    with pytest.raises(ValueError):
        m.pixels_per_inch(100, 100, 0)


def test_aspect_ratio__sixteen_nine():
    assert m.aspect_ratio(1920, 1080) == "16:9"


def test_aspect_ratio__square():
    assert m.aspect_ratio(800, 800) == "1:1"


def test_aspect_ratio__portrait_keeps_width_first():
    assert m.aspect_ratio(1080, 1920) == "9:16"


def test_aspect_ratio__zero_raises():
    with pytest.raises(ValueError):
        m.aspect_ratio(0, 100)


def test_scale_to_width__already_even():
    assert m.scale_to_width(1920, 1080, 1280) == 720


def test_scale_to_width__nearest_even_down():
    assert m.scale_to_width(1000, 500, 333) == 166


def test_scale_to_width__nearest_even_up():
    assert m.scale_to_width(1000, 500, 335) == 168


def test_scale_to_width__tie_goes_to_larger_even():
    assert m.scale_to_width(200, 101, 200) == 102


def test_scale_to_width__bad_size_raises():
    with pytest.raises(ValueError):
        m.scale_to_width(100, 100, 0)


def test_dp_to_px__double_density():
    assert m.dp_to_px(16, 320) == 32


def test_dp_to_px__halves_round_up():
    assert m.dp_to_px(10, 240) == 15


def test_dp_to_px__fraction_rounds_down():
    assert m.dp_to_px(1, 240) == 2


def test_dp_to_px__zero_density_raises():
    with pytest.raises(ValueError):
        m.dp_to_px(10, 0)
