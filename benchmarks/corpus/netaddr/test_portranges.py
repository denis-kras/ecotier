import importlib, os
m = importlib.import_module(os.environ.get("MODULE_UNDER_TEST", "ledgerkit.netaddr.portranges"))

import pytest


def test_parse_port_spec__single():
    assert m.parse_port_spec(" 22 ") == (22, 22)


def test_parse_port_spec__range_without_spaces():
    assert m.parse_port_spec("1-65535") == (1, 65535)


def test_parse_port_spec__reversed_raises():
    with pytest.raises(ValueError):
        m.parse_port_spec("90-80")


def test_parse_port_spec__zero_raises():
    with pytest.raises(ValueError):
        m.parse_port_spec("0")


def test_parse_port_spec__text_raises():
    with pytest.raises(ValueError):
        m.parse_port_spec("http")


def test_merge_port_ranges__overlap():
    assert m.merge_port_ranges([(10, 20), (15, 30)]) == [(10, 30)]


def test_merge_port_ranges__touching_ranges_join():
    assert m.merge_port_ranges([(80, 90), (91, 100)]) == [(80, 100)]


def test_merge_port_ranges__gap_stays():
    assert m.merge_port_ranges([(80, 90), (92, 100)]) == [(80, 90), (92, 100)]


def test_merge_port_ranges__contained_range_and_sorting():
    assert m.merge_port_ranges([(50, 60), (1, 100)]) == [(1, 100)]


def test_merge_port_ranges__empty():
    assert m.merge_port_ranges([]) == []


def test_classify_port__well_known_edge():
    assert m.classify_port(1023) == "well-known"


def test_classify_port__registered_edges():
    assert m.classify_port(1024) == "registered"
    assert m.classify_port(49151) == "registered"


def test_classify_port__dynamic_edge():
    assert m.classify_port(49152) == "dynamic"


def test_classify_port__zero_raises():
    with pytest.raises(ValueError):
        m.classify_port(0)


def test_port_in_ranges__low_bound():
    assert m.port_in_ranges([(100, 200)], 100) is True


def test_port_in_ranges__high_bound():
    assert m.port_in_ranges([(100, 200)], 200) is True


def test_port_in_ranges__empty():
    assert m.port_in_ranges([], 80) is False
