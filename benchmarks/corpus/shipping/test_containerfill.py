import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.shipping.containerfill"))

import pytest


def test_container_volume_m3__each_kind():
    assert (m.container_volume_m3("20ft"), m.container_volume_m3("40ft"), m.container_volume_m3("40hc")) == (33.0, 67.0, 76.0)


def test_container_volume_m3__case_and_spaces():
    assert m.container_volume_m3("  40Ft ") == 67.0


def test_container_volume_m3__unknown_raises():
    with pytest.raises(ValueError):
        m.container_volume_m3("45ft")


def test_cartons_that_fit__full_ratio():
    assert m.cartons_that_fit("20ft", 0.5, 1.0) == 66


def test_cartons_that_fit__rounds_down():
    assert m.cartons_that_fit("40ft", 1.0, 0.5) == 33


def test_cartons_that_fit__default_ratio():
    assert m.cartons_that_fit("20ft", 0.5) == 56


def test_cartons_that_fit__bad_ratio_raises():
    with pytest.raises(ValueError):
        m.cartons_that_fit("20ft", 0.5, 1.5)


def test_cartons_that_fit__bad_carton_raises():
    with pytest.raises(ValueError):
        m.cartons_that_fit("20ft", 0)


def test_payload_ok__exact_limit():
    assert m.payload_ok("20ft", 28000) is True


def test_payload_ok__over_limit():
    assert m.payload_ok("40hc", 26501) is False


def test_payload_ok__empty():
    assert m.payload_ok("40ft", 0) is True


def test_payload_ok__negative_raises():
    with pytest.raises(ValueError):
        m.payload_ok("20ft", -1)


def test_containers_needed__several():
    assert m.containers_needed(60.0, "20ft") == 3


def test_containers_needed__one_for_small_load():
    assert m.containers_needed(0.5, "40hc") == 1


def test_containers_needed__zero_load():
    assert m.containers_needed(0, "20ft") == 0 and m.containers_needed(0.0, "40ft") == 0


def test_containers_needed__uses_ninety_percent():
    assert m.containers_needed(30.0, "20ft") == 2


def test_containers_needed__negative_raises():
    with pytest.raises(ValueError):
        m.containers_needed(-1, "20ft")
